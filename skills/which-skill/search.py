"""Search the installed bundle. No checkout, network or third-party packages required."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent


def installed():
    try:
        rows = json.loads((HERE / "skill_catalog.json").read_text(encoding="utf-8"))
        if isinstance(rows, list) and all(isinstance(r, dict) and
                                          all(isinstance(r.get(k), str) for k in "novd") for r in rows):
            return [r for r in rows if (HERE.parent / r["n"] / "SKILL.md").is_file()]
    except (OSError, ValueError):
        pass
    print("目录缺失或无效，改查同级 SKILL.md。来源和调用方式请核对原文。", file=sys.stderr)
    rows = []
    for path in sorted(HERE.parent.glob("*/SKILL.md")):
        header = path.read_text(encoding="utf-8-sig", errors="replace").split("\n---", 1)[0]
        desc = re.search(r"^description:\s*(.+)", header, re.M)
        rows.append(dict(n=path.parent.name, o="?", v="?", d=desc[1] if desc else ""))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("words", nargs="*")
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    rows = installed()
    if not args.words:
        for tag, count in sorted(Counter(r["o"] for r in rows).items()):
            print(f"{tag}  {count}")
        return
    handbook = HERE / "SKILLS-CN.md"
    hints = {}
    if handbook.is_file():
        text = handbook.read_text(encoding="utf-8")
        hints = dict(re.findall(r"^\|\s*\x60([^\x60\n]+)\x60\s*\|(.+)$", text, re.M))
    words = set(" ".join(args.words).casefold().split())
    matches = []
    for r in rows:
        name = r["n"]
        hint = "|".join(hints.get(name, "").split("|")[:2]).casefold()
        desc = r["d"].casefold()
        score = sum(20 if w == name.casefold() else 8 if w in name.casefold()
                    else 5 if w in hint else 3 if w in desc else 1 if w == r["o"] else 0
                    for w in words)
        if score:
            label = hints.get(name, "").split("|")[0].strip() or r["d"][:160]
            mode = r["v"]
            if r.get("codex") != mode:
                mode = f"DSH {mode}, Codex {r.get('codex', '?')}"
            matches.append((-score, f"{name} [{r['o']}, {mode}] {label}"))
    for _, line in sorted(matches)[:args.limit]:
        print(line)
    if not matches:
        print("未找到匹配项。可换用更短的关键词或英文名称。")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    main()
