#!/usr/bin/env python3
"""Сборка архива Ryazhenka: прошлый выпуск, новые части поверх него и проверка (pack_check.py).

    python scripts/pack_make.py --base v8.1.5.zip --parts parts.txt --tag v8.2.0 --out Ryazhenkabestcfw.zip

parts.txt — по строке на часть, «#» начинает пояснение:

    C:/…/ryazhenka-updater.nro   -> switch/aio-switch-updater/aio-switch-updater.nro    md5:4ec910f5
    C:/…/Ryazha-clk.zip          -> /                    архив: его файлы ложатся поверх прежних
    C:/…/Fizeau/                 => switch/Fizeau/       папка или архив целиком: чего в ней нет, уходит и из пака
    - switch/haze.nro                                    убрать файл или папку (папка — со слэшем на конце)

Хэш (md5 или sha256, можно первые 8 знаков) — тот, с которым часть проверили на консоли: другой файл в пак не попадёт.
Строки ложатся по порядку, и архив ниже может перекрыть отдельный файл, названный выше (exosphere.bin есть в трёх архивах). Тогда
сборка останавливается: строку с файлом надо поставить после архива.
То, чему в паке не место никогда (DROP ниже), убирается само. Порядок файлов и время в архиве постоянные: из одних и тех же
частей с одной датой выходит один и тот же архив, байт в байт.
"""
import argparse
import datetime
import hashlib
import pathlib
import re
import sys
import zipfile
import zlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pack_check

# Попало в прошлые выпуски с чьей-то карты
DROP = {
    'config/ryazha-home/github.ini': 'токен для отчётов теперь внутри HOME',
    'atmosphere/bluetooth_devices.db': 'пустой список стирал сопряжённые контроллеры',
    'config/ryazhahand/fuse.ini': 'параметры чипа одной консоли, меню читает их само',
    'saltysd/flags/log.flag': 'включал запись журнала на карту',
    'atmosphere/logs/dns_mitm_startup.log': 'журнал',
    'config/sys-patch/log.ini': 'журнал',
    'config/sys-dock/log.ini': 'журнал',
    'readme.md': 'описание отдельного архива, в корне карты оно сбивает с толку',
}
LINE = re.compile(r'^(?P<src>.+?)\s*(?P<how>[-=])>\s*(?P<dst>.+?)(?:\s+(?P<alg>md5|sha256):(?P<sum>[0-9a-f]{8,64}))?$', re.I)


class Bad(Exception):
    pass


def parse(text):
    """[(что, куда, целиком ли, (вид хэша, хэш) или None)], {что убрать}"""
    parts, drop = [], []
    for number, line in enumerate(text.splitlines(), 1):
        line = re.sub(r'(^|\s)#.*', '', line).strip()
        if not line:
            continue
        if line.startswith('- '):
            drop.append(line[2:].strip().lstrip('/'))
            continue
        m = LINE.match(line)
        if not m:
            raise Bad(f'строка {number} непонятна: {line}')
        parts.append((m['src'].strip('"'), m['dst'].lstrip('/'), m['how'] == '=', (m['alg'].lower(), m['sum'].lower()) if m['alg'] else None))
    return parts, drop


def load(src, dst, want):
    """{путь в паке: содержимое} одной части"""
    p = pathlib.Path(src)
    if p.is_dir():
        if want:
            raise Bad(f'у папки нет хэша: {src}')
        return {dst + f.relative_to(p).as_posix(): f.read_bytes() for f in sorted(p.rglob('*')) if f.is_file()}
    if not p.is_file():
        raise Bad(f'нет файла: {src}')
    data = p.read_bytes()
    if want and not hashlib.new(want[0], data).hexdigest().startswith(want[1]):
        raise Bad(f'{src}: {want[0]} {hashlib.new(want[0], data).hexdigest()}, а проверяли {want[1]}')
    if not dst or dst.endswith('/'):
        if p.suffix.lower() != '.zip':
            return {dst + p.name: data}
        with zipfile.ZipFile(p) as z:
            return {dst + i.filename.replace('\\', '/').lstrip('/'): z.read(i) for i in z.infolist() if not i.is_dir()}
    return {dst: data}


def build(base, parts, drop, say=print):
    """новое содержимое {путь: данные} и пустые папки"""
    files, folders = {}, set()
    with zipfile.ZipFile(base) as z:
        for i in z.infolist():
            if i.is_dir():
                folders.add(i.filename)
            else:
                files[i.filename] = z.read(i)
    spell = {n.lower(): n for n in files}
    was, by, named = dict(files), {}, {}        # by — из какой части файл, named — файлы, названные своей строкой

    def put(name, data, part):
        low = name.lower()                      # на карте это один и тот же файл, как ни напиши
        files.pop(spell.get(low), None)
        spell[low] = spell.get(low, name)
        files[spell[low]] = data
        by[spell[low]] = part

    def out(name):
        low = name.lower()
        hit = [n for n in files if n.lower() == low or low.endswith('/') and n.lower().startswith(low)]
        for n in hit:
            del files[n]
            spell.pop(n.lower())
        return hit

    for name in DROP:
        for n in out(name):
            say(f'- {n}: {DROP[name]}')
    for src, dst, whole, want in parts:
        new = load(src, dst, want)
        if not new:
            raise Bad(f'в части нет файлов: {src}')
        if whole:
            if not dst.endswith('/'):
                raise Bad(f'«=>» заменяет папку, а здесь файл: {dst}')
            keep = {n.lower() for n in new}
            for n in [n for n in files if n.lower().startswith(dst.lower()) and n.lower() not in keep]:
                out(n)
                say(f'- {n}: в новой части его нет')
        same = 0
        for name, data in new.items():
            old = was.get(spell.get(name.lower()))
            if name.lower() in DROP:
                say(f'! {name} из {pathlib.Path(src).name} не взят: {DROP[name.lower()]}')
                continue
            put(name, data, src)
            n = spell[name.lower()]
            if old == data:
                same += 1
            else:
                say(f'{"~" if old is not None else "+"} {n}: ' + (f'{len(old)} {zlib.crc32(old):08x} → ' if old is not None else '') + f'{len(data)} {zlib.crc32(data):08x}')
        if same == len(new):
            say(f'! {src}: ничего нового, в прошлом выпуске уже это')
        if list(new) == [dst]:
            named[dst] = src, new[dst]
    for name, (src, data) in named.items():
        now = spell.get(name.lower())
        if files.get(now) != data:
            raise Bad(f'{name}: {src} перекрыла другая часть, {by.get(now)}. Поставьте строку с файлом ниже неё')
    for name in drop:
        hit = out(name)
        for n in hit:
            say(f'- {n}')
        if not hit:
            raise Bad(f'убирать нечего: {name}')
    empty = {f for f in folders if not any(n.lower().startswith(f.lower()) for n in files)}
    # папка, что была не пустой, а теперь пуста, нужна программам, которые в неё пишут
    return files, {f for f in empty if not any(e != f and e.startswith(f) for e in empty)}


def save(path, files, folders, date):
    stamp = (date.year, date.month, date.day, 0, 0, 0)
    tmp = path.with_suffix('.part')
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted([*files, *folders], key=lambda n: (n.lower(), n)):
            i = zipfile.ZipInfo(name, stamp)
            i.create_system, i.external_attr = 0, 0x10 if name.endswith('/') else 0x20
            z.writestr(i, files.get(name, b''), zipfile.ZIP_STORED if name.endswith('/') else zipfile.ZIP_DEFLATED, 9)
    with zipfile.ZipFile(tmp) as z:
        if z.testzip():
            raise Bad('записанный архив не читается')
    tmp.replace(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--base', type=pathlib.Path, required=True, help='архив прошлого выпуска')
    ap.add_argument('--parts', type=pathlib.Path, required=True, help='список новых частей')
    ap.add_argument('--tag', required=True, help='метка этого выпуска: v8.2.0')
    ap.add_argument('--out', type=pathlib.Path, required=True)
    ap.add_argument('--date', type=datetime.date.fromisoformat, default=datetime.date.today(), help='дата файлов в архиве, ГГГГ-ММ-ДД; без неё — сегодня')
    a = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8')
    try:
        parts, drop = parse(a.parts.read_text('utf-8-sig'))
        files, folders = build(a.base, parts, drop)
        save(a.out, files, folders, a.date)
    except Bad as e:
        print('НЕ СОБРАН', e)
        return 1
    print(f'{a.out}: {len(files)} файлов')
    ok = pack_check.run(a.out, a.tag, put=True)
    data = a.out.read_bytes()
    print(f'{len(data)} байт, sha256 {hashlib.sha256(data).hexdigest()}' + ('' if ok else ' — ВЫПУСКАТЬ НЕЛЬЗЯ, причины выше'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
