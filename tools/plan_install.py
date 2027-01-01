"""Preview a first install, optionally as JSON."""
import argparse
import json

from kit_paths import PRUNED, ROOT
from managed import SOURCES, managed_sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    plan = {key: {"upstream_total": 0, "to_install": [], "skipped": [], "renamed": {}} for key in SOURCES}
    try:
        for name, (origin, src) in managed_sources().items():
            row = plan[origin]
            row["upstream_total"] += 1
            if name in PRUNED or (ROOT / name).exists():
                reason = "pruned" if name in PRUNED else "already installed"
                row["skipped"].append({"upstream": src.name, "installed_as": name, "reason": reason})
            else:
                row["to_install"].append({"upstream": src.name, "install_as": name})
                if name != src.name:
                    row["renamed"][src.name] = name
    except (OSError, ValueError) as e:
        parser.error(str(e))

    if args.json:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
    else:
        for origin, row in plan.items():
            print(f"[{origin}] {row['upstream_total']} skills")
            for item in row["to_install"]:
                print(f"  + {item['install_as']}")
            for item in row["skipped"]:
                print(f"  = {item['installed_as']} ({item['reason']})")


if __name__ == "__main__":
    main()
