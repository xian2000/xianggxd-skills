"""Export installed managed skills to build/snapshot. Use --all to include external skills."""
import argparse
import datetime as dt
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import zipfile

import build_catalog
from kit_paths import KIT, PRUNED, ROOT
from managed import is_link, managed_sources, validate_name
from ownership import require_managed

OUT = KIT / "build/snapshot"


def export(stage, rows):
    skills = stage / "skills"
    skills.mkdir(parents=True)
    index = []
    bundle = build_catalog.bundle(rows)
    for row in rows:
        name = row["n"]
        validate_name(name)
        src, dst = ROOT / name, skills / name
        if is_link(src) or any(is_link(p) for p in src.rglob("*")):
            raise ValueError(f"Refusing to export linked files from {name}")
        shutil.copytree(src, dst)
        if name == "which-skill":
            for path, data in bundle.items():
                (skills / path.relative_to(ROOT)).write_bytes(data)
        files = [p for p in dst.rglob("*") if p.is_file()]
        index.append({"name": name, "origin": row["o"], "files": len(files),
                      "bytes": sum(p.stat().st_size for p in files)})

    manifest = {
        "exported_at": dt.datetime.now().isoformat(timespec="seconds"),
        "upstreams": {
            "pstack": "https://github.com/cursor/plugins/tree/main/pstack/skills",
            "matt": "https://github.com/mattpocock/skills",
        },
        "skills": index,
    }
    (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                         encoding="utf-8")
    for name in ("SKILLS-CN.md", "WORKFLOWS-CN.md", "GETTING-STARTED-CN.md", "PLAYBOOK-CN.md"):
        shutil.copy2(KIT / name, stage / name)
    shutil.copytree(KIT / "patches", stage / "patches")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="include every installed skill")
    parser.add_argument("--zip", action="store_true", help="also create a dated zip archive")
    args = parser.parse_args()
    rows = build_catalog.build()
    if not args.all:
        sources = managed_sources()
        rows = [r for r in rows if r["n"] in sources and r["n"] not in PRUNED]
        require_managed((r["n"] for r in rows), sources)
    if not rows:
        parser.error("No matching skills. Check DSH_SKILLS_DIR and DSH_SKILLS_UPSTREAM_ROOT.")
    if is_link(OUT.parent) or is_link(OUT):
        parser.error("Refusing linked snapshot directory")
    OUT.parent.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        stage = Path(tmp) / OUT.name
        export(stage, rows)
        if args.zip:
            archive = Path(tmp) / f"snapshot-skills-{dt.date.today():%Y%m%d}.zip"
            with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
                for path in sorted(stage.rglob("*")):
                    if path.is_file():
                        z.write(path, path.relative_to(tmp))

        if OUT.exists():
            if not (OUT / "manifest.json").is_file():
                parser.error(f"Refusing to replace unrecognized directory {OUT}")
            shutil.rmtree(OUT)
        stage.rename(OUT)
        print(f"Exported {len(rows)} skills to {OUT}")
        if args.zip:
            print("Zip:", archive.replace(OUT.parent / archive.name))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Export stopped: {exc}")
