"""Turn build/update-report.json into build/REVIEW.md for the human, and print a summary.

The scheduled job calls this after update_skills.py. REVIEW.md is written every run;
its first line says plainly whether anything needs attention.
"""

import json
import pathlib
import sys

KIT = pathlib.Path(__file__).resolve().parent.parent
REPORT = KIT / "build" / "update-report.json"
OUT = KIT / "build" / "REVIEW.md"

NOTES = {
    "diagnosing-bugs": "本地版本比上游多一行 `disable-model-invocation: true`（模型不会自动调用它）。上游没有这一行。",
    "perfect-docs": "本地版本比上游多一行 `disable-model-invocation: true`。上游没有这一行。",
    "prototype": "本地版本比上游多一行 `disable-model-invocation: true`。上游没有这一行。",
    "research": "本地版本比上游多一行 `disable-model-invocation: true`。上游没有这一行。",
    "setup-matt-pocock-skills": "上游更新了措辞（区分术语表和 agent 上下文文件、补充了符号链接的处理）。",
    "wayfinder": "上游更新了一处措辞（决议指针写到哪个标题下）。",
}


def main() -> int:
    if not REPORT.is_file():
        print("no update report yet; run update.cmd first")
        return 0
    r = json.loads(REPORT.read_text(encoding="utf-8"))
    L = []
    review = r.get("needs_review")
    L.append("# skills-kit 更新报告" + ("：有事项需要你审查" if review else "：一切正常"))
    L.append("")
    L.append(f"运行时间：{r['when']}")
    L.append("")
    L.append("## 这次做了什么")
    L.append("")
    L.append(f"- 拉取上游：{'; '.join(r['fetched']) or '未联网（--no-fetch）'}")
    L.append(f"- 新安装的 skill：{', '.join(r['installed_new']) or '无'}")
    L.append(f"- 已更新的 skill：{', '.join(r['updated']) or '无'}")
    L.append("- 本地补丁：" + "；".join(f"{p['patch'].split('-restore-')[-1][:-6]} → {p['status']}" for p in r["patches"]))
    L.append(f"- 正文完整性扫描：{'通过，无缺陷' if not r['body_scan_flagged'] else '发现 ' + str(len(r['body_scan_flagged'])) + ' 个可疑'}")
    L.append("")
    if not review:
        L.append("不需要你做任何事。")
        OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
        print("\n".join(L))
        return 0

    L.append("## 需要你决定的事")
    L.append("")
    if r["conflicts"]:
        L.append("### 补丁冲突（必须处理）")
        L.append("")
        L.append("上游改动了我们打过补丁的文件，补丁无法自动应用。已安装的版本**保持原样未被覆盖**。")
        L.append("请打开对应 skill 对照上游新版本，手工合并后更新 `patches/` 里的补丁文件：")
        L.append("")
        for c in r["conflicts"]:
            L.append(f"- `{c}`")
        L.append("")
    if r["pending_review"]:
        L.append("### 本地版本与上游不一致（不会自动覆盖）")
        L.append("")
        L.append("这些 skill 你本地装的版本和上游最新版不一样。更新脚本**不会**擅自覆盖。")
        L.append("确认想换成上游版本时，执行：`update.cmd --accept-updates`（会先备份到 `build\\backup\\`）。")
        L.append("")
        for x in r["pending_review"]:
            L.append(f"- **{x['skill']}**（{x['source']}）" + (f"：{NOTES.get(x['skill'], '')}" if x["skill"] in NOTES else ""))
        L.append("")
    if r.get("removed_upstream"):
        L.append("### 上游已删除的 skill")
        L.append("")
        L.append("上游仓库里已经没有这些 skill 了。本地的副本**保留未删**，由你决定是否移除：")
        L.append("")
        for n in r["removed_upstream"]:
            L.append(f"- `{n}`")
        L.append("")
    if r["body_scan_flagged"]:
        L.append("### 正文疑似残缺")
        L.append("")
        L.append("扫描发现下列 skill 的正文像被截断过（和之前上游那两个缺陷同类）。请打开看一眼：")
        L.append("")
        for l in r["body_scan_flagged"]:
            L.append(f"- {l}")
        L.append("")
    if r["errors"]:
        L.append("### 运行错误")
        L.append("")
        for e in r["errors"]:
            L.append(f"- `{e[:300]}`")
        L.append("")
    L.append("---")
    L.append("完整原始数据：`build\\update-report.json`　日志：`build\\update.log`")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 1 if review else 0


if __name__ == "__main__":
    sys.exit(main())
