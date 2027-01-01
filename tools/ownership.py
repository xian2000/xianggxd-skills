"""Check installed content before treating a skill as managed by this kit."""
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from install_skills import STATE, digest
from kit_paths import ROOT
from managed import is_link, materialize


def require_managed(names, sources, *, allow_local_edits=False):
    """Only pruning can keep local edits, and only with a matching installation record."""
    state = {}
    if not is_link(STATE.parent) and not is_link(STATE) and STATE.is_file():
        try:
            state = json.loads(STATE.read_text(encoding="utf-8"))
        except ValueError:
            pass  # A damaged record cannot establish ownership. Check the source instead.
    history = {}
    if isinstance(state, dict) and state.get("root") == str(ROOT.resolve()):
        history = state.get("skills")

    with TemporaryDirectory() as tmp:
        for name in names:
            origin, src = sources[name]
            record = history.get(name) if isinstance(history, dict) else None
            actual = digest(ROOT / name)
            if isinstance(record, dict) and record.get("source") == origin:
                saved = record.get("hash")
                if isinstance(saved, str) and re.fullmatch("[0-9a-f]{64}", saved):
                    if allow_local_edits or saved == actual:
                        continue
            expected = Path(tmp) / name
            materialize(name, origin, src, expected)
            if actual != digest(expected):
                raise ValueError(f"{name}: unverified local content. Review this skill before proceeding.")
