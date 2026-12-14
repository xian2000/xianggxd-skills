"""Compute the install plan: which upstream skills to add, which collide, which are patched.

Usage: python plan_install.py [--json]
"""

import json
import pathlib
import sys
from kit_paths import PS_REPO, MT_REPO, PS, MT, RENAME, SKIP, PRUNED, KIT  # noqa: E402

HOME = pathlib.Path.home()
INSTALLED = HOME / ".agents" / "skills"
UPSTREAM = {
    "pstack": PS,
}



def dirs(root):
    return {p.name for p in root.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()}


have = dirs(INSTALLED)
plan = {}
for src, root in UPSTREAM.items():
    up = dirs(root)
    to_install, skipped = [], []
    for name in sorted(up):
        target = RENAME.get(name, name)
        if target in have:
            skipped.append({"upstream": name, "installed_as": target, "reason": "already installed"})
        else:
            to_install.append({"upstream": name, "install_as": target})
    plan[src] = {
        "upstream_total": len(up),
        "to_install": to_install,
        "skipped": skipped,
        "renamed": {k: v for k, v in RENAME.items() if k in up and v not in have},
    }

if "--json" in sys.argv:
    print(json.dumps(plan, ensure_ascii=False, indent=2))
else:
    for src, p in plan.items():
        print(f"[{src}] upstream has {p['upstream_total']} skills")
        print(f"  to install : {len(p['to_install'])}")
        print(f"  skipped    : {[s['upstream'] for s in p['skipped']]}")
        print(f"  renamed    : {p['renamed']}")
    print(f"\ninstalled before: {len(have)}  ->  after: {len(have) + sum(len(p['to_install']) for p in plan.values())}")
