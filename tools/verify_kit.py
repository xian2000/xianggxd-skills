"""End-to-end acceptance check for the skills-kit. Exits 1 if anything is wrong."""

import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

KIT = pathlib.Path(__file__).resolve().parent.parent
ROOT = pathlib.Path.home() / ".agents" / "skills"
sys.path.insert(0, str(KIT / "tools"))
from scan_skill_bodies import check  # noqa: E402
from kit_paths import PS_REPO, MT_REPO, PS, MT, RENAME, PRUNED, KIT  # noqa: E402

ok = True


def line(label, good, detail=""):
    global ok
    ok = ok and good
    print(f"[{'PASS' if good else 'FAIL'}] {label}" + (f"  {detail}" if detail else ""))


def norm(p: pathlib.Path) -> bytes:
    return p.read_bytes().replace(b"\r\n", b"\n").rstrip()


def fm(text: str):
    t = text.lstrip("\ufeff").replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---", t, re.S)
    return m.group(1) if m else ""


def is_manual(p: pathlib.Path) -> bool:
    return bool(re.search(r"^disable-model-invocation:[ \t]*true", fm(p.read_text(encoding="utf-8")), re.M | re.I))


installed = {d.name for d in ROOT.iterdir() if d.is_dir() and (d / "SKILL.md").is_file()}
ps_names = {d.name for d in PS.iterdir() if (d / "SKILL.md").is_file()}
# skills owned by this repo (which-skill, and anything the user distils later) live in skills/
mine = {d.name for d in (KIT / "skills").iterdir() if d.is_dir() and (d / "SKILL.md").is_file()} if (KIT / "skills").is_dir() else set()
# expected = every pstack skill (renamed where needed) + every installed matt category + this repo's own skills
_exp = {RENAME.get(n, n) for n in ps_names}
_exp |= {p.parent.name for c in ("engineering", "productivity", "in-progress") for p in MT.glob(f"{c}/*/SKILL.md")}
_exp |= mine
line(f"installed set == pstack({len(ps_names)}) + matt(36) + mine({len(mine)})",
     installed == (_exp - PRUNED), f"actual {len(installed)}, expected {len(_exp - PRUNED)}; unexpected {sorted(installed - _exp)}; missing {sorted((_exp - PRUNED) - installed)}")
for m in sorted(mine):
    same = (KIT / "skills" / m).is_dir() and (ROOT / m).is_dir() and all(
        norm(p) == norm(ROOT / m / p.relative_to(KIT / "skills" / m))
        for p in (KIT / "skills" / m).rglob("*") if p.is_file() and p.name not in ("skill_catalog.json", "SKILLS-CN.md"))
    line(f"own skill installed and identical to the repo copy: {m}", same or m in PRUNED)
ps_installed = {RENAME.get(n, n) for n in ps_names}
line("pstack: all 60 installed (colliding ones renamed)", ps_installed <= installed, f"missing {sorted(ps_installed - installed)}")
mt_names = {p.parent.name for c in ("engineering", "productivity", "in-progress") for p in (MT / c).glob("*/SKILL.md")}
line("matt: 36 installed (engineering+productivity+in-progress)", mt_names <= installed, f"missing {sorted(mt_names - installed)}")

# --- patches really applied, byte-exact against the good upstream revision ---
good = {
    # skill -> last upstream commit that still carried the full text (git log -1 <cut>^ -- <file>)
    "principle-exhaust-the-design-space": "45c66fde",
    "principle-migrate-callers-then-delete-legacy-apis": "e8d856f0",
    "principle-guard-the-context-window": "b0b9c7a0",
    "principle-laziness-protocol": "e8d856f0",
    "principle-encode-lessons-in-structure": "00b14f1d",
    "principle-type-system-discipline": "00b14f1d",
}
for s, rev in good.items():
    up = subprocess.run(["git", "-C", str(PS_REPO), "show", f"{rev}:pstack/skills/{s}/SKILL.md"], capture_output=True).stdout
    line(f"patched body == upstream full version: {s}", norm(ROOT / s / "SKILL.md") == up.replace(b"\r\n", b"\n").rstrip())
sp = (ROOT / "setup-pstack" / "SKILL.md").read_text(encoding="utf-8")
line("setup-pstack is manual-only in DSH", is_manual(ROOT / "setup-pstack" / "SKILL.md"))
a = fm(sp).replace("\r", "")
b = fm((PS / "setup-pstack" / "SKILL.md").read_text(encoding="utf-8")).replace("\r", "")
line("setup-pstack differs from upstream by exactly that one line", a == b + "\ndisable-model-invocation: true" and sp.count("disable-model-invocation") == 1)

# --- the four restored skills are byte-identical to upstream and auto-visible ---
for s in ("prototype", "diagnosing-bugs", "research", "perfect-docs"):
    up = next(p for p in MT.rglob("SKILL.md") if p.parent.name == s)
    same = norm(ROOT / s / "SKILL.md") == norm(up)
    line(f"restored to upstream & auto-visible: {s}", same and not is_manual(ROOT / s / "SKILL.md"))

# --- nothing else drifted from upstream, except by design ---
expected_drift = set(good) | {"setup-pstack", "which-skill"} | set(RENAME.values())
# names owned by Matt even though pstack has a skill of the same name
matt_owned = {p.parent.name for p in MT.rglob("SKILL.md")}
drift = []
for name in sorted(installed - expected_drift):
    mine = ROOT / name
    inv = {v: k for k, v in RENAME.items()}
    if name in inv:
        src = PS / inv[name]
    elif name in ps_names and name not in matt_owned:
        src = PS / name
    elif name in matt_owned:
        src = next(p for p in MT.rglob("SKILL.md") if p.parent.name == name).parent
    else:
        continue  # not from either upstream (DSH built-ins etc.)
    if not src.is_dir():
        continue
    mine_files = {str(p.relative_to(mine)).replace("\\", "/"): p for p in mine.rglob("*") if p.is_file()}
    src_files = {str(p.relative_to(src)).replace("\\", "/"): p for p in src.rglob("*") if p.is_file()}
    if set(mine_files) != set(src_files) or any(norm(mine_files[k]) != norm(src_files[k]) for k in mine_files):
        drift.append(name)
line("no unexpected drift from upstream", not drift, f"drifted: {drift}")

# --- body integrity over everything installed ---
flagged = {d.name: p for d in sorted(ROOT.iterdir()) if d.is_dir() and (d / "SKILL.md").is_file() for p in check(d / "SKILL.md")}
line("no truncated skill bodies", not flagged, str(flagged))

# --- catalog matches reality ---
cat = json.loads((KIT / "tools" / "skill_catalog.json").read_text(encoding="utf-8"))
line("catalog covers every installed skill", {r["n"] for r in cat} == installed, f"catalog {len(cat)}")
wrong = [r["n"] for r in cat if (r["v"] == "manual") != is_manual(ROOT / r["n"] / "SKILL.md")]
line("catalog auto/manual flags are correct", not wrong, str(wrong))
auto = sorted(r["n"] for r in cat if r["v"] == "auto")
# Auto-visible is not a fixed list: it is "no disable-model-invocation in the frontmatter".
# Check the rule, and report the list so a change is visible. The pstack skills are all
# manual-only by design (setup-pstack via a local patch), which is worth asserting.
pstack_auto = sorted(r["n"] for r in cat if r["o"] == "pstack" and r["v"] == "auto")
matt_auto = sorted(r["n"] for r in cat if r["o"] == "matt" and r["v"] == "auto")
line("auto-visible set follows the frontmatter rule", auto == sorted(r["n"] for r in cat if not is_manual(ROOT / r["n"] / "SKILL.md")) if all((ROOT / r["n"] / "SKILL.md").is_file() for r in cat) else False)
line("pstack skills are all manual-only in DSH", not pstack_auto, f"auto: {pstack_auto}")
line("matt auto-visible skills are the 12 the author marks model-invoked", matt_auto == sorted(
    ["code-review", "codebase-design", "diagnosing-bugs", "domain-modeling", "grilling", "perfect-docs",
     "pr", "prototype", "research", "tdd", "wizard", "writing-for-agents"]), " ".join(matt_auto))
print(f"       auto-visible now ({len(auto)}): {' '.join(auto)}")

# --- bundled copies inside which-skill are current ---
ws = ROOT / "which-skill"
line("which-skill bundles a current catalog", (ws / "skill_catalog.json").is_file() and json.loads((ws / "skill_catalog.json").read_text(encoding="utf-8")) == cat)
hb = KIT / "SKILLS-CN.md"
line("which-skill bundles the handbook", (ws / "SKILLS-CN.md").is_file() and norm(ws / "SKILLS-CN.md") == norm(hb), "" if (ws / "SKILLS-CN.md").is_file() else "not bundled yet")

# --- patches/candidate/ holds backups only: nothing there may duplicate an active patch ---
def _target(p):
    for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith("+++ b/"):
            return ln[6:].split("/")[0]
    return None
active_targets = {_target(p) for p in (KIT / "patches").glob("*.patch")}
candidates = sorted(p.name for p in (KIT / "patches" / "candidate").glob("*.patch"))
line("candidate patches stay out of patches/", all(_target(KIT / "patches" / "candidate" / n) not in active_targets for n in candidates), str(candidates))
line("7 active patches", len(list((KIT / "patches").glob("*.patch"))) == 7, str(sorted(p.name for p in (KIT / "patches").glob("*.patch"))))

# --- optional-skills config is coherent with the dependency graph ---
import subprocess
subprocess.run([sys.executable, str(KIT / "tools" / "skill_deps.py"), "--json"], capture_output=True, cwd=str(KIT))
opt = json.loads((KIT / "tools" / "optional_skills.json").read_text(encoding="utf-8"))
deps = {r["name"]: set(r["referenced_by"]) - {"which-skill", "poteto-help", "ask-matt"} for r in json.loads((KIT / "build" / "deps.json").read_text(encoding="utf-8"))}
prot = {x["name"] for x in opt.get("protected", [])}
listed = {e["name"] for g in opt["groups"].values() for e in g["optional"]}
line("every optional entry is installed or pruned on this machine", listed <= (installed | PRUNED), f"unknown {sorted(listed - installed - PRUNED)}")
line("optional and protected are disjoint", not (set(listed) & prot))
unknown_prot = sorted(prot - installed)
line("every protected entry is an installed skill", not unknown_prot, str(unknown_prot))
line("pruned list matches reality (in the list <=> not installed)", PRUNED == {n for n in listed if n not in installed}, f"pruned: {sorted(PRUNED)}")

print("\nRESULT:", "ALL PASS" if ok else "FAILURES ABOVE")
sys.exit(0 if ok else 1)
