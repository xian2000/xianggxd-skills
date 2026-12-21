# 工作流指引：什么时候用哪个 skill

> 配合 [SKILLS-CN.md](SKILLS-CN.md)（全量索引）使用。这份只回答一个问题：**手头的活，该按什么顺序用哪些 skill。**
> 用法：在对话里说出 skill 名即可，例如「用 grilling 追问我」。除少数几个外，skill 不会自动触发，必须你点名。

## 先记住这一条

**你装的 99 个 skill 里，模型只能看到 15 个，其余 84 个它根本不知道存在。**

这是 `disable-model-invocation: true` 的效果：防止 84 条描述撑爆上下文。代价是——你不点名，AI 永远不会自己用它们。所以「不知道用哪个」是这套体系的固有问题，不是你的问题。

两个出口：

- 不确定时直接问：**「帮我选个 skill，我想……」**。`which-skill` 会检索全部 99 个再回答。
- 或者看下面的表。

---

## 一、两位作者的思路，以及为什么互补

| | Matt Pocock | 土豆姐（poteto） |
| --- | --- | --- |
| **组织方式** | 按**失败模式**：每种「AI 常出的错」配一个 skill | 按**原则 + 触发条件**：24 条 principle，每条写明何时适用 |
| **核心主张** | 先对齐，再动手。他的原话：「每次要改动前都用 grilling」 | 不靠文字约束，靠结构约束。规则要变成类型、lint、测试 |
| **形态** | 一串独立的工序（grill → spec → tickets → implement） | 一个总入口（poteto-mode）按任务挑 playbook 并调度子代理 |
| **最擅长的阶段** | 需求澄清、规格化、任务拆分 | 写代码时的判断、验证闭环、防止 AI 重复犯错 |
| **在 DSH 里** | 基本都能用（为通用 agent 设计） | 约三分之二能用；依赖 Cursor 的部分落空 |

**一句话概括区别**：Matt 解决「AI 做的不是我要的」；土豆姐解决「AI 做得对，但做得烂、还会再犯」。

两套可以串起来用，下面每条流程都混用了两家。

### Matt 自己列的四个失败模式（他的一手说法）

1. **AI 没做对我想要的** → 用 grilling 让 AI 反过来追问你
2. **AI 太啰嗦** → 建立共享语言（术语表），一个词代替二十个词
3. **代码跑不通** → 建立反馈回路：类型、测试（tdd）、调试（diagnosing-bugs）
4. **搅成一团泥** → 关心设计：`to-spec`、每隔几天跑一次 `improve-codebase-architecture`

### 土豆姐的「不可协商项」（poteto-mode 里她列的）

- 第一句先复述目标，和满足目标的最小改动
- 能靠跑一下解决的分歧，就做原型去试，不要问
- 写代码先说出数据形状；跨函数边界用 `architect`；有争议的设计用 `interrogate`
- 回复和文档不许有套话（`unslop`、`technical-writing`）
- 做完之前先证明它能用（`principle-prove-it-works`）
- 重构、想加抽象时，倾向删除和最小改动（`principle-laziness-protocol`）

---

## 二、七条常用流程

每条流程后面的「」里是直接照抄的说法。

### 流程 1：从模糊想法到可执行任务

适用于：想做个东西，但还说不清楚。

```
grilling  →  to-questionnaire（可选）  →  to-spec  →  to-tickets  →  implement
```

| 步骤 | skill | 产出 |
| --- | --- | --- |
| 1 | 「用 grilling 追问我，把这个想法问清楚」 | 一轮轮问答，每个问题带推荐答案，直到达成共识 |
| 2 | 「用 to-spec 把刚才的讨论整理成规格文档」 | 含背景、术语、边界、验收标准的 spec |
| 3 | 「用 to-tickets 把 spec 拆成任务」 | 一串能各自独立完成的小任务 |
| 4 | 「用 implement 做第一个 ticket」 | 代码 |

- 想法已经比较清楚，只想确认 AI 理解对了 → 把第 1 步换成 `in-your-own-words`，一句话就够。
- 发现自己缺词汇、描述笨拙 → 第 1 步后加 `reframe`：「用 reframe 给这个项目提炼专业术语」。
- 项目会持续做下去 → 加 `domain-modeling` 建术语表，这是 Matt 说的「整个仓库里最厉害的技巧」。
- 需求太大、一次会话做不完 → `handoff`：「用 handoff 写一份交接文档，我要换个新会话继续」。

### 流程 2：做一个具体的功能

适用于：需求明确，要动手了。

```
（in-your-own-words）  →  architect 或 codebase-design  →  tdd  →  code-review
```

- 开工前花十秒确认：「用 in-your-own-words 复述一下你要做什么」
- 涉及接口或模块划分：「用 architect 先把类型、签名和模块结构画出来」
- 想让模块设计得更「深」（接口简单、实现藏起来）：「用 codebase-design 看看这个模块怎么改」
- 写的时候：「用 tdd，先写一个会失败的测试」
- 写完：「用 code-review 审查这次改动，对照 spec」（这个会自动触发，也可以点名）

- 不确定 bug 的原因时 `diagnosing-bugs` 会自动触发；想验证一个设计想法 `prototype` 会自动触发；要查文档/API 事实 `research` 会自动触发

### 流程 3：修一个 bug

```
diagnosing-bugs  →  poteto-tdd 或 tdd  →  （同一个错反复出现 → correct）
```

- 不确定原因：「用 diagnosing-bugs 排查这个问题」
- 原因清楚、想稳妥修复：「用 poteto-tdd，先写一个能稳定复现这个 bug 的测试」（土豆姐的 tdd 专门聚焦 bug 修复）
- **这个错 AI 已经犯过不止一次** → 停下来，别再修代码了：「用 correct 处理这个反复出现的错误」。它会找出是哪一类错，然后在架构、类型、lint、测试这几层里挑最高的一层把它堵死。

### 流程 4：让 AI 做完能自己验证

适用于：项目能在本地跑起来，你受够了每次都要自己测。

```
create-verification-skill  →  （以后每次）  →  maintain-verification-skill
```

- 第一次：「用 create-verification-skill 给这个项目建一套验证流程」。它会分析你的项目怎么启动、怎么像用户一样操作、怎么留证据，然后生成一个项目专属的验证 skill。
- 项目改了几轮之后：「用 maintain-verification-skill 检查验证流程还准不准」。功能地图会随代码变化而过时，这个负责保鲜。

注意：产出会写在项目的 `.cursor\skills\` 目录下（pstack 写死的路径）。

### 流程 5：同一个错 AI 犯了第三次

这是土豆姐那套最有价值的部分。**核心思想：每次纠正 AI，都应该变成一次改进它工作环境的机会。**

```
correct  →  no-prose  →  principle-encode-lessons-in-structure
```

按顺序问自己三个问题：

1. **这个错能不能从结构上杜绝？** →「用 correct」。优先级：架构 > 类型 > lint > 测试 > 文档。写文档是最后一招，因为 AI 会忽略文档。
2. **AGENTS.md 是不是越写越长、却没变好？** →「用 no-prose 审查这个项目的 AGENTS.md」。它会把能变成代码的规则变成代码，然后删掉文字；剩下的文字用对照实验证明值不值得留。
3. **我是不是在同一条规则上写第二遍了？** → 那就别写了，去加一个 lint 或类型。

### 流程 6：代码越写越乱

```
improve-codebase-architecture  →  （逐项）codebase-design  →  principle-subtract-before-you-add
```

- Matt 建议每隔几天跑一次：「用 improve-codebase-architecture 扫一下这个代码库」。它是一份体检报告，不是抢救——它找出候选，不会替你重构。
- 动手前先想能不能删：「先别加东西，看看有没有能删的」（`principle-subtract-before-you-add`）
- AI 想加一堆抽象层：「用 principle-laziness-protocol 审视这个改动是不是过度设计了」

### 流程 7：写给 AI 看的东西

```
writing-for-agents  →  technical-writing  →  unslop
```

- 写 skill、写 AGENTS.md：「用 writing-for-agents 帮我写这个 skill」（会自动触发）
- 写文档、PR 描述、提交信息：「用 technical-writing 重写这段」
- 觉得 AI 的回复一股 AI 味：「用 unslop 把这段重写，去掉套话」
- 觉得某个页面一股 AI 味：「用 heydamir-unslop 重新设计这个页面，先给我方向」

---

## 三、几组容易混淆的，怎么选

| 情况 | 选这个 | 不选那个，因为 |
| --- | --- | --- |
| 想法模糊，要被追问 | `grilling` | `to-questionnaire` 是把一个决定变成问卷发给**别人**填 |
| 只想确认 AI 听懂了 | `in-your-own-words` | 一句话的 skill，最快。`grilling` 是完整的一轮轮问答 |
| 缺专业词汇 | `reframe` | `domain-modeling` 是为**项目**建术语表并写 ADR，更重 |
| 修 bug 时写测试 | `poteto-tdd` | 聚焦「先复现再修」。`tdd`（Matt 版）是通用的红绿重构 |
| AI 说话听不懂 | `bro` | 只是让 AI 把**上一条**重说一遍，范围很窄。要让 AI 留下决策记录用 `show-me-your-work`（它维护一份决策日志，不是汇报进度） |
| 同一个错反复犯 | `correct` | 动手改结构。`no-prose` 是处理**文档**的 |
| 想知道一个改动或设计哪里会坏 | `interrogate` | 派多个对手去攻破它，每条发现都要有运行结果作证；**只报告，不修** |
| 一个新设计没有先例，拿不准 | `principle-exhaust-the-design-space` | 做 2–3 个原型并排比较后再定 |
| 要开很多子代理并行做不同切片 | `swarm` | 按切片分工。`arena` 是同一个任务给多个模型做，评分后选最好的 |

---

## 四、在 DSH 里要知道的减项

**能完整用**：Matt 的 36 个几乎全部；土豆姐的 8 个纯提示词 skill（`in-your-own-words`、`reframe`、`sharpen`、`bro`、`correct`、`no-prose`、`poteto-tdd`、`poteto-teach`）和全部 24 个 `principle-*`。

**功能受限**（在 DSH 里部分步骤会落空）：

| skill | 受限在哪 |
| --- | --- |
| `poteto-mode` | 调度子代理、按角色选模型依赖 Cursor，大部分落空。不建议直接点名 |
| `setup-pstack` | 写的是 Cursor 配置文件，在 DSH 里是空操作（本地补丁已让它不再自动可见） |
| `arena`、`swarm`、`interrogate` | 用的是 Cursor 的子代理类型和模型名，需要模型临场适配 |
| `reflect`、`recall`、`automate-me`、`show-me-your-work` | 去读 Cursor 的会话记录目录，基本不可用 |
| `make-bot-ui` | 依赖 Cursor 的自动化功能，不可用 |
| `typescript-best-practices` | 靠 Cursor 按文件类型自动触发，需要手动点名 |
| `statechart` | 需要 TLA+、Lean 4 等重型工具 |

详见 [SKILLS-CN.md](SKILLS-CN.md) 的兼容性章节。

**会自动触发的 14 个**（不用点名，模型自己判断）：`code-review`、`codebase-design`、`diagnosing-bugs`、`domain-modeling`、`grilling`、`perfect-docs`、`pr`、`prototype`、`research`、`tdd`、`wizard`、`writing-for-agents`，以及本仓库自带的选型工具 `which-skill`、教学工具 `socratic-tutor` 和界面去 AI 味的 `heydamir-unslop`。

---

## 五、不知道该用哪个的时候

三种办法，按省事程度排：

1. **直接问**：「帮我选个 skill，我想让 AI 改完代码后自己验证」。`which-skill` 会检索全部 99 个，必要时问你两三个问题，然后给你一句可以直接照抄的话。
2. **看速查表**：[SKILLS-CN.md](SKILLS-CN.md) 第 1 部分，按「我想做什么」查，覆盖 30 多个场景。
3. **看这份的第二节**：七条流程，看你的活属于哪一条。

---

## 六、给这套体系加东西的时候

土豆姐和 Matt 都遵守同一条规矩，值得你也遵守：**能用现有 skill 组合出来的，不要新加 skill。**

- Matt 的原话：「如果这个行为能由现有 skill 组合得到，就不会有新 skill。」
- 要加的话，先想它属于哪条原则、什么时候触发，描述里写清楚触发条件——因为你加的 skill 如果带了 `disable-model-invocation: true`，就只有描述能让人找到它。
- 写 skill 本身有专门的 skill：`writing-for-agents`（会自动触发）。

---

*来源：Matt Pocock 的 [skills 仓库](https://github.com/mattpocock/skills) README「Why These Skills Exist」与 SCOPE.md；土豆姐的 [pstack](https://github.com/cursor/plugins/tree/main/pstack/skills) 中 `poteto-mode/SKILL.md` 与 `worker.md`；视频《盘点外网AI高手的Skills，解读Matt跟土豆姐AI核心思想》。*
