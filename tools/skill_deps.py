"""Report explicit dependencies in installed skill instructions. --json prints the rows."""

import argparse
import json
import re

import build_catalog
from kit_paths import ROOT
from managed import references

NAVIGATION = {"which-skill", "poteto-help", "ask-matt"}
INDEXES = {"skills-cn.md", "index.md", "readme.md", "credits.md"}
CURSOR = re.compile(
    r"cursor-team-kit|/deslop|control-ui|control-cli|pstack-models\.mdc|subagent_type|"
    r'environment: "cloud"|generalPurpose|cursor/projects|\.cursor/skills|claude-opus|'
    r"claude-fable|gemini-4|/autopilot|/loop\b|bugbot|automations", re.I)
EXTRA = re.compile(r"\b(bun|TLA\+|Lean 4|playwright|graphviz|mermaid|tmux|adb)(?!\w)", re.I)


def build():
    catalog = build_catalog.build()
    names = {row["n"] for row in catalog}
    reverse = {name: [] for name in names}
    rows = []
    for row in catalog:
        name = row["n"]
        files = [p for p in (ROOT / name).rglob("*") if p.is_file()]
        text = "\n".join(p.read_text(encoding="utf-8-sig", errors="replace") for p in files
                         if p.suffix.lower() in {".md", ".txt"} and p.name.lower() not in INDEXES)
        refs = set() if name in NAVIGATION else references(text) & names - {name}
        for target in refs:
            reverse[target].append(name)
        rows.append({
            "name": name,
            "references": sorted(refs),
            "referenced_by": reverse[name],
            "in_context": row["v"] == "auto",
            "size_kb": round(sum(p.stat().st_size for p in files) / 1024, 1),
            "cursor_bound": bool(CURSOR.search(text)),
            "extra_deps": sorted({m.group().lower() for m in EXTRA.finditer(text)}),
        })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    rows = build()
    if parser.parse_args().json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return
    print(f"{len(rows)} skills\n\nReferenced by other skills")
    for row in rows:
        if row["referenced_by"]:
            print(f"  {row['name']:44} <- {', '.join(row['referenced_by'])}")
    print("\nNo explicit references found")
    for row in rows:
        if row["referenced_by"]:
            continue
        flags = []
        if row["in_context"]:
            flags.append("IN-CONTEXT")
        if row["cursor_bound"]:
            flags.append("cursor-bound")
        if row["extra_deps"]:
            flags.append("needs " + ",".join(row["extra_deps"]))
        print(f"  {row['name']:44} {row['size_kb']:7.1f}KB  {' '.join(flags)}")


if __name__ == "__main__":
    main()
