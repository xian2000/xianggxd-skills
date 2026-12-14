"""Install upstream skills into the DSH user skill folder, then re-apply local patches.

Design rules (it is re-run by the scheduled update job):
  * never overwrite a skill that already exists unless --force is given for it
  * copy whole skill directories, byte for byte, from the upstream checkout
  * apply every patch in ../patches/ whose target exists, and report the result
  * refuse to touch anything outside the user skill folder

Usage:
    python install_skills.py                 # install what is missing, apply patches
    python install_skills.py --force NAME    # also replace an already-installed skill
    python install_skills.py --dry-run
"""

import argparse
import json
import pathlib
import shutil
import subprocess
import sys
from kit_paths import PS_REPO, MT_REPO, PS, MT, RENAME, SKIP, PRUNED, KIT  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
KIT = HERE.parent
INSTALLED = pathlib.Path.home() / ".agents" / "skills"
UPSTREAM = {"pstack": PS}


def skills_in(root: pathlib.Path) -> dict:
    return {p.name: p for p in sorted(root.iterdir()) if p.is_dir() and (p / "SKILL.md").is_file()}


def sha_of(path: pathlib.Path) -> str:
    import hashlib

    return hashlib.sha1(path.read_bytes()).hexdigest()


def apply_patches(dry: bool) -> list:
    """Apply each patch to the installed tree. Returns one result per patch.

    status is one of: applied / already-applied / would-apply / CONFLICT / pending.
    'pending' means the target file is not installed yet (not an error: a dry run
    reports it before the copy step, and a real run re-checks after copying).
    """
    results = []
    patch_dir = KIT / "patches"
    git = shutil.which("git")

    # git apply rejects a drive letter inside --directory ("invalid path"), so run it
    # with the skills folder as the working directory and plain relative paths.
    def run(cmd):
        return subprocess.run(cmd, capture_output=True, text=True, cwd=str(INSTALLED))

    def target_of(patch: pathlib.Path) -> pathlib.Path | None:
        for line in patch.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("+++ b/"):
                return INSTALLED / line[len("+++ b/"):].strip()
        return None

    for patch in sorted(patch_dir.glob("*.patch")):
        r = {"patch": patch.name, "applied": False, "status": "unknown"}
        target = target_of(patch)
        if target is None:
            r.update(status="CONFLICT", detail="patch has no +++ b/ header")
            results.append(r)
            continue
        if not target.is_file():
            r.update(status="pending", detail=f"{target.name} not installed yet")
            results.append(r)
            continue
        # Upstream checkouts on Windows are CRLF (core.autocrlf) while the patches are
        # LF; --ignore-whitespace lets the match succeed and keeps the file's endings.
        fwd = [git, "apply", "--ignore-whitespace", "--verbose", str(patch)]
        chk = [git, "apply", "--ignore-whitespace", "--check", str(patch)]
        rev = [git, "apply", "--ignore-whitespace", "--check", "-R", str(patch)]
        if dry:
            p = run(chk)
            if p.returncode == 0:
                r.update(status="would-apply")
            else:
                q = run(rev)
                r.update(status="already-applied" if q.returncode == 0 else "CONFLICT",
                         detail=(p.stderr or "").strip()[:300])
            results.append(r)
            continue
        p = run(fwd)
        if p.returncode == 0:
            r.update(applied=True, status="applied", detail=(p.stderr or "").strip()[:160])
        else:
            q = run(rev)
            r.update(status="already-applied" if q.returncode == 0 else "CONFLICT",
                     detail=(p.stderr or "").strip()[:300])
        results.append(r)
    return results


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", nargs="*", default=[], help="skill names to replace even if installed")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    report = {"installed": [], "replaced": [], "skipped": [], "missing_upstream": []}
    have = skills_in(INSTALLED)
    for src, root in UPSTREAM.items():
        if not root.is_dir():
            report["missing_upstream"].append(str(root))
            continue
        for name, path in skills_in(root).items():
            target = RENAME.get(name, name)
            dst = INSTALLED / target
            if dst.exists() and name not in a.force and target not in a.force:
                report["skipped"].append(target)
                continue
            if a.dry_run:
                report["replaced" if dst.exists() else "installed"].append(target)
                continue
            if dst.exists():
                shutil.rmtree(dst)
                report["replaced"].append(target)
            shutil.copytree(path, dst)
            report["installed"].append(target)

    report["patches"] = apply_patches(a.dry_run)
    report["total_installed"] = len(skills_in(INSTALLED)) if not a.dry_run else None

    if a.dry_run:
        report["would_total"] = len(skills_in(INSTALLED)) + len(report["installed"]) - len(report["replaced"])
    print(json.dumps(report, ensure_ascii=False, indent=2))

    conflicts = [p for p in report["patches"] if p["status"] == "CONFLICT"]
    return 1 if conflicts or report["missing_upstream"] else 0


if __name__ == "__main__":
    sys.exit(main())
