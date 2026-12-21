# SKILLS-CN.md：96 个 agent skill 快速查询手册（DSH 版）

> 数字口径：本手册收录来自两套上游的 96 个 skill（土豆姐 60 + Matt 36）。你的机器上另有 3 个本仓库自带的：`which-skill`（选型导航）、`socratic-tutor`（第三方收录的苏格拉底式教学）和 `heydamir-unslop`（第三方收录的界面去 AI 味），合计 99 个。

> **这是什么。** 你的 DSH（DeepSeek Harness）里装了 99 个 agent skill，其中 96 个来自两位作者（另 3 个是本仓库自带的 `which-skill`、`socratic-tutor`、`heydamir-unslop`，见下）：
> - **土豆姐**（Lauren Tan，网名 poteto）：60 个，全部来自 Cursor 官方开源插件 pstack v0.15.51（MIT）。其中 `tdd`、`teach` 与 Matt 的 skill 同名，分别装成了 `poteto-tdd`、`poteto-teach`（两个 `teach` 内容完全不同，见索引）。
> - **Matt Pocock**：36 个，来自 github.com/mattpocock/skills v1.3.2（MIT）。engineering 20 + productivity 7 + in-progress 9。
>
> **最重要的一个事实。** 99 个里**只有 15 个会自动进入模型上下文**：`code-review`、`codebase-design`、`diagnosing-bugs`、`domain-modeling`、`grilling`、`perfect-docs`、`pr`、`prototype`、`research`、`tdd`、`wizard`、`writing-for-agents`（Matt 的 12 个）、`which-skill`、`socratic-tutor` 和 `heydamir-unslop`（本仓库自带的 3 个）。**其余 84 个模型完全看不到、也不会自己用，必须你在对话里点名。**
>
> **不知道该用哪个时**，直接问：「**帮我选个 skill，我想……**」。`which-skill` 会检索全部 99 个的描述，必要时问你两三个问题，然后给你一句可以直接照抄的话。 点名就是在聊天里用自然语言说出 skill 名，没有斜杠命令：例如「用 to-spec 把刚才的讨论整理成规格文档」「用 no-prose 审查这个项目的 AGENTS.md」。
>
> **怎么用这本手册。** 先看第 1 部分，按「我现在想做什么」找到该点名的 skill 和一句可以照抄的话。想了解某个 skill 的细节看第 2 部分。想知道两家怎么互补看第 3、4 部分。点名之前，先看第 5 部分里它是不是在 DSH 里功能受限。
>
> **可信度。** 所有描述都来自已安装的 `SKILL.md` 原文。这些 skill 没有逐个在 DSH 里实测过，所以只写「预计可用」或「功能受限」，不写「已验证」。

---

## 第 1 部分：按「我想做什么」查

| 我现在想…… | 点名这个 | 照着说 | 备选 / 搭配 |
|---|---|---|---|
| **需求与设计** | | | |
| 我有个模糊的想法，还没想清楚 | `grill-me` |「用 grill-me 拷问我这个想法，每题附推荐答案，直到没有分支没问到」 | 在仓库里做改动用 `grill-with-docs`，顺手写 GLOSSARY 和 ADR；想压力测试已有计划也用它 |
| 需求我说清了，但怕 AI 理解偏了 | `in-your-own-words` |「用 in-your-own-words 复述一下你理解的目标和问题，复述完先别动手」 | 能说清→复述；说不清→`grill-me` |
| 我描述得很笨、缺专业词 | `reframe` |「用 reframe：我在做……（你的描述）」 | 学完词再用 `in-your-own-words` 核一遍 |
| 需求清楚，但任务本身太浅 | `sharpen` |「用 sharpen 打磨这条提示词：……」 | 拿到的是新提示词，不是结果 |
| 新需求要塞进旧设计，不想打补丁 | `architect` |「用 architect：先画类型、签名和模块边界，给我两个方案」 | 原则：`principle-redesign-from-first-principles`；大型或争议设计用 `arena` |
| 这种交互/架构没人做过，怕一上来就锁死 | `prototype` |「用 prototype 做 2–3 个互相竞争的原型回答这个问题：……」 | 原则：`principle-exhaust-the-design-space` |
| 同一个词团队里各有各的理解，AI 也跟着啰嗦 | `domain-modeling`（自动可见） |「用 domain-modeling 把"订单"这个词敲定，写进 GLOSSARY.md」 | `grill-with-docs` 会自动带上它 |
| **计划与拆分** | | | |
| 讨论了很久，想沉淀成一份规格 | `to-spec` |「用 to-spec 把刚才的讨论整理成 spec」 | 不再提问，只综合；先跑过 `setup-matt-pocock-skills` |
| 需求太大，一个会话做不完 | `to-tickets` |「用 to-tickets 把这份 spec 拆成 ticket，每张标明被谁阻塞」 | 每张 ticket 刚好塞进一个干净会话 |
| 一个大而模糊的工程，路都看不清 | `wayfinder` |「用 wayfinder 给这个项目画一张决策地图，先定终点」 | 产决策不产代码；地图清晰后转 `to-spec` |
| 大迁移/多阶段改动，想要可审计的流程 | `figure-it-out` |「用 figure-it-out 设计一个可审计的执行方案：先写 done 的判定条件，先别写代码」 | 配 `show-me-your-work` 留决策日志 |
| **写代码** | | | |
| 有 spec/ticket 了，要开工 | `implement` |「用 implement 做 ticket #12」 | 想让 AI 并发编排整份 spec：`implement-spec`；内部自动走 `tdd` 和 `code-review` |
| 想测试先行、红绿循环 | `tdd`（自动可见） |「用 tdd 实现这个行为，先和我确认测试缝」 | 测试只断言可观察行为：`principle-test-behavior-not-implementation` |
| TypeScript 项目，类型想写对 | `typescript-best-practices` |「用 typescript-best-practices 审查这个模块的类型设计」 | 底层原则：`principle-type-system-discipline` |
| AI 又想加抽象、加层、留兼容层 | `principle-laziness-protocol` |「按 laziness protocol：先删，再做能解决问题的最小改动」 | 迁移时一波迁完：`principle-migrate-callers-then-delete-legacy-apis`；先删后加：`principle-subtract-before-you-add` |
| **验证** | | | |
| AI 说"做完了"，我不确定对不对 | `create-verification-skill` |「用 create-verification-skill 给这个仓库生成验证 skill，看不出来的再问我端口和环境变量」 | 日常口头提醒用原则 `principle-prove-it-works`；过时后用 `maintain-verification-skill` |
| 并发/重试/状态机，测试覆盖不到 | `create-formal-verification-skill` |「用 create-formal-verification-skill 验证这段重试逻辑：一个任务绝不能同时跑两次」 | 看结果图：`statechart`；代码变了后：`maintain-formal-verification-skill` |
| AI 报了个提速 30%，我不信 | `benchmark-checklist` |「用 benchmark-checklist 审一下这个 30% 的数字，七个问题逐个给证据」 | 原则：`principle-explain-the-number` |
| 这个小改动会不会在别处炸 | `blast-radius` |「用 blast-radius 看这个改动会波及什么，把那个关键事实跑出来证明」 | 想让多个模型分别挑毛病：`interrogate`（DSH 里受限） |
| **重构与质量** | | | |
| 代码越写越乱，想重构 | `improve-codebase-architecture` |「用 improve-codebase-architecture 扫描这个仓库，重点看最近常改的地方，出 HTML 报告」 | 选一个候选后进入 grilling；设计接口用 `codebase-design` |
| 模块接口怎么设计才算"深" | `codebase-design`（自动可见） |「用 codebase-design 的词汇评估这个模块：接口多小、藏了多少行为」 | 删除测试：删掉它，复杂度是消失还是转移 |
| **文档与规则** | | | |
| AGENTS.md 越写越长 | `no-prose` |「用 no-prose 审查这个项目的 AGENTS.md 和规则文件，先只做第 1、2 步，不要跑消融」 | 第 2 步内部用 `principle-encode-lessons-in-structure` |
| 写的文档是给 AI 看的（skill、AGENTS.md） | `writing-for-agents`（自动可见） |「用 writing-for-agents 改写这份 skill / 这段 AGENTS.md」 | 写给人看的 README、RFC、提交信息用 `technical-writing` |
| AI 写的东西一股 AI 味 | `unslop` |「用 unslop 把这段文字重写一遍，意思不变」 | 纯文字，预计直接可用 |
| 界面一股 AI 味（紫色渐变、发光、emoji 标签、"New ✨" 徽章、间距忽大忽小） | `heydamir-unslop`（自动可见） |「用 heydamir-unslop 把这个登录页重新设计一下，别像 AI 生成的」 | 先给出设计方向等你确认，再按间距→颜色→图标→文案→字体→布局→细节→视觉→动效九步改；只有线上链接时要先在目标项目装 Playwright 才能截图 |
| **调试排查** | | | |
| 一个难缠的 bug，看了半天没头绪 | `diagnosing-bugs` |「用 diagnosing-bugs 诊断这个 bug，先把一条能变红的反馈回路建起来，别急着猜」 | 简单 bug 直接修 |
| 修 bug 想先写一个会失败的测试 | `poteto-tdd` |「用 poteto-tdd 修这个 bug：先写一个复现它的失败测试，再改代码」 | 测试路径太贵时它会自己跳过 |
| 修了两三次都修不好 | `principle-attack-the-premise` |「按 attack-the-premise：先写下这几个修法共用的前提，设计一个观察来验证它」 | 配 `principle-fix-root-causes` |
| 这段代码是干嘛的 / 为什么这么写 | `how` / `why` |「用 how 解释这个子系统怎么跑」/「用 why 讲讲为什么这里选了 Y」 | `how` 看行为，`why` 看提交和 PR 记录；要查官方文档用 `research` |
| **协作交接** | | | |
| 要提交 PR 了 | `code-review` → `pr`（都自动可见） |「用 code-review 审查 main 之后的改动」，然后「用 pr 写 PR 描述」 | code-review 要先告诉它固定点（分支、commit、tag） |
| 要换会话/换模型/换目录 | `handoff` |「用 handoff 把这次会话整理成交接文档，下一个会话要做……」 | 存到系统临时目录；`claude-handoff` 在 DSH 里不可用 |
| 离开一阵回来，想知道 AI 干了什么 | `ketchup` |「用 ketchup 同步一下我离开后发生了什么，有哪些等我拍板」 | 跨多个聊天恢复上下文：`recall`（DSH 里受限） |
| AI 说的看不懂 | `bro` / `wait-what` |「bro，用大白话再说一遍」/「wait-what」 | `bro` 不用术语；`wait-what` 用 GLOSSARY 词汇 |
| 我想真正掌握一个主题，而不是问一次就完 | `socratic-tutor`（自动可见） |「用 socratic-tutor 教我 React hooks，先摸底我现在到哪了」 | 想搞懂仓库里的一段代码或一次改动用 `poteto-teach`（需点名）；随口问「X 是什么」不走这条 |
| **元技能（改进 AI 本身）** | | | |
| 同一个错 AI 犯了第三次 | `correct` |「用 correct：你已经三次在路由里直接查数据库了，从结构上堵住它」 | 会改代码，先确认工作区干净 |
| 这次会话结束，想让 AI 下次做得更好 | `retro` |「用 retro 复盘这次会话，按严重程度列改进建议」 | 改的是环境（检查、指针、标准），不是代码 |
| 想把我的工作习惯 / 这次对话的教训写进 skill | `reflect` |「用 reflect 从这次对话里提炼教训，改到对应 skill 里」 | 从零生成个人 mode skill：`automate-me`；两者在 DSH 里都受限 |
| 不知道该用哪个 skill | `ask-matt` / `poteto-help` |「用 ask-matt：我想做 X，该用哪个 skill？」 | 它们只导航不干活；`poteto-help` 会给提示词和源文件链接 |

共 38 个场景。

---

## 第 2 部分：全量索引表（96 个）

「自动可见」列：**是** = 模型能看到描述并自行选用（你也可以点名）；**否** = 带 `disable-model-invocation: true`，模型看不到，必须点名。

### 2A. 土豆姐（pstack，60 个，全部需点名）

**入口与导航（3）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `poteto-mode` | 工作风格总入口，按手册调度 | 任何非琐碎任务，想要土豆姐式严谨流程 | 否 | 调度依赖 Cursor；DSH 里不建议直接点名，见第 5 部分 |
| `poteto-help` | pstack 导航：问它用哪个 skill | 不知道该用土豆姐哪个 skill | 否 | 回答里给一条提示词和源文件公开链接，不干活 |
| `setup-pstack` | 按角色配模型和推理预算 | Cursor 里首次安装后 | 否 | 写 `~/.cursor/rules/pstack-models.mdc`；DSH 里是空操作，不必用（本地补丁已把它改为仅人工调用，见第 6 部分） |

**理解需求与代码（6）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `in-your-own-words` | 让 AI 复述它理解的目标 | 开工前核对 AI 是否听懂 | 否 | 正文一句话；建议加「复述完先别动手」 |
| `reframe` | 教你 8–12 个专家术语并重写需求 | 描述笨拙、缺词时 | 否 | 需联网逐个确认链接，确认不了的引用会删掉 |
| `sharpen` | 把任务变深而非变大，重写提示词 | 需求清楚但任务太浅 | 否 | 产出是提示词，不执行任务 |
| `how` | 解释子系统怎么工作 | 「X 是怎么跑的」「这段代码该放哪」 | 否 | 需只读子代理；原文写法是 Cursor 的 `generalPurpose`，可改写 |
| `why` | 从提交和 PR 记录解释为什么这么设计 | 「为什么选 Y」「这个阈值哪来的」 | 否 | 纯文字，预计可用 |
| `blast-radius` | 找改动在别处会炸什么并证明 | 小 diff 但不放心时 | 否 | 大改动它会转 `arena`；要求用脚本跑出证据 |

**设计与决策（5）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `architect` | 写码前画类型、签名、模块边界 | 改动跨函数边界、形状不确定 | 否 | 纯文字；大型或争议设计转 `arena` |
| `arena` | N 个候选并行做同一任务，选优嫁接 | 一个尝试会锁死错误形状时 | 否 | 需子代理 + Cursor 模型规则文件；DSH 里受限 |
| `swarm` | 并行派发 N 个 worker，汇总一份报告 | 切片覆盖、赛跑、批量探索 | 否 | 需云端子代理（`environment: "cloud"`）；DSH 里受限 |
| `interrogate` | 多模型对抗审查，只留跑通的发现 | 「挑战这个 diff」「找盲点」 | 否 | 复用 `arena` 的派发；DSH 里受限 |
| `figure-it-out` | 没有手册匹配时设计可审计流程 | 大迁移、多阶段、无人值守 | 否 | 依赖 poteto-mode 原则和子代理 |

**写代码（3）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `poteto-tdd` | 修 bug 先写会失败的测试 | bug 有便宜的本地测试路径时 | 否 | 上游名 `tdd`，装成 `poteto-tdd`；测试不实际时用最接近的验证替代 |
| `poteto-teach` | 一次性讲清一个东西是什么、怎么工作、为什么这么设计 | 想让 AI 口头解释某段代码或某个概念 | 否 | 上游名 `teach`，装成 `poteto-teach`；基于 `how` 和 `why`。**和 Matt 的 `teach` 不是一回事**——Matt 的是跨会话的教学系统（生成 HTML 课程），这个只是一次性解释 |
| `typescript-best-practices` | TS 类型与代码规则表 | 读写 `.ts`/`.tsx` 时 | 否 | 上游靠 `paths:` 自动触发；DSH 里需点名 |
| `no-comments` | 评审前清掉多余注释 | 提交前 | 否 | 需 Cursor 的 `comment-sicko` 子代理；DSH 里受限 |

**验证与度量（6）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `create-verification-skill` | 生成项目专属验证 skill 和功能地图 | 项目没有脚本化验证方式时 | 否 | 产出写死 `.cursor/skills/verify-<app>/`；需项目能本地跑 |
| `maintain-verification-skill` | 让验证 skill 和功能地图跟上 App | 验证 skill 过时后定期跑 | 否 | 需子代理；只改验证目录，不改产品代码；结果 clean/changed/blocked |
| `create-formal-verification-skill` | 对测试够不到的属性做形式验证 | 并发、重试、状态机、解析器 | 否 | 需 TLA+/Lean 等工具；TLA+ 结果配 `statechart` |
| `maintain-formal-verification-skill` | 代码变了后让形式验证重新对齐 | 合并/重构后 | 否 | 只改验证，不改产品代码；结果 in sync/updated/bug/blocked |
| `statechart` | 把 TLA+/Lean 4 结果画成 Mermaid | 要看状态流转和最短 bug 路径 | 否 | 需 Node 22.18+/Bun/Deno，TLA+ 首跑装 TLC+Java（需联网），Lean 固定 v4.34.1 |
| `benchmark-checklist` | 报告性能数字前的 7 问清单 | 要报提速/回归/基准时 | 否 | 纯文字，预计可用 |

**改进 AI 本身（4）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `correct` | 找出 AI 反复犯的错并在最高层堵死 | 同一个错犯第二次起 | 否 | 会改代码、加检查；先确认工作区干净 |
| `no-prose` | 审查写给 AI 的文字，能转代码就转 | AGENTS.md/规则/skill 越来越厚 | 否 | 第 1、2 步预计可用；第 3 步依赖 poteto-mode 的 eval 手册 |
| `reflect` | 从本次对话提炼教训改到 skill | 会话结束前 | 否 | 读 Cursor transcripts，写 `.cursor/skills/`；DSH 里受限 |
| `automate-me` | 把你的工作习惯变成个人 mode skill | 想让 AI 按你的风格干活 | 否 | 需 Cursor 内置 `create-skill` 和 transcripts；DSH 里受限 |

**文字（2）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `unslop` | 去掉 AI 味（33 条编号规则） | 任何文字，包括 AI 自己的回复 | 否 | 纯文字，预计可用；规则编号被其他 skill 引用。**界面**去 AI 味是另一回事，用本仓库自带的 `heydamir-unslop` |
| `technical-writing` | 技术写作标准（四层） | 写/审 README、RFC、PR 描述、提交信息 | 否 | 纯文字；会自动套 `unslop` |

**协作与同步（5）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `bro` | 用大白话重说上一条回复 | AI 满屏术语看不懂 | 否 | 正文一句话 |
| `ketchup` | 同步你离开后本聊天发生了什么 | 回到电脑前、AI 跑了一阵 | 否 | 只读；引用 Cursor 的 `/visualize`，没有就只用文字 |
| `ketchup-video` | ketchup 的视频版（带字幕幻灯片） | 同上，但想要视频 | 否 | 需视频渲染能力；未验证 |
| `recall` | 从聊天记录和共享记录恢复工作上下文 | 开始或恢复工作前 | 否 | 读 `~/.cursor/projects/` 的 transcripts；DSH 里受限 |
| `show-me-your-work` | 维护可审计的决策日志 TSV | 长时/无人值守工作 | 否 | 日志格式可用；审计步骤读 Cursor transcripts，跨模型评审需子代理 |

**Cursor 专用（1）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `make-bot-ui` | 做一个按钮唤醒 Grok Bot 的页面 | 无 | 否 | Cursor 专有 webhook；DSH 里不可用 |

**原则 · Core（10）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `principle-laziness-protocol` | 偏向删除和最小改动 | 重构、diff 太大、想加抽象时 | 否 | 正文被上游精简删坏（5 条剩 2 条），本地补丁 `0005` 已恢复（见第 6 部分） |
| `principle-foundational-thinking` | 先定核心类型和数据结构 | 写逻辑之前 | 否 | |
| `principle-redesign-from-first-principles` | 新需求当作第一天就有来重设计 | 往旧设计里塞新需求 | 否 | |
| `principle-attack-the-premise` | 两个修法共用前提都败了，先测前提 | 修了几次都修不好 | 否 | |
| `principle-subtract-before-you-add` | 先删再加 | 排序新增/重构/重写 | 否 | |
| `principle-minimize-reader-load` | 减少读者要追的层数和隐藏状态 | 代码难追踪 | 否 | 测试：新人 30 秒内能否回答「X 从哪来」 |
| `principle-outcome-oriented-execution` | 直奔目标架构，不留临时兼容层 | 有阶段边界的重写/迁移 | 否 | |
| `principle-experience-first` | 用户体验优先于实现方便 | 产品/UX/范围取舍 | 否 | |
| `principle-exhaust-the-design-space` | 做 2–3 个竞争原型再定 | 无先例的交互/架构决策 | 否 | **本地已修复正文** |
| `principle-build-the-lever` | 造工具而不是手工做 | 任何非琐碎工作 | 否 | 产出的标志是 diff 里有脚本 |

**原则 · Architecture（6）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `principle-model-the-domain` | 把领域编进数据结构，删分支 | 有状态逻辑、if/else 泛滥 | 否 | |
| `principle-boundary-discipline` | 只在系统边界校验，内部信任类型 | 接校验、错误处理、框架适配 | 否 | |
| `principle-type-system-discipline` | 让非法状态不可表示 | 设计类型和签名 | 否 | TS 语法见 `typescript-best-practices`；正文被上游两轮精简删坏（8 条剩 3 条），本地补丁 `0007` 已恢复（见第 6 部分） |
| `principle-make-operations-idempotent` | 重跑收敛到同一终态 | 命令、生命周期、会崩溃重试的循环 | 否 | |
| `principle-migrate-callers-then-delete-legacy-apis` | 一波迁完调用方并删旧 API | 新内部 API 上线、旧调用方还在 | 否 | **本地已修复正文** |
| `principle-separate-before-serializing-shared-state` | 先消除共享，再谈加锁 | 并发写同一文件/分支/键 | 否 | |

**原则 · Verification（5）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `principle-prove-it-works` | 对真实产物验证，不信"能编译" | 宣布完成之前 | 否 | |
| `principle-fix-root-causes` | 修根因不修表象 | 调试时 | 否 | |
| `principle-sequence-verifiable-units` | 每个小单元以检查收尾再下一个 | 扫荡、迁移、堆提交/PR | 否 | |
| `principle-test-behavior-not-implementation` | 测行为不测实现 | 写/改/留测试时 | 否 | |
| `principle-explain-the-number` | 测出的数字先弄清受什么限制 | 测量前后、报数前 | 否 | 性能数字转 `benchmark-checklist` |

**原则 · Delegation（2）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `principle-guard-the-context-window` | 大块内容给子代理，主线程只留摘要 | 上下文快满 | 否 | 正文被上游精简删坏（4 条剩 1 条），本地补丁 `0004` 已恢复（见第 6 部分） |
| `principle-never-block-on-the-human` | 可逆的事直接做，再汇报 | 想问"要不要做 X"时 | 否 | 不可逆操作（强推、部署、删数据）仍要停 |

**原则 · Meta（1）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `principle-encode-lessons-in-structure` | 同一指令写第二遍就改成 lint/脚本 | 第二次纠正同一件事 | 否 | `correct` 和 `no-prose` 的核心思想；正文被上游精简删坏（只剩悬空的第 3 步），本地补丁 `0006` 已恢复（见第 6 部分） |

土豆姐小计：3 + 6 + 5 + 3 + 6 + 4 + 2 + 5 + 1 = 35，加 24 条原则 = **59**。

### 2B. Matt Pocock（36 个）

**导航与配置（2）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `ask-matt` | 问 Matt 该用哪个 skill 或流程 | 不确定走哪条流程 | 否 | 会先读目标 skill 原文再推荐；提到的 `/clear` `/compact` 是 Claude Code 命令 |
| `setup-matt-pocock-skills` | 配置仓库的 issue 跟踪器和文档布局 | 每个仓库第一次用工程 skill 前 | 否 | 支持 GitHub/GitLab/本地 markdown；写到 `docs/agents/` |

**需求澄清与规划（6）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `grill-me` | 无状态版拷问 | 不在仓库里、打磨任何想法 | 否 | 只有一行：调 `grilling` |
| `grill-with-docs` | 拷问 + 顺手写 GLOSSARY 和 ADR | 在仓库里做新改动前 | 否 | 只有一行：调 `grilling` + `domain-modeling` |
| `grilling` | 拷问的底层机制：按轮问、附推荐答案 | 想压力测试想法 | 是 | 其他 grill 类 skill 的基础；找事实派子代理，决策归你 |
| `to-spec` | 把当前对话沉淀成 spec 发到跟踪器 | 讨论完、细节敲定后 | 否 | 不再提问，只综合；先和你确认测试缝 |
| `to-tickets` | 把 spec/计划拆成 tracer-bullet ticket | 需求太大一个会话做不完 | 否 | 每张声明阻塞关系；宽重构按 expand–contract 排 |
| `wayfinder` | 把超大工程画成决策地图逐个解决 | 想法太大、路看不清 | 否 | 产决策不产交付物；一个会话只解一张 ticket |

**实现与验证（8）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `implement` | 按 spec/ticket 实现，内部走 tdd 和 code-review | 要开始做功能 | 否 | 会提交到当前分支 |
| `implement-spec` | 一个集成分支上并发实现整份 spec | 想让 AI 编排整份 spec | 否 | 需子代理 + worktree |
| `tdd` | 红-绿循环，一次一个垂直切片 | 测试先行做功能或修 bug | 是 | 先定测试缝；重构不属于循环 |
| `code-review` | 双轴评审：规范 + spec | 审分支/PR/未提交改动 | 是 | 需并行子代理；要固定点 |
| `pr` | PR 正文的形状：图、证据、风险 | 写 PR 描述 | 是 | 模板来自 Humanlayer 的 show-me |
| `prototype` | 丢弃式原型回答一个设计问题 | 状态模型对不对、UI 该长啥样 | 是 | 上游归为"模型可调"；本机已恢复为与上游一致 |
| `diagnosing-bugs` | 硬 bug 的六阶段诊断循环 | 难缠 bug、性能回归 | 是 | 第一阶段"建反馈回路"是核心 |
| `research` | 后台 agent 查一手资料写成带引用笔记 | 要查文档/API 事实 | 是 | 需后台子代理 |

**架构与领域语言（3）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `codebase-design` | 深模块词汇：module/interface/seam | 设计或评估模块接口 | 是 | 其他 skill 的词汇基础；不用"组件/服务/API" |
| `domain-modeling` | 敲定术语，写 GLOSSARY 和 ADR | 讨论术语、记决策 | 是 | `grill-with-docs` 会调它；ADR 只在难逆转+反直觉+真取舍时才写 |
| `improve-codebase-architecture` | 扫描代码库找"加深"机会出 HTML 报告 | 代码越写越乱时 | 否 | 优先看最近常改的地方；选一个后进入 grilling |

**流程与复盘（2）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `triage` | 把 issue 推过状态机，写成 agent 可做的简报 | 一堆外来 bug/需求要分类 | 否 | 需先配好跟踪器；每条评论带"AI 生成"声明 |
| `retro` | 复盘会话，改进 AI 的环境 | 一次会话结束前 | 否 | 会调 `writing-for-agents`；机械错误→检查，判断题→标准 |

**交接、协作与学习（5）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `handoff` | 把会话压成交接文档 | 换会话/换模型/换目录 | 否 | 存到系统临时目录（Windows 是 `%TEMP%`）；不重复已有产物 |
| `claude-handoff` | 交接并立刻启动 Claude 后台 agent | 同上且有 Claude CLI | 否 | 依赖 `claude --bg`；**DSH 里不可用**，用 `handoff` |
| `teach` | 多会话教学，当前目录作工作区 | 想系统学一个概念 | 否 | 生成 HTML 课程；实验性 |
| `to-questionnaire` | 把你答不了的决定变成给别人的问卷 | 关键信息在别人脑子里 | 否 | 拷问的是"发给谁、要什么"，不是主题 |
| `wait-what` | 用大白话和 GLOSSARY 词汇重说上一条 | 消息没看懂 | 否 | 正文一句话 |

**需要人才能做的步骤（1）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `wizard` | 生成交互式 bash 向导引导人做手工步骤 | 配基础设施、密钥、第三方后台 | 是 | 产 bash 脚本；AI 自己能做的事不要用它 |

**写作（5）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `writing-for-agents` | 写给 agent 看的文档的参考 | 写/改 skill、AGENTS.md | 是 | `retro` 会调它；讲上下文指针、信息层级、首词 |
| `writing-fragments` | 拷问你，攒写作碎片 | 写文章的探索阶段 | 否 | 实验性 |
| `writing-beats` | 按节拍逐段成文 | 有了碎片材料后 | 否 | 实验性；choose-your-own-adventure 式 |
| `writing-shape` | 把原材料逐段塑形成文章 | 同上，另一种方式 | 否 | 实验性；逐段争论格式选择 |
| `perfect-docs` | 库文档站的目标状态和自动检查 | 写/审/重构文档站 | 是 | 实验性（in-progress） |

**自动化与工作流设计（3）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `software-factory` | 设计"软件工厂"的共享语言 | 设计 agent 流水线 | 否 | 实验性 |
| `ea`（原 chief-of-staff） | 派子代理干活，用 wiki 记住教训 | 长期多会话的协调者 | 否 | 实验性；需后台子代理 |
| `loop-me` | 拷问你，把重复流程写成 workflow spec | 想把生活里的循环自动化 | 否 | 实验性 |

**代码库边界（1）**

| skill | 一句话作用 | 何时用 | 自动可见 | 备注 |
|---|---|---|---|---|
| `setup-ts-deep-modules` | 装 dependency-cruiser 强制包边界 | TS monorepo | 否 | 实验性；会装 devDependency |

Matt 小计：2 + 6 + 8 + 3 + 2 + 5 + 1 + 5 + 3 + 1 = **36**。

**总计：60 + 36 = 96。** 自动可见 12 个（全是 Matt 的），需点名 84 个（土豆姐 60 + Matt 24）。土豆姐的 60 个**全部**需点名——`setup-pstack` 原本自动可见，本地补丁已把它改为需点名。另有本仓库自带的 `which-skill`、`socratic-tutor`、`heydamir-unslop` 自动可见，未收录在本表。

---

## 第 3 部分：两位作者的设计思路对比

**Matt：一条流程线，skill 是线上的站。** 他的口号是 "skills for real engineers, not vibe coding"，反对 GSD/BMAD/Spec-Kit 那种接管整个流程的框架，主张 skill 小、可改、可组合、人保留控制权。README 用四个失败模式解释每个 skill 为何存在：AI 没做对（→ grilling）、太啰嗦（→ 共享语言 GLOSSARY）、代码跑不起来（→ 反馈回路、tdd）、代码变成泥球（→ 深模块）。组织方式是一条主流程 `grill-with-docs → to-spec → to-tickets → implement → retro`，外加三条入口（triage、diagnosing-bugs、wayfinder）。skill 分两类：**用户调用**的负责编排，**模型调用**的承载可复用的纪律；用户调用的可以调模型调用的，反过来不行。他强调上下文卫生：grill、spec、tickets 放在同一个未清空的窗口里，每次 implement 开新窗口。

**土豆姐：一套纪律，skill 是纪律的把手。** pstack 的定位是把她的工程纪律变成可调用的 skill：60 个 skill、24 条原则、22 份任务手册。默认入口 `poteto-mode` 把任务匹配到一份手册，把步骤复制进待办，再按步骤调其他 skill；原则是单句 skill，用户用名字"推"AI（"apply prove it works"），很少单独调用。几条贯穿全部 skill 的思想：实证（对真实产物验证，不信"能编译"）、把教训编码进结构而不是文字（倒金字塔：架构 > 类型 > lint > 测试 > 文档）、非结构化文本是负债（no-prose）、造工具而不是手工做（build the lever）。自主性边界很明确：可逆的直接做，不可逆的（强推、部署、删数据）必须停，"No 是可以接受的回答"。

**怎么互补。** Matt 管流程骨架：问出来、写成规格、拆成任务、交接、复盘；土豆姐在线上各点加纪律：用对词（reframe）、想得深（sharpen）、建验证机制（create-verification-skill）、用结构约束 AI（correct）、清理文本（no-prose）。两边重叠的几处：都有 tdd（Matt 版是功能开发的红绿循环，土豆姐版专注修 bug，测试太贵就跳过）；Matt 的 `handoff` 对土豆姐的 `ketchup`/`recall`（前者交接给下一个 agent，后两者是给你本人同步进度）；Matt 的 `retro` 对土豆姐的 `correct`/`no-prose`/`reflect`（前者改环境，后三者改约束和文本）。两家都把"每次纠正 AI 都是改进环境的机会"当作核心信条。

---

## 第 4 部分：推荐工作流

每条流程里的 skill 都是点名调用（标 ★ 的是自动可见，不点名模型也可能用，但点名更稳）。

**流程 1：从模糊想法到可执行任务**

1. `grill-with-docs`：AI 按轮拷问，每题附推荐答案，顺手把术语写进 `GLOSSARY.md`。产出：一棵问完的决策树。
2. `reframe`（可选，觉得描述笨时）：学 8–12 个专家术语，用它们重写需求。
3. `in-your-own-words`：让 AI 复述它理解的目标，你当场纠偏。
4. `sharpen`（可选，任务太浅时）：拿到一份"专家级"提示词。
5. `to-spec`：把整段讨论综合成 spec（问题、方案、用户故事、实现决策、测试决策、范围外），发到 issue 跟踪器。
6. `to-tickets`：拆成一张张 tracer-bullet ticket，标好阻塞关系。
7. 开新会话，`implement` 逐张做（内部走 ★`tdd` 和 ★`code-review`）。

**流程 2：修一个难缠的线上 bug**

1. `in-your-own-words`：AI 复述它理解的故障和影响范围。
2. `diagnosing-bugs`：先建一条能变红、能确定、秒级、AI 自己能跑的反馈回路，再复现、最小化、列 3–5 个可证伪假设、插桩、修。
3. `poteto-tdd`：修之前先写一个复现 bug 的失败测试（有便宜测试路径时）。
4. 修了几次不好：`principle-attack-the-premise`，写下共用前提再验证。
5. ★`code-review` 审 `main..HEAD`，★`pr` 写 PR 正文。
6. 同一会话里 `retro`：问"什么检查本可以提前抓住这个 bug"，把它加进环境。

**流程 3：让 AI 不再重复犯错**

1. 你纠正 AI 后，`correct`：翻提交、revert、评审意见找同类错误（犯两次才算一类），在最高层堵死（架构 > 类型 > lint > 测试 > 文档），每个新检查在历史错误上验证会失败，维护规则表。
2. 过一阵，`no-prose`（第 1、2 步）：盘点 AGENTS.md 和规则文件，复述代码的删，能机械执行的转成类型/lint/测试，常驻文件缩到只剩检查抓不到的判断题。
3. 会话结束 `retro`：从环境角度找改进（导航指针、自动检查、编码标准、工具开销）。
4. 想把教训固化进 skill：`reflect`（DSH 里受限，可手动描述教训让 AI 改 skill，改时用 ★`writing-for-agents`）。

**流程 4：给项目建立自动验证**

1. `setup-matt-pocock-skills`：配好 issue 跟踪器（没有 GitHub 就选本地 markdown）。
2. `create-verification-skill`：AI 问仓库不问你，生成 `verify-<app>` skill（启动、体检、驱动、取证、清理、脚本）和功能地图，**实跑一个功能**证明能用。在 DSH 里明确告诉它输出到哪。
3. 之后每次做功能：`implement` 或 ★`tdd`，做完按验证 skill 自证（DSH 里不保证自动调用，自己点名文件路径最稳）。
4. App 改了几轮后：`maintain-verification-skill`，每个功能从源码和实跑两面过一遍，结果是 clean/changed/blocked。
5. 有并发/重试/状态机：`create-formal-verification-skill` 选工具做一个属性的形式验证，`statechart` 画图，之后用 `maintain-formal-verification-skill` 对齐。

**流程 5：代码越写越乱时**

1. `improve-codebase-architecture`：扫提交历史找热点，派子代理找浅模块，出 HTML 报告（文件、问题、方案、前后对比图、推荐强度）。
2. 选一个候选，它自动进入 `grilling` + ★`domain-modeling`，用 ★`codebase-design` 的词汇（module/interface/seam/depth）讨论新形状。
3. `to-spec` → `to-tickets`：把重构拆成 ticket；宽重构按 expand–contract 排。
4. `implement` 逐张做，每张以 ★`code-review` 收尾。
5. 重构时 AI 想加抽象：`principle-laziness-protocol`；测试总坏：`principle-test-behavior-not-implementation`。

**流程 6：大迁移 / 无人值守**

1. `figure-it-out`：先定可证伪的 done 条件和严格度，拆成可独立落地的小单元，最危险的未知排前面，先建验证 harness 并记基线。
2. 跨函数边界的设计：`architect` 出两个方案；多种有效形状时 `arena`（DSH 里受限）。
3. 执行：`implement-spec` 并发推进任务图，或按 `principle-sequence-verifiable-units` 一个单元一个检查。
4. 全程 `show-me-your-work` 记决策 TSV（时间、阶段、决定、原因、证据、结果），只追加不改。
5. 回来 `ketchup` 看发生了什么、等你拍板什么；读日志，★`code-review`，★`pr`。
6. 迁移原则：`principle-migrate-callers-then-delete-legacy-apis`（一波迁完不留适配层）、`principle-make-operations-idempotent`（中途崩了能重跑）。

---

## 第 5 部分：兼容性与注意事项

**DSH 和 Cursor / Claude Code 的差异在哪。** 这两套 skill 都不是给 DSH 写的。Matt 的写法是 "Call the Skill tool with X"，DSH 有同名工具，预计能走通；土豆姐的写法大量依赖 Cursor 专有对象。另外 `disable-model-invocation: true` 在 DSH 里已实测生效：带这个标记的 skill，模型连描述都看不到。

**在 DSH 里功能受限的 skill 清单**

| 受限程度 | skill | 卡在哪 |
|---|---|---|
| 不可用 | `make-bot-ui` | Cursor 的 Grok Bot webhook 和 routine 机制 |
| 不可用 | `claude-handoff` | 需要 `claude --bg` CLI；用 `handoff` 代替 |
| 空操作 | `setup-pstack` | 只写 `~/.cursor/rules/pstack-models.mdc`，DSH 不读 |
| 严重受限 | `poteto-mode` | `subagent_type: "poteto-agent"`、`/deslop`、`cursor-team-kit` 插件、`/loop`、Custom Mode、写死的 Cursor 模型名（`claude-opus-5-5-xhigh-fast` 等）、按角色配模型 |
| 严重受限 | `arena`、`swarm`、`interrogate` | 读 `pstack-models.mdc` 选模型；`swarm` 要 `environment: "cloud"` 和 `cloud_base_branch`；`interrogate` 复用 arena 的派发 |
| 严重受限 | `no-comments` | 需要 Cursor 定义的 `comment-sicko` 子代理类型 |
| 严重受限 | `reflect`、`recall`、`automate-me` | 读 `~/.cursor/projects/*/agent-transcripts/` 的聊天记录；`automate-me` 还要 Cursor 内置 `create-skill` 和 `AskQuestion`；`reflect` 写到 `.cursor/skills/` |
| 严重受限 | `no-prose` 第 3 步 | eval 手册依赖 `arena` 和 `agent-transcripts/`；第 1、2 步预计可用 |
| 部分受限 | `show-me-your-work` | 日志格式和写法可用；"审计日志"步骤读 Cursor transcripts；跨模型评审需能派不同厂商子代理 |
| 部分受限 | `how` | 要派只读子代理，原文写 `subagent_type: generalPurpose`；DSH 子代理可替代 |
| 部分受限 | `create-verification-skill`、`maintain-verification-skill` | 产出/查找位置写死 `.cursor/skills/verify-*/`；调用时明确指定目录 |
| 部分受限 | `typescript-best-practices` | 靠 `paths:` 在读写 `.ts/.tsx` 时自动触发；DSH 里必须点名 |
| 部分受限 | `ketchup`、`ketchup-video` | `ketchup` 引用 Cursor 的 `/visualize`；`ketchup-video` 要渲染 mp4，未验证 |
| 部分受限 | `figure-it-out` | 依赖 poteto-mode 的原则和子代理；"todolist"对应 DSH 的 todo 工具 |
| 需额外软件 | `statechart` | Node 22.18–22.x 或 23.6+、Bun 1.1.5+ 或 Deno 2.0+；TLA+ 模式首跑用 mise 装 TLC 和 Java（需联网）；Lean 4 固定 v4.34.1 |
| 需额外软件 | `poteto-mode/scripts/` | `watch-pr` 是 TypeScript、`bun.lock`、`bootstrap.ts` 用 `Bun.spawnSync`，需 bun 运行时；只被 Shipping 和 worktree-cleanup 手册用 |

**Matt 侧要注意的**

- **先跑 `setup-matt-pocock-skills`** 再用 `to-spec`、`to-tickets`、`triage`、`wayfinder`、`code-review`、`implement-spec`、`implement`：它们都要知道 issue 跟踪器在哪。没有 GitHub 就选本地 markdown（写到 `.scratch/<feature>/`）。
- **需要子代理**：`code-review`（并行两个）、`implement-spec`（实现者 + 合并者，各自 worktree）、`research`（后台）、`improve-codebase-architecture`（探索）、`grilling`（查事实）、`ea`。DSH 有子代理工具，预计可用，并发能力未验证。
- **Claude Code 命令**：`ask-matt` 里的 `/clear`、`/compact` 在 DSH 里没有同名命令，意思分别是"清空窗口"和"压缩上下文"，自己开新会话或手动说明。
- **`prototype`、`diagnosing-bugs`、`research`、`perfect-docs`** 上游 README 归为"模型可调"。之前本机装的版本多出一行 `disable-model-invocation: true`（与作者本意不符），已恢复为和上游一致，现在**会自动触发**。
- **in-progress 的 9 个是实验性的**：`loop-me`、`writing-beats`、`writing-fragments`、`writing-shape`、`claude-handoff`、`setup-ts-deep-modules`、`software-factory`、`ea`（原 chief-of-staff）、`perfect-docs`。上游说明它们"可能无预警地改动或消失"。
- **会改代码、删文件的**：`correct`、`no-prose`、`implement`、`implement-spec`、`setup-ts-deep-modules`。跑之前确认工作区干净、可回滚。
- **自动可见的 8 个 Matt skill** 不点名也可能被模型自己用。想强制走某个，仍然点名最稳。

---

## 第 6 部分：维护

**已本地修复的 7 处（补丁在 `patches/`，每日更新任务会自动重放；`verify_kit.py` 每次核对已装正文与上游删前版本逐字节一致）。**

| 补丁 | 改了什么 | 为什么 |
| --- | --- | --- |
| `0001-restore-principle-exhaust-the-design-space` | 恢复正文 | 上游提交 `08bd59b3` 删减时把规则、适用/不适用场景全删了，只剩一句指代不存在的 "It also applies to…" |
| `0002-restore-principle-migrate-callers-then-delete-legacy-apis` | 恢复正文 | 上游提交 `99743e9c` 删减时把统领句和规则前三条删了，只剩第四条孤悬 |
| `0003-hide-setup-pstack-in-dsh` | 加一行 `disable-model-invocation: true` | 它只写 Cursor 的配置文件，在 DSH 里是空操作，却自动占着上下文 |
| `0004-restore-principle-guard-the-context-window` | 恢复正文 | 同一提交 `08bd59b3` 删掉了开头句和 4 条 Pattern 里的 3 条 |
| `0005-restore-principle-laziness-protocol` | 恢复正文 | 同一提交 `08bd59b3` 删掉了开头句、3 条规则和判据 "The test" |
| `0006-restore-principle-encode-lessons-in-structure` | 恢复正文 | 同一提交 `08bd59b3` 删掉了 3 步 Pattern、机制选择和反模式，只剩悬空的第 3 步；`no-prose` 第 2 步要用它 |
| `0007-restore-principle-type-system-discipline` | 恢复正文 | `99743e9c`（PR #634）删了 8 条里的 5 条，含招牌的 "Make illegal states unrepresentable"；补丁同时撤回 `2f87c854` 对它的压缩 |

补丁和上游历史上紧邻删除之前的完整版逐字节一致（`verify_kit.py` 核对）。上游若再改动这些文件导致补丁打不上，更新任务**不会覆盖**已安装版本，会在 `build\REVIEW.md` 里报「补丁冲突」让你人工处理。

**已全部启用（2026-12-20）。** 原先放在 `patches/candidate/` 的四个同类补丁已编为 `0004`–`0007` 启用，`candidate/` 现在为空。其中 `0004`、`0005` 按紧邻删除之前的版本重新生成：之前备好的版本多撤回了作者更早两次有意的删改（#419 删掉 "Don't read what you won't use"，#329 把 "Prime directive" 改写为 "The test"），现在只撤回真正的删坏。

上游还有第三轮精简（`2f87c854`，PR #1249，2026-11-16，动了 58 个 SKILL.md），其中约 20 个删除占比过半、尚未逐个核对，清单见 TODO.md「待你决定」第 1 条。要恢复某一个：在上游 clone 里 `git diff --relative=pstack/skills <删前修订> <删后修订> -- pstack/skills/<名字>/SKILL.md > patches/000N-restore-<名字>.patch`，运行一次 `update.cmd`，再把「删前修订」登记进 `tools/verify_kit.py` 的 `good` 表。

**怎么更新。** 已设 DSH 定时任务，**每天 09:30** 自动运行 `D:\projects\xianggxd-skills\update.cmd`：拉取两个上游仓库 → 安装新增的 skill → 重放补丁 → 扫描正文完整性 → 生成 `build\REVIEW.md`。它不会覆盖你本地改动过的 skill，也不会删除任何 skill；有补丁冲突、本地与上游不一致、上游删除、正文疑似残缺时，会在报告里提醒你。

手动更新：在普通终端里运行 `D:\projects\xianggxd-skills\update.cmd`。确认要把本地改动过的 skill 换成上游版本时加 `--accept-updates`（会先备份到 `build\backup\`）。

**常用工具（都在 `tools/`）**：`verify_kit.py` 一键体检（19 项断言）；`list_context_skills.py` 列出哪些自动可见、哪些需点名；`build_catalog.py` 重建 `which-skill` 用的目录；`scan_skill_bodies.py` 扫描正文是否被截断。

**上游地址。**
- 土豆姐 pstack：<https://github.com/cursor/plugins/tree/main/pstack/skills>（v0.15.51，MIT），说明页 <https://poteto.fyi/en/pstack/>；本地 checkout 在 `D:\projects\plugins\pstack\skills\`。
- Matt Pocock：<https://github.com/mattpocock/skills>（v1.3.2，MIT）；本地 clone 在 `D:\projects\skills\`（skill 本体在 `skills\` 下的 engineering / in-progress / productivity / misc，说明文档 README、SCOPE、GLOSSARY 等在根目录）。
- 已安装目录：`C:\Users\zhanghaoxian\.agents\skills\`，99 个文件夹（96 个 + `which-skill` + `socratic-tutor` + `heydamir-unslop`）。

---

## 附录：按名字字母序索引（96 个）

格式：`skill` → 所在分组（P = 土豆姐，M = Matt）。三列各自按字母序排列：先读第一列从上到下，再第二列，再第三列。

| | | |
|---|---|---|
| `architect` → P 设计与决策 | `make-bot-ui` → P Cursor 专用 | `principle-type-system-discipline` → P 原则·Architecture |
| `arena` → P 设计与决策 | `no-comments` → P 写代码 | `prototype` → M 实现与验证 |
| `ask-matt` → M 导航与配置 | `no-prose` → P 改进 AI 本身 | `recall` → P 协作与同步 |
| `automate-me` → P 改进 AI 本身 | `perfect-docs` → M 写作 | `reflect` → P 改进 AI 本身 |
| `benchmark-checklist` → P 验证与度量 | `poteto-help` → P 入口与导航 | `reframe` → P 理解需求与代码 |
| `blast-radius` → P 理解需求与代码 | `poteto-mode` → P 入口与导航 | `research` → M 实现与验证 |
| `bro` → P 协作与同步 | `poteto-tdd` → P 写代码 | `retro` → M 流程与复盘 |
| `ea` → M 自动化与工作流 | `poteto-teach` → P 入口与导航 | `setup-matt-pocock-skills` → M 导航与配置 |
| `claude-handoff` → M 交接协作与学习 | `pr` → M 实现与验证 ★ | `setup-pstack` → P 入口与导航 ★ |
| `code-review` → M 实现与验证 ★ | `principle-attack-the-premise` → P 原则·Core | `setup-ts-deep-modules` → M 代码库边界 |
| `codebase-design` → M 架构与领域语言 ★ | `principle-boundary-discipline` → P 原则·Architecture | `sharpen` → P 理解需求与代码 |
| `correct` → P 改进 AI 本身 | `principle-build-the-lever` → P 原则·Core | `show-me-your-work` → P 协作与同步 |
| `create-formal-verification-skill` → P 验证与度量 | `principle-encode-lessons-in-structure` → P 原则·Meta | `software-factory` → M 自动化与工作流 |
| `create-verification-skill` → P 验证与度量 | `principle-exhaust-the-design-space` → P 原则·Core（已修复） | `statechart` → P 验证与度量 |
| `diagnosing-bugs` → M 实现与验证 | `principle-experience-first` → P 原则·Core | `swarm` → P 设计与决策 |
| `domain-modeling` → M 架构与领域语言 ★ | `principle-explain-the-number` → P 原则·Verification | `tdd` → M 实现与验证 ★ |
| `figure-it-out` → P 设计与决策 | `principle-fix-root-causes` → P 原则·Verification | `teach` → M 交接协作与学习 |
| `grill-me` → M 需求澄清与规划 | `principle-foundational-thinking` → P 原则·Core | `technical-writing` → P 文字 |
| `grill-with-docs` → M 需求澄清与规划 | `principle-guard-the-context-window` → P 原则·Delegation | `to-questionnaire` → M 交接协作与学习 |
| `grilling` → M 需求澄清与规划 ★ | `principle-laziness-protocol` → P 原则·Core | `to-spec` → M 需求澄清与规划 |
| `handoff` → M 交接协作与学习 | `principle-make-operations-idempotent` → P 原则·Architecture | `to-tickets` → M 需求澄清与规划 |
| `how` → P 理解需求与代码 | `principle-migrate-callers-then-delete-legacy-apis` → P 原则·Architecture（已修复） | `triage` → M 流程与复盘 |
| `implement` → M 实现与验证 | `principle-minimize-reader-load` → P 原则·Core | `typescript-best-practices` → P 写代码 |
| `implement-spec` → M 实现与验证 | `principle-model-the-domain` → P 原则·Architecture | `unslop` → P 文字 |
| `improve-codebase-architecture` → M 架构与领域语言 | `principle-never-block-on-the-human` → P 原则·Delegation | `wait-what` → M 交接协作与学习 |
| `in-your-own-words` → P 理解需求与代码 | `principle-outcome-oriented-execution` → P 原则·Core | `wayfinder` → M 需求澄清与规划 |
| `interrogate` → P 设计与决策 | `principle-prove-it-works` → P 原则·Verification | `why` → P 理解需求与代码 |
| `ketchup` → P 协作与同步 | `principle-redesign-from-first-principles` → P 原则·Core | `wizard` → M 需要人做的步骤 ★ |
| `ketchup-video` → P 协作与同步 | `principle-separate-before-serializing-shared-state` → P 原则·Architecture | `writing-beats` → M 写作 |
| `loop-me` → M 自动化与工作流 | `principle-sequence-verifiable-units` → P 原则·Verification | `writing-for-agents` → M 写作 ★ |
| `maintain-formal-verification-skill` → P 验证与度量 | `principle-subtract-before-you-add` → P 原则·Core | `writing-fragments` → M 写作 |
| `maintain-verification-skill` → P 验证与度量 | `principle-test-behavior-not-implementation` → P 原则·Verification | `writing-shape` → M 写作 |

