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
        {"id": "a", "title": "Группа А", "emoji": "🧩", "topics": ["tesla-overlay"]},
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
              "EdiZon", "ovlSysmodules", "ReverseNX-RT", "RCU", "RyazhaTune", "Sys-clk"}


def md013_ok(line):
    """markdownlint MD013 (120, не strict): длиннее можно, только если за 120-м символом нет пробелов."""
    return len(line) <= 120 or " " not in line[120:]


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


class Private(unittest.TestCase):
    def test_private_repo_never_rendered(self):
        for text in (eco.render_table(FIX), eco.render_graph(FIX),
                     eco.render_repo_block(FIX, "Ovl"), eco.render_repo_block(FIX, "Lib")):
            self.assertNotIn("Secret", text)

    def test_no_private_names_in_real_output(self):
        reg = eco.load_registry(REAL)
        hidden = [r["name"] for r in reg["repos"] if r["private"]]
        outputs = [eco.render_table(reg), eco.render_graph(reg)]
        outputs += [eco.render_repo_block(reg, r["name"]) for r in eco.public(reg)]
        for text in outputs:
            for name in hidden:
                self.assertNotRegex(text, rf"(?<![\w-]){re.escape(name)}(?![\w-])")


class Table(unittest.TestCase):
    def test_table_group_order_without_emoji(self):
        heads = re.findall(r"^### (.+)$", eco.render_table(FIX), re.M)
        self.assertEqual(heads, ["Группа А", "Группа Б"])

    def test_version_badges(self):
        table = eco.render_table(FIX)
        ovl = [line for line in table.splitlines() if "**Ovl**" in line][0]
        lib = [line for line in table.splitlines() if "**Lib**" in line][0]
        self.assertIn("img.shields.io/github/v/release/Dimasick-git/Ovl", ovl)
        self.assertIn("img.shields.io/github/last-commit/Dimasick-git/Lib", lib)
        self.assertIn("[**Ovl**](https://github.com/Dimasick-git/Ovl)", ovl)


class NightlyBadge(unittest.TestCase):
    def test_prerelease_badge_only_where_flagged(self):
        table = eco.render_table(eco.load_registry(REAL))
        hub = [line for line in table.splitlines() if "[**Ryazhenka**]" in line][0]
        rumble = [line for line in table.splitlines() if "[**Switch Lite Rumble**]" in line][0]
        self.assertNotIn("include_prereleases", hub)  # ночной предрелиз хаба не должен стать «версией»
        self.assertIn("include_prereleases", rumble)  # у Rumble есть только предрелизы


class Graph(unittest.TestCase):
    def test_graph_edges_from_dependency_to_user(self):
        g = eco.render_graph(FIX)
        self.assertTrue(g.startswith("```mermaid\n") and g.endswith("\n```"))
        self.assertRegex(g, r"\bLib\b.* --> .*\bOvl\b")
        self.assertNotIn("Droid", g)  # без связей — только в таблице

    def test_real_graph_has_hub_and_library(self):
        g = eco.render_graph(eco.load_registry(REAL))
        self.assertIn("Ryzhenka", g)
        self.assertIn("libryazhahand_deko --> Ryazhahand_Overlay", g)
        self.assertNotIn("subgraph", g)  # рамки групп путают раскладку; группа видна по цвету
        self.assertIn(":::hub", g)
        self.assertNotIn("🥛", g)
        self.assertNotRegex(g, r"[\U0001F300-\U0001FAFF]")

    def test_mindmap(self):
        m = eco.render_mindmap(FIX)
        self.assertTrue(m.startswith("```mermaid\nmindmap\n") and m.endswith("\n```"))
        self.assertIn("Группа А", m)
        self.assertNotRegex(m, r"[\U0001F300-\U0001FAFF]")
        self.assertIn("Droid", m)
        self.assertNotIn("Secret", m)
        self.assertNotIn("Пустая", m)
        reg = eco.load_registry(REAL)
        real = eco.render_mindmap(reg)
        for r in eco.public(reg):
            if r["name"] != eco.HUB:
                self.assertIn(r["title"], real)


class Blocks(unittest.TestCase):
    def test_replace_block_idempotent(self):
        text = "до\n<!--M-->\nстарое\n<!--/M-->\nпосле\n"
        once = eco.replace_block(text, "M", "новое")
        self.assertEqual(eco.replace_block(once, "M", "новое"), once)
        self.assertTrue(once.startswith("до\n<!--M-->\n"))
        self.assertTrue(once.endswith("<!--/M-->\nпосле\n"))
        self.assertNotIn("старое", once)
        self.assertIn("<!--M-->\n\nновое\n\n<!--/M-->", once)  # MD022: заголовок блока не вплотную к метке
        with self.assertRaises(ValueError):
            eco.replace_block("нет меток", "M", "x")

    def test_replace_inline(self):
        self.assertEqual(eco.replace_inline("a **<!--N-->5<!--/N-->** b", "N", "7"), "a **<!--N-->7<!--/N-->** b")
        with self.assertRaises(ValueError):
            eco.replace_inline("нет", "N", "7")

    def test_upsert_appends_once(self):
        a = eco.upsert_block("# README\n", "M", "блок")
        self.assertEqual(eco.upsert_block(a, "M", "блок"), a)
        self.assertEqual(a.count("<!--M-->"), 1)
        self.assertTrue(a.startswith("# README\n"))

    def test_crlf_preserved(self):
        t = "a\r\n<!--M-->\r\nold\r\n<!--/M-->\r\nb\r\n"
        for r in (eco.replace_block(t, "M", "x\ny"), eco.upsert_block("a\r\nb\r\n", "M", "x\ny")):
            self.assertNotIn("\n", r.replace("\r\n", ""))

    def test_repo_block(self):
        blk = eco.render_repo_block(FIX, "Ovl")
        self.assertIn("[Lib](https://github.com/Dimasick-git/Lib)", blk)
        self.assertIn("https://github.com/Dimasick-git/Ryzhenka", blk)
        self.assertIn("https://t.me/Ryazhenkacfw", blk)
        self.assertNotRegex(blk, r"(^|\s)_\S")  # MD049: без курсива подчёркиванием
        self.assertNotRegex(blk, r"<(?!!--)[a-zA-Z]")  # MD033 у PPSSPP: без HTML
        reg = eco.load_registry(REAL)
        for r in eco.public(reg):
            for line in eco.render_repo_block(reg, r["name"]).splitlines():
                self.assertTrue(md013_ok(line), f"{r['name']}: {line}")
        deko = eco.render_repo_block(reg, "libryazhahand-deko")
        self.assertIn("\n  - [Ryzhand Overlay](https://github.com/Dimasick-git/Ryazhahand-Overlay)", deko)


class Cli(unittest.TestCase):
    def test_repo_block_prints_on_cp1251_console(self):
        import io
        buf = io.BytesIO()
        old = sys.stdout
        console = io.TextIOWrapper(buf, encoding="cp1251")  # консоль Windows
        sys.stdout = console
        try:
            code = eco.main(["repo-block", "libryazhahand-deko"])
            console.flush()
        finally:
            sys.stdout = old
            console.detach()  # иначе обёртка закроет buf
        self.assertEqual(code, 0)
        self.assertIn("## Экосистема Ryazhenka", buf.getvalue().decode("utf-8"))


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
