# 待办与遗留项

## 待你决定

### 1. 候选补丁：已全部启用（2026-12-20）；剩第三轮精简未审

不是意外截断，是作者有意的「精简」，共三轮：`08bd59b3`（2026-10-11，PR #571）、`99743e9c`（2026-10-15，PR #634）、`2f87c854`（2026-11-16，PR #1249，动了 58 个 SKILL.md）。删掉的是规则本身，留下的是标题、描述和一两句泛泛的话——文件看起来完整，AI 点名读到时却拿不到规则。已修复 7 个（`patches/0001`–`0007`，其中 4 个原为候选，2026-12-20 全部启用）：

| 补丁 | 删后现状 | 没了什么 | 恢复到 |
| --- | --- | --- | --- |
| `0004-restore-principle-guard-the-context-window` | 4 条规则剩 1 条 | 开头句和 3 条 Pattern | `08bd59b3^` |
| `0005-restore-principle-laziness-protocol` | 5 条剩 2 条 | 开头句、3 条规则、判据 "The test" | `08bd59b3^` |
| `0006-restore-principle-encode-lessons-in-structure` | 3 步 Pattern、机制选择、反模式全没 | 只剩悬空的第 3 步 | `08bd59b3^` |
| `0007-restore-principle-type-system-discipline` | 8 条删 5 条 | 含招牌的 "Make illegal states unrepresentable"；同时撤回 `2f87c854` 对它的压缩 | `99743e9c^` |

- 已启用：四个 `.patch` 已移到 `patches/`（编为 `0004`–`0007`），`update.cmd` 已重放，`verify_kit.py` ALL PASS
- 撤回某一个：把它的 `.patch` 移回 `patches/candidate/`，运行 `update.cmd --accept-updates`（旧版先备份到 `build\backup\`，再换回上游版）
- `encode-lessons` 不是无人依赖：`no-prose` 第 2 步内部用它（见 SKILLS-CN.md），`0006` 启用后，下文「沉淀的五个信号」引用的那句原话回到了已安装的正文里
- **还没审的**：第三轮 `2f87c854` 按「删除行占比 > 50%」粗筛还有 20 个 SKILL.md 受影响明显（`architect` −70 行、`reflect` −57、`principle-boundary-discipline` −25、`poteto-mode`、`technical-writing`、`unslop`、`setup-pstack`、`poteto-help` 及 11 个 `principle-*`）。粗筛分不清「压缩改写」和「掏空」，要逐个对照删前版本；要恢复的话机制同上

### 2. 在每台机器上决定删掉哪些 skill

99 个 skill 里模型只看得到 15 个，其余 84 个你不点名就不会被用到。不用的 skill 留在机器上只是占文件，但会让目录、手册和 `which-skill` 的检索结果变长。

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

**按客观信号，不删也不影响任何自动可见能力的候选**（都已放进 `default` 组）：实验性的 9 个 in-progress（`ea`（原 chief-of-staff）、`software-factory`、`writing-beats`、`writing-fragments`、`writing-shape`、`setup-ts-deep-modules`、`loop-me`、`wait-what`、`claude-handoff`），以及 `make-bot-ui`、`ketchup-video`、`to-questionnaire`、`blast-radius`、`grill-me`。约 144KB。

**体积最大的一个**：`statechart`，735KB，占全部 skill 体积约 40%，需要 TLA+、Lean 4 才能跑。因为 `create-formal-verification-skill` 引用它，默认被拦，确认不用可以 `--force`。

**没有放进清单的**：11 个 `principle-*` 叶子（不自动可见、无人依赖，但每个不到 1KB，是土豆姐原则体系的骨架）。要删可自行加进某个组。

### 3. 推送状态：已完成

候选补丁在内的全部内容已在 GitHub 上：远端 `main` 与本地一致（2026-12-15 核实）。
每日任务的自动推送可用，不需要再手动推。

日常只需要知道：有待你审查的事项时，任务会**只提交不推送**并在会话里提醒你；
处理完后运行 `python tools\sync_repo.py` 即可推上去。

### 4. 受限的 skill：逐个判断，按机器取舍

「受限」不是一句话，分三个等级。下面每一条都对照已安装的 SKILL.md 核实过（2026-12-15），
写明了依赖什么、在你这台机器上是否可用、能不能解决。

#### A 级：确定不可用，且无法解决（建议删，除非你同时用 Cursor）

它们读取 Cursor 的会话记录目录。本机 `~/.cursor/projects`、`~/.cursor/skills`、`~/.cursor/rules` **都不存在**。

| skill | 依赖什么 | 删了的后果 |
| --- | --- | --- |
| `recall` | 读 `~/.cursor/projects/` 的会话转录 | Matt 的 `teach`、`triage` 会把它当作「可选的深挖步骤」引用，少了这一步不影响主体 |
| `show-me-your-work` | 读 `~/.cursor/projects/` 维护决策日志 | 只被 `poteto-mode`、`figure-it-out` 引用 |
| `automate-me` | 读 `~/.cursor/projects/`，往 `~/.cursor/skills/` 写 | 只被 `recall` 引用 |
| `reflect` | 读 `~/.cursor/skills/` | 只被 `setup-pstack` 引用 |
| `make-bot-ui` | Cursor 的 automations + webhook + Tailscale | 无人依赖 |

另有 `setup-pstack`：它只写 `~/.cursor/rules/pstack-models.mdc`，在 DSH 里是空操作（本地补丁已让它不占上下文）。无人依赖时可删。

#### B 级：核心能用，只有一步要手工替代（建议保留）

它们主体是纯提示词，只有「派子代理」这一步写的是 Cursor 的语法。

| skill | 哪一步受限 | 怎么办 |
| --- | --- | --- |
| `no-comments` | 用 `subagent_type: "comment-sicko"` 派一个审查子代理 | 让 AI 直接按 `comment-sicko` 的要求做，不派子代理。见下方「可解决」 |
| `interrogate` | 走 `arena` 的流程派多个对手子代理 | 同上；或减少对手数量、串行执行 |
| `arena`、`swarm` | 用 Cursor 的 `Task` + 写死的模型名（`claude-opus-5-5-…`） | 让 AI 用 DSH 的子代理工具，模型名换成你有的 |

这几个的价值在「怎么组织工作」（评分标准、对手式评审、切片并行），而不在 Cursor 的调用方式。模型读到指令后通常能临场适配。

#### C 级：需要额外软件（装了就能用）

| skill | 需要什么 | 体积 | 说明 |
| --- | --- | --- | --- |
| `statechart` | TLA+（Java）、Lean 4、Node | **4.6 MB**，占全部 skill 约 40% | 形式化验证状态机。做协议、并发、工作流状态设计时才有用。被 `create-formal-verification-skill` 引用，默认拦截，确认不用可 `--force` |
| `ketchup-video` | 依赖 `ketchup`；要录制屏幕 | 小 | 把一次工作过程做成带字幕的短视频。它基于 `ketchup`，而 `ketchup` 又依赖 `poteto-mode` 的调度 |
| `poteto-mode` 的脚本 | bun + npm 包 | 198 KB | 只有 `scripts/watch-pr` 需要 bun，不运行它不影响 skill 其它部分 |

#### 不算「Cursor 专用」，之前归错了的

- `figure-it-out`：不依赖任何 Cursor 路径或子代理类型，只是和 `poteto-mode` 的流程概念绑定。可正常使用。
- `poteto-mode`：在 DSH 里**调度能力落空**，但 `SKILL.md` 里的工作风格要求和 `playbooks/` 是通用文字。
  **不要删**：`no-prose` 第 3 步要读它的 `playbooks/eval.md`。

#### 一个可以解决的限制（还没做）

`no-comments` 和 `poteto-mode` 要派的子代理，定义在上游仓库的 `pstack/agents/` 目录里（`comment-sicko.md`、`poteto-agent.md`），
**这两个文件当初没有安装**（它们不是 skill，安装器只认带 `SKILL.md` 的目录）。

- **能解决的部分**：把这两个文件装进来，AI 派子代理时就能把对应文件的内容作为指令交给它。相当于手工实现 `subagent_type`。
- **解决不了的**：DSH 的子代理工具没有「类型」参数（只有 `provider`、`model`、`reasoning_effort`、`name`、`cwd`），
  所以只能由模型每次临场把文件内容贴进子代理的指令里，不能像 Cursor 那样按名字自动加载。

要做的话：把两个 `.md` 复制成 skill（各加一个 `SKILL.md` 入口），或者写进 DSH 的子代理预设。这是一个独立的小任务。

#### 怎么按机器取舍

不同机器情况不同，所以取舍**不进仓库**，每台机器各自执行：

```bat
python tools\prune_skills.py --list                          看候选和理由
python tools\prune_skills.py --group default --apply         实验性、场景窄的
python tools\prune_skills.py --group cursor-only --apply     上面 A 级为主
python tools\prune_skills.py --restore <skill名>             反悔
```

工具会拒绝删除「被保留下来的 skill 依赖」的那些，并说明是谁依赖它，所以不必背上面的表。
删掉的记录在本机的 `tools\kit_config.local.json` 的 `pruned` 里，不会被每日更新装回来，也不影响别的机器。

建议的取舍顺序：先删 A 级（确定不可用）→ 再按体积删 `statechart`（如果不做形式化验证）→ 最后按喜好删实验性的。
B 级建议保留。


## 沉淀 skill 的方法和时机

### 为什么要写这一节

规则装在人身上是会丢的。Matt 在 `writing-for-agents` 里把它说得很清楚：每份文档花的是两种预算，
**上下文负担**（常驻的，每一轮都在花钱）和**认知负担**（人得记住有哪些、什么时候用）。
人会忘记规则，所以「该沉淀了」这个判断不能靠记性，要让**信号在过程中自己冒出来**。

### 什么时候该沉淀：五个信号

前三个来自两位作者的一手说法，后两个是这套体系里已经存在的检查点。

**信号 1：你发现自己在给 AI 下第二遍同样的指令。**
土豆姐 `principle-encode-lessons-in-structure` 的原话是「当你发现自己在写同一条指令的第二遍时」（这句原文被上游精简删掉，本地补丁 `0006` 已恢复，见「待你决定」第 1 条）。
这时候先问：这条规则能不能变成 lint、类型检查或脚本？能就变成代码（那比 skill 更可靠）；不能，才写成 skill。

**信号 2：这件事会延续到本次会话之外。**
土豆姐 `principle-build-the-lever`：「门槛是『是否琐碎』，不是『是否重复』」，以及「当这项工作会延续到会话之外时，就提交它」。
判断方法是问自己：**下次我还会用同样的步骤做同样的事吗？** 会，就值得沉淀；只是这一次，就不用。

**信号 3：你刚刚纠正了 AI 的同一个错误。**
`correct` 这个 skill 的出发点：每纠正 AI 一次，都应该变成一次改进它工作环境的机会。
如果这个错「不是第一次犯」，那就是沉淀的时机——优先变成结构约束，实在不行才写成 skill。

**信号 4：你刚刚查了半天才知道该用哪个 skill / 哪套做法。**
如果某类活你每次都要想一下怎么开口，说明缺一个把这几步串起来的 skill。
本仓库的 `WORKFLOWS-CN.md` 里七条流程就是这么来的。

**信号 5：AI 帮你做成了一件事，而你事后觉得「这个做法值得留住」。**
这时当场说一句「把刚才的做法写成一个 skill，放到仓库的 skills 目录」，比事后再回忆准确得多。

### 外置提醒（A、C 已做；B 不做）

上面五个信号仍然要你自己在心里数。更可靠的做法是让 DSH 在过程中主动提示，三种方式按侵入性从低到高：

| 方式 | 做法 | 代价 | 状态 |
| --- | --- | --- | --- |
| A. 入口提示 | `which-skill` 第 4 节：目录里找不到合适 skill 时，顺带提一句「这类事如果常做，可以沉淀成 skill」，后续轮不重复 | 几乎为零，只在「没找到」时出现 | 2026-12-20 已做 |
| B. 复盘钩子 | 在 `retro`（Matt 的复盘 skill）的流程里加一步：「这次会话里有没有值得沉淀的做法？」 | 只在你跑复盘时出现 | 不做：`retro` 是上游 skill，不想改它的原功能 |
| C. 常驻提醒 | `which-skill` 的描述加了触发词（「沉淀」「写个 skill」「记下来」"save this as a skill"），第 5 节是从起草、安装到体检的完整流程 | 描述多一句常驻；需要你主动说 | 2026-12-20 已做 |

### 怎么沉淀：三步

1. **写**。对 DSH 说：「用 writing-for-agents 帮我把这件事写成一个 skill」，把你刚才的做法讲给它。
   Matt 的 `writing-for-agents` 和它的 `SKILL-MECHANICS.md` 是专门讲怎么写 skill 的，会自动触发。
   也可以参考土豆姐 `poteto-mode` 的 `playbooks/authoring-a-skill.md`，它的建议是「拿不准就删，只留会改变决策的文字」。

2. **放**。存成 `skills\<名字>\SKILL.md`（路径说明见 README「自己沉淀的 skill 放哪」），
   然后运行 `python tools\install_kit_skills.py`，重启 DSH 或新开会话。

3. **验**。`python tools\verify_kit.py` 应输出 `ALL PASS`；再对 DSH 说「帮我选个 skill，我想…」，
   确认 `which-skill` 能检索到它。最后 `python tools\sync_repo.py` 提交推送，其它机器 `git pull` 就能用。

### 写的时候最容易犯的错（来自两位作者）

- **描述写得太笼统**。模型靠 `description` 决定要不要用。Matt 的建议：把最关键的触发词放最前面，一个分支一个触发词，同义词合并。
- **该手动触发的没加标记**。如果每次都该由你决定何时用，加 `disable-model-invocation: true`，否则它的描述每一轮都在占上下文。
- **写成了教程**。skill 是指令，不是解释。土豆姐：告诉它做什么，省略原因；只有规则本身令人困惑时才解释。
- **能用代码的非要用文字**。土豆姐 `encode-lessons`：能用 lint、类型、脚本表达的，就不要写成 skill。
- **和现有的重复**。动手前先问一句「有没有 skill 能…」。两套上游已经有 96 个，Matt 的规矩是「能由现有 skill 组合出来的，不新增 skill」。

### 和「精简」的关系

沉淀和精简是一件事的两面：**自己的 skill 越贴身，上游里用不上的越可以删**。
所以顺序建议是：先想清楚自己真正反复做的是哪几类活，把它们沉淀下来，
再按 TODO 第 4 节把上游里对应不上的 skill 在这台机器上删掉。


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
- 定时任务从 2026-12-16 起带 `--accept-updates` 运行：本地**没有**本地改动的 skill 如果落后于上游，会先备份到
  `build\\backup\\<skill>.<日期>\\` 再替换为上游版，不停下来等确认。打过补丁的（`patches/` 里列出的）和
  `KNOWN_LOCAL_EDITS` 里登记的不会被碰，仍走人工审查。注意它的范围是**当时所有落后的 skill**，不只是上一次报告里
  列出的——所以可能出现「报告里没有、却被换了」的情况（2026-12-16 的 `setup-matt-pocock-skills` 就是：上游刚删了
  symlink 那两行，拉取恢复后才比对出来）。这是正常行为，旧版在备份目录里。
- 上游**改名**（如 `chief-of-staff → ea`）不会被自动识别，更新器把它报成「装了新的 + 旧的被上游删除」。
  这是故意的：改名是应该让人知道的事，不要自动删旧名。处理方式：确认新名已装好后手动删旧目录，并把
  `tools\\optional_skills.json` 里的登记改成新名，否则 `verify_kit.py` 会报 FAIL。
- 行尾不算内容变化。仓库用 `.gitattributes` 统一存 LF（`.cmd`/`.bat` 用 CRLF，`.patch` 不转换），
  同步脚本比较内容时会忽略行尾。所以重新生成一个内容相同的文件**不会**产生提交。如果发现「每天一个内容相同的提交」，
  先查 `.gitattributes` 在不在，再运行 `git add --renormalize .`。
- `build{BS}deps.json`（skill 依赖图）由 `skill_deps.py --json` 或 `verify_kit.py` 自动生成，新机器上第一次运行不必手动创建。
