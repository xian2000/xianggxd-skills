"""Scheduled job: refresh upstream skills, re-apply local patches, report what needs a human.

Safe by construction:
  * upstream is fetched into upstream/ inside this kit, never into ~/.agents/skills directly
  * a skill that is installed and UNCHANGED upstream is left alone
  * a skill that CHANGED upstream is NOT overwritten; it is listed for review, unless
    --accept-updates is given
  * local patches are re-applied after any install; a patch that no longer applies is
    a CONFLICT and is reported, never forced
  * the exit code and build/update-report.json tell the scheduler whether to notify

Usage:
    python update_skills.py                      # fetch + install new skills + patches
    python update_skills.py --accept-updates     # also replace skills changed upstream
    python update_skills.py --no-fetch           # skip the network, just re-apply patches
"""

import argparse
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import datetime as dt
from kit_paths import PS_REPO, MT_REPO, PS, MT, RENAME, SKIP, PRUNED, KIT  # noqa: E402,F401

HERE = pathlib.Path(__file__).resolve().parent
KIT = HERE.parent
ROOT = pathlib.Path.home() / ".agents" / "skills"
PATCHES = KIT / "patches"
REPORT = KIT / "build" / "update-report.json"

SOURCES = {
    "pstack": {
        "kind": "git",
        "repo": PS_REPO,                                         # clone of cursor/plugins
        "skills": PS,
        "url": "https://github.com/cursor/plugins/tree/main/pstack/skills",
    },
    "matt": {
        "kind": "git",
        "repo": MT_REPO,                                         # clone of mattpocock/skills
        "skills": MT,
        "url": "https://github.com/mattpocock/skills",
    },
}
# installed skills that are expected to differ from upstream by design (name field rewritten)
KNOWN_LOCAL_EDITS = set(RENAME.values())


def sh(cmd, cwd=None, timeout=120):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")


def tree_hash(root: pathlib.Path) -> str:
    h = hashlib.sha1()
    for p in sorted(x for x in root.rglob("*") if x.is_file()):
        h.update(str(p.relative_to(root)).replace("\\", "/").encode())
        h.update(p.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:12]


def skill_dirs(root: pathlib.Path) -> dict:
    out = {}
    if not root.is_dir():
        return out
    for p in root.iterdir():
        if p.is_dir() and (p / "SKILL.md").is_file():
            out[p.name] = p
        elif p.is_dir() and p.name not in ("deprecated",):
            for q in p.iterdir():  # Matt's layout: skills/<category>/<skill>
                if q.is_dir() and (q / "SKILL.md").is_file():
                    out[q.name] = q
    return out


def pull_all(rep: dict) -> None:
    """Fast-forward each upstream clone. Never writes anything into the clones.

    A pull that cannot fast-forward (local commits, divergence) is reported as an
    error and that source is simply used as-is; installed skills are untouched.
    """
    for tag, info in SOURCES.items():
        repo = info["repo"]
        if not (repo / ".git").is_dir():
            rep["errors"].append(f"{tag}: clone not found at {repo}")
            rep["fetched"].append(f"{tag}: clone missing")
            continue
        before = sh(["git", "-C", str(repo), "rev-parse", "--short", "HEAD"]).stdout.strip()
        r = sh(["git", "-C", str(repo), "pull", "--ff-only", "origin", "main"], timeout=120)
        after = sh(["git", "-C", str(repo), "rev-parse", "--short", "HEAD"]).stdout.strip()
        if r.returncode != 0:
            rep["errors"].append(f"{tag} pull failed: {(r.stderr or r.stdout).strip()[:300]}")
            rep["fetched"].append(f"{tag}: pull FAILED, using {after}")
        else:
            rep["fetched"].append(f"{tag}: {before} -> {after}" + (" (up to date)" if before == after else " (NEW)"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--accept-updates", action="store_true")
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args()

    rep = {"when": dt.datetime.now().isoformat(timespec="seconds"), "fetched": [], "installed_new": [],
           "updated": [], "pending_review": [], "patches": [], "conflicts": [], "errors": []}

    if not a.no_fetch:
        pull_all(rep)

    have = skill_dirs(ROOT)
    seen_upstream = set()
    # skills removed on purpose on this machine (tools/prune_skills.py); never re-install them
    pruned = set(PRUNED)   # removed on purpose on this machine (kit_config.local.json)
    # skills a local patch deliberately changes: expected to differ from upstream
    patched = set()
    for patch in PATCHES.glob("*.patch"):
        for line in patch.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("+++ b/"):
                patched.add(line[6:].strip().split("/")[0])
    local_edits = []  # installed copy differs from upstream for a reason other than a patch
    for tag, info in SOURCES.items():
        for name, src in sorted(skill_dirs(info["skills"]).items()):
            if name in SKIP:
                continue
            # only pstack's copies are renamed; Matt's keep their names
            target = RENAME.get(name, name) if tag == "pstack" else name
            if target in seen_upstream and tag != "pstack":
                continue  # Matt already claimed this name (pstack's copy lives under RENAME)
            seen_upstream.add(target)
            dst = ROOT / target
            if not dst.exists():
                if target in pruned:
                    continue  # removed on purpose on this machine; do not bring it back
                shutil.copytree(src, dst)
                rep["installed_new"].append(f"{tag}/{name}" + (f" -> {target}" if target != name else ""))
                continue
            if tree_hash(src) == tree_hash(dst):
                continue
            row = {"skill": target, "source": tag}
            if target in patched or name in patched or target in KNOWN_LOCAL_EDITS:
                continue  # our own change; nothing to review
            if a.accept_updates:
                backup = KIT / "build" / "backup" / f"{target}.{rep['when'][:10]}"
                if backup.exists():
                    shutil.rmtree(backup)
                shutil.copytree(dst, backup)
                shutil.rmtree(dst)
                shutil.copytree(src, dst)
                rep["updated"].append(row["skill"])
            else:
                local_edits.append(row)

    rep["pending_review"] = local_edits
    # skills installed here that no source provides any more (never deleted automatically)
    kit_owned = {p.name for p in (KIT / "skills").iterdir() if p.is_dir()}
    rep["removed_upstream"] = sorted(n for n in have if n not in seen_upstream and n not in kit_owned and n not in SKIP)

    # ---- patches (always after installs) ----
    for patch in sorted(PATCHES.glob("*.patch")):
        target = None
        for line in patch.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("+++ b/"):
                target = ROOT / line[6:].strip()
                break
        row = {"patch": patch.name, "status": "unknown"}
        if target is None or not target.is_file():
            row["status"] = "pending"
        else:
            base = [shutil.which("git"), "apply", "--ignore-whitespace"]
            if sh(base + ["--check", str(patch)], cwd=str(ROOT)).returncode == 0:
                sh(base + ["--verbose", str(patch)], cwd=str(ROOT))
                row["status"] = "applied"
            elif sh(base + ["--check", "-R", str(patch)], cwd=str(ROOT)).returncode == 0:
                row["status"] = "already-applied"
            else:
                row["status"] = "CONFLICT"
                rep["conflicts"].append(patch.name)
        rep["patches"].append(row)

    # keep the bundled catalog current
    r = sh([sys.executable, str(HERE / "build_catalog.py")])
    if r.returncode != 0:
        rep["errors"].append("build_catalog failed: " + (r.stderr or "")[-200:])
    r = sh([sys.executable, str(HERE / "install_kit_skills.py")])
    if r.returncode != 0:
        rep["errors"].append("install_kit_skills failed: " + (r.stderr or "")[-200:])

    body_scan = sh([sys.executable, str(HERE / "scan_skill_bodies.py"), str(ROOT)])
    rep["body_scan_flagged"] = [l.strip() for l in (body_scan.stdout or "").splitlines() if l.startswith("[!]")]

    rep["needs_review"] = bool(rep["conflicts"] or rep["pending_review"] or rep["errors"] or rep.get("removed_upstream") or rep["body_scan_flagged"])
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    with REPORT.open("w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2)
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    return 1 if rep["needs_review"] else 0


if __name__ == "__main__":
    sys.exit(main())
