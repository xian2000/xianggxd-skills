"""Preview optional skills, move them to build/pruned with --apply, or --restore NAME."""
import argparse
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import build_catalog
from install_skills import write_json
from kit_paths import KIT, LOCAL, PRUNED, ROOT
from managed import available_sources, is_link, materialize, validate_name
from ownership import require_managed
import skill_deps

CFG = KIT / "tools/optional_skills.json"
LOCAL_CFG = KIT / "tools/kit_config.local.json"
BIN = KIT / "build/pruned"


def options():
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    groups = {k: v["optional"] for k, v in cfg["groups"].items()}
    explicit = cfg.get("explicit_only", [])
    protected = {x["name"] for x in cfg.get("protected", [])} | {"which-skill"}
    for entries in [*groups.values(), explicit]:
        for entry in entries:
            validate_name(entry["name"])
    return groups, explicit, protected


def plan(rows, selected, protected, force):
    installed = {row["name"] for row in rows}
    going = selected & installed - protected
    refused = {n: "protected" for n in selected & installed & protected}
    if not force:
        # A candidate that has to stay can itself require more candidates.
        incoming = {row["name"]: set(row["referenced_by"]) for row in rows}
        while blocked := {n: incoming[n] - going for n in going if incoming[n] - going}:
            going.difference_update(blocked)
            for name, keep in blocked.items():
                refused[name] = "referenced by " + ", ".join(sorted(keep))
    return sorted(going), refused


def change(names, restore):
    for path in (ROOT, BIN.parent, BIN, LOCAL_CFG, build_catalog.WS):
        if is_link(path):
            raise ValueError(f"Refusing linked path: {path}")
    if not (build_catalog.WS / "SKILL.md").is_file():
        raise ValueError("Install which-skill before changing the installation.")
    sources = available_sources() if restore else {}
    with TemporaryDirectory() as tmp:
        moves = []
        for name in names:
            validate_name(name)
            src, dst = ROOT / name, BIN / name
            if restore:
                src, dst = dst, src
                if not src.exists() and not is_link(src):
                    if name not in sources:
                        raise ValueError(f"{name}: missing both recycle bin copy and source")
                    src = Path(tmp) / name
                    materialize(name, *sources[name], src)
            if dst.exists() or is_link(dst):
                raise ValueError(f"Destination already exists: {dst}")
            if is_link(src) or not (src / "SKILL.md").is_file() or any(is_link(p) for p in src.rglob("*")):
                raise ValueError(f"Invalid or linked skill: {src}")
            moves.append((src, dst))

        if not restore:
            BIN.mkdir(parents=True, exist_ok=True)
        updated = PRUNED.difference(names) if restore else PRUNED.union(names)
        moved = []
        try:
            for src, dst in moves:
                shutil.move(src, dst)
                moved.append((src, dst))
            build_catalog.refresh()
            write_json(LOCAL_CFG, {**LOCAL, "pruned": sorted(updated)})
        except (OSError, ValueError):
            for src, dst in reversed(moved):
                shutil.move(dst, src)
            if moved:
                build_catalog.refresh()
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--restore", nargs="+", metavar="NAME")
    mode.add_argument("--list", action="store_true")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--group", nargs="+")
    selection.add_argument("--only", nargs="+", metavar="NAME")
    parser.add_argument("--force", action="store_true", help="ignore dependencies only")
    args = parser.parse_args()
    if (args.restore or args.list) and (args.group or args.only or args.force):
        parser.error("--restore and --list cannot be combined with selection or --force")
    if args.restore:
        names = sorted(set(args.restore))
        for name in names:
            validate_name(name)
            if name not in PRUNED:
                parser.error(f"{name} is not recorded as pruned")
        change(names, restore=True)
        print("Restored:", ", ".join(names))
        return

    groups, explicit, protected = options()
    if args.list:
        for group, entries in {**groups, "explicit_only": explicit}.items():
            print(f"[{group}]")
            for item in entries:
                print(f"  {item['name']:22} {item.get('reason', '')}")
        return

    if args.only:
        pool = {x["name"] for group in [*groups.values(), explicit] for x in group}
        selected = set(args.only)
        if selected - pool:
            parser.error(f"Not optional: {sorted(selected - pool)}")
    else:
        chosen = set(args.group or ["default"])
        if chosen - groups.keys():
            parser.error(f"Unknown group: {sorted(chosen - groups.keys())}")
        selected = {x["name"] for g in chosen for x in groups[g]}

    rows = skill_deps.build()
    sources = available_sources()
    external = selected.intersection(r["name"] for r in rows) - sources.keys()
    if external:
        parser.error(f"Unmanaged skills or unavailable sources: {sorted(external)}")
    names, refused = plan(rows, selected, protected, args.force)
    if names:
        require_managed(names, sources, allow_local_edits=True)
    print(f"would remove {len(names)} skill(s)")
    for name in names:
        print("  ", name)
    for name, reason in sorted(refused.items()):
        print(f"  keep {name}: {reason}")
    if not args.apply:
        print("Preview only. Use --apply to move these skills to the recycle bin.")
    elif names:
        change(names, restore=False)
        print(f"Moved {len(names)} skill(s) to {BIN}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"Prune stopped: {exc}")
