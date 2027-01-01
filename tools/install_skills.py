"""Install missing managed skills. Use --dry-run to preview without writing."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
from tempfile import NamedTemporaryFile, TemporaryDirectory, mkdtemp

import build_catalog
from kit_paths import KIT, PRUNED, ROOT
from managed import PatchConflict, is_link, managed_sources, materialize, validate_name

BUILD = KIT / "build"
STATE = BUILD / "install-state.json"


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    Path(stream.name).replace(path)


def digest(root):
    if is_link(root) or not root.is_dir():
        raise ValueError(f"Expected a regular directory: {root}")
    h = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if is_link(path):
            raise ValueError(f"Linked file: {path}")
        rel = path.relative_to(root).as_posix()
        if root.name == "which-skill" and rel in {"skill_catalog.json", "SKILLS-CN.md"} and path.is_file():
            continue
        h.update(rel.encode() + b"\0")
        if path.is_file():
            data = path.read_bytes()
            if b"\0" not in data:
                data = data.replace(b"\r\n", b"\n")
            h.update(hashlib.sha256(data).digest())
    return h.hexdigest()


def change_reason(previous, origin, actual, desired):
    if not previous:
        return "unknown"
    if previous["source"] != origin:
        return "source_changed"
    if actual == previous["hash"]:
        return "upstream"
    return "local" if previous["hash"] == desired else "both"


def publish(stage, dest, actual):
    if actual is None:
        stage.rename(dest)
        return
    backups = BUILD / "backup"
    backups.mkdir(parents=True, exist_ok=True)
    backup = Path(mkdtemp(dir=backups)) / dest.name
    shutil.copytree(dest, backup)
    if digest(backup) != actual or digest(dest) != actual:
        raise ValueError(f"Local changes during backup: {dest}")
    previous = stage.parent / "previous" / dest.name
    previous.parent.mkdir(exist_ok=True)
    dest.rename(previous)
    try:
        stage.rename(dest)
    except OSError:
        previous.rename(dest)
        raise


def install(report, *, dry=False, accept=False, force=(), own_only=False):
    sources = managed_sources(own_only=own_only)
    managed = sources.keys() - PRUNED
    invalid = set(force) - managed
    if invalid:
        raise ValueError("Unknown or pruned installation name: " + ", ".join(sorted(invalid)))
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.is_file() else {}
    root = str(ROOT.resolve())
    history = state["skills"] if state.get("root") == root else {}
    if not own_only:
        for name in sorted(history.keys() - sources.keys()):
            validate_name(name)
            if not (ROOT / name / "SKILL.md").is_file():
                del history[name]
            elif name not in PRUNED:
                report["removed_upstream"].append(name)
    refresh_catalog = False
    if not dry:
        ROOT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=None if dry else ROOT) as tmp:
        for name, (origin, src) in sources.items():
            if name in PRUNED:
                report["skipped"].append(name)
                continue
            stage, dest = Path(tmp) / name, ROOT / name
            try:
                patches = materialize(name, origin, src, stage)
            except PatchConflict as exc:
                report["conflicts"].append(exc.patch)
                report["patches"].append({"patch": exc.patch, "status": "CONFLICT", "detail": str(exc)})
                report["skipped"].append(name)
                continue
            for patch in patches:
                if dry and patch["status"] == "applied":
                    patch["status"] = "would-apply"
                report["patches"].append(patch)
            desired = digest(stage)
            actual = digest(dest) if dest.exists() else None
            if actual == desired:
                report["skipped"].append(name)
            else:
                if actual is not None:
                    reason = change_reason(history.get(name), origin, actual, desired)
                    if name not in force and not (accept and reason == "upstream"):
                        report["pending_review"].append({"skill": name, "source": origin, "reason": reason})
                        report["skipped"].append(name)
                        continue
                if not dry:
                    publish(stage, dest, actual)
                if actual is None:
                    report["installed_new"].append(f"{origin}/{src.name}" + (f" -> {name}" if name != src.name else ""))
                    report["installed"].append(name)
                else:
                    report["updated"].append(name)
            history[name] = {"source": origin, "hash": desired}
            if name == "which-skill":
                refresh_catalog = True
    if not dry:
        new_state = {"root": root, "skills": history}
        if not STATE.is_file() or json.loads(STATE.read_text(encoding="utf-8")) != new_state:
            write_json(STATE, new_state)
        if refresh_catalog:
            build_catalog.refresh()
    return managed


def new_report():
    return {key: [] for key in ("installed", "installed_new", "updated", "skipped", "patches",
                                "pending_review", "conflicts", "errors", "removed_upstream")}


def main(argv=None, *, own_only=False):
    description = "Install or update only this kit's own skills." if own_only else __doc__
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", nargs="+", default=[], metavar="NAME",
                        help="back up and replace only these installed names, including local edits")
    args = parser.parse_args(argv)
    report = new_report()
    try:
        install(report, dry=args.dry_run, force=args.force, own_only=own_only, accept=own_only)
    except (OSError, ValueError) as exc:
        report["errors"].append(str(exc))
    report["replaced"] = report["updated"]
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["pending_review"] or report["errors"] or report["conflicts"]))


if __name__ == "__main__":
    raise SystemExit(main())
