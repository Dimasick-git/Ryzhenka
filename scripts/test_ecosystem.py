"""Тесты scripts/ecosystem.py. Запуск: python3 -m unittest scripts/test_ecosystem.py -v"""
import copy
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ecosystem as eco  # noqa: E402

REAL = os.path.join(HERE, "ecosystem.json")

FIX = {
    "groups": [
        {"id": "a", "title": "Группа А", "topics": ["tesla-overlay"]},
        {"id": "b", "title": "Группа Б", "topics": []},
        {"id": "c", "title": "Пустая", "topics": []},
    ],
    "repos": [
        {"name": "Lib", "title": "Lib", "group": "a", "about": "библиотека",
         "private": False, "releases": False, "depends": [], "topics": ["deko3d"]},
        {"name": "Ovl", "title": "Ovl", "group": "a", "about": "оверлей",
         "private": False, "releases": True, "depends": ["Lib", "Secret"], "topics": []},
        {"name": "Secret", "title": "Secret", "group": "b", "about": "модуль",
         "private": True, "releases": False, "depends": ["Lib"], "topics": []},
        {"name": "Droid", "title": "Droid", "group": "b", "about": "порт",
         "private": False, "releases": True, "depends": [], "topics": [], "switch": False},
    ],
}

DEKO_USERS = {"Ryazhahand-Overlay", "sys-quick", "Ryazha-Status-Monitor", "FPSLocker", "Fizeau",
              "EdiZon", "ovlSysmodules", "ReverseNX-RT", "RCU", "RyazhaTune"}


class Registry(unittest.TestCase):
    def test_validate_real_registry(self):
        self.assertEqual(eco.validate(eco.load_registry(REAL)), [])

    def test_validate_catches_unknown_dep_and_group(self):
        reg = copy.deepcopy(FIX)
        reg["repos"][0]["depends"] = ["Nope"]
        reg["repos"][1]["group"] = "x"
        self.assertEqual(len(eco.validate(reg)), 2)

    def test_used_by(self):
        self.assertEqual(eco.used_by(FIX, "Lib"), ["Ovl", "Secret"])
        self.assertEqual(set(eco.used_by(eco.load_registry(REAL), "libryazhahand-deko")), DEKO_USERS)

    def test_counter_repos(self):
        self.assertEqual(eco.counter_repos(FIX), ["Ovl", "Droid"])
        real = eco.counter_repos(eco.load_registry(REAL))
        self.assertIn("Ryzhenka", real)
        for gone in ("Ryazhenka", "Minecraft-Online-for-switch", "RCU", "Ryazhenka-resore"):
            self.assertNotIn(gone, real)


class Table(unittest.TestCase):
    def test_private_row_has_no_link(self):
        row = [line for line in eco.render_table(FIX).splitlines() if "**Secret**" in line][0]
        self.assertIn("закрытый", row)
        self.assertNotIn("github.com/Dimasick-git/Secret", row)

    def test_table_group_order(self):
        heads = re.findall(r"^### (.+)$", eco.render_table(FIX), re.M)
        self.assertEqual(heads, ["Группа А", "Группа Б"])


class Blocks(unittest.TestCase):
    def test_replace_block_idempotent(self):
        text = "до\n<!--M-->\nстарое\n<!--/M-->\nпосле\n"
        once = eco.replace_block(text, "M", "новое")
        self.assertEqual(eco.replace_block(once, "M", "новое"), once)
        self.assertTrue(once.startswith("до\n<!--M-->\n"))
        self.assertTrue(once.endswith("<!--/M-->\nпосле\n"))
        self.assertNotIn("старое", once)
        with self.assertRaises(ValueError):
            eco.replace_block("нет меток", "M", "x")

    def test_upsert_appends_once(self):
        a = eco.upsert_block("# README\n", "M", "блок")
        self.assertEqual(eco.upsert_block(a, "M", "блок"), a)
        self.assertEqual(a.count("<!--M-->"), 1)
        self.assertTrue(a.startswith("# README\n"))

    def test_crlf_preserved(self):
        t = "a\r\n<!--M-->\r\nold\r\n<!--/M-->\r\nb\r\n"
        for r in (eco.replace_block(t, "M", "x\ny"), eco.upsert_block("a\r\nb\r\n", "M", "x\ny")):
            self.assertNotIn("\n", r.replace("\r\n", ""))

    def test_repo_block_links(self):
        blk = eco.render_repo_block(FIX, "Ovl")
        self.assertIn("[Lib](https://github.com/Dimasick-git/Lib)", blk)
        self.assertIn("Secret (закрытый)", blk)
        self.assertNotIn("github.com/Dimasick-git/Secret", blk)
        self.assertIn("https://github.com/Dimasick-git/Ryzhenka", blk)


class Topics(unittest.TestCase):
    def test_topics_valid(self):
        self.assertEqual(eco.topics_for(FIX, "Lib"),
                         ["ryazhenka", "nintendo-switch", "homebrew", "tesla-overlay", "deko3d"])
        droid = eco.topics_for(FIX, "Droid")
        self.assertNotIn("nintendo-switch", droid)
        self.assertNotIn("homebrew", droid)
        reg = eco.load_registry(REAL)
        for r in reg["repos"]:
            topics = eco.topics_for(reg, r["name"])
            self.assertIn("ryazhenka", topics)
            self.assertLessEqual(len(topics), 20)
            for t in topics:
                self.assertRegex(t, r"^[a-z0-9][a-z0-9-]{0,49}$")


if __name__ == "__main__":
    unittest.main()
