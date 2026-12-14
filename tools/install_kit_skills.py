"""Install the kit's own skills (currently: which-skill) into ~/.agents/skills.

which-skill must be self-contained: once it lives in ~/.agents/skills its
relative paths to tools/ and SKILLS-CN.md no longer resolve, so the catalog and
a copy of the handbook are placed inside the skill folder.

Usage: python install_kit_skills.py [--dry-run]
"""

import json
import pathlib
import shutil
import sys

KIT = pathlib.Path(__file__).resolve().parent.parent
SRC = KIT / "skills"
ROOT = pathlib.Path.home() / ".agents" / "skills"
CATALOG = KIT / "tools" / "skill_catalog.json"
HANDBOOK = KIT / "SKILLS-CN.md"

PACK = {
    "which-skill": [CATALOG, HANDBOOK],
}


def main() -> int:
    dry = "--dry-run" in sys.argv
    report = []
    for name, extras in PACK.items():
        src = SRC / name
        dst = ROOT / name
        files = [p for p in src.rglob("*") if p.is_file()]
        report.append(f"{name}: {len(files)} skill file(s) + {sum(1 for e in extras if e.is_file())} bundled")
        if dry:
            continue
        # always rebuild so stale bundled files never survive
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        for e in extras:
            if e.is_file():
                shutil.copy2(e, dst / e.name)
            else:
                report.append(f"  WARN missing {e}")
        got = sorted(p.name for p in dst.rglob("*") if p.is_file())
        report.append(f"  installed -> {dst}  files: {got}")
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
