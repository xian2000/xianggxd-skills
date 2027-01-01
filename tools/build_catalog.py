"""Generate and inspect the machine-local which-skill bundle."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import tempfile

from kit_paths import KIT, ROOT
from managed import available_sources

WS = ROOT / "which-skill"
OUT = WS / "skill_catalog.json"


def frontmatter(text: str) -> str:
    match = re.match(r"^---\n(.*?)\n---(?:\n|$)", text.lstrip("\ufeff").replace("\r\n", "\n"), re.S)
    return match[1] if match else ""


def field(fm: str, key: str):
    match = re.search(rf"^{re.escape(key)}:[ \t]*(.*?)(?=\n[^ \t\n]|\Z)", fm, re.M | re.S)
    if not match:
        return None
    value = re.sub(r"^[>|][+-]?\n", "", match[1].strip()).strip()
    if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return " ".join(value.split())


def origin(name: str) -> str:
    return available_sources().get(name, ("other", None))[0]


def build() -> list:
    sources = available_sources()
    rows = []
    for f in sorted(ROOT.glob("*/SKILL.md")):
        if not f.is_file():
            continue
        name = f.parent.name
        text = f.read_text(encoding="utf-8-sig", errors="replace")
        fm = frontmatter(text)
        manual = (field(fm, "disable-model-invocation") or "").lower() in ("true", "yes", "1")
        rows.append({
            "n": name,
            "o": sources[name][0] if name in sources else "other",
            "v": "manual" if manual else "auto",
            "d": field(fm, "description") or "",
            "body_chars": len(text) - len(fm),
        })
    return rows


def bundle(rows):
    return {OUT: (json.dumps(rows, ensure_ascii=False, indent=1) + "\n").encode(),
            WS / "SKILLS-CN.md": (KIT / "SKILLS-CN.md").read_bytes()}


def refresh(rows=None):
    if not (WS / "SKILL.md").is_file():
        raise FileNotFoundError("Install which-skill before refreshing its catalog.")
    for path, data in bundle(build() if rows is None else rows).items():
        if path.is_file() and path.read_bytes() == data:
            continue
        with tempfile.NamedTemporaryFile(dir=WS, delete=False) as tmp:
            tmp.write(data)
        try:
            Path(tmp.name).replace(path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)


def show(rows, as_json=False):
    groups = {"auto": [], "manual": [], "odd": []}
    for r in rows:
        groups[r["v"] if r["d"] else "odd"].append(
            dict(name=r["n"], origin=r["o"], desc=r["d"], desc_chars=len(r["d"])))
    if as_json:
        print(json.dumps(groups, ensure_ascii=False, indent=1))
        return
    print(f"{len(rows)} installed in {ROOT}")
    for kind, group in groups.items():
        print(f"{kind}: {len(group)} ({sum(r['desc_chars'] for r in group)} description characters)")
        counts = Counter(row["origin"] for row in group)
        for tag, count in sorted(counts.items()):
            print(f"  {tag} ({count}):", " ".join(r["name"] for r in group if r["origin"] == tag))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="compare both files without writing")
    mode.add_argument("--list", action="store_true", help="list by invocation and origin")
    mode.add_argument("--json", action="store_true", help="print the same inventory as JSON")
    args = parser.parse_args()
    rows = build()
    if args.list or args.json:
        show(rows, args.json)
    elif args.check:
        stale = [p.name for p, data in bundle(rows).items() if not p.is_file() or p.read_bytes() != data]
        if stale or not (WS / "SKILL.md").is_file():
            print("Stale or missing which-skill bundle:", ", ".join(stale))
            return 1
        print(f"Catalog and handbook current ({len(rows)} skills)")
    else:
        refresh(rows)
        print(f"Updated {OUT} ({len(rows)} skills)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
