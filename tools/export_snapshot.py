#!/usr/bin/env python3
"""Export a portable snapshot of every installed skill into build/snapshot/.

The kit itself does not vendor skill files (they belong to two upstream MIT
projects and would drift). This command bundles them on demand, so another
machine can install offline, or you can keep a known-good copy.

Usage: python export_snapshot.py            # writes build/snapshot/skills/
       python export_snapshot.py --zip      # also writes build/snapshot-skills-YYYYMMDD.zip
"""

import argparse
import datetime as dt
import json
import pathlib
import shutil
import sys
import zipfile
from kit_paths import PS_REPO, MT_REPO, PS, MT, RENAME, SKIP, PRUNED, KIT  # noqa: E402

KIT = pathlib.Path(__file__).resolve().parent.parent
ROOT = pathlib.Path.home() / ".agents" / "skills"
OUT = KIT / "build" / "snapshot"


def origin(name: str) -> str:
    for up_name, inst in RENAME.items():
        if name == inst:
            return f"pstack (renamed from {up_name})"
    if (PS / name / "SKILL.md").is_file():
        return "pstack"
    if any(MT.glob(f"*/{name}/SKILL.md")):
        return "matt"
    if name == "which-skill":
        return "skills-kit"
    return "dsh-builtin/other"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", action="store_true")
    a = ap.parse_args()
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "skills").mkdir(parents=True)
    index = []
    for d in sorted(ROOT.iterdir()):
        if d.is_dir() and (d / "SKILL.md").is_file():
            shutil.copytree(d, OUT / "skills" / d.name)
            files = [p for p in d.rglob("*") if p.is_file()]
            index.append({"name": d.name, "origin": origin(d.name), "files": len(files), "bytes": sum(p.stat().st_size for p in files)})
    size = sum(x["bytes"] for x in index)
    manifest = {
        "exported_at": dt.datetime.now().isoformat(timespec="seconds"),
        "machine_skills_dir": str(ROOT),
        "upstreams": {
            "pstack": "https://github.com/cursor/plugins/tree/main/pstack/skills",
            "matt": "https://github.com/mattpocock/skills",
        },
        "note": "Includes the local patches in patches/; skills renamed on install are listed per skill (origin field). Both upstreams are MIT.",
        "skills": index,
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    for name in ("SKILLS-CN.md", "WORKFLOWS-CN.md"):
        shutil.copy2(KIT / name, OUT / name)
    shutil.copytree(KIT / "patches", OUT / "patches")
    print(f"exported {len(index)} skills ({size / 1024 / 1024:.1f} MB) -> {OUT}")
    if a.zip:
        zpath = KIT / "build" / f"snapshot-skills-{dt.date.today():%Y%m%d}.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for p in OUT.rglob("*"):
                if p.is_file():
                    z.write(p, p.relative_to(OUT.parent))
        print(f"zip -> {zpath} ({zpath.stat().st_size / 1024 / 1024:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
