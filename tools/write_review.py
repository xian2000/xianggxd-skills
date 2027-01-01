"""Run one daily job and format its local report, or reprint a saved report."""
import json
import subprocess
import sys

from install_skills import write_json
from update_skills import REPORT, main as update
from sync_repo import sync, verify

REASONS = {
    "unknown": "缺少安装基线",
    "source_changed": "来源改变",
    "upstream": "来源内容有更新",
    "local": "本地有改动",
    "both": "本地和来源都已改变",
}


def render(data):
    status = "有事项需要审查" if data["needs_review"] else "通过"
    lines = [f"# Skills 更新报告 · {status}", "", data["when"], "",
             f"- 上游　{' / '.join(data['fetched']) or '未拉取'}",
             f"- 新装　{', '.join(data['installed_new']) or '无'}",
             f"- 已更新　{', '.join(data['updated']) or '无'}",
             f"- 补丁　{len(data['patches'])} 项已检查",
             f"- 验证和同步　{data.get('delivery', '未执行')}"]
    for entry in data["pending_review"]:
        reason = REASONS.get(entry.get("reason"), "需要比对")
        lines.append(f"- 保留本地副本　{entry['skill']}，{reason}")
    for key, label in (("removed_upstream", "来源已移除，保留本机副本"),
                       ("body_scan_flagged", "正文异常"), ("conflicts", "补丁冲突"),
                       ("errors", "错误")):
        lines.extend(f"- {label}　{item}" for item in data[key])
    if data["pending_review"]:
        lines += ["", "先比对本地和来源。确认替换后执行 "
                  "\x60python -B tools/install_skills.py --force 安装名\x60，旧版保存在 \x60build/backup/\x60。"]
    text = "\n".join(lines) + "\n"
    REPORT.with_name("REVIEW.md").write_text(text, encoding="utf-8")
    print(text)


def main(args):
    run = args[:1] == ["--run"]
    rc = update(args[1:]) if run else 0
    data = json.loads(REPORT.read_text(encoding="utf-8"))
    if run:
        data["delivery"] = "待审查，未推送"
        if not rc and not data["needs_review"]:
            try:
                if not data["fetched"] or "--no-fetch" in args:
                    verify()
                    data["delivery"] = "本机验证通过，离线模式跳过推送"
                else:
                    data["delivery"] = sync()
            except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
                data["delivery"] = "未完成，见错误和 build/update.log"
                data["errors"].append(str(exc))
                data["needs_review"] = True
                rc = 2
        write_json(REPORT, data)
    render(data)
    return rc or int(data["needs_review"])


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
