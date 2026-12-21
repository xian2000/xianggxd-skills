# 来源

- 上游：https://github.com/heydamir/unslop
- 路径：`skills/unslop/`（整个目录，含 `references/`、`scripts/`、`agents/openai.yaml`）
- 提交：`7b01aa91a3f0074dadc00d6d4b3d098ab12dcbfd`（2026-12-18）
- 收录日期：2026-12-21
- 许可：CC BY 4.0，见同目录 `LICENSE`（署名 Damir Sokolovsky / @heydamir，并链接回上游仓库）

与上游的唯一差别：frontmatter 的 `name: unslop` 改为 `name: heydamir-unslop`，正文一字未改。
改名的原因：土豆姐 pstack 已有一个同名的 `unslop`（文字去 AI 味），被 `technical-writing`、`poteto-mode` 等
9 个 skill 按名字引用，不能动；而 `install_kit_skills.py` 按目录名安装，同名会直接覆盖它。
CC BY 4.0 允许改编，正文里保留了作者署名。

它不属于本仓库的两个上游，每日更新不会碰它；要更新时重新拉取上游、比对后手动替换本目录
（保留 `name` 那一行的改动）。

可选依赖：两条分支需要 Playwright，不装时只是这两条落空，其余流程不受影响——

- 第 1 步「只有线上链接」的快照脚本 `scripts/snapshot.mjs`
- story 视频 `scripts/story.mjs`（另需 ffmpeg）

脚本按当前项目目录解析依赖，所以要在**目标项目**里安装：
`npm install -D playwright && npx playwright install chromium`。脚本里硬编码的 Chrome 路径只有 macOS/Linux，
Windows 上靠 Playwright 自带的 Chromium 或 `CHROME_PATH` 环境变量。
