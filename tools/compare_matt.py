"""Compare Matt's upstream skills with what is installed, by category; scan bodies.

Usage: python compare_matt.py
"""

import json
import pathlib
import sys

HOME = pathlib.Path.home()
INSTALLED = HOME / ".agents" / "skills"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scan_skill_bodies import check  # noqa: E402
from kit_paths import PS_REPO, MT_REPO, PS, MT  # noqa: E402
UP = MT

up = {}
for cat in sorted(p for p in UP.iterdir() if p.is_dir()):
    for s in sorted(p for p in cat.iterdir() if p.is_dir()):
        if (s / "SKILL.md").is_file():
            up[s.name] = cat.name

have = {p.name for p in INSTALLED.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()}

print(f"upstream: {len(up)} skills | installed that come from Matt: {len(set(up) & have)}\n")
by_cat = {}
for n, c in up.items():
    by_cat.setdefault(c, {"installed": [], "missing": []})
    by_cat[c]["installed" if n in have else "missing"].append(n)
for c, d in by_cat.items():
    print(f"[{c}] installed {len(d['installed'])} / missing {len(d['missing'])}")
    if d["missing"]:
        print("    not installed:", " ".join(d["missing"]))
    print()

print("=== body scan of upstream ===")
flagged = []
for n in up:
    p = check(UP / up[n] / n / "SKILL.md")
    if p:
        flagged.append((n, up[n], p))
for n, c, p in flagged:
    print(f"  [!] {n:34} [{c}] {', '.join(p)}")
print(f"  scanned {len(up)}, flagged {len(flagged)}")

print("\n=== installed copy differs from upstream? (ignoring line endings) ===")
diff = []
for n in sorted(set(up) & have):
    a = (INSTALLED / n / "SKILL.md").read_bytes().replace(b"\r\n", b"\n").rstrip()
    b = (UP / up[n] / n / "SKILL.md").read_bytes().replace(b"\r\n", b"\n").rstrip()
    if a != b:
        diff.append((n, len(a), len(b)))
for n, la, lb in diff:
    print(f"  ~ {n:34} installed {la}B vs upstream {lb}B")
print(f"  {len(diff)} differ" if diff else "  all identical")
