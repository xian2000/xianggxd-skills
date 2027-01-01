"""Fetch both upstreams, install missing skills and report changes needing review."""
import argparse
import datetime as dt
import json
import subprocess

import sync_repo
from install_skills import BUILD, install, new_report, write_json
from kit_paths import MT_REPO, PS_REPO, ROOT
from scan_skill_bodies import check

REPORT = BUILD / "update-report.json"


def pull_all(report):
    repos = (("pstack", PS_REPO), ("matt", MT_REPO))
    for origin, repo in repos:
        if not (repo / ".git").exists():
            raise ValueError(f"{origin}: clone not found at {repo}")
        sync_repo.check_upstream(origin, repo, before_pull=True)
    for origin, repo in repos:
        try:
            output = sync_repo.git(repo, "pull", "--ff-only", "origin", "main")
        except RuntimeError as exc:
            raise RuntimeError(f"{origin} pull failed: {exc}") from exc
        report["fetched"].append(f"{origin}: {output[:300]}")
    for origin, repo in repos:
        sync_repo.check_upstream(origin, repo)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--accept-updates", action="store_true")
    parser.add_argument("--no-fetch", action="store_true")
    parser.add_argument("--force", nargs="+", default=[], metavar="NAME",
                        help="back up and replace only these installed names, including local edits")
    args = parser.parse_args(argv)
    report = new_report()
    report.update(when=dt.datetime.now().isoformat(timespec="seconds"), fetched=[], body_scan_flagged=[])
    try:
        if not args.no_fetch:
            pull_all(report)
        managed = install(report, accept=args.accept_updates, force=args.force)
        for name in sorted(managed):
            path = ROOT / name / "SKILL.md"
            if path.is_file() and (problems := check(path)):
                report["body_scan_flagged"].append(f"[!] {name}: {', '.join(problems)}")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        report["errors"].append(str(exc))
    report["needs_review"] = any(report[key] for key in
        ("conflicts", "pending_review", "errors", "removed_upstream", "body_scan_flagged"))
    write_json(REPORT, report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(report["needs_review"])


if __name__ == "__main__":
    raise SystemExit(main())
