#!/usr/bin/env python3
"""Проверка архива Ryazhenka перед выпуском и списки для обновления. Собирает архив pack_make.py, он вызывает и эту проверку.

    python scripts/pack_check.py Ryazhenkabestcfw.zip --tag v8.2.0            проверить архив
    python scripts/pack_check.py Ryazhenkabestcfw.zip --tag v8.2.0 --write    и вложить в него списки

Проверка: токены и пароли, ключи консоли, журналы и включённые журналы, данные одной консоли, повторяющиеся имена, и та ли
версия записана в Atmosphère. Её показывает консоль, и по ней решают, есть ли обновление: если она не совпадёт с меткой
выпуска, «новая версия» будет предлагаться и после установки. С такими ошибками архив не выпускать: код возврата 1.

Списки, везде «crc32 размер путь». Архивы прошлых выпусков не скачиваются, читается их оглавление.
config/ryazhenka/obsolete.txt — что ставили прошлые выпуски и чего нет в этом: обновление убирает это с карты.
config/ryazhenka/settings.txt — файлы настроек: такой файл обновление заменяет новым. И там, и там — каждая вышедшая версия файла
и только то, что совпало с нашим до байта: изменённое пользователем остаётся.
config/ryazhenka/files.txt — файлы самого этого выпуска. Нужен, когда пак положили на карту без уборки (старый Ryazhenka Updater,
ПК): по нему и по obsolete.txt новый Ryazhenka Updater убирает лишнее при первом запуске.
config/ryazhenka/override_config.txt — вторая копия настроек загрузчика homebrew. Старый Ryazhenka Updater на вопрос «перезаписать .ini?»
мог оставить прежние, а с ними кнопка R открывает /hbmenu.nro, которого в паке больше нет: уборка кладёт эту копию на их место.
"""
import argparse
import collections
import concurrent.futures
import json
import os
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile

REPO = 'Dimasick-git/Ryzhenka'
LIST, SETTINGS, FILES = 'config/ryazhenka/obsolete.txt', 'config/ryazhenka/settings.txt', 'config/ryazhenka/files.txt'
LOADER, LOADER_INI, MENU = 'config/ryazhenka/override_config.txt', 'atmosphere/config/override_config.ini', 'hbmenu.nro'
CACHE = pathlib.Path(tempfile.gettempdir()) / 'ryazhenka-pack-toc'

# Никогда не считается устаревшим: сохранения, кипы, настройки разгона и самой HOME, скачанные патчи FPSLocker, данные консоли,
# патчи системы (привязаны к версии прошивки: без своей версии ничего не делают, а кому-то ещё нужны)
KEEP = ('atmosphere/kips/', 'config/ryazha-clk/', 'config/ryazha-home/', 'config/ryazhenka/', 'saltysd/plugins/', 'saltysd/patches/', 'nintendo/', 'emummc/',
        'jksv/', 'switch/checkpoint/', 'switch/jksv/', 'switch/dbi/', 'atmosphere/config/', 'atmosphere/automatic_backups/', 'atmosphere/exefs_patches/', 'atmosphere/kip_patches/', 'atmosphere/nro_patches/', 'backup/')

SECRET = [('токен GitHub', rb'(?:github_pat_[A-Za-z0-9_]{20,}|gh[opusr]_[A-Za-z0-9]{20,})'), ('бот Telegram', rb'\b\d{8,10}:[A-Za-z0-9_-]{35}\b'),
          ('ключ Google', rb'AIza[0-9A-Za-z_-]{35}'), ('ключ AWS', rb'AKIA[0-9A-Z]{16}'), ('ключ sk-', rb'\bsk-[A-Za-z0-9_-]{20,}'),
          ('закрытый ключ', rb'-----BEGIN [A-Z ]*PRIVATE KEY-----\s+[A-Za-z0-9+/=\r\n]{100,}')]      # один заголовок есть в любой программе с TLS
# «token = …» в ini и "api_key": "…" в json; значение должно быть похоже на ключ, а не на слово
FIELD = re.compile(r'(?:^|[{,\s])["\']?([\w.-]*(?:token|secret|passw|api_?key)[\w.-]*)["\']?\s*[=:]\s*["\']?(?=[\w+/=.-]*\d)(?=[\w+/=.-]*[A-Za-z])([\w+/=.-]{12,})', re.I | re.M)
STOP = [('ключи консоли', r'(^|/)(prod|title|dev)\.keys$|(^|/)prodinfo'), ('данные Nintendo', r'^nintendo/'), ('эмуНАНД', r'^emummc/'),
        ('сотрёт сопряжённые контроллеры (без этого файла Atmosphère возьмёт их список из консоли)', r'^atmosphere/bluetooth_devices\.db$'),
        ('токен для отчётов теперь внутри HOME', r'^config/ryazha-home/github\.ini$')]
WARN = [('журнал', r'\.log$|(^|/)log\.(txt|ini)$|^atmosphere/(logs|crash_reports|fatal_reports|erpt_reports)/'), ('включает запись журнала на карту', r'(^|/)log\.flag$'),
        ('параметры чипа одной консоли', r'(^|/)fuse\.ini$'), ('следы работы', r'\.(bak|old|orig|tmp)$|~$|playlog|\.titles$|saved_playlist|seen_version'),
        ('мусор ПК', r'(^|/)(__macosx|\.ds_store|thumbs\.db|desktop\.ini|\.git)')]
# Одно и то же под двумя именами. Из разных сборок им быть нельзя: fusee берёт часть своего кода из package3, а nyx.bin у hekate один
PAIRS = [('загрузчик Atmosphère', 'atmosphere/reboot_payload.bin', 'bootloader/payloads/fusee.bin'), ('hekate', 'payload.bin', 'bootloader/update.bin')]
TEXT = ('.ini', '.json', '.txt', '.cfg', '.conf', '.toml', '.yaml', '.yml', '.xml', '.template')


def fetch(url, first=None, last=None, accept=None):
    head = {'User-Agent': 'ryazhenka-pack-check'}
    if accept:
        head['Accept'] = accept
        if os.environ.get('GITHUB_TOKEN'):
            head['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    if first is not None:
        head['Range'] = f'bytes={first}-{last}'
    fail = None
    for _ in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=40) as f:
                data = f.read()
                if first is None or (f.status == 206 and len(data) == last - first + 1):
                    return data
                fail = 'сервер не отдаёт часть файла'
        except OSError as e:
            fail = e
    raise RuntimeError(f'{url}: {fail}')


def parse_toc(tail, base, size, read):
    """оглавление zip по хвосту файла: {имя: (размер, crc)}"""
    at = tail.rfind(b'PK\x05\x06')
    if at < 0:
        raise RuntimeError('у архива нет оглавления')
    count = struct.unpack('<H', tail[at + 10:at + 12])[0]
    length, start = struct.unpack('<II', tail[at + 12:at + 20])
    data = tail[start - base:start - base + length] if start >= base else read(start, start + length - 1)
    files, p = {}, 0
    for _ in range(count):
        if data[p:p + 4] != b'PK\x01\x02':
            raise RuntimeError('оглавление архива обрезано')
        flags, crc = struct.unpack('<H', data[p + 8:p + 10])[0], struct.unpack('<I', data[p + 16:p + 20])[0]
        unpacked, name, extra, comment = struct.unpack('<IHHH', data[p + 24:p + 34])
        raw = data[p + 46:p + 46 + name]
        path = raw.decode('utf-8' if flags & 0x800 else 'cp437', 'replace').replace('\\', '/').lstrip('/')
        if path and not path.endswith('/'):
            files[path] = (unpacked, crc)
        p += 46 + name + extra + comment
    return files


def through_gh(path):
    """тот же запрос от имени вошедшего в gh: у анонимных запросов предел — 60 в час с одного адреса"""
    try:
        return subprocess.run(['gh', 'api', path], capture_output=True, check=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError) as e:
        raise RuntimeError(f'gh не помог: {type(e).__name__}') from None


def releases():
    """список выпусков; когда GitHub не отвечает — сохранённый в прошлый раз"""
    every, page, store = [], 1, CACHE / 'releases.json'
    try:
        while True:
            path = f'repos/{REPO}/releases?per_page=30&page={page}'
            try:
                part = json.loads(fetch('https://api.github.com/' + path, accept='application/vnd.github+json'))
            except RuntimeError:
                part = json.loads(through_gh(path))
            every += part
            if len(part) < 30:
                break
            page += 1
        store.write_text(json.dumps([{'tag_name': r['tag_name'], 'published_at': r['published_at'], 'draft': r['draft'], 'assets': [{k: a[k] for k in ('id', 'name', 'size', 'browser_download_url')} for a in r['assets']]} for r in every]), 'utf-8')
        return every
    except RuntimeError as e:
        if not store.exists():
            raise
        print(f'GitHub не ответил ({e}); список выпусков сохранён {time.strftime("%d.%m %H:%M", time.localtime(store.stat().st_mtime))}: если с тех пор вышел новый, запустите ещё раз позже')
        return json.loads(store.read_text('utf-8'))


def history(skip=()):
    """прошлые выпуски, от старых к новым: [(метка, {имя: (размер, crc)})]; что уже читали — из временной папки"""
    CACHE.mkdir(parents=True, exist_ok=True)
    jobs = [(r['tag_name'], r['published_at'], a) for r in releases() if r['tag_name'].startswith('v') and not r['draft'] and r['tag_name'] not in skip
            for a in r['assets'] if a['name'].lower().endswith('.zip') and 'aio' not in a['name'].lower()]

    def one(job):
        tag, when, a = job
        store = CACHE / f"{a['id']}-{a['size']}.json"
        if store.exists():
            return tag, when, {k: tuple(v) for k, v in json.loads(store.read_text('utf-8')).items()}
        url, size = a['browser_download_url'], a['size']
        base = max(0, size - 70000)
        files = parse_toc(fetch(url, base, size - 1), base, size, lambda x, y: fetch(url, x, y))
        store.write_text(json.dumps(files), 'utf-8')
        return tag, when, files

    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        done = list(pool.map(one, jobs))
    return [(tag, files) for tag, _, files in sorted(done, key=lambda x: x[1])]


def kept(path):
    low = path.lower()
    return low.startswith(KEEP) or '/' not in low and low != 'hbmenu.nro'      # файлы в корне карты — тоже нет, кроме меню homebrew


def tunable(path):
    """файл настроек пользователя: то же правило, что в программе обновления (include/ryazhenka_settings.hpp)"""
    low = path.lower()
    if low.startswith('config/aio-switch-updater/') or low in ('atmosphere/bluetooth_devices.db', 'config/nx-ovlloader/heap_size.bin', 'switch/dbi/dbi.config', 'switch/dbi/dbi.locations'):
        return True
    if not low.endswith('.ini') or low.startswith('atmosphere/config_templates/') or low.endswith('/release.ini'):
        return False
    return not low.startswith('switch/.packages/') or low.endswith('/config.ini')


def blz(d):
    """распаковка раздела KIP (сжат с конца)"""
    size, head, more = struct.unpack('<III', d[-12:])
    b, base = bytearray(d) + bytearray(more), len(d) - size
    at, out = size - head, size + more
    while out:
        at -= 1
        control = b[base + at]
        for _ in range(8):
            if control & 0x80:
                at -= 2
                pair = b[base + at] | b[base + at + 1] << 8
                n, back = min((pair >> 12) + 3, out), (pair & 0xFFF) + 3
                out -= n
                for j in range(base + out, base + out + n):
                    b[j] = b[j + back]
            else:
                at -= 1
                out -= 1
                b[base + out] = b[base + at]
            control = control << 1 & 0xFF
            if not out:
                break
    return bytes(b)


def version(z):
    """версия Ryazhenka внутри Atmosphère: «v8.1.5», None — своей Atmosphère в архиве нет, '' — есть, но не наша"""
    name = next((n for n in z.namelist() if n.lower() == 'atmosphere/package3'), None)
    if not name:
        return None
    d, p = z.read(name), -1
    while (p := d.find(b'KIP1', p + 1)) >= 0:
        if d[p + 4:p + 16].rstrip(b'\0') != b'ams.mitm':
            continue
        text, ro = struct.unpack('<I', d[p + 0x28:p + 0x2C])[0], struct.unpack('<I', d[p + 0x38:p + 0x3C])[0]      # сколько код и константы занимают в файле
        raw = d[p + 0x100 + text:p + 0x100 + text + ro]
        m = re.search(rb'RYZ (v\d+\.\d+\.\d+)', blz(raw) if d[p + 0x1F] & 2 else raw)
        if m:
            return m.group(1).decode()
    return ''


def settings(path, here):
    """настройки программы, которая в паке осталась: лежат прямо в config/<программа>/ и могли совпасть с нашими"""
    parts = path.lower().split('/')
    return len(parts) == 3 and parts[0] == 'config' and any(n.startswith(f'config/{parts[1]}/') for n in here)


def obsolete(past, now):
    """{путь: {(размер, crc): последняя метка}} — было в прошлых выпусках, а в этом нет"""
    here = {n.lower() for n in now}
    gone, spell = collections.defaultdict(dict), {}
    for tag, files in past:
        for name, ver in files.items():
            low = name.lower()
            if low in here or low in (LIST, SETTINGS, FILES) or kept(name) or settings(name, here):
                continue
            spell[low] = name                         # написание имени — как в последнем выпуске
            gone[low][tuple(ver)] = tag
    return {spell[k]: v for k, v in gone.items()}


def render(gone, tag):
    lines = ['ryazhenka-obsolete 1', f'# {tag}: что ставили прошлые выпуски и чего нет в этом; crc32 размер путь']
    for path in sorted(gone, key=str.lower):
        for size, crc in sorted(gone[path]):
            lines.append(f'{crc:08x} {size} {path}')
    return ('\n'.join(lines) + '\n').encode('utf-8')


def shipped(packs, tag):
    """все вышедшие версии файлов настроек, этот выпуск — последним"""
    seen, spell = collections.defaultdict(set), {}
    for _, files in packs:
        for name, ver in files.items():
            if tunable(name):
                seen[name.lower()].add(tuple(ver))
                spell[name.lower()] = name
    lines = ['ryazhenka-settings 1', f'# все версии настроек, что ставили выпуски до {tag} включительно: такой файл пользователь не менял; crc32 размер путь']
    lines += [f'{crc:08x} {size} {spell[low]}' for low in sorted(seen) for size, crc in sorted(seen[low])]
    return ('\n'.join(lines) + '\n').encode('utf-8')


def itself(now, tag):
    """файлы этого выпуска, без самих списков"""
    lines = ['ryazhenka-files 1', f'# {tag}: файлы этого выпуска; crc32 размер путь']
    lines += [f'{crc:08x} {size} {name}' for name, (size, crc) in sorted(now.items(), key=lambda x: x[0].lower()) if name.lower() not in (LIST, SETTINGS, FILES, LOADER)]
    return ('\n'.join(lines) + '\n').encode('utf-8')


def loader(z):
    """настройки загрузчика homebrew в архиве; пусто — их нет"""
    return next((z.read(i) for i in z.infolist() if i.filename.lower() == LOADER_INI), b'')


def opens_menu(ini):
    """открывает ли Atmosphère с такими настройками (b'' — без файла) /hbmenu.nro. Читаем, как она и как OpensMenu в upd_clean.hpp: строка
    с отступом продолжает прошлую, « ;» начинает заметку, а без ключей включены и Альбом, и R"""
    space, any_app, ids, path, section, name = b' \t\n\v\f\r', True, [True] + [False] * 7, b'atmosphere/hbl.nsp', b'', b''

    def cut(s, stop=b''):
        """до первого знака из stop или до заметки"""
        was = False
        for n, c in enumerate(s):
            if c in stop or was and c == 0x3b:
                return n
            was = c in space
        return len(s)

    for n, line in enumerate(re.findall(rb'[^\n]{0,1150}(?:\n|[^\n])', ini)):
        if not n and line.startswith(b'\xef\xbb\xbf'):
            line = line[3:]
        s = line.strip(space)
        if not s or s[0] in b';#':
            continue
        if name and line[0] in space:
            value = s
        elif s[0] == 0x5b:
            end = 1 + cut(s[1:], b']')
            if s[end:end + 1] == b']':
                section, name = s[1:end].lower(), b''
            continue
        else:
            end = cut(s, b'=:')
            if s[end:end + 1] not in (b'=', b':'):
                continue
            name, value = s[:end].strip(space).lower(), s[end + 1:]
            value = value[:cut(value)].strip(space)
        value, number = value.lower(), re.fullmatch(rb'program_id(?:_([0-7]))?', name)
        if section != b'hbl_config':
            continue
        if name == b'override_any_app':
            any_app = value in (b'true', b'1') or any_app and value not in (b'false', b'0')
        elif name == b'path':
            path = value.replace(b'\\', b'/').lstrip(b'/')
        elif number:
            digits = re.match(rb'[+-]?(?:0x)?([0-9a-f]+)', value)
            ids[int(number[1] or 0)] = bool(digits and int(digits[1], 16))
    return path == b'atmosphere/hbl.nsp' and (any_app or any(ids))


def lint(z):
    stop, warn, seen = [], [], {}
    for i in z.infolist():
        if i.is_dir():
            continue
        low = i.filename.lower()
        if low in seen:
            stop.append(f'два файла с одним именем: {i.filename}')
        seen[low] = i.filename
        if low.startswith('/') or '..' in low.split('/') or re.search(r'[\\:*?"<>|\x00-\x1f]', i.filename):
            stop.append(f'такое имя на карту не записать: {i.filename!r}')
        for why, rule in STOP:
            if re.search(rule, low):
                stop.append(f'{why}: {i.filename}')
        for why, rule in WARN:
            if re.search(rule, low):
                warn.append(f'{why}: {i.filename}')
        data = z.read(i) if i.file_size < 32 << 20 else b''
        found = [name for name, rule in SECRET if re.search(rule, data)]
        if not found and low.endswith(TEXT) and not low.endswith('.template'):
            found = [f'поле «{m.group(1)}»' for m in FIELD.finditer(data.decode('utf-8', 'replace'))]
        if found:
            stop.append(f"секрет ({', '.join(dict.fromkeys(found))}): {i.filename}")
    for what, a, b in PAIRS:
        if a in seen and b in seen and z.read(seen[a]) != z.read(seen[b]):
            stop.append(f'{what}: {seen[a]} и {seen[b]} из разных сборок')
    if MENU not in seen and opens_menu(loader(z)):
        stop.append(f'Альбом или R при запуске игры открывали бы /{MENU}, а его в паке нет (ошибка 2347-0003): {LOADER_INI}' + ('' if LOADER_INI in seen else ', файла нет'))
    return stop, warn


def write(path, lists):
    """вложить списки {имя: содержимое}; прежние в архиве заменяются"""
    tmp = path.with_suffix('.tmp')
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as dst:
        for i in src.infolist():
            if i.filename.lower() in lists:
                continue
            with src.open(i) as a, dst.open(i, 'w') as b:
                shutil.copyfileobj(a, b, 1 << 20)
        for name, data in sorted(lists.items()):
            dst.writestr(zipfile.ZipInfo(name, max((i.date_time for i in src.infolist()), default=(1980, 1, 1, 0, 0, 0))), data, zipfile.ZIP_DEFLATED, 9)
    with zipfile.ZipFile(tmp) as z:
        bad = z.testzip()
        if bad:
            raise RuntimeError(f'записанный архив не читается: {bad}')
    os.replace(tmp, path)


def run(pack, tag='', put=False, out=None):
    """True — архив можно выпускать"""
    with zipfile.ZipFile(pack) as z:
        stop, warn = lint(z)
        now = {i.filename: (i.file_size, i.CRC) for i in z.infolist() if not i.is_dir()}
        inside, hbl = version(z), loader(z)
    print(f'{pack.name}: файлов {len(now)}, Atmosphère внутри: ' + (inside or ('не Ryazhenka' if inside == '' else 'нет')))
    if tag and inside is not None and inside != tag:
        stop.append(f'Atmosphère называет себя «{inside or "не Ryazhenka"}», а выпуск — {tag}: обновление будет предлагаться и после установки')
    for s in stop:
        print('НЕЛЬЗЯ ВЫПУСКАТЬ', s)
    for s in warn:
        print('лишнее', s)
    past = history(skip=(tag,) if tag else ())
    gone = obsolete(past, now)
    lists = {LIST: render(gone, tag or 'этот выпуск'), SETTINGS: shipped(past + [(tag, now)], tag or 'этого'), FILES: itself(now, tag or 'этот выпуск')}
    if hbl:
        lists[LOADER] = hbl
    prev = past[-1][1] if past else {}
    here = {n.lower() for n in now}
    fresh = [n for n in prev if n.lower() not in here and not kept(n)]
    print(f'выпусков в истории {len(past)}, устаревших файлов {len(gone)} (версий {sum(map(len, gone.values()))}), списки {sum(map(len, lists.values())) >> 10} КБ')
    print(f'после {past[-1][0] if past else "—"} ушло {len(fresh)}:', *sorted(fresh)[:20], *(['…'] if len(fresh) > 20 else []), sep='\n  ')
    if out:
        out.write_bytes(lists[LIST])
    if put and stop:
        print('списки не вложены: сначала уберите то, с чем архив нельзя выпускать')
    elif put:
        write(pack, lists)
        print('вложены', *lists)
    return not stop


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('pack', type=pathlib.Path)
    ap.add_argument('--tag', default='', help='метка этого выпуска (уже вышедший с такой меткой прошлым не считается)')
    ap.add_argument('--write', action='store_true', help='вложить списки в архив')
    ap.add_argument('--out', type=pathlib.Path, help='сохранить список устаревших файлов ещё и сюда')
    a = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8')
    return 0 if run(a.pack, a.tag, a.write, a.out) else 1


if __name__ == '__main__':
    sys.exit(main())
