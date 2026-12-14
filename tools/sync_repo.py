"""Commit and push the kit when its content actually changed.

Called by update.cmd after the daily refresh. Deliberately conservative:

  * builds first (catalog + bundled copies), then compares the tracked files
  * commits ONLY if a tracked file's content differs from HEAD (timestamps alone
    never cause a commit, so an idle day produces no empty commits)
  * REFUSES to push when the report says a human must review something
    (patch conflict, local-vs-upstream drift, a skill removed upstream, a
    suspicious body) -- that state is kept local and reported in the session
  * never force-pushes, never touches the upstream clones, never commits the
    machine specific file (kit_config.local.json) or build/

Usage:
    python sync_repo.py              # commit + push if there is something to push
    python sync_repo.py --check      # report only, change nothing
    python sync_repo.py --message "..."   # override the commit message
Exit code: 0 nothing to do or pushed; 1 needs review (not pushed); 2 git error.
"""

import argparse
import json
import pathlib
import subprocess
import sys

KIT = pathlib.Path(__file__).resolve().parent.parent
REPORT = KIT / "build" / "update-report.json"
NEVER = {"build", "tools/kit_config.local.json", "__pycache__"}


def git(*args, check=False):
    r = subprocess.run(["git", *args], cwd=str(KIT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout).strip()[:400])
    return r


def _norm(data: bytes) -> bytes:
    """Line endings are not content: CRLF vs LF must never count as a change."""
    return data.replace(b"\r\n", b"\n")


def changed_files() -> list:
    """Files whose CONTENT differs from HEAD, ignoring line endings.

    Untracked new files count as changed. A file git reports as modified only
    because of CRLF/LF is filtered out, so regenerating a file with identical
    content never produces a commit (otherwise every machine would fight the
    others with whitespace-only commits).
    """
    out = []
    r = git("status", "--porcelain", "--untracked-files=all")
    for line in r.stdout.splitlines():
        code, path = line[:2], line[3:]
        if not path or path.endswith("/"):
            continue
        p = path.replace("\\", "/")
        if p.split("/")[0] in NEVER or p in NEVER or p.endswith(".pyc"):
            continue
        f = KIT / path
        if code.strip() in ("M", "MM", "AM", "T") and f.is_file():
            head = git("show", f"HEAD:{p}")
            if head.returncode == 0 and _norm(head.stdout.encode("utf-8")) == _norm(f.read_bytes()):
                continue  # line endings only
        out.append((code.strip(), path))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--message", default=None)
    ap.add_argument("--allow-review", action="store_true", help="push even if the report asks for a human review")
    a = ap.parse_args()

    if not (KIT / ".git").is_dir():
        print("not a git repository; nothing to sync (run the initial setup in README.md)")
        return 0
    if git("remote", "get-url", "origin", check=True).stdout.strip() == "":
        print("no 'origin' remote; nothing to sync")
        return 0

    # refresh generated files so the comparison sees the current state
    for tool in ("build_catalog.py", "install_kit_skills.py"):
        subprocess.run([sys.executable, str(KIT / "tools" / tool)], cwd=str(KIT), capture_output=True)

    changes = changed_files()
    if not changes:
        print("nothing to commit: kit content unchanged")
        return 0

    needs_review = False
    if REPORT.is_file():
        needs_review = bool(json.loads(REPORT.read_text(encoding="utf-8")).get("needs_review"))
    if needs_review and not a.allow_review:
        print("NOT committed: the update report says a human must review something first.")
        for _, p in changes:
            print("   pending:", p)
        print("   (see build/REVIEW.md; re-run after resolving, or pass --allow-review to push anyway)")
        return 1

    if a.check:
        print(f"would commit {len(changes)} file(s):")
        for _, p in changes:
            print("   ", p)
        return 0

    git("add", "-A", "--", ".", check=True)
    # make sure the machine specific file never lands in a commit even if .gitignore changes
    git("reset", "-q", "--", "tools/kit_config.local.json")
    msg = a.message or "chore(kit): daily refresh " + json.loads(REPORT.read_text(encoding="utf-8"))["when"][:10] if REPORT.is_file() and not a.message else (a.message or "chore(kit): refresh")
    r = git("commit", "-q", "-m", msg)
    if r.returncode != 0:
        print("commit failed or nothing staged:", (r.stderr or r.stdout).strip()[:300])
        return 2
    sha = git("rev-parse", "--short", "HEAD").stdout.strip()
    branch = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    # push to the same branch name on origin; never create a differently named branch
    p = git("push", "origin", f"{branch}:{branch}")
    if p.returncode != 0:
        print(f"committed {sha} but PUSH FAILED:", (p.stderr or p.stdout).strip()[:400])
        print("   the commit stays local; fix the cause and run sync_repo.py again")
        return 2
    print(f"pushed {sha} ({len(changes)} file(s))")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except RuntimeError as e:
        print("git error:", e)
        sys.exit(2)
