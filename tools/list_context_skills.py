"""List which skills the model can invoke itself vs. which are manual-only.

Ground truth is DSH's own behaviour, observed in this session: a skill whose
frontmatter has `disable-model-invocation: true` is hidden from the model (the
skill tool answers "not available for model invocation"), so its description is
NOT part of the model's context. Everything else is listed in the system prompt.

Usage: python list_context_skills.py [--json]
"""

import json
import pathlib
import re
import sys
from kit_paths import PS_REPO, MT_REPO, PS, MT, RENAME, SKIP, PRUNED, KIT  # noqa: E402

ROOT = pathlib.Path.home() / ".agents" / "skills"


def frontmatter(text: str) -> str:
    t = text.lstrip("\ufeff").replace("\r\n", "\n")
    if not t.startswith("---\n"):
        return ""
    end = t.find("\n---", 4)
    return t[4:end] if end != -1 else ""


def field(fm: str, key: str):
    m = re.search(rf"^{key}:[ \t]*(.*?)(?=\n[A-Za-z_-]+:|\Z)", fm, re.M | re.S)
    if not m:
        return None
    v = m.group(1).strip()
    if v[:1] in "\"'" and v[-1:] == v[:1] and len(v) > 1:  # quoted (possibly multi-line)
        v = v[1:-1]
    return " ".join(v.split())


def origin(name: str, src: dict) -> str:
    return src.get(name, "dsh-builtin/other")


up = {}
for root, tag in (
    (PS, "pstack"),
    (pathlib.Path(__file__).resolve().parent.parent / "upstream" / "matt-skills" / "skills", "matt"),
):
    if not root.is_dir():
        continue
    for p in root.rglob("SKILL.md"):
        up[p.parent.name] = tag
for _v in RENAME.values():
    up[_v] = "pstack"

auto, manual, odd = [], [], []
for d in sorted(ROOT.iterdir()):
    f = d / "SKILL.md"
    if not d.is_dir() or not f.is_file():
        continue
    fm = frontmatter(f.read_text(encoding="utf-8", errors="replace"))
    flag = field(fm, "disable-model-invocation") if fm else None
    desc = field(fm, "description") if fm else None
    row = {"name": d.name, "origin": origin(d.name, up), "desc": desc or "", "desc_chars": len(desc or "")}
    if not fm or not desc:
        odd.append({**row, "problem": "no frontmatter" if not fm else "no description"})
    elif flag is not None and flag.lower() in ("true", "yes", "1"):
        manual.append(row)
    else:
        auto.append(row)

if "--json" in sys.argv:
    print(json.dumps({"auto": auto, "manual": manual, "odd": odd}, ensure_ascii=False, indent=2))
    sys.exit(0)

print(f"total {len(auto) + len(manual) + len(odd)} skills in {ROOT}\n")
print(f"=== A. 自动进入模型上下文（模型能看到描述、会自己选用）: {len(auto)} 个 ===")
for r in auto:
    print(f"  {r['name']:40} [{r['origin']:6}] {r['desc_chars']:4}字  {r['desc'][:58]}")
print(f"\n  描述总字数: {sum(r['desc_chars'] for r in auto)}")
print(f"\n=== B. 仅人工调用（disable-model-invocation: true，模型看不到）: {len(manual)} 个 ===")
by = {}
for r in manual:
    by.setdefault(r["origin"], []).append(r["name"])
for o, names in by.items():
    print(f"  [{o}] {len(names)} 个:")
    for i in range(0, len(names), 4):
        print("     " + "  ".join(f"{n:38}" for n in names[i:i + 4]))
if odd:
    print(f"\n=== C. 异常: {len(odd)} 个 ===")
    for r in odd:
        print(f"  {r['name']} -> {r['problem']}")
