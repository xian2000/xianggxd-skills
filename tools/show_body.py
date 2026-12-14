"""Print the body (everything after the frontmatter) of SKILL.md files, CRLF-safe."""

import pathlib
import sys

for arg in sys.argv[1:]:
    p = pathlib.Path(arg)
    text = p.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        body = text[end:].split("\n", 1)[1] if end != -1 else text
    else:
        body = text
    lines = [l for l in body.split("\n") if l.strip()]
    print(f"################ {p.parent.name}  ({len(lines)} non-empty body lines) ################")
    for l in lines[:40]:
        print(l)
    if len(lines) > 40:
        print(f"... (+{len(lines) - 40} more lines)")
    print()
