#!/usr/bin/env python3
"""Реестр экосистемы Ryazhenka — один источник правды для связей между репозиториями.

scripts/ecosystem.json -> таблица «Состав экосистемы» в README.md, scripts/repos.txt (счётчик загрузок),
блок «Экосистема Ryazhenka» для README любого репозитория и темы (topics).

  python3 scripts/ecosystem.py update-readme                  README.md и scripts/repos.txt хаба
  python3 scripts/ecosystem.py repo-block <Name>              напечатать блок для README репозитория
  python3 scripts/ecosystem.py upsert-readme <README> <Name>  вписать блок в README (без меток — в конец)
  python3 scripts/ecosystem.py topics                         name<TAB>t1,t2,... для публичных
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REGISTRY = os.path.join(HERE, "ecosystem.json")

OWNER_URL = "https://github.com/Dimasick-git/"
HUB_URL = OWNER_URL + "Ryzhenka"
TABLE_MARKER = "ECOSYSTEM"
REPO_MARKER = "RYAZHENKA-ECOSYSTEM"
BASE_TOPICS = ["ryazhenka", "nintendo-switch", "homebrew"]
SWITCH_TOPICS = {"nintendo-switch", "homebrew"}
TOPIC_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,49}$")
REQUIRED = {"name": str, "title": str, "group": str, "about": str,
            "private": bool, "releases": bool, "depends": list, "topics": list}


def load_registry(path=REGISTRY):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _repos(reg):
    return {r["name"]: r for r in reg["repos"]}


def validate(reg):
    errors = []
    groups = {g["id"]: g for g in reg["groups"]}
    names = [r.get("name") for r in reg["repos"]]
    known = set(names)
    for name in sorted({n for n in names if names.count(n) > 1}):
        errors.append(f"{name}: имя повторяется")
    for g in reg["groups"]:
        for t in g.get("topics", []):
            if not TOPIC_RE.match(t):
                errors.append(f"группа {g['id']}: тема {t!r} не подходит GitHub")
    for r in reg["repos"]:
        name = r.get("name", "?")
        for key, typ in REQUIRED.items():
            if not isinstance(r.get(key), typ):
                errors.append(f"{name}: поле {key} отсутствует или не {typ.__name__}")
        if r.get("group") not in groups:
            errors.append(f"{name}: неизвестная группа {r.get('group')}")
        for dep in r.get("depends", []):
            if dep not in known:
                errors.append(f"{name}: неизвестная зависимость {dep}")
        for key in ("title", "about"):
            if "|" in str(r.get(key, "")):
                errors.append(f"{name}: символ | в поле {key} ломает таблицу")
        for t in r.get("topics", []):
            if not TOPIC_RE.match(t):
                errors.append(f"{name}: тема {t!r} не подходит GitHub")
    return errors


def used_by(reg, name):
    return [r["name"] for r in reg["repos"] if name in r.get("depends", [])]


def counter_repos(reg):
    return [r["name"] for r in reg["repos"]
            if not r["private"] and r["releases"] and r.get("count", True)]


def _cell_link(r):
    return "закрытый" if r["private"] else f"[{r['name']}]({OWNER_URL}{r['name']})"


def render_table(reg):
    chunks = []
    for g in reg["groups"]:
        rows = [r for r in reg["repos"] if r["group"] == g["id"]]
        if not rows:
            continue
        lines = [f"### {g['title']}", "", "| Проект | Назначение | Репозиторий |", "|---|---|---|"]
        lines += [f"| **{r['title']}** | {r['about']} | {_cell_link(r)} |" for r in rows]
        chunks.append("\n".join(lines))
    return "\n\n".join(chunks)


def _eol(text):
    return "\r\n" if "\r\n" in text else "\n"


def _marks(marker):
    return f"<!--{marker}-->", f"<!--/{marker}-->"


def _inner(body, eol):
    return body.replace("\r\n", "\n").strip("\n").replace("\n", eol)


def replace_block(text, marker, body):
    start, end = _marks(marker)
    i = text.find(start)
    j = text.find(end, i + len(start)) if i >= 0 else -1
    if i < 0 or j < 0:
        raise ValueError(f"нет меток {start} ... {end}")
    eol = _eol(text)
    return text[:i + len(start)] + eol + _inner(body, eol) + eol + text[j:]


def upsert_block(text, marker, body):
    try:
        return replace_block(text, marker, body)
    except ValueError:
        eol = _eol(text)
        start, end = _marks(marker)
        head = text if (not text or text.endswith("\n")) else text + eol
        return head + eol + start + eol + _inner(body, eol) + eol + end + eol


def _ref(reg, name):
    r = _repos(reg)[name]
    return f"{r['title']} (закрытый)" if r["private"] else f"[{r['title']}]({OWNER_URL}{name})"


def render_repo_block(reg, name):
    r = _repos(reg)[name]
    group = {g["id"]: g["title"] for g in reg["groups"]}[r["group"]]
    lines = ["## Экосистема Ryazhenka", "",
             f"Проект входит в [Ryazhenka CFW]({HUB_URL}), раздел «{group}».", ""]
    deps, users = r.get("depends", []), used_by(reg, name)
    if deps:
        lines.append("- **Использует:** " + ", ".join(_ref(reg, d) for d in deps) + ".")
    if users:
        lines.append("- **Используется в:** " + ", ".join(_ref(reg, u) for u in users) + ".")
    lines.append(f"- Все проекты экосистемы — в [таблице хаба]({HUB_URL}#состав-экосистемы).")
    lines += ["", f"_EN: part of the [Ryazhenka CFW]({HUB_URL}) ecosystem._"]
    return "\n".join(lines)


def topics_for(reg, name):
    r = _repos(reg)[name]
    group_topics = {g["id"]: g.get("topics", []) for g in reg["groups"]}[r["group"]]
    base = [t for t in BASE_TOPICS if r.get("switch", True) or t not in SWITCH_TOPICS]
    out = []
    for t in base + group_topics + r.get("topics", []):
        if t not in out:
            out.append(t)
    return out[:20]


def render_repos_txt(reg, old):
    eol = _eol(old) if old else "\n"
    header = [line for line in old.replace("\r\n", "\n").split("\n")
              if line.startswith("#") and "Генерируется" not in line]
    header.append("# Генерируется из scripts/ecosystem.json: python3 scripts/ecosystem.py update-readme")
    return eol.join(header + [""] + counter_repos(reg)) + eol


def _read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def _write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    cmd, args = argv[0], argv[1:]
    reg = load_registry()
    errors = validate(reg)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    if cmd == "update-readme" and not args:
        readme_path = os.path.join(ROOT, "README.md")
        readme = _read(readme_path)
        new = replace_block(readme, TABLE_MARKER, render_table(reg))
        if new != readme:
            _write(readme_path, new)
            print("README.md: таблица обновлена")
        repos_path = os.path.join(HERE, "repos.txt")
        old = _read(repos_path)
        txt = render_repos_txt(reg, old)
        if txt != old:
            _write(repos_path, txt)
            print("scripts/repos.txt обновлён")
        return 0
    if cmd == "repo-block" and len(args) == 1:
        print(render_repo_block(reg, args[0]))
        return 0
    if cmd == "upsert-readme" and len(args) == 2:
        path, name = args
        text = _read(path)
        new = upsert_block(text, REPO_MARKER, render_repo_block(reg, name))
        if new != text:
            _write(path, new)
            print(f"{path}: блок экосистемы вписан")
        return 0
    if cmd == "topics" and not args:
        for r in reg["repos"]:
            if not r["private"]:
                print(r["name"] + "\t" + ",".join(topics_for(reg, r["name"])))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
