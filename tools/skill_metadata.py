"""Read the kit's simple SKILL.md headers and block-style Codex policy."""
import re
from textwrap import dedent


def frontmatter(text: str) -> str:
    match = re.match(r"^---\n(.*?)\n---(?:\n|$)", text.lstrip("\ufeff").replace("\r\n", "\n"), re.S)
    return match[1] if match else ""


def field(fm: str, key: str):
    match = re.search(rf"^{re.escape(key)}:[ \t]*(.*?)(?=\n[^ \t\n]|\Z)", fm, re.M | re.S)
    if not match:
        return None
    value = re.sub(r"^[>|][+-]?\n", "", match[1].strip()).strip()
    if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return " ".join(value.split())


def dsh_mode(header):
    flag = field(header, "disable-model-invocation")
    if flag is None:
        return "auto"
    flag = flag.split(" #", 1)[0].strip().strip("\"'").lower()
    if flag in {"true", "yes", "on", "1"}:
        return "manual"
    if flag in {"false", "no", "off", "0"}:
        return "auto"
    return "unknown"


def codex_mode(folder):
    path = folder / "agents/openai.yaml"
    if not path.is_file():
        return "auto"
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    policies = re.findall(r"(?m)^policy[ \t]*:", text)
    if not policies:
        return "unknown" if "allow_implicit_invocation" in text else "auto"
    block = re.search(r"(?m)^policy:[ \t]*(?:#.*)?\n((?:[ \t].*\n?|\n)+)", text)
    if len(policies) != 1 or not block:
        return "unknown"
    lines = [s for s in block[1].splitlines() if s.strip() and not s.lstrip().startswith("#")]
    fields = dedent("\n".join(lines)).splitlines()
    flags = [s for s in fields if s.lstrip().startswith("allow_implicit_invocation")]
    if len(flags) != 1:
        return "unknown"
    value = re.fullmatch(r"allow_implicit_invocation: +(true|false) *(?:#.*)?", flags[0])
    if not value:
        return "unknown"
    return "manual" if value[1] == "false" else "auto"


def adapt_policy(folder):
    header = frontmatter((folder / "SKILL.md").read_text(encoding="utf-8-sig"))
    mode = dsh_mode(header)
    if mode == "manual":
        path = folder / "agents/openai.yaml"
        if not path.exists():
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(b"policy:\n  allow_implicit_invocation: false\n")
    if mode == "unknown" or codex_mode(folder) != mode:
        raise ValueError(f"{folder.name}: review SKILL.md and agents/openai.yaml invocation settings")
