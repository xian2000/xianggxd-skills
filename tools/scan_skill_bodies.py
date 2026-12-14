"""Detect truncated / self-inconsistent SKILL.md bodies.

A heuristic scan, deliberately conservative. Flags a skill when its body looks
like a fragment of a larger text rather than a complete instruction:

  ORPHAN   – body starts with a word that refers to earlier text that is not
             there ("It also ...", "Also ...", "In addition ...").
  TINY     – body (after the title) has no complete sentence.
  DANGLING – body refers to a section that does not exist ("see below",
             "the following", "as listed above") but nothing follows.
  UNBALANCED – an unterminated fenced code block.

Usage:
    python scan_skill_bodies.py <skills_dir> [<skills_dir> ...] [--json]
Exit code 0 = nothing flagged, 1 = something flagged, 2 = usage error.
"""

import json
import pathlib
import re
import sys

ORPHAN = re.compile(r"^(it also|this also|also|in addition|additionally|likewise|similarly)\b", re.I)
DANGLING = re.compile(r"\b(see below|the following (steps|sections?|list)|as (listed|described) above|see above)\b", re.I)
TITLE = re.compile(r"^#{1,6}\s*.*$")
SENTENCE = re.compile(r"[.!?。！？]")


def split_frontmatter(text: str):
    """Return (frontmatter, body). Tolerates CRLF and a BOM."""
    text = text.lstrip("\ufeff")
    norm = text.replace("\r\n", "\n")
    if not norm.startswith("---\n"):
        return "", norm
    end = norm.find("\n---", 4)
    if end == -1:
        return "", norm
    # skip the closing fence line itself
    after = norm[end:]
    return norm[4:end], after.split("\n", 1)[1] if "\n" in after else ""


def check(path: pathlib.Path):
    raw = path.read_text(encoding="utf-8", errors="replace")
    fm, body = split_frontmatter(raw)
    lines = [l for l in body.split("\n")]
    content = [l for l in lines if l.strip()]
    problems = []

    if not fm.strip():
        problems.append("NO_FRONTMATTER")
    if not content:
        return problems + ["EMPTY_BODY"]

    # drop the title, look at the real prose
    prose = [l for l in content if not TITLE.match(l.strip())]
    prose = [l for l in prose if not l.strip().startswith("---")]
    first = prose[0].strip() if prose else ""
    rest = " ".join(l.strip() for l in prose)

    if first and ORPHAN.match(first):
        problems.append("ORPHAN")
    if prose and not SENTENCE.search(rest):
        problems.append("TINY")
    if DANGLING.search(rest) and len(prose) < 4:
        problems.append("DANGLING")
    if sum(1 for l in lines if l.strip().startswith("```")) % 2 == 1:
        problems.append("UNBALANCED_FENCE")
    return problems


def main(argv):
    as_json = "--json" in argv
    dirs = [a for a in argv if not a.startswith("--")]
    if not dirs:
        print(__doc__)
        return 2
    flagged, total = [], 0
    for d in dirs:
        root = pathlib.Path(d)
        if not root.is_dir():
            print(f"not a directory: {root}", file=sys.stderr)
            return 2
        for skill in sorted(root.iterdir()):
            f = skill / "SKILL.md"
            if not f.is_file():
                continue
            total += 1
            p = check(f)
            if p:
                flagged.append({"skill": skill.name, "dir": str(root), "problems": p})
    if as_json:
        print(json.dumps({"total": total, "flagged": flagged}, ensure_ascii=False, indent=2))
    else:
        for x in flagged:
            print(f"[!] {x['skill']:48} {', '.join(x['problems'])}   ({x['dir']})")
        print(f"\nscanned {total} skills, flagged {len(flagged)}")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
