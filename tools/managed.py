"""Shared sources and expected installation content."""
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import subprocess

from kit_paths import KIT, MT, PS, RENAME, SKIP
from skill_metadata import adapt_policy

SOURCES = {"pstack": PS, "matt": MT, "mine": KIT / "skills"}
ROLES = {"poteto-mode": "poteto-agent", "no-comments": "comment-sicko"}


def validate_name(name: str) -> None:
    if (not isinstance(name, str) or not name or name in (".", "..")
            or name != name.rstrip(" .") or PureWindowsPath(name).name != name
            or PureWindowsPath(name).is_reserved() or any(c in name for c in ':*?"<>|\0')):
        raise ValueError(f"Invalid skill name: {name!r}")


def is_link(path: Path) -> bool:
    if path.is_symlink():
        return True
    if os.name == "nt" and path.exists():
        return bool(path.lstat().st_file_attributes & 0x400)  # FILE_ATTRIBUTE_REPARSE_POINT
    return False


def available_sources(*, own_only=False) -> dict[str, tuple[str, Path]]:
    """Find local skills even if one or both upstream clones are unavailable."""
    result = {}
    claimed = {}
    for origin, root in SOURCES.items():
        if own_only and origin != "mine":
            continue
        if not root.is_dir():
            continue
        folders = sorted(root.iterdir())
        if origin == "matt":
            for category in list(folders):
                if (category.is_dir() and category.name != "deprecated"
                        and not (category / "SKILL.md").is_file()):
                    folders.extend(sorted(category.iterdir()))
        for src in folders:
            if src.name in SKIP or src.name == "deprecated" or not (src / "SKILL.md").is_file():
                continue
            name = RENAME.get(src.name, src.name) if origin == "pstack" else src.name
            validate_name(name)
            if name.casefold() in claimed:
                raise ValueError(f"Duplicate skill {name}: {claimed[name.casefold()]} and {src}")
            claimed[name.casefold()] = src
            result[name] = origin, src
    return result


def managed_sources(*, own_only=False) -> dict[str, tuple[str, Path]]:
    found = available_sources(own_only=own_only)
    populated = {origin for origin, _ in found.values()}
    required = ("mine",) if own_only else SOURCES
    missing = [str(SOURCES[origin]) for origin in required if origin not in populated]
    if missing:
        raise ValueError("Missing or empty sources: " + ", ".join(missing)
                         + ". Check DSH_SKILLS_UPSTREAM_ROOT or tools/kit_config.local.json.")
    return found


NAME = r"([a-zA-Z0-9_][a-zA-Z0-9_-]*)"
REFERENCE = re.compile("|".join([
    r"(?<![\w./-])[/\$]" + NAME + r"(?![\w/-])",
    r"(?:\.\./|skills/)" + NAME + r"/",
    r"`" + NAME + r"`|\*\*" + NAME + r"\*\*",
    r"(?i:\bskill(?: tool)? (?:with |named )?)[\"']" + NAME + r"[\"']",
    r"^\s*(?:-\s+)?skill:\s*" + NAME + r"\s*$",
]), re.M)


def references(text):
    return {m[m.lastindex] for m in REFERENCE.finditer(text)}


def rewrite_routes(text: str) -> str:
    """Only rewrite explicit pstack commands, skill names and sibling links."""
    def replace(m):
        index = m.lastindex
        name = m[index]
        if name not in RENAME:
            return m[0]
        start, end = m.span(index)
        return text[m.start():start] + RENAME[name] + text[end:m.end()]

    return REFERENCE.sub(replace, text)


class PatchConflict(ValueError):
    def __init__(self, patch, detail):
        self.patch = patch.name
        super().__init__(f"{patch.name}: {detail}")


def patch_targets():
    for patch in sorted((KIT / "patches").glob("*.patch")):
        targets = {line[6:].split("/")[0] for line in patch.read_text(encoding="utf-8").splitlines()
                   if line.startswith(("+++ b/", "--- a/"))}
        if len(targets) != 1:
            raise PatchConflict(patch, "Each patch must target exactly one skill")
        yield patch, targets.pop()


def apply_patch(patch: Path, dest: Path) -> str:
    # Strip a/<skill>/ so git only touches this staged directory, even inside another repository.
    cmd = ["git", "apply", "-p2", "--ignore-whitespace"]
    env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(dest.resolve().parent))
    env.pop("GIT_DIR", None)
    env.pop("GIT_WORK_TREE", None)
    for args, status in (([], "applied"), (["--check", "-R"], "already-applied")):
        result = subprocess.run([*cmd, *args, str(patch)], cwd=dest, env=env,
                                capture_output=True, encoding="utf-8", errors="replace")
        if result.returncode == 0:
            return status
    raise PatchConflict(patch, result.stderr.strip()[:300])


def bundle_role(name: str, dest: Path) -> None:
    role = ROLES[name]
    source = PS.parent / "agents" / f"{role}.md"
    relative = f"references/{role}.md"
    guide = dest / relative
    if (is_link(source.parent) or is_link(source) or not source.is_file()
            or not source.read_bytes().strip() or guide.exists()):
        raise ValueError(f"Review missing, linked, empty or conflicting role guide: {source}")
    guide.parent.mkdir(exist_ok=True)
    shutil.copyfile(source, guide)
    note = (
        f"> Codex and DSH: where the workflow calls for `{role}`, use a fresh worker "
        f"only if permitted. Give it the absolute path of [{role}]({relative}) and the agreed scope. "
        "If no worker is available, report the missing independent pass. "
        "Follow host permissions and model choices. Report unavailable Cursor tools and checks."
    )
    if name == "poteto-mode":
        note += (" Include the absolute paths to this SKILL.md and worker.md. Read sibling "
                 "principles as references. Leave manual skill execution to the user.")
    path = dest / "SKILL.md"
    text = path.read_bytes().decode("utf-8")
    header = re.match(r"^\ufeff?---\r?\n.*?\r?\n---(\r?\n)", text, re.S)
    if not header:
        raise ValueError(f"Missing header for {name}")
    path.write_bytes((header[0] + note + header[1] * 2 + text[header.end():]).encode("utf-8"))


def materialize(name: str, origin: str, src: Path, dest: Path) -> list[dict]:
    """Stage expected bytes without reading or writing the installed copy."""
    validate_name(name)
    if is_link(src) or any(is_link(path) for path in src.rglob("*")):
        raise ValueError(f"Linked source: {src}")
    shutil.copytree(src, dest)
    patches = [{"patch": p.name, "status": apply_patch(p, dest)}
               for p, target in patch_targets() if target == name]
    if origin == "pstack":
        for path in dest.rglob("*.md"):
            text = path.read_bytes().decode("utf-8")
            new = rewrite_routes(text)
            if src.name == "poteto-help":
                new = re.sub(r"(?<=\]\()\.\./\.\./(?=README\.md[)#?]|docs/)",
                             "https://github.com/cursor/plugins/blob/main/pstack/", new)
            if path == dest / "SKILL.md" and name != src.name:
                new, count = re.subn(rf"(?m)^name:[ \t]*['\"]?{re.escape(src.name)}['\"]?[ \t]*(?=\r?$)",
                                     lambda _: "name: " + name, new, count=1)
                if not count:
                    raise ValueError(f"Cannot rename {src / 'SKILL.md'} to {name}")
            if text != new:
                path.write_bytes(new.encode("utf-8"))
        if name in ROLES:
            bundle_role(name, dest)
    adapt_policy(dest)
    return patches
