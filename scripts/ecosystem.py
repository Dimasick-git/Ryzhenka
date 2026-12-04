#!/usr/bin/env python3
"""Реестр экосистемы Ryazhenka — один источник правды для связей между репозиториями.

scripts/ecosystem.json -> README.md хаба (таблица по группам, карта связей, счётчики), scripts/repos.txt
(счётчик загрузок), общий блок «Экосистема Ryazhenka» для README любого репозитория и темы (topics).
Закрытые репозитории (private) остаются в реестре для связей, но нигде не выводятся.

  python3 scripts/ecosystem.py update-readme                  README.md и scripts/repos.txt хаба
  python3 scripts/ecosystem.py repo-block <Name>              напечатать блок для README репозитория
  python3 scripts/ecosystem.py upsert-readme <README> <Name>  вписать блок в README (без меток — в конец)
  python3 scripts/ecosystem.py topics                         name<TAB>t1,t2,... для публичных
"""
import json
import os
import re
import sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REGISTRY = os.path.join(HERE, "ecosystem.json")

OWNER_URL = "https://github.com/Dimasick-git/"
HUB = "Ryzhenka"
HUB_URL = OWNER_URL + HUB
HUB_ANCHOR = HUB_URL + "#экосистема"  # якорь заголовка «## Экосистема» в README хаба
TG_URL = "https://t.me/Ryazhenkacfw"
RUST, FOREST = "c55a2b", "3e6b48"  # цвета плаката-логотипа: ржавое солнце и лес
HUB_STYLE = "fill:#e8d9b5,stroke:#c55a2b,stroke-width:3px,color:#3b2a1a"

TABLE_MARKER = "ECOSYSTEM"
MAP_MARKER = "ECOSYSTEM-MAP"
GRAPH_MARKER = "ECOSYSTEM-GRAPH"
PROJECTS_MARKER = "ECOSYSTEM-PROJECTS"
COUNT_MARKER = "ECOSYSTEM-COUNT"
REPO_MARKER = "RYAZHENKA-ECOSYSTEM"

BASE_TOPICS = ["ryazhenka", "nintendo-switch", "homebrew"]
SWITCH_TOPICS = {"nintendo-switch", "homebrew"}
TOPIC_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,49}$")
REQUIRED = {"name": str, "title": str, "group": str, "about": str,
            "private": bool, "releases": bool, "depends": list, "topics": list}


# ── реестр ─────────────────────────────────────────────────────────────────────────────────────────────

def load_registry(path=REGISTRY):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _repos(reg):
    return {r["name"]: r for r in reg["repos"]}


def _groups(reg):
    return {g["id"]: g for g in reg["groups"]}


def public(reg):
    return [r for r in reg["repos"] if not r["private"]]


def validate(reg):
    errors = []
    groups = _groups(reg)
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
            if "|" in str(r.get(key, "")) or '"' in str(r.get(key, "")):
                errors.append(f"{name}: символ | или \" в поле {key} ломает таблицу или схему")
        for t in r.get("topics", []):
            if not TOPIC_RE.match(t):
                errors.append(f"{name}: тема {t!r} не подходит GitHub")
    return errors


def used_by(reg, name):
    return [r["name"] for r in reg["repos"] if name in r.get("depends", [])]


def counter_repos(reg):
    return [r["name"] for r in public(reg) if r["releases"] and r.get("count", True)]


def topics_for(reg, name):
    r = _repos(reg)[name]
    group_topics = _groups(reg)[r["group"]].get("topics", [])
    base = [t for t in BASE_TOPICS if r.get("switch", True) or t not in SWITCH_TOPICS]
    out = []
    for t in base + group_topics + r.get("topics", []):
        if t not in out:
            out.append(t)
    return out[:20]


# ── оформление ─────────────────────────────────────────────────────────────────────────────────────────

def _head(group):
    return group["title"]


def _url(name):
    return OWNER_URL + name


def _shield_part(text):
    return quote(text.replace("-", "--").replace("_", "__"), safe="")


def _badge(label, message, color, logo, link):
    src = (f"https://img.shields.io/badge/{_shield_part(label)}-{_shield_part(message)}-{color}"
           f"?style=for-the-badge&logo={logo}&logoColor=white")
    return f"[![{label} {message}]({src})]({link})"


def _version(r):
    url = _url(r["name"])
    if r["releases"]:
        # Предрелизы — только тем, у кого других релизов нет (Rumble): у хаба есть ночной предрелиз nightly.
        pre = "include_prereleases&" if r.get("prerelease_badge") else ""
        src = (f"https://img.shields.io/github/v/release/Dimasick-git/{r['name']}"
               f"?{pre}style=flat-square&label=&color={RUST}")
        return f"[![релиз]({src})]({url}/releases)"
    src = f"https://img.shields.io/github/last-commit/Dimasick-git/{r['name']}?style=flat-square&label=&color={FOREST}"
    return f"[![обновлён]({src})]({url}/commits)"


def render_table(reg):
    chunks = []
    for g in reg["groups"]:
        rows = [r for r in public(reg) if r["group"] == g["id"]]
        if not rows:
            continue
        lines = [f"### {_head(g)}", "", "| Проект | Что это | Версия |", "|---|---|:-:|"]
        lines += [f"| [**{r['title']}**]({_url(r['name'])}) | {r['about']} | {_version(r)} |" for r in rows]
        chunks.append("\n".join(lines))
    return "\n\n".join(chunks)


def _nid(name):
    return re.sub(r"\W", "_", name)


def render_graph(reg):
    """Карта связей: стрелка от того, что используют, к тому, кто использует. Без связей — только в таблице.

    Без рамок групп: с ними раскладка тянет стрелки через всю схему. Группа видна по цвету узла.
    """
    groups = _groups(reg)
    pub = {r["name"] for r in public(reg)}
    edges = [(d, r["name"]) for r in public(reg) for d in r.get("depends", []) if d in pub]
    linked = {n for edge in edges for n in edge}
    lines = ["```mermaid", "flowchart LR"]
    for r in public(reg):
        if r["name"] not in linked:
            continue
        g = groups[r["group"]]
        if r["name"] == HUB:
            lines.append(f'  {_nid(r["name"])}(["{r["title"]}"]):::hub')
        else:
            lines.append(f'  {_nid(r["name"])}["{r["title"]}"]:::g_{g["id"]}')
    lines += [f"  {_nid(a)} --> {_nid(b)}" for a, b in edges]
    lines += [f"  classDef g_{g['id']} {g['style']}" for g in reg["groups"] if g.get("style")]
    lines.append(f"  classDef hub {HUB_STYLE}")
    lines.append("```")
    return "\n".join(lines)


def render_mindmap(reg):
    """Вся экосистема одним взглядом: хаб в центре, вокруг группы с проектами."""
    lines = ["```mermaid", "mindmap", "  root((Ryazhenka))"]
    for g in reg["groups"]:
        rows = [r for r in public(reg) if r["group"] == g["id"] and r["name"] != HUB]
        if not rows:
            continue
        lines.append(f"    {_head(g)}")
        lines += [f"      {r['title']}" for r in rows]
    lines.append("```")
    return "\n".join(lines)


def _ref(reg, name):
    r = _repos(reg)[name]
    return f"[{r['title']}]({_url(name)})"


def render_repo_block(reg, name):
    """Общий блок для README любого публичного репо: только Markdown (markdownlint MD033), закрытых нет."""
    r = _repos(reg)[name]
    pub = {p["name"] for p in public(reg)}
    lines = ["## Экосистема Ryazhenka", "",
             _badge("Ryazhenka", "CFW", RUST, "nintendoswitch", HUB_URL),
             _badge("экосистема", "все проекты", FOREST, "github", HUB_ANCHOR),
             _badge("Telegram", "сообщество", "2CA5E0", "telegram", TG_URL),
             "",
             f"**{r['title']}** — часть **Ryazhenka CFW**, раздел «{_head(_groups(reg)[r['group']])}».",
             ""]
    for label, names in (("Использует", r.get("depends", [])), ("Используется в", used_by(reg, name))):
        refs = [_ref(reg, n) for n in names if n in pub]
        if not refs:
            continue
        inline = f"- **{label}:** " + ", ".join(refs) + "."
        if len(inline) <= 120:  # иначе вложенными пунктами (markdownlint MD013)
            lines.append(inline)
        else:
            lines.append(f"- **{label}:**")
            lines += [f"  - {ref}" for ref in refs]
    lines.append(f"- Карта связей и все проекты — в [хабе Ryzhenka]({HUB_ANCHOR}).")
    lines += ["", f"EN: part of the [Ryazhenka CFW]({HUB_URL}) ecosystem for Nintendo Switch."]
    return "\n".join(lines)


# ── блоки между метками ────────────────────────────────────────────────────────────────────────────────

def _eol(text):
    return "\r\n" if "\r\n" in text else "\n"


def _marks(marker):
    return f"<!--{marker}-->", f"<!--/{marker}-->"


def _inner(body, eol):
    return body.replace("\r\n", "\n").strip("\n").replace("\n", eol)


def _span(text, marker):
    start, end = _marks(marker)
    i = text.find(start)
    j = text.find(end, i + len(start)) if i >= 0 else -1
    if i < 0 or j < 0:
        raise ValueError(f"нет меток {start} ... {end}")
    return i + len(start), j


def replace_block(text, marker, body):
    a, b = _span(text, marker)
    eol = _eol(text)
    # Пустая строка внутри меток: заголовок блока не прилипает к метке (markdownlint MD022).
    return text[:a] + eol + eol + _inner(body, eol) + eol + eol + text[b:]


def replace_inline(text, marker, value):
    a, b = _span(text, marker)
    return text[:a] + value + text[b:]


def upsert_block(text, marker, body):
    try:
        return replace_block(text, marker, body)
    except ValueError:
        eol = _eol(text)
        start, end = _marks(marker)
        head = text if (not text or text.endswith("\n")) else text + eol
        return head + eol + start + eol + eol + _inner(body, eol) + eol + eol + end + eol


def render_repos_txt(reg, old):
    eol = _eol(old) if old else "\n"
    header = [line for line in old.replace("\r\n", "\n").split("\n")
              if line.startswith("#") and "Генерируется" not in line]
    header.append("# Генерируется из scripts/ecosystem.json: python3 scripts/ecosystem.py update-readme")
    return eol.join(header + [""] + counter_repos(reg)) + eol


def update_hub_readme(reg, text):
    text = replace_block(text, TABLE_MARKER, render_table(reg))
    optional = ((MAP_MARKER, lambda t: replace_block(t, MAP_MARKER, render_mindmap(reg))),
                (GRAPH_MARKER, lambda t: replace_block(t, GRAPH_MARKER, render_graph(reg))),
                (PROJECTS_MARKER, lambda t: replace_inline(t, PROJECTS_MARKER, str(len(public(reg))))),
                (COUNT_MARKER, lambda t: replace_inline(t, COUNT_MARKER, str(len(counter_repos(reg))))))
    for marker, apply in optional:
        try:
            text = apply(text)
        except ValueError:
            print(f"README.md: нет меток {marker} — пропуск", file=sys.stderr)
    return text


# ── CLI ────────────────────────────────────────────────────────────────────────────────────────────────

def _read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def _write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def main(argv):
    for stream in (sys.stdout, sys.stderr):  # консоль Windows (cp1251) не печатает эмодзи блока
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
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
        new = update_hub_readme(reg, readme)
        if new != readme:
            _write(readme_path, new)
            print("README.md: экосистема обновлена")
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
        for r in public(reg):
            print(r["name"] + "\t" + ",".join(topics_for(reg, r["name"])))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
