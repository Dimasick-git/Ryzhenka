"""Проверка scripts/pack_check.py и scripts/pack_make.py без сети:  python scripts/test_pack_check.py"""
import datetime
import hashlib
import io
import pathlib
import struct
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pack_check as pc
import pack_make as pm


def pack(files):
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)
    return b


def lint(files):
    with zipfile.ZipFile(pack(files)) as z:
        return pc.lint(z)


# меню в паке нет, и настройки загрузчика homebrew его не открывают
OFF = {pc.LOADER_INI: b'[hbl_config]\nprogram_id_0=0000000000000000\noverride_any_app=false\n'}


class Lint(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(lint({**OFF, 'atmosphere/package3': b'x' * 5000, 'switch/.overlays/a.ovl': b'-----BEGIN PRIVATE KEY-----\0', 'config/a.ini': b'token = \n[x]\n',
                               'lang/ru.json': '{"token": "Введите токен GitHub", "password": "Password12"}'.encode()}), ([], []))

    def test_stop(self):
        for name, data in {'atmosphere/bluetooth_devices.db': b'\0' * 8, 'config/ryazha-home/github.ini': b'token=\n', 'config/x.ini': b'token = github_pat_' + b'A1' * 20, 'a/b.json': b'{"api_key": "abcdefgh12345678"}', 'switch/prod.keys': b'1', 'Nintendo/Contents/a': b'1',
                           'emuMMC/emummc.ini': b'1', 'a/../b': b'1', 'x.bin': b'-----BEGIN RSA PRIVATE KEY-----\n' + b'QUJD' * 40, 'a:b': b'1'}.items():
            self.assertTrue(lint({**OFF, name: data})[0], name)
        self.assertTrue(lint({**OFF, 'A/x': b'1', 'a/X': b'2'})[0], 'на FAT это один файл')

    def test_loader(self):
        head = b'[hbl_config]\n'
        self.assertEqual((lint(OFF), lint({'hbmenu.nro': b'1'})), (([], []), ([], [])))
        self.assertTrue(lint({'a.txt': b'1'})[0], 'без файла Atmosphère открывает меню сама')
        for on in (b'', b'override_any_app=false\n', b'program_id_0=0\n', b'program_id_0=0\noverride_any_app=true\n', b'program_id_0=0\noverride_any_app=false\nprogram_id_3=0100AAAA00000000\n',
                   b'  program_id_0=0\n  override_any_app=false\n', b'; override_any_app=false\nprogram_id_0=0\n', b'program_id_0=0\n[default_config]\noverride_any_app=false\n'):
            self.assertTrue(lint({pc.LOADER_INI: head + on})[0], on)
            self.assertEqual(lint({pc.LOADER_INI: head + on, 'hbmenu.nro': b'1'}), ([], []), on)
        for off in (b'program_id=0\r\nOverride_Any_App = 0 ; no\r\n', b'path=/atmosphere/my.nsp\n', b'override_any_app=true\nprogram_id_0=0x0\noverride_any_app:FALSE\n'):
            self.assertEqual(lint({pc.LOADER_INI: head + off}), ([], []), off)
        with zipfile.ZipFile(pack(OFF)) as z:
            self.assertEqual(pc.loader(z), OFF[pc.LOADER_INI])

    def test_pairs(self):
        for _, a, b in pc.PAIRS:
            self.assertEqual(lint({**OFF, a: b'1', b.upper(): b'1'}), ([], []))
            self.assertEqual(lint({**OFF, b: b'1'}), ([], []))
            self.assertEqual(len(lint({**OFF, a: b'1', b.upper(): b'2'})[0]), 1, a)

    def test_warn(self):
        for name in ('config/sys-patch/log.ini', 'SaltySD/flags/log.flag', 'atmosphere/logs/dns_mitm_startup.log', 'config/ryazhahand/fuse.ini', 'config/sys-con/log.txt', 'a.bak', '__MACOSX/a', 'config/sphaira/playlog.ini'):
            stop, warn = lint({**OFF, name: b'x'})
            self.assertTrue(warn and not stop, name)


def squeeze(t):
    """сжать так же, как раздел KIP: с конца, буквами и повторами того, что лежит выше"""
    out, end = bytearray(), len(t)
    while end:
        control, piece = 0, bytearray()
        for bit in range(8):
            best = (0, 0)
            for back in range(3, min(0x1002, len(t) - end) + 1):
                n = 0
                while n < min(18, back, end) and t[end - 1 - n] == t[end - 1 - n + back]:
                    n += 1
                best = max(best, (n, back))
            if best[0] >= 3:
                control |= 0x80 >> bit
                piece += struct.pack('>H', best[0] - 3 << 12 | best[1] - 3)
                end -= best[0]
            elif end:
                end -= 1
                piece.append(t[end])
        out.append(control)
        out += piece
    return bytes(out[::-1]) + struct.pack('<III', len(out) + 12, 12, len(t) - len(out) - 12)


def package3(text, packed):
    """package3 с модулем ams.mitm, у которого среди констант этот текст"""
    ro = squeeze(text) if packed else text
    head = bytearray(0x100)
    head[:12] = b'KIP1ams.mitm'
    head[0x1F] = 2 if packed else 0
    head[0x28:0x2C], head[0x38:0x3C] = struct.pack('<I', 16), struct.pack('<I', len(ro))
    return b'PK31' + b'\0' * 60 + b'KIP1Loader' + b'\0' * 300 + bytes(head) + b'c' * 16 + ro + b'tail'


class Version(unittest.TestCase):
    def read(self, files):
        with zipfile.ZipFile(pack(files)) as z:
            return pc.version(z)

    def test_version(self):
        text = b'0123456789' * 9 + b'%s|RYZ v8.2.0|%c\0' + b'RYZ and something after it ' * 5 + b'\0' * 99
        self.assertEqual(pc.blz(squeeze(text)), text)
        self.assertNotIn(b'v8.2.0|%c\0RYZ', squeeze(text))
        self.assertEqual(self.read({'Atmosphere/package3': package3(text, False)}), 'v8.2.0')
        self.assertEqual(self.read({'atmosphere/package3': package3(text, True)}), 'v8.2.0')
        self.assertEqual(self.read({'atmosphere/package3': package3(b'%s|AMS 1.12.3|%c', False)}), '')
        self.assertIsNone(self.read({'a': b''}))


class Obsolete(unittest.TestCase):
    past = [('v1', {'switch/.overlays/Old.ovl': (3, 1), 'config/a.ini': (1, 9), 'atmosphere/kips/loader.kip': (5, 5), 'SaltySD/plugins/FPSLocker/patches/x': (1, 1)}),
            ('v2', {'switch/.overlays/old.ovl': (4, 2), 'config/a.ini': (1, 9), 'switch/app.nro': (7, 7)})]

    def test_gone(self):
        gone = pc.obsolete(self.past, {'Config/A.ini': (1, 9)})
        self.assertEqual(gone, {'switch/.overlays/old.ovl': {(3, 1): 'v1', (4, 2): 'v2'}, 'switch/app.nro': {(7, 7): 'v2'}})
        text = pc.render(gone, 'v3').decode()
        self.assertEqual(text.splitlines()[0], 'ryazhenka-obsolete 1')
        self.assertIn('00000001 3 switch/.overlays/old.ovl\n00000002 4 switch/.overlays/old.ovl\n', text)

    def test_settings_of_living_program(self):
        past = [('v1', {n: (1, 1) for n in ('config/Fizeau/ui_language.ini', 'config/Fizeau/old/ru.json', 'config/sys-clk/config.ini', 'atmosphere/exefs_patches/x/1.ips', 'boot.ini')})]
        self.assertEqual(sorted(pc.obsolete(past, {'config/fizeau/config.ini': (1, 2)})), ['config/Fizeau/old/ru.json', 'config/sys-clk/config.ini'])

    def test_wrong_list_of_controllers_leaves_the_card(self):
        past = [('v1', {'config/ryazha-home/github.ini': (9, 9), 'atmosphere/bluetooth_devices.db': (8, 0)})]
        self.assertEqual(sorted(pc.obsolete(past, {'a': (1, 1)})), ['atmosphere/bluetooth_devices.db'])         # папку HOME обновление не чистит

    def test_menu_in_the_root(self):
        past = [('v1', {'hbmenu.nro': (5, 1), 'payload.bin': (6, 2)})]
        self.assertEqual(pc.obsolete(past, {'atmosphere/package3': (1, 1)}), {'hbmenu.nro': {(5, 1): 'v1'}})      # меню больше нет в паке: уходит и с карты
        self.assertEqual(pc.obsolete(past, {'HBMENU.nro': (7, 3)}), {})                                          # заменили другим: новый файл ляжет сам

    def test_itself(self):
        now = {'switch/b.nro': (3, 0x1F), 'Atmosphere/a': (0, 0), pc.LIST: (9, 9), pc.SETTINGS: (9, 9), pc.FILES: (9, 9)}
        self.assertEqual(pc.itself(now, 'v2').decode().splitlines()[1:], ['# v2: файлы этого выпуска; crc32 размер путь', '00000000 0 Atmosphere/a', '0000001f 3 switch/b.nro'])
        self.assertEqual(pc.obsolete([('v1', {pc.FILES: (1, 1)})], {'a/b': (1, 1)}), {})

    def test_settings(self):
        packs = [('v1', {'exosphere.ini': (3, 1), 'a.nro': (1, 1), 'config/ryazhahand/RELEASE.ini': (1, 1)}), ('v2', {'Exosphere.ini': (3, 2), 'switch/.packages/T/package.ini': (1, 1), 'switch/.packages/T/config.ini': (4, 4), 'switch/DBI/dbi.config': (5, 5)})]
        self.assertEqual(pc.shipped(packs, 'v2').decode().splitlines()[2:], ['00000001 3 Exosphere.ini', '00000002 3 Exosphere.ini', '00000004 4 switch/.packages/T/config.ini', '00000005 5 switch/DBI/dbi.config'])

    def test_write(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / 'pack.zip'
            p.write_bytes(pack({'a/b': b'1' * 9000, pc.LIST: b'old'}).getvalue())
            pc.write(p, {pc.LIST: b'new'})
            pc.write(p, {pc.LIST: b'newer'})
            with zipfile.ZipFile(p) as z:
                self.assertEqual(sorted(z.namelist()), sorted(['a/b', pc.LIST]))
                self.assertEqual((z.read(pc.LIST), z.read('a/b')), (b'newer', b'1' * 9000))

    def test_toc(self):
        data = pack({'папка/имя.txt': b'123456789', 'dir/': b'', 'b': b''}).getvalue()
        base = max(0, len(data) - 120)
        got = pc.parse_toc(data[base:], base, len(data), lambda a, b: data[a:b + 1])
        self.assertEqual(got, {'папка/имя.txt': (9, 0xCBF43926), 'b': (0, 0)})


class Make(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.d = pathlib.Path(self.dir.name)
        with zipfile.ZipFile(self.d / 'base.zip', 'w') as z:
            for name, data in {'switch/A/a.nro': b'old', 'switch/A/lang/ru.json': b'{}', 'switch/B.nro': b'b', 'SaltySD/flags/log.flag': b'', 'config/ryazha-home/github.ini': b'token', 'config/x/config.ini': b'x'}.items():
                z.writestr(name, data)
            z.writestr('SaltySD/flags/', b'')
            z.writestr('switch/', b'')
        (self.d / 'new.nro').write_bytes(b'new')
        (self.d / 'dir' / 'sub').mkdir(parents=True)
        (self.d / 'dir' / 'a.nro').write_bytes(b'from the folder')
        (self.d / 'dir' / 'sub' / 'b').write_bytes(b'2')
        with zipfile.ZipFile(self.d / 'part.zip', 'w') as z:
            z.writestr('switch/b.nro', b'other')
            z.writestr('config/y/', b'')
            z.writestr('config/ryazha-home/github.ini', b'token again')

    def tearDown(self):
        self.dir.cleanup()

    def make(self, text):
        log = []
        files, folders = pm.build(self.d / 'base.zip', *pm.parse(text.replace('@', self.d.as_posix())), say=log.append)
        return files, folders, '\n'.join(log)

    def test_replace(self):
        good = hashlib.md5(b'new').hexdigest()
        files, folders, log = self.make(f'# проба\n@/new.nro -> /switch/a/A.nro  md5:{good[:8]}  # пояснение\n@/part.zip -> /\n- switch/A/lang/\n')
        self.assertEqual(files, {'switch/A/a.nro': b'new', 'switch/B.nro': b'other', 'config/x/config.ini': b'x'})        # имя — как было в паке
        self.assertEqual(folders, {'SaltySD/flags/'})
        self.assertIn('~ switch/A/a.nro: 3 ', log)
        self.assertIn('github.ini из part.zip не взят', log)

    def test_whole_folder(self):
        files, _, log = self.make('@/dir/ => switch/A/')
        self.assertEqual(sorted(files), ['config/x/config.ini', 'switch/A/a.nro', 'switch/A/sub/b', 'switch/B.nro'])
        self.assertIn('- switch/A/lang/ru.json: в новой части его нет', log)

    def test_refuse(self):
        for text in ('@/new.nro -> a md5:00000000', '@/none -> a', 'what is this', '- switch/none.nro', '@/new.nro => switch/A/a.nro', '@/dir/ -> x/ sha256:00000000'):
            with self.assertRaises(pm.Bad, msg=text):
                self.make(text)

    def test_named_file_is_not_covered(self):
        files, _, _ = self.make('@/part.zip -> /\n@/new.nro -> switch/B.nro')
        self.assertEqual(files['switch/B.nro'], b'new')
        for text in ('@/new.nro -> switch/B.nro\n@/part.zip -> /', '@/new.nro -> switch/b.nro\n@/dir/a.nro -> switch/B.nro'):
            with self.assertRaisesRegex(pm.Bad, 'перекрыла', msg=text):
                self.make(text)
        files, _, _ = self.make('@/new.nro -> switch/B.nro\n- switch/A/lang/')          # остальное этому не мешает
        self.assertEqual(files['switch/B.nro'], b'new')

    def test_same_bytes(self):
        out = []
        for name in ('1.zip', '2.zip'):
            files, folders, _ = self.make('@/new.nro -> switch/A/a.nro')
            pm.save(self.d / name, dict(reversed(files.items())), folders, datetime.date(2026, 12, 24))
            pc.write(self.d / name, {pc.LIST: b'1', pc.SETTINGS: b'2'})
            out.append((self.d / name).read_bytes())
        self.assertEqual(out[0], out[1])
        with zipfile.ZipFile(self.d / '1.zip') as z:
            self.assertEqual({i.date_time for i in z.infolist()}, {(2026, 12, 24, 0, 0, 0)})
            self.assertTrue(z.getinfo('SaltySD/flags/').is_dir())


if __name__ == '__main__':
    unittest.main()
