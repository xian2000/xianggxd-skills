"""Build tools/skill_catalog.json from the skills installed in ~/.agents/skills.

The which-skill skill reads this catalog to recommend skills, because most skills
are hidden from the model and cannot be recalled from memory.

Usage: python build_catalog.py            # rewrite the catalog, print a summary
       python build_catalog.py --check    # exit 1 if the catalog is stale
"""

import json
import os
import pathlib
import re
import sys
from kit_paths import PS_REPO, MT_REPO, PS, MT, RENAME, SKIP, PRUNED, KIT  # noqa: E402


OUT = KIT / "tools" / "skill_catalog.json"
ROOT = pathlib.Path.home() / ".agents" / "skills"
SOURCES = {"pstack": PS, "matt": MT}   # upstream skill trees, from tools/kit_config.json
ALIAS = {v: "pstack" for v in RENAME.values()}  # installed name -> origin


def frontmatter(text: str) -> str:
    t = text.lstrip("\ufeff").replace("\r\n", "\n")
    if not t.startswith("---\n"):
        return ""
    end = t.find("\n---", 4)
    return t[4:end] if end != -1 else ""


def field(fm: str, key: str):
    m = re.search(rf"^{key}:[ \t]*(.*?)(?=\n[A-Za-z_-]+:|\Z)", fm, re.M | re.S)
    if not m:
        return None
    v = m.group(1).strip()
    if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1]
    return " ".join(v.split())


def origin(name: str) -> str:
    if name in ALIAS:
        return ALIAS[name]
    for tag, root in SOURCES.items():
        if root.is_dir() and (root / name / "SKILL.md").is_file():
            return tag
        if root.is_dir() and any(root.glob(f"*/{name}/SKILL.md")):
            return tag
    return "other"


def build() -> list:
    rows = []
    for d in sorted(ROOT.iterdir()):
        f = d / "SKILL.md"
        if not d.is_dir() or not f.is_file():
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        fm = frontmatter(text)
        flag = field(fm, "disable-model-invocation")
        manual = flag is not None and flag.lower() in ("true", "yes", "1")
        rows.append({
            "n": d.name,
            "o": origin(d.name),
            "v": "manual" if manual else "auto",
            "d": field(fm, "description") or "",
            "body_chars": max(0, len(text) - len(fm)),
        })
    return rows


def main() -> int:
    rows = build()
    if "--check" in sys.argv:
        current = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else None
        stale = current != rows
        print("catalog is STALE" if stale else f"catalog is up to date ({len(rows)} skills)")
        return 1 if stale else 0
    with OUT.open("w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    manual = sum(r["v"] == "manual" for r in rows)
    print(f"wrote {OUT.name}: {len(rows)} skills, {len(rows) - manual} auto, {manual} manual-only")
    return 0


if __name__ == "__main__":
    sys.exit(main())
