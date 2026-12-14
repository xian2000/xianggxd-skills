"""Install every skill this repo owns (everything under skills/) into ~/.agents/skills.

skills/ holds this repo's own skills: which-skill (the picker) and any skill the user
distils later. Anything placed there is installed automatically; no code change needed.

A skill is copied as-is. which-skill additionally gets two files bundled into its folder,
because once installed its relative paths to tools/ and the handbook no longer resolve.

Usage: python install_kit_skills.py [--dry-run]
"""

import pathlib
import shutil
import sys

KIT = pathlib.Path(__file__).resolve().parent.parent
SRC = KIT / "skills"
ROOT = pathlib.Path.home() / ".agents" / "skills"

# extra files copied INTO the installed skill folder (skill name -> files). Generated
# files are skipped if absent, so a fresh clone never fails here.
BUNDLE = {
    "which-skill": [KIT / "tools" / "skill_catalog.json", KIT / "SKILLS-CN.md"],
}


def own_skills() -> list:
    if not SRC.is_dir():
        return []
    return sorted(d for d in SRC.iterdir() if d.is_dir() and (d / "SKILL.md").is_file())


def main() -> int:
    dry = "--dry-run" in sys.argv
    report = []
    for src in own_skills():
        name = src.name
        dst = ROOT / name
        extras = [e for e in BUNDLE.get(name, []) if e.is_file()]
        files = [p for p in src.rglob("*") if p.is_file()]
        report.append(f"{name}: {len(files)} file(s)" + (f" + {len(extras)} bundled" if extras else ""))
        if dry:
            continue
        # always rebuild so a removed file or a stale bundled file never survives
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        for e in extras:
            shutil.copy2(e, dst / e.name)
        report.append(f"  installed -> {dst}  ({len([p for p in dst.rglob('*') if p.is_file()])} files)")
    if not report:
        report.append("no own skills found under skills/")
    # the catalog is built from what is installed; keep it in step so no ordering trap remains
    if not dry and any(d.name == "which-skill" for d in own_skills()):
        import subprocess
        r = subprocess.run([sys.executable, str(KIT / "tools" / "build_catalog.py")], capture_output=True, text=True, cwd=str(KIT))
        if r.returncode == 0 and r.stdout.strip():
            report.append("  " + r.stdout.strip())
        # which-skill bundles the catalog, so re-copy it now that the catalog is current
        ws = ROOT / "which-skill"
        cat = KIT / "tools" / "skill_catalog.json"
        if ws.is_dir() and cat.is_file():
            shutil.copy2(cat, ws / cat.name)
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
