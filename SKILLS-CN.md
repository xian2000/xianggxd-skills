# Skill 中文索引

按安装名或中文用途搜索。这里列出套件提供的条目，实际安装情况以本机 `which-skill` 的检索结果和相应的 `SKILL.md` 为准。表中列出默认行为，提交、推送和对外发布仍须在授权范围内。

`manual` 表示请直接点名，`auto` 表示也可以按描述选用。宿主、运行环境和同名项见[兼容性](#兼容性)。

## 本仓库自有及收录项

| 安装名 | 中文用途 | 要点和副作用 | 调用 |
| --- | --- | --- | --- |
| `which-skill` | 查本机目录，推荐适合任务的 Skill | 选型只读，给出下一句指令。明确要求沉淀时才写个人 Skill | auto |
| `ea-delegate` | 把本轮任务委派给独立的子代理 | 主会话负责沟通、分工和验收。沿用任务权限，无需建知识库 | manual |
| `socratic-tutor` | 苏格拉底式教学、测验和间隔复习 | 先评估水平，逐题练习并记录进度。可导出状态供下次继续 | auto |
| `heydamir-unslop` | 界面改版，去掉模板化的 AI 风格 | 保留功能和内容顺序，修改布局、配色、文案和动效。可生成配图 | auto |

## Matt Pocock

### 需求、决策与拆单

| 安装名 | 中文用途 | 要点和副作用 | 调用 |
| --- | --- | --- | --- |
| `ask-matt` | 咨询 Matt 的流程和下一步 | 核对候选原文，给出建议后停止 | manual |
| `setup-matt-pocock-skills` | 配置项目跟踪器、标签和文档位置 | 写项目指引和 `docs/agents/`。可配置 Git 远端并补建远端标签 | manual |
| `grill-me` | 通过问答澄清想法或方案 | 只讨论，逐轮确认决定和边界 | manual |
| `grill-with-docs` | 在项目里做需求访谈并保留结论 | 结合 `grilling` 和 `domain-modeling`，按需写术语表和架构决策记录 | manual |
| `grilling` | 用分轮提问澄清需求和设计 | 查明事实，每个待决问题附建议答案，等你确认理解一致 | auto |
| `to-questionnaire` | 为掌握关键信息的人准备问卷 | 确认收件人和信息缺口，写入当前目录的 Markdown 文件 | manual |
| `wayfinder` | 跨会话梳理方向和相互依赖的决策 | 在跟踪器建决策清单和子议题。研究任务会推送独立分支 | manual |
| `prototype` | 用原型验证交互、逻辑或状态模型 | 将原型提交到独立分支，把结论和分支引用留在实施议题里 | auto |
| `research` | 查一手资料，调研文档或 API | 后台查证各项结论，在仓库写带出处的 Markdown 笔记 | auto |
| `to-spec` | 把已谈清的需求整理成规格 | 确认测试入口，在项目跟踪器发布规格并加标签 | manual |
| `to-tickets` | 把规格、计划或讨论拆成任务单 | 标出每项的前置依赖，确认后发布到跟踪器 | manual |
| `triage` | 分类并核实议题和外部 PR | 按配置更新标签、评论和处理状态，写出执行简报 | manual |

### 实现、审查与架构

| 安装名 | 中文用途 | 要点和副作用 | 调用 |
| --- | --- | --- | --- |
| `implement` | 实现当前需求或指定任务单 | 按 `tdd` 开发并提交到当前分支，审查后再提交修正 | manual |
| `implement-spec` | 按依赖并行实施整份规格 | 创建工作树并合入集成分支。按配置或要求开 PR，否则按跟踪器规则结单 | manual |
| `tdd` | 用测试驱动开发功能或修复故障 | 每轮选一个可观察行为，先写失败测试，再写足够让它通过的代码 | auto |
| `diagnosing-bugs` | 排查难复现的故障和性能下降 | 建立可重复的复现步骤，缩小范围，验证假设后修复并复测 | auto |
| `code-review` | 对照项目规范和需求做代码审查 | 指定比较起点，分别报告规范问题和实现偏差 | auto |
| `pr` | 撰写 PR 描述 | 说明改动理由、风险和验证证据 | auto |
| `codebase-design` | 设计模块接口和测试边界 | 评估小接口能封装多少行为，判断调用方需要了解哪些细节 | auto |
| `domain-modeling` | 统一领域术语，记录架构决策 | 更新 `GLOSSARY.md`。对难逆转、反直觉且有取舍的决定写 ADR | auto |
| `improve-codebase-architecture` | 查找值得重构的模块 | 在系统临时目录生成 HTML 报告，你选定一项后再讨论设计 | manual |
| `setup-ts-deep-modules` | 约束 TypeScript 包的导入边界 | 安装 `dependency-cruiser`，写检查配置和示例包，验证非法导入会失败 | manual |

### 协作、交接与自动化

| 安装名 | 中文用途 | 要点和副作用 | 调用 |
| --- | --- | --- | --- |
| `ea` | 跨会话协调任务，积累项目知识 | 把工作分给后台子代理，在共享 Wiki 留记录。大任务可发规格和任务单 | manual |
| `handoff` | 整理会话交接材料 | 在系统临时目录写入目标、进度、未决事项和已有材料的位置 | manual |
| `claude-handoff` | 交接并立即启动后台任务 | 写交接材料，启动新的 Claude 会话继续执行 | manual |
| `retro` | 复盘编程会话 | 检查现有工具、验证步骤和项目规则，按严重程度提出改进建议 | manual |
| `wait-what` | 用项目术语重新解释上一条回复 | 结合术语表把难懂的内容讲清楚 | manual |
| `teach` | 用多次会话系统学习一个主题 | 在当前目录保存学习目标、资料、HTML 课程和学习记录 | manual |
| `wizard` | 生成人工配置向导 | 写交互式脚本。运行后可更新 `.env` 或 CI 密钥 | auto |
| `software-factory` | 设计自动化软件生产流程 | 统一任务与外部服务的称呼，明确各自职责 | manual |
| `loop-me` | 把重复工作写成自动化规格 | 逐轮确定触发条件和人工决策点，增删改 `workflows/*.md` 并记录笔记 | manual |

### 写作与文档

| 安装名 | 中文用途 | 要点和副作用 | 调用 |
| --- | --- | --- | --- |
| `writing-for-agents` | 编写 Skill、项目指引和代理文档 | 明确触发条件和完成标准，把分支材料放到按需读取的文件里 | auto |
| `perfect-docs` | 组织或审查软件库的文档站 | 检查示例、公开接口、链接和重定向，补充自动校验 | auto |
| `writing-fragments` | 通过问答收集写作素材 | 把片段追加到一个 Markdown 文件，暂不安排结构 | manual |
| `writing-beats` | 用已有素材逐段选择文章走向 | 给出备选开头和后续内容，每次只写选中的一段 | manual |
| `writing-shape` | 逐段打磨文章论点和顺序 | 保留原始素材，将谈妥的段落写进单独文稿 | manual |

## Lauren Tan 的 pstack

### 咨询、执行与设计

| 安装名 | 中文用途 | 要点和副作用 | 调用 |
| --- | --- | --- | --- |
| `poteto-help` | 咨询 pstack 的配置、流程或原则 | 回答问题，给出提示词和原文链接后停止 | manual |
| `poteto-mode` | 按任务选择操作手册并执行 | 调查、计划、开发和发布的终点各异。开发流程通常会提交并开 PR | manual |
| `setup-pstack` | 按角色配置模型和推理预算 | 重写模型规则文件，可另行生成项目验证 Skill | manual |
| `in-your-own-words` | 复述需求 | 说明理解到的目标和要解决的问题，便于开工前纠偏 | manual |
| `reframe` | 用专业术语重写需求 | 解释术语，联网核对实例和引用，再改写描述 | manual |
| `sharpen` | 在原范围内改进提示词 | 具体说明要用的原始材料、专业方法和独立验收方式，只返回新指令 | manual |
| `how` | 追踪代码运行路径和模块归属 | 结合源码解释调用顺序、层次和修改位置 | manual |
| `why` | 追溯设计原因 | 查提交和 PR，给出历史依据、取舍和仍不确定的部分 | manual |
| `poteto-teach` | 一次讲清一个概念、子系统或改动 | 结合 `how` 和 `why`，解释运行方式和设计动机 | manual |
| `architect` | 比较类型、接口和模块边界 | 先画两种结构，按状态归属和调用方需要了解的细节选择 | manual |
| `figure-it-out` | 为大迁移或多阶段任务设计执行流程 | 定义验收方法，分阶段试验并记录决策。可能将日志提交到分支 | manual |
| `arena` | 让多个候选并行解决同一问题 | 各自生成方案或产物，比较后整合优点并验证 | manual |
| `swarm` | 分工并行调查、测量或试验 | 给各组划定独立输出位置，汇总证据和未完成的部分 | manual |
| `make-bot-ui` | 用网页按钮唤醒 Grok Bot | 创建 webhook，在本机保存发送密钥，启动服务并配置网络访问 | manual |

### 开发、审查与验证

| 安装名 | 中文用途 | 要点和副作用 | 调用 |
| --- | --- | --- | --- |
| `poteto-tdd` | 修复缺陷前补本地回归测试 | 先证明测试会失败，再修复并复测。测试代价太高时说明替代证据 | manual |
| `typescript-best-practices` | 按 TypeScript 规范读写代码 | 检查 `.ts` 和 `.tsx` 文件的类型、函数和数据处理方式 | manual |
| `no-comments` | 审查并清理多余的代码注释 | 可修改范围内的代码来消除变通做法。把约束改成检查前先征得同意 | manual |
| `blast-radius` | 排查改动对其他代码的影响 | 沿调用方和数据格式追踪风险，编写并运行脚本或测试来验证关键假设 | manual |
| `interrogate` | 用反例挑战设计或改动 | 在独立工作树运行复现步骤，只报告有证据的问题，止于审查 | manual |
| `create-verification-skill` | 把真实用户操作写成项目验证 Skill | 启动应用，生成操作步骤和功能清单，跑通后留下证据 | manual |
| `maintain-verification-skill` | 核查项目验证步骤是否过时 | 逐项操作应用，只修正验证目录。有确证的修正时会开 PR | manual |
| `create-formal-verification-skill` | 为并发、重试等关键行为建立形式验证 | 生成模型或检查程序和项目 Skill，用临时故障验证检查能发现错误 | manual |
| `maintain-formal-verification-skill` | 代码变化后更新形式验证 | 对照提交更新模型、属性或脚本。区分验证过时和产品缺陷 | manual |
| `statechart` | 将 TLA+ 模型或 Lean 4 证明画成 Mermaid 图 | 运行检查并生成报告，标出最短故障路径或证明缺口 | manual |
| `benchmark-checklist` | 检查性能基准测试是否可信 | 核对瓶颈、资源限制、错误和可重复性，确认实际工作已完成 | manual |

### 写作、复盘与进度

| 安装名 | 中文用途 | 要点和副作用 | 调用 |
| --- | --- | --- | --- |
| `technical-writing` | 编写或审阅技术文档、README 和提交说明 | 区分教程、操作指南、参考和解释，配合 `unslop` 精简文字 | manual |
| `unslop` | 润色文字，去掉 AI 套话 | 删去空泛评价、重复和多余格式，保留原意和语气 | manual |
| `no-prose` | 精简写给代理的说明和规则 | 用代码或测试落实可检查的要求，盲评后可删除文档、规则或 Skill | manual |
| `correct` | 防止代理重复犯错 | 修改架构、类型或检查，用真实旧错验证，再按错误类别分别提交 | manual |
| `reflect` | 提炼本次对话里的经验 | 提议修改已有 Skill，经同意再编辑副本 | manual |
| `automate-me` | 把个人工作习惯写成 Skill | 根据工作区记录和问答创建或更新个人 `-mode` 文件 | manual |
| `bro` | 用大白话重说上一条回复 | 直接去掉术语，保留意思 | manual |
| `ketchup` | 总结上次发言后的会话进度 | 列出已完成事项和等你决定的问题 | manual |
| `ketchup-video` | 用带字幕的短视频汇报进度 | 在仓库外渲染静音视频，待决定事项另列为文字 | manual |
| `recall` | 恢复上次工作的上下文 | 查聊天记录、当前状态和共享记录，按主题整理带来源的进展 | manual |
| `show-me-your-work` | 为长任务保留决策日志 | 在本地追加 TSV，记录理由、证据和结果。审查需要时可提交 | manual |

### 设计与实现原则

| 安装名 | 中文用途 | 要点和副作用 | 调用 |
| --- | --- | --- | --- |
| `principle-laziness-protocol` | 缩小改动范围 | 比较能解决问题的最小改法，优先删除多余抽象 | manual |
| `principle-subtract-before-you-add` | 安排重构和新增功能的先后 | 先删无用代码、重复校验和占位引用，再加功能 | manual |
| `principle-foundational-thinking` | 先确定核心类型和数据结构 | 写逻辑前查清哪些数据需要共享，谁可以改 | manual |
| `principle-redesign-from-first-principles` | 重新设计以容纳新需求 | 假设最初就有这项需求，检查现有结构哪里需要调整 | manual |
| `principle-exhaust-the-design-space` | 比较没有先例的交互或架构选择 | 实做两到三个不同原型，放在一起比较再定方案 | manual |
| `principle-experience-first` | 按用户体验确定功能范围 | 比较用户完成任务的效果，必要时缩减功能范围 | manual |
| `principle-minimize-reader-load` | 降低阅读代码的难度 | 缩短追踪路径，合并多余包装，减少隐藏状态 | manual |
| `principle-model-the-domain` | 把业务规则写进领域模型 | 用状态机、表或类型替代散落各处的条件分支 | manual |
| `principle-boundary-discipline` | 确定输入校验和错误处理的位置 | 在配置、网络和接口边界校验，内部逻辑依赖明确类型 | manual |
| `principle-type-system-discipline` | 用类型排除非法状态 | 区分含义不同的值，穷举分支，按权威数据定义推导类型 | manual |
| `principle-make-operations-idempotent` | 让命令和重试操作保持幂等 | 从部分完成或中断状态重跑，也应得到相同终态 | manual |
| `principle-separate-before-serializing-shared-state` | 避免并发写入冲突 | 先分离文件、分支或键，必须共享时再安排串行写入 | manual |
| `principle-outcome-oriented-execution` | 按目标架构安排迁移 | 在明确的阶段边界检查成果，减少一次性兼容代码 | manual |
| `principle-migrate-callers-then-delete-legacy-apis` | 迁移内部 API 并删除旧接口 | 同一批迁完调用方，核对引用后移除旧实现 | manual |
| `principle-build-the-lever` | 用工具执行或验证重复工作 | 留下审查者可重跑的脚本、生成器或操作步骤 | manual |

### 验证与协作原则

| 安装名 | 中文用途 | 要点和副作用 | 调用 |
| --- | --- | --- | --- |
| `principle-attack-the-premise` | 连续修复失败后检查共同前提 | 写下不同修法依赖的同一假设，直接验证它 | manual |
| `principle-fix-root-causes` | 定位并修复根因 | 追到系统首次偏离预期的位置，在那里修正 | manual |
| `principle-test-behavior-not-implementation` | 用测试保护可观察行为 | 行为出错时测试应失败，仅内部重构时应继续通过 | manual |
| `principle-sequence-verifiable-units` | 把批量改动拆成可验证的小步 | 每批检查后再继续，按依赖安排提交和 PR | manual |
| `principle-prove-it-works` | 交付前验证真实产物 | 运行功能、读取实际值或检查改动，指出未验证项 | manual |
| `principle-explain-the-number` | 解释测量数字和性能变化 | 找出限制因素，排除测错对象的可能 | manual |
| `principle-guard-the-context-window` | 节省主会话上下文 | 子代理处理长文和大段输出，主会话保留摘要和证据位置 | manual |
| `principle-never-block-on-the-human` | 减少可逆工作的确认次数 | 在授权内先做可逆选择并说明理由，部署、删除数据等操作前暂停 | manual |
| `principle-encode-lessons-in-structure` | 把反复提醒的规则变成检查 | 选择静态检查、运行时校验、元数据标记或脚本来约束行为 | manual |

## 兼容性

本套件把 Skill 安装成并列目录。DSH 可直接说「用某个安装名」，Codex 可用 `$` 选择已有项。上游文档里的 `/` 命令、自动触发和模型选项取决于客户端。`manual` 对应文件头的 `disable-model-invocation: true`。

| 要核对的能力 | 涉及的 Skill 和使用限制 |
| --- | --- |
| 同名项 | Matt 的 `tdd` 和 `teach` 保留原名。pstack 的同名项装成 `poteto-tdd` 和 `poteto-teach`。读 pstack 手册里的相对路径或命令时也要按来源核对。文字润色用 `unslop`，界面用 `heydamir-unslop` |
| 跟踪器 | Matt 的工程流程按项目配置读写记录。本地 Markdown 使用 `.scratch/`，GitHub 和 GitLab 分别需要可用的 `gh` 和 `glab` 及相应权限 |
| 子代理和工作树 | `ea-delegate`、`ea`、`research`、`grilling`、`code-review`、`how` 和 `figure-it-out` 等依赖分工能力。`implement-spec` 还需要 Git 工作树。无法并行时可逐项执行，注明实际覆盖范围 |
| Cursor 角色和模型 | 套件只安装 Skill。`poteto-mode` 的 `poteto-agent`、`no-comments` 的 `comment-sicko` 需另核实。`setup-pstack` 写 `~/.cursor/rules/pstack-models.mdc`，DSH 和 Codex 未必读取。`arena`、`interrogate` 需要多模型，`swarm` 默认使用云端任务 |
| Cursor 插件和会话 | `poteto-help` 引用的上游指南可能只在插件仓库里。`poteto-mode` 使用的 `/loop`、自定义模式和 `cursor-team-kit` 要另查支持情况。缺少界面控制时，单独说明哪些交互未经验证 |
| 聊天记录和写入位置 | `recall`、`reflect`、`automate-me` 和决策日志审计依赖相应的聊天记录。`reflect`、`automate-me`、`create-verification-skill` 默认使用 `.cursor/skills/`。核对目标客户端是否扫描该目录 |
| 隔离评测 | `no-prose` 的盲评需隔离运行、原始会话记录和独立评分模型。缺少这些条件时，区分已验证的规则替代和未经盲评的删减建议 |
| 外部命令 | `claude-handoff` 需要 `claude --bg`，只交接可用 `handoff`。`wizard` 生成 Bash 脚本。pstack 部分 PR 辅助脚本需要 Bun。原文的 `/clear` 和 `/compact` 取决于客户端 |
| 本机服务和媒体 | `make-bot-ui` 需要 Cursor 的 Grok Bot webhook 和发送密钥，跨设备访问涉及 Tailscale。`ketchup` 可用文字汇报，`ketchup-video` 需要视频渲染能力 |
| 界面快照与演示 | `heydamir-unslop` 的网页快照和演示脚本从目标项目加载 Playwright。Windows 可用 Playwright 安装的 Chromium，或用 `CHROME_PATH` 指定 Chrome。渲染视频还需 ffmpeg |
| 形式验证 | `statechart` 支持 Node 22.18 至 22.x、Node 23.6 及以上、Bun 1.1.5 及以上或 Deno 2 及以上。原生 Windows 用 Node。首次验证 TLA+ 需联网安装 TLC 和 Java。Lean 4 固定为 `v4.34.1` |
