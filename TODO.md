# 待办与遗留项

## 待你决定

### 1. 要不要启用另外两个上游缺陷的补丁

`principle-guard-the-context-window`（3 条规则只剩 1 条）和 `principle-laziness-protocol`（5 条只剩 2 条）被同一次上游提交删坏，和已修复的两个是同一类问题。补丁已备好，**没有启用**。

- 启用：把 `patches/candidate/` 里的两个 `.patch` 移到上一级 `patches/`，运行一次 `update.cmd`
- 不启用也能用：描述是完整的，只是 AI 读到的规则不全

### 2. 在每台机器上决定删掉哪些 skill

97 个 skill 里模型只看得到 13 个，其余 84 个你不点名就不会被用到。不用的 skill 留在机器上只是占文件，但会让目录、手册和 `which-skill` 的检索结果变长。

**这件事只能你来定**——哪些用得上取决于你的工作。工具已经备好：

```bat
python tools\prune_skills.py --list                          :: 看候选清单和理由
python tools\prune_skills.py                                 :: 预览：default 组会删哪些
python tools\prune_skills.py --apply                         :: 执行
python tools\prune_skills.py --apply --group default cursor-only
python tools\prune_skills.py --restore <skill名>              :: 反悔
```

规则（工具强制执行，不需要你记住）：

- 清单在 `tools/optional_skills.json`，分两组：`default`（实验性、场景窄，15 个）和 `cursor-only`（DSH 里功能落空的，12 个）。每个都写了理由。
- **被保留下来的 skill 依赖的，拒绝删除**。例如 `poteto-mode` 被 `no-prose` 依赖，`arena` 被 `architect` 依赖——工具会拦下来并说明原因。
- `protected` 列表里的永远不删（核心 skill、`how`、`why`、`which-skill`）。
- 删掉的先进 `build/pruned/`（回收站），所以 `--restore` 不需要联网。
- 删掉的 skill **不会被每日更新装回来**（记在 `skip_on_prune`）。
- `which-skill` 是每台机器本地的，删完后它的检索结果自动变短；手册 `SKILLS-CN.md` 仍然覆盖全部，作为总目录。

**按客观信号，不删也不影响任何自动可见能力的候选**（都已放进 `default` 组）：实验性的 9 个 in-progress（`chief-of-staff`、`software-factory`、`writing-beats`、`writing-fragments`、`writing-shape`、`setup-ts-deep-modules`、`loop-me`、`wait-what`、`claude-handoff`），以及 `make-bot-ui`、`ketchup-video`、`to-questionnaire`、`blast-radius`、`grill-me`。约 144KB。

**体积最大的一个**：`statechart`，735KB，占全部 skill 体积约 40%，需要 TLA+、Lean 4 才能跑。因为 `create-formal-verification-skill` 引用它，默认被拦，确认不用可以 `--force`。

**没有放进清单的**：11 个 `principle-*` 叶子（不自动可见、无人依赖，但每个不到 1KB，是土豆姐原则体系的骨架）。要删可自行加进某个组。

### 3. 首次推送到 GitHub

仓库 `xian2000/xianggxd-skills`，clone 在 `D:\projects\xianggxd-skills`。只需手动推这一次，之后每日任务会自动推送变化。步骤见 README「在新电脑上安装」和仓库目录里的 `PUSH-COMMANDS.txt`。

## 已知限制

- `poteto-mode` 在 DSH 里大部分调度能力落空，但 `no-prose` 依赖它的 `playbooks/eval.md`，所以不能删。不建议直接点名使用。
- `create-verification-skill` 的产出位置写死在项目的 `.cursor/skills/`。
- `disable-model-invocation` 经实测 DSH **会遵守**（模型无法调用带标记的 skill）。这是现状，不是保证；DSH 升级后如果行为变了，`python tools\list_context_skills.py` 可以重新核对。
- 定时任务由 DSH 触发，绑定在创建它的会话上。换会话或换机器后需要重新建一次。

## 维护时容易忘的

- 改名规则只在 `tools/kit_config.json` 一处（`tdd → poteto-tdd`、`teach → poteto-teach`）。再加同名冲突时改这里，**不要**在脚本里硬编码。
- 上游仓库的路径只在 `tools\kit_config.local.json`（每台机器一份，不进仓库）。所有脚本都通过 `tools\kit_paths.py` 读配置，没有例外。
- 仓库目录是 `D:\projects\xianggxd-skills`。`skills-kit` 只是当初生成内容的工作目录，以后以仓库目录为准。
- 手册里的数字（总数、自动可见数）是从实际状态推算的。增删 skill 后重新核对：`python tools\verify_kit.py`。
- `which-skill` 目录里打包着 `skill_catalog.json` 和 `SKILLS-CN.md` 的副本。改了这两份之后要运行 `python tools\install_kit_skills.py` 重新打包。
- `prune_skills.py` 删除和恢复后会自动重建目录；其它情况下如果改了已安装的 skill，运行 `python tools\build_catalog.py --check` 确认目录没过期。
- 新装或删除 skill 后要**重启 DSH 或新开会话**才生效。
