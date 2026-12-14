"""Remove skills marked optional from this machine, and keep the daily update from
re-installing them.

The decision of what is optional lives in tools/optional_skills.json, grouped so a
machine can pick a group instead of individual names. Nothing is deleted unless it is
listed there, nothing protected is ever deleted, and a skill another skill depends on
is refused unless --force is given.

Usage:
    python prune_skills.py                     # show what would be removed
    python prune_skills.py --apply             # remove the "default" group
    python prune_skills.py --apply --group default cursor-only
    python prune_skills.py --apply --only statechart ketchup
    python prune_skills.py --restore NAME      # put a removed skill back from upstream
    python prune_skills.py --list

Removed skills go to build/pruned/<name>/ first (a recycle bin), so --restore can bring
them back without the network. Their names are appended to skip_on_prune in the config
so the daily job will not re-install them on this machine.
"""

import argparse
import datetime as dt
import json
import pathlib
import shutil
import sys
from kit_paths import PS_REPO, MT_REPO, PS, MT, RENAME, PRUNED, KIT  # noqa: E402

CFG = KIT / "tools" / "optional_skills.json"
ROOT = pathlib.Path.home() / ".agents" / "skills"
BIN = KIT / "build" / "pruned"
UPSTREAM = {
    "pstack": PS,
    "matt": MT,
}


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def save(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def installed():
    return {d.name for d in ROOT.iterdir() if d.is_dir() and (d / "SKILL.md").is_file()}


def deps_of():
    """name -> set of installed skills that reference it (navigation skills ignored)."""
    out = KIT / "build" / "deps.json"
    if not out.is_file():
        import subprocess
        subprocess.run([sys.executable, str(KIT / "tools" / "skill_deps.py"), "--json"], capture_output=True, cwd=str(KIT))
    nav = {"which-skill", "poteto-help", "ask-matt"}
    rows = load(out) if out.is_file() else []
    return {r["name"]: set(r["referenced_by"]) - nav for r in rows}


def optional_names(cfg, groups, only):
    chosen = groups or ["default"]
    names = []
    for g in chosen:
        for e in cfg["groups"].get(g, {}).get("optional", []):
            names.append(e["name"])
    if only:
        pool = {e["name"] for g in cfg["groups"].values() for e in g.get("optional", [])}
        bad = [o for o in only if o not in pool]
        if bad:
            sys.exit(f"--only: not marked optional anywhere: {bad}")
        names = only
    return list(dict.fromkeys(names))


def upstream_dir(name):
    up = {v: k for k, v in RENAME.items()}.get(name, name)
    for root in UPSTREAM.values():
        for cand in (root / up, *root.glob(f"*/{up}")):
            if (cand / "SKILL.md").is_file():
                return cand
    return None


LOCAL_CFG = KIT / "tools" / "kit_config.local.json"


def set_pruned(names):
    """Record which skills were removed on THIS machine. Kept out of the repository."""
    local = load(LOCAL_CFG) if LOCAL_CFG.is_file() else {}
    local["pruned"] = sorted(set(names))
    save(LOCAL_CFG, local)


def refresh_catalog():
    """Keep which-skill's bundled catalog in step with what is installed."""
    import subprocess
    for tool in ("build_catalog.py", "install_kit_skills.py"):
        r = subprocess.run([sys.executable, str(KIT / "tools" / tool)], capture_output=True, text=True, cwd=str(KIT))
        if r.returncode != 0:
            print(f"  WARN {tool} failed: {(r.stderr or '').strip()[:160]}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--group", nargs="*", default=[])
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--force", action="store_true", help="remove even if another skill references it")
    ap.add_argument("--restore", nargs="*", default=[])
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    cfg = load(CFG)

    if a.restore:
        pruned_now = set(PRUNED)
        rc = 0
        for name in a.restore:
            src = BIN / name
            dst = ROOT / name
            if dst.exists():
                print(f"  {name}: already installed")
                continue
            if src.is_dir():
                shutil.copytree(src, dst)
            else:
                up = upstream_dir(name)
                if not up:
                    print(f"  {name}: not found in recycle bin or upstream")
                    rc = 1
                    continue
                shutil.copytree(up, dst)
                # re-apply the local patch if one targets this skill
                import subprocess
                for patch in sorted((KIT / "patches").glob("*.patch")):
                    if f"b/{name}/" in patch.read_text(encoding="utf-8", errors="replace"):
                        subprocess.run([shutil.which("git"), "apply", "--ignore-whitespace", str(patch)], cwd=str(ROOT), capture_output=True)
            if name in pruned_now:
                pruned_now.discard(name)
                set_pruned(pruned_now)
            shutil.rmtree(src, ignore_errors=True)
            print(f"  {name}: restored")
        if a.restore:
            refresh_catalog()
        return rc

    have = installed()
    if a.list:
        for g, body in cfg["groups"].items():
            print(f"[{g}] {body.get('_why', '')}")
            for e in body.get("optional", []):
                mark = "" if e["name"] in have else "   (not installed)"
                print(f"   {e['name']:22} {e.get('size_kb', 0):5}KB  {e.get('reason', '')}{mark}")
        return 0

    protected = {p["name"] for p in cfg.get("protected", [])}
    names = optional_names(cfg, a.group, a.only)
    deps = deps_of()
    # Only references from skills that will STAY matter. Skills removed together may
    # reference each other freely (cursor-only is one such cluster).
    going = {n for n in names if n in have and n not in protected}
    plan, refused = [], []
    for n in names:
        if n not in have:
            continue
        if n in protected:
            refused.append((n, "protected"))
            continue
        if n not in going:
            continue
        survivors = sorted(x for x in deps.get(n, ()) if x not in going)
        if survivors and not a.force:
            refused.append((n, f"referenced by skills that stay: {survivors[:4]}"))
        else:
            plan.append(n)

    total_kb = sum(e.get("size_kb", 0) for g in cfg["groups"].values() for e in g.get("optional", []) if e["name"] in plan)
    print(f"would remove {len(plan)} skill(s), about {total_kb} KB:")
    for n in plan:
        print(f"   {n}")
    if refused:
        print("\nrefused:")
        for n, why in refused:
            print(f"   {n:22} {why}")
    if not a.apply:
        print("\n(dry run; add --apply to remove)")
        return 0

    BIN.mkdir(parents=True, exist_ok=True)
    for n in plan:
        dst = BIN / n
        if dst.exists():
            shutil.rmtree(dst)
        shutil.move(str(ROOT / n), str(dst))
    set_pruned(set(PRUNED) | set(plan))
    refresh_catalog()
    print(f"\nremoved {len(plan)} -> {BIN}")
    print("the daily job will skip them on this machine (pruned in tools/kit_config.local.json, not committed)")
    print("restart DSH or start a new session for the change to take effect")
    return 0


if __name__ == "__main__":
    sys.exit(main())
