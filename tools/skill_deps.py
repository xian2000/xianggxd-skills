"""Map which skills reference which, so a skill can be classified as depended-on or leaf.

A reference is a skill name that appears in another skill's text (any file in the
skill folder). Names are matched as whole words. Self-references are ignored.

Usage: python skill_deps.py            # print the graph and the safe-to-remove list
       python skill_deps.py --json     # machine readable
"""

import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit_paths import RENAME  # noqa: E402

ROOT = pathlib.Path.home() / ".agents" / "skills"
RENAMED = RENAME                    # upstream name -> installed name


def files_of(d: pathlib.Path):
    return [p for p in d.rglob("*") if p.is_file() and p.suffix.lower() in (".md", ".txt", ".json", ".yaml", ".yml", ".ts", ".sh", ".py")]


def main() -> int:
    skills = {d.name: d for d in sorted(ROOT.iterdir()) if d.is_dir() and (d / "SKILL.md").is_file()}
    names = sorted(skills)
    pattern = {n: re.compile(rf"(?<![a-z0-9-]){re.escape(n)}(?![a-z0-9-])") for n in names}
    # a pstack text says "tdd"/"teach" meaning its own copy, which is installed under the renamed name
    alias = dict(RENAMED)

    refs = {n: set() for n in names}      # n -> skills that n mentions
    text = {}
    for n, d in skills.items():
        blob = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in files_of(d))
        text[n] = blob
        for m in names:
            if m == n:
                continue
            if pattern[m].search(blob) or (m in alias and re.search(rf"(?<![a-z0-9-]){re.escape(m)}(?![a-z0-9-])", blob) and m in ("tdd", "teach") and False):
                refs[n].add(m)
        # upstream pstack text refers to its own tdd/teach by the plain name
        for up, inst in RENAMED.items():
            if inst != n and re.search(rf"(?<![a-z0-9-]){re.escape(up)}(?![a-z0-9-])", blob) and n.startswith(("poteto-", "principle-", "create-", "maintain-")) is not False:
                if inst in skills and blob.find(f"`{up}`") != -1 or re.search(rf"\*\*{re.escape(up)}\*\*|\*\*{re.escape(up)} skill", blob):
                    refs[n].add(inst)

    referenced_by = {n: sorted(x for x in names if n in refs[x]) for n in names}

    # Cursor / Claude Code specific: needs things DSH does not have
    cursor_only = re.compile(r"cursor-team-kit|/deslop|control-ui|control-cli|pstack-models\.mdc|subagent_type|environment: \"cloud\"|generalPurpose|cursor/projects|\.cursor/skills|claude-opus|claude-fable|gemini-4|/autopilot|/loop\b|bugbot|automations", re.I)
    extra_deps = re.compile(r"\b(bun|TLA\+|Lean 4|playwright|graphviz|mermaid|tmux|adb)\b", re.I)

    rows = []
    for n in names:
        blob = text[n]
        is_manual = bool(re.search(r"^disable-model-invocation:[ \t]*true", blob.split("---")[1] if blob.startswith("---") and "---" in blob[3:] else "", re.M | re.I))
        rows.append({
            "name": n,
            "references": sorted(refs[n]),
            "referenced_by": referenced_by[n],
            "in_context": not is_manual,
            "size_kb": round(sum(p.stat().st_size for p in files_of(skills[n])) / 1024, 1),
            "cursor_bound": bool(cursor_only.search(blob)),
            "extra_deps": sorted(m.group(0).lower() for m in extra_deps.finditer(blob)),
        })

    if "--json" in sys.argv:
        out = pathlib.Path(__file__).resolve().parent.parent / "build" / "deps.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return 0

    print(f"{len(rows)} skills\n")
    print("=== A. referenced by at least one other skill (removing breaks something) ===")
    for r in sorted((r for r in rows if r["referenced_by"]), key=lambda r: (-len(r["referenced_by"]), r["name"])):
        print(f"  {r['name']:44} <- {', '.join(r['referenced_by'])}")
    print("\n=== B. leaf: referenced by nothing ===")
    leaves = [r for r in rows if not r["referenced_by"]]
    for r in leaves:
        flags = []
        if r["in_context"]:
            flags.append("IN-CONTEXT")
        if r["cursor_bound"]:
            flags.append("cursor-bound")
        if r["extra_deps"]:
            flags.append("needs " + ",".join(r["extra_deps"]))
        print(f"  {r['name']:44} {r['size_kb']:7.1f}KB  {' '.join(flags)}")
    print(f"\nreferenced: {len(rows) - len(leaves)} | leaf: {len(leaves)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
