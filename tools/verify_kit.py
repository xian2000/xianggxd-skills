"""Check managed skills, historical repairs and the local which-skill bundle without writing."""
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
try:
    import build_catalog
    from kit_paths import KIT, PRUNED, PS_REPO, RENAME, ROOT
    from managed import is_link, managed_sources, materialize, patch_targets, references
    from prune_skills import options
    from scan_skill_bodies import check
    from skill_metadata import field, frontmatter
except (OSError, ValueError, KeyError, TypeError) as exc:
    raise SystemExit(f"[FAIL] Configuration: {exc}\nRESULT: FAILURES ABOVE")

# Last full upstream body before each deletion.
RESTORED = {
    "principle-exhaust-the-design-space": "45c66fde",
    "principle-migrate-callers-then-delete-legacy-apis": "e8d856f0",
    "principle-guard-the-context-window": "b0b9c7a0",
    "principle-laziness-protocol": "e8d856f0",
    "principle-encode-lessons-in-structure": "00b14f1d",
    "principle-type-system-discipline": "00b14f1d",
}


def normalized(data):
    return data if b"\0" in data else data.replace(b"\r\n", b"\n")


def files(folder):
    result = {}
    if is_link(folder):
        raise ValueError(f"Linked directory: {folder}")
    for path in folder.rglob("*"):
        if is_link(path):
            raise ValueError(f"Linked path: {path}")
        key = path.relative_to(folder).as_posix()
        result[key] = normalized(path.read_bytes()) if path.is_file() else None
    return result


def patch_checks(sources, stage):
    targets = [target for _, target in patch_targets()]
    required = set(RESTORED) | {"setup-pstack"}
    if len(targets) != len(required) or set(targets) != required:
        yield f"expected seven repairs, found {sorted(targets)}"
    for candidate in sorted((KIT / "patches/candidate").glob("*.patch")):
        if any(line.startswith("+++ b/") and line[6:].split("/")[0] in targets
               for line in candidate.read_text(encoding="utf-8").splitlines()):
            yield f"candidate duplicates an active target: {candidate.name}"

    for name in sorted(required):
        path = stage / name / "SKILL.md"
        if name not in sources or not path.is_file():
            yield f"missing patch target: {name}"
            continue
        if name == "setup-pstack":
            src = normalized((sources[name][1] / "SKILL.md").read_bytes())
            actual = normalized(path.read_bytes())
            flag = b"disable-model-invocation: true\n"
            if actual.count(flag) != 1 or actual.replace(flag, b"") != src.replace(flag, b""):
                yield "setup-pstack: expected only the manual invocation flag"
            continue
        revision = RESTORED[name]
        rel = (sources[name][1] / "SKILL.md").relative_to(PS_REPO).as_posix()
        result = subprocess.run(["git", "-C", str(PS_REPO), "show", f"{revision}:{rel}"],
                                env=dict(os.environ, GIT_NO_LAZY_FETCH="1"), capture_output=True)
        if result.returncode:
            yield f"{name}: missing history at {revision}. Check the local pstack clone."
        elif normalized(path.read_bytes()).rstrip() != normalized(result.stdout).rstrip():
            yield f"{name}: restoration differs from {revision}"


def alias_errors(folder, content, active):
    for key, data in content.items():
        if not key.endswith(".md") or data is None:
            continue
        text = data.decode("utf-8")
        refs = references(text)
        for old in refs.intersection(RENAME):
            yield f"{folder.name}/{key}: stale pstack reference {old}, expected {RENAME[old]}"
        for alias in refs.intersection(RENAME.values()) - active:
            yield f"{folder.name}/{key}: missing alias {alias}"
        if folder.name == "poteto-help" and key == "SKILL.md":
            for alias in RENAME.values():
                link = f"../{alias}/SKILL.md"
                if f"/{alias}" not in text or f"]({link})" not in text or not (folder / link).is_file():
                    yield f"poteto-help/SKILL.md: missing command or broken link to {alias}"


def checks():
    sources = managed_sources()
    rows = build_catalog.build()
    installed = {row["n"] for row in rows}
    expected = sources.keys() - PRUNED
    external = installed - sources.keys()
    print(f"[INFO] External skills ({len(external)}):", ", ".join(sorted(external)) or "none")
    yield f"Managed installation ({len(expected)} expected)", [
        *(f"missing {n}/SKILL.md" for n in sorted(expected - installed)),
        *(f"{n} is installed but marked pruned" for n in sorted(PRUNED & installed)),
    ]
    groups, explicit, protected = options()
    optional = {e["name"] for group in [*groups.values(), explicit] for e in group}
    yield "Optional and protected skills", [
        *(f"unknown {n}" for n in sorted((optional | protected) - sources.keys())),
        *(f"protected and optional: {n}" for n in sorted(protected & optional)),
        *(f"invalid pruned entry: {n}" for n in sorted(PRUNED - optional)),
    ]
    bundle = build_catalog.bundle(rows)
    yield "Installed which-skill catalog and handbook", [
        f"stale or missing which-skill/{path.name}" for path, data in bundle.items()
        if not path.is_file() or path.read_bytes() != data
    ]

    drift, bodies, aliases = [], [], []
    with TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for name, (origin, src) in sources.items():
            if name in PRUNED and name not in RESTORED and name != "setup-pstack":
                continue
            try:
                materialize(name, origin, src, stage / name)
                if name in PRUNED or name not in installed:
                    continue
                folder = ROOT / name
                wanted, actual = files(stage / name), files(folder)
                if name == "which-skill":
                    for path in bundle:
                        actual.pop(path.name, None)
                for key in sorted(wanted.keys() | actual.keys()):
                    if key not in wanted or key not in actual or actual[key] != wanted[key]:
                        drift.append(f"{name}/{key}")
                main = folder / "SKILL.md"
                problems = check(main)
                header = frontmatter(main.read_text(encoding="utf-8-sig"))
                if field(header, "name") != name:
                    problems.append("wrong name")
                if problems:
                    bodies.append(f"{name}: {', '.join(problems)}")
                if origin == "pstack":
                    aliases.extend(alias_errors(folder, actual, expected & installed))
            except (OSError, ValueError) as exc:
                drift.append(f"{name}: {exc}")
        yield "Managed files match sources, patches and renames", drift
        yield "Managed SKILL.md bodies and names", bodies
        yield "Pstack alias commands and links", aliases
        yield "Seven active patches and historical upstream bodies", list(patch_checks(sources, stage))
    yield "Pstack skills require explicit invocation", [
        r["n"] for r in rows if r["o"] == "pstack" and r["v"] != "manual"
    ]
    yield "Managed DSH and Codex invocation metadata", [
        f"{r['n']}: DSH {r['v']}, Codex {r['codex']}" for r in rows if r["n"] in expected
        and (r["v"] != r["codex"] or r["v"] == "unknown")
    ]


def main():
    passed = True
    try:
        for label, issues in checks():
            print(f"[{'FAIL' if issues else 'PASS'}] {label}")
            for issue in issues:
                print("  ", issue)
            if issues:
                passed = False
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        print(f"[FAIL] {exc}")
        passed = False
    print("\nRESULT:", "ALL PASS" if passed else "FAILURES ABOVE")
    return int(not passed)


if __name__ == "__main__":
    raise SystemExit(main())
