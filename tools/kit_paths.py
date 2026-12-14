r"""Configuration and paths for every tool in this kit. The only module that reads config.

Two layers, merged here:
  tools/kit_config.json        committed. Shared by every machine: rename rules, what is
                               never installed, the relative layout of the upstream repos.
  tools/kit_config.local.json  NOT committed (machine specific). Created from
                               kit_config.local.example.json on each machine. Holds where
                               the two upstream clones are and which skills were pruned
                               on this machine. Overrides the shared file key by key.

An upstream root can also be given without any file: set DSH_SKILLS_UPSTREAM_ROOT to a
directory containing the clones as `plugins/` and `skills/`.

Exposed names:
    PS_REPO, MT_REPO   the two upstream clones
    PS, MT             the two skill trees inside them
    RENAME             upstream skill name -> installed name
    SKIP               upstream skills that are never installed
    PRUNED             skills removed on this machine (the daily job must not re-install)
    CFG, LOCAL         the raw merged / local dicts
"""

import json
import os
import pathlib

KIT = pathlib.Path(__file__).resolve().parent.parent
_TOOLS = KIT / "tools"


def _load(name):
    p = _TOOLS / name
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


CFG = _load("kit_config.json")
LOCAL = _load("kit_config.local.json")

# merge: local values win; nested dicts are merged key by key, lists are replaced
_M = dict(CFG)
for k, v in LOCAL.items():
    if isinstance(v, dict) and isinstance(_M.get(k), dict):
        _M[k] = {**_M[k], **v}
    else:
        _M[k] = v

RENAME = _M["renames"]
SKIP = set(_M.get("skip", []))
PRUNED = set(LOCAL.get("pruned", []))

_UP = _M.get("upstream_repos", {})
_ROOT = os.environ.get("DSH_SKILLS_UPSTREAM_ROOT")
if not _ROOT and not (_UP.get("pstack") and _UP.get("matt")):
    # A fresh clone has no machine config yet. Say what to do instead of a KeyError traceback.
    _msg = (
        "本机还没有配置上游仓库的位置。二选一：\n"
        "  1) 把 tools/kit_config.local.example.json 复制为 tools/kit_config.local.json，"
        "填上两个上游 clone 的路径；或\n"
        "  2) 设置环境变量 DSH_SKILLS_UPSTREAM_ROOT，指向一个含有 plugins\\ 和 skills\\ 的目录。\n"
        "上游仓库：https://github.com/cursor/plugins  和  https://github.com/mattpocock/skills"
    )
    raise SystemExit(_msg)
PS_REPO = pathlib.Path(_ROOT, "plugins") if _ROOT else pathlib.Path(_UP["pstack"])
MT_REPO = pathlib.Path(_ROOT, "skills") if _ROOT else pathlib.Path(_UP["matt"])
PS = PS_REPO / _UP["pstack_skills_subpath"]
MT = MT_REPO / _UP["matt_skills_subpath"]
