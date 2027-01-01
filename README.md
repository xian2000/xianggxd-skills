# xianggxd-skills

在 Codex 和 DSH（DeepSeek Harness）中使用 [Lauren Tan 的 pstack](https://github.com/cursor/plugins/tree/main/pstack/skills)、[Matt Pocock 的 Skills](https://github.com/mattpocock/skills) 和[本仓库的 Skill](skills/)。

**第一次用，先跟着[零基础教程](GETTING-STARTED-CN.md)做一张待办清单。** 只要能打开 Codex 或 DSH 就可以开始，安装留到需要时再做。

- [场景手册](PLAYBOOK-CN.md)从你看到的问题出发，按助手的不同回复选下一句话。
- [工作流手册](WORKFLOWS-CN.md)按任务选择入口，说明何时结束、何时交接。
- [中文索引](SKILLS-CN.md)列出安装名、用途和写入范围。[兼容性](SKILLS-CN.md#兼容性)说明同名项、客户端限制和外部依赖。
- [待办](TODO.md)只记录尚未解决的问题。

## 首次安装

准备 Git 和 Python 3.10 或更高版本。以下示例用 PowerShell。先克隆本仓库，后续命令都在仓库根目录运行。

```powershell
git clone https://github.com/xian2000/xianggxd-skills.git
Set-Location xianggxd-skills
```

已有两个上游仓库时，跳过下面的克隆命令。把 [配置模板](tools/kit_config.local.example.json)复制为 `tools/kit_config.local.json`，将 `pstack` 和 `matt` 填为各自的仓库根目录。也可设置环境变量 `DSH_SKILLS_UPSTREAM_ROOT` 指向同时包含 `plugins/` 和 `skills/` 的父目录。环境变量优先。

没有本地副本时，克隆到默认位置，无需额外配置。

```powershell
git clone https://github.com/cursor/plugins.git upstream/plugins
git clone https://github.com/mattpocock/skills.git upstream/skills
```

安装器一次装齐两套上游和本仓库的 Skill，应用本地补丁，并刷新 `which-skill` 的中文索引和检索目录。默认安装到 `~/.agents/skills/`。`DSH_SKILLS_DIR` 可以指定测试目录，客户端的扫描位置需另行配置。

```powershell
python -B tools/install_skills.py
python -B tools/verify_kit.py
```

验证通过后新开会话。点名时，Codex 输入 `$which-skill`，DSH 输入 `/which-skill`，留一个空格再写「我遇到一个偶发故障，如何开始？只给建议，先别改文件」。确认客户端识别了名称。如果菜单里没找到，先核对安装路径，再重启客户端。

### 核对客户端差异

安装验证检查文件、调用设置和补丁。各项的执行条件见[中文索引](SKILLS-CN.md#兼容性)。用下面的命令检查两端的本机设置和中文检索。最后一条应能查到 `poteto-tdd`。

```powershell
python -B tools/build_catalog.py --list --client dsh
python -B tools/build_catalog.py --list --client codex
python -B "$HOME/.agents/skills/which-skill/search.py" 回归
```

安装器在暂存副本里处理差异，不改两个上游。对 [DSH 要求用户点名](https://github.com/deepseek-ai/deepseek-harness/blob/master/.agents/notes/archived/feature/2026-08-08-user-explicit-skill-invocation.md)且缺少 `agents/openai.yaml` 的受管项，补上 [Codex 的显式调用设置](https://learn.chatgpt.com/docs/build-skills) `allow_implicit_invocation: false`。已有配置会保留。两端策略冲突或无法识别时，先核对报告里的来源和文件。命令显示的是文件设置，实际可见性还受客户端启用状态和项目配置影响。

`poteto-mode` 和 `no-comments` 的 `references/` 分别带上游的 `poteto-agent.md` 和 `comment-sicko.md`。宿主支持委派且任务允许时，普通子代理可按需读这些说明。安装器不会注册 Cursor 专用角色、模型或插件。

## 迁移已有安装

先按上节配置上游路径。已有 `build/install-state.json` 且想接收新版适配时，运行 `.\update.cmd --no-fetch --accept-updates`。它会备份再更新与安装记录一致的副本，保留个人修改。没有安装记录或报告要求审查时，按以下步骤处理。

1. 用 `python -B tools/install_skills.py --dry-run` 预览。检查 `pending_review` 中的安装名和原因。首次接管时，已有文件与来源不同且缺少基线的条目标为 `unknown`。
2. 比对安装目录和对应来源，留意[补丁](#本地补丁)及[改名规则](tools/kit_config.json)。有意保留的个人改动先另存或合入个人 Skill。直接运行普通安装会保留待审查的副本。
3. 确认要用来源覆盖后，按安装名执行 `python -B tools/install_skills.py --force 安装名`。多个名称用空格分隔。每个被替换的旧副本都有单独的 `build/backup/` 子目录。补丁冲突仍需先解决。
4. 运行 `python -B tools/verify_kit.py` 核对结果。安装器把已核对或已安装的内容记在 `build/install-state.json`，供下次区分本地改动和来源更新。

## 每日更新和同步

沿用 DSH 现有的每日任务。工作目录指向本仓库根目录，命令为 `update.cmd --accept-updates`。仓库搬家时修改原任务的路径即可。保留任务所在的会话，运行结束后在该会话查看报告。若 DSH 使用 Git Bash，在仓库根目录用 `MSYS_NO_PATHCONV=1 cmd.exe /c "update.cmd --accept-updates"`。

| 在 PowerShell 里运行 | 结果 |
| --- | --- |
| `.\update.cmd` | 快进拉取两个上游，安装新增项，已有副本的差异交给你审查。通过后可同步版本记录 |
| `.\update.cmd --accept-updates` | 还会更新所有与基线一致且来源有变化的副本。替换前备份。本地修改和无法判断来源的差异保留待审 |
| `.\update.cmd --no-fetch` | 使用本机现有上游执行安装和检查，不拉取、不推送。可加 `--accept-updates` 接受符合条件的来源更新 |
| `python -B tools/sync_repo.py --check` | 只读检查上次更新报告、安装结果和 Git 状态，预览将发布的版本记录 |

更新结果见 `build/REVIEW.md`，详细输出见 `build/update.log`，程序可读 `build/update-report.json`。退出码 `0` 表示成功，`1` 表示有事项需审查。验证或同步失败也会返回非零值。按报告处理后重跑原命令。来源移除或更名时，先确认替代项可用，再决定如何处置旧副本。

自动发布只提交并推送 [tools/upstream_versions.json](tools/upstream_versions.json) 里的两项上游提交号，不附带标签。更新报告必须没有待审事项，安装验证必须通过。两个上游均须位于干净的 `main` 且与各自的 `origin/main` 一致。上游 Skill 目录和 `pstack/agents/` 中被 Git 忽略的文件也会阻止更新。

本仓库须位于干净的 `main`，没有未发布的个人提交。`origin` 的推送地址只能有一个，且须与拉取地址相同。推送失败后可重试符合条件的单条版本记录提交。

### 在其他机器复用

在本仓库运行 `git pull --ff-only` 后，按需更新两个上游副本，再运行 `.\update.cmd --no-fetch --accept-updates`。个人 Skill 需要先手动提交并推送，其他机器才能拉到。

版本记录只说明验证过哪些提交，不锁定安装版本。需要复现时，在两份干净的上游仓库中分别用 `git switch --detach <提交号>` 切到记录的 `pstack` 和 `matt` 版本，再运行上述离线更新。恢复每日更新前，在两个上游分别运行 `git switch main`。

## 保存个人 Skill

对 DSH 说「把刚才的做法沉淀成 Skill」。`which-skill` 会先找已有做法，再按[沉淀说明](skills/which-skill/CAPTURE.md)写入 `skills/<安装名>/SKILL.md`。只想看草稿时，说明「只在对话里给草稿」。

手动添加时，目录名和文件头的 `name` 要一致，避免与本机已有项重名。只装本仓库的 Skill 用 `python -B tools/install_kit_skills.py`，然后运行安装验证。安装只影响本机。

## 维护命令

| 目标 | 在仓库根目录运行 |
| --- | --- |
| 预览来源、安装名和跳过项 | `python -B tools/plan_install.py --json` |
| 列出本机调用方式和来源 | `python -B tools/build_catalog.py --list` 默认查 DSH。查 Codex 加 `--client codex`。程序读取用 `--json` 替换 `--list` |
| 检查检索目录和中文索引 | `python -B tools/build_catalog.py --check`。去掉 `--check` 重新生成 |
| 核对显式依赖 | `python -B tools/skill_deps.py --json`。自然语言中的隐含依赖还需看原文 |
| 查看精简候选 | `python -B tools/prune_skills.py --list`。候选和保护项见[配置](tools/optional_skills.json) |
| 预览移除一项 | `python -B tools/prune_skills.py --only 安装名`。加 `--apply` 才移入 `build/pruned/`，并写入本机配置 |
| 恢复已移除的 Skill | `python -B tools/prune_skills.py --restore 安装名` |
| 导出离线快照 | `python -B tools/export_snapshot.py --zip`。默认只导出已安装的受管项，加 `--all` 才包含本机其他 Skill |
| 运行测试 | `python -B -m unittest discover -s tests` |

精简前，脚本会核对本机安装记录或比对来源内容，防止误移同名目录。`--force` 只跳过依赖检查。回收站有副本时，可以离线恢复其中的个人修改。

默认导出需要两个上游仓库，安装内容须与安装记录或应用本地适配后的来源一致。`--all` 支持离线导出，也会收录个人修改和外部 Skill，分享前请检查私密文件。解压后，先核对同名目录，再把快照 `skills/` 下需要的目录复制到安装目录。后续维护仍需配置上游仓库。

## 本地补丁

安装时在临时副本中应用 [patches/](patches/) 下的补丁，上游仓库保持原样。遇到冲突时保留该项的已安装副本。

| 编号 | 目标 | 用途 |
| --- | --- | --- |
| 0001 | `principle-exhaust-the-design-space` | 恢复比较不同原型的规则和适用条件 |
| 0002 | `principle-migrate-callers-then-delete-legacy-apis` | 恢复迁移调用方和移除旧接口的完整步骤 |
| 0003 | `setup-pstack` | 加入 `disable-model-invocation: true`，改为点名调用 |
| 0004 | `principle-guard-the-context-window` | 恢复处理长文件、大段输出和分工摘要的方法 |
| 0005 | `principle-laziness-protocol` | 恢复缩小改动范围的规则和判断标准 |
| 0006 | `principle-encode-lessons-in-structure` | 恢复将反复提醒的规则写入检查的步骤和反例 |
| 0007 | `principle-type-system-discipline` | 恢复用类型排除非法状态、解析外部输入等规则 |

## 作者与许可

pstack 和 Matt Pocock 的上游项目均采用 MIT 许可。另收录 [Jane Street 的 socratic-tutor](skills/socratic-tutor/SOURCE.md)，采用 MIT 许可，以及 [Damir Sokolovsky 的 heydamir-unslop](skills/heydamir-unslop/SOURCE.md)，采用 CC BY 4.0 许可。各自目录保留了来源、许可和本地改动说明。
