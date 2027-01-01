"""Verify the installation and publish only the two upstream commit IDs."""
import argparse
import json
import os
import subprocess
import sys

from kit_paths import KIT, MT, MT_REPO, PS, PS_REPO

REPORT = KIT / "build/update-report.json"
RECORD = "tools/upstream_versions.json"
SUBJECT = "chore(kit): record verified upstream revisions"


def git(repo, *args):
    p = subprocess.run(["git", *args], cwd=repo, capture_output=True, timeout=120,
                       encoding="utf-8", errors="replace", env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"))
    if p.returncode:
        raise RuntimeError((p.stderr or p.stdout).strip()[:500])
    return p.stdout.strip()


def check_upstream(name, repo, *, before_pull=False):
    folders = [str({"pstack": PS, "matt": MT}[name].relative_to(repo))]
    if name == "pstack":
        folders.append(str((PS.parent / "agents").relative_to(repo)))
    status = ("status", "--porcelain", "--untracked-files=all")
    if (git(repo, "branch", "--show-current") != "main" or git(repo, *status)
            or git(repo, *status, "--ignored", "--", *folders)):
        raise RuntimeError(f"{name} must be on clean main, including ignored files under {', '.join(folders)}")
    sha = git(repo, "rev-parse", "HEAD")
    if before_pull:
        if git(repo, "rev-list", "--count", "origin/main..HEAD") != "0":
            raise RuntimeError(f"{name} has unpublished commits on main")
    elif git(repo, "rev-parse", "origin/main") != sha:
        raise RuntimeError(f"{name} must match origin/main")
    return sha


def upstream_versions():
    versions = {"pstack": check_upstream("pstack", PS_REPO),
                "matt": check_upstream("matt", MT_REPO)}
    return json.dumps(versions, indent=2) + "\n"


def verify():
    p = subprocess.run([sys.executable, "-B", str(KIT / "tools/verify_kit.py")], cwd=KIT)
    if p.returncode:
        raise RuntimeError("Installation verification failed")


def publish(content, check):
    if git(KIT, "branch", "--show-current") != "main":
        raise RuntimeError("Automatic publishing requires main")
    if git(KIT, "status", "--porcelain", "--untracked-files=all"):
        raise RuntimeError("Kit has local edits. Publish them manually before syncing.")
    if git(KIT, "remote", "get-url", "--push", "--all", "origin") != git(KIT, "remote", "get-url", "origin"):
        raise RuntimeError("Automatic publishing requires a single matching origin URL")
    base = git(KIT, "rev-parse", "origin/main")
    head = git(KIT, "rev-parse", "HEAD")
    path = KIT / RECORD
    if head == base:
        if path.read_text(encoding="utf-8") == content:
            return "Upstream revisions unchanged"
        if check:
            return f"Would publish {RECORD}"
        path.write_text(content, encoding="utf-8", newline="\n")
        git(KIT, "commit", "--only", "-m", SUBJECT, "--", RECORD)
        head = git(KIT, "rev-parse", "HEAD")

    # Retry only a single verified record commit. Never push an unrelated local ancestor.
    if (git(KIT, "show", "-s", "--format=%P", head) != base
            or git(KIT, "show", "-s", "--format=%B", head) != SUBJECT
            or git(KIT, "diff", "--name-only", base, head) != RECORD
            or git(KIT, "show", f"{head}:{RECORD}") != content.strip()):
        raise RuntimeError("Local commits need manual review. Nothing pushed.")
    if check:
        return f"Would retry {head[:10]}"
    remote = git(KIT, "ls-remote", "--refs", "origin", "refs/heads/main")
    if remote != f"{base}\trefs/heads/main":
        raise RuntimeError("Remote main changed or is missing. Review the remote before retrying.")
    git(KIT, "push", "--no-follow-tags", "origin", f"{head}:refs/heads/main")
    return f"pushed {head[:10]} ({RECORD})"


def sync(check=False):
    if json.loads(REPORT.read_text(encoding="utf-8")).get("needs_review") is not False:
        raise RuntimeError("Resolve the update report before publishing")
    content = upstream_versions()
    verify()
    if upstream_versions() != content:
        raise RuntimeError("Upstream changed during verification")
    return publish(content, check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify and preview without writing or pushing")
    try:
        print(sync(parser.parse_args().check))
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Sync stopped: {exc}", file=sys.stderr)
        raise SystemExit(2)
