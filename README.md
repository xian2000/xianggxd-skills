# dsh-skills-kit

在 DSH（DeepSeek Harness）里使用 agent skill 的一套工具。它管三类东西：两位作者的 96 个 skill、你以后自己沉淀的 skill，以及让它们保持最新、能查得到、选得对的工具。

- **土豆姐**（Lauren Tan / poteto）的 [pstack](https://github.com/cursor/plugins/tree/main/pstack/skills)：60 个（MIT）
- **Matt Pocock** 的 [skills](https://github.com/mattpocock/skills)：36 个（MIT）
- **你自己沉淀的 skill**：放在本仓库的 `skills\` 下，目前有 `which-skill`（选型工具）、`socratic-tutor`（第三方收录的苏格拉底式教学）和 `heydamir-unslop`（第三方收录的界面去 AI 味；因为和土豆姐的 `unslop` 同名，加了作者前缀）。两个第三方的来源都记在各自目录内的 `SOURCE.md`。

两套里有 2 个同名但内容不同的 skill（`tdd`、`teach`）。土豆姐的版本装成 `poteto-tdd`、`poteto-teach`，Matt 的保留原名。规则只写在 `tools/kit_config.json` 一处，所有脚本都读它。 你自己的 skill 和它们并列，同样会被安装、检索和体检。

## 为什么需要它

96 个 skill 里有 **84 个模型看不见**。它们带 `disable-model-invocation: true`，模型既不知道它们存在，也不会自己用——必须你在对话里点名。所以最大的问题不是「有没有 skill」，而是「不知道该用哪个」。

这套东西就是解决这个问题的。

## 30 秒上手

| 你想要 | 做法 |
| --- | --- |
| 不知道用哪个 skill | 在 DSH 里直接说：**「帮我选个 skill，我想……」** |
| 把刚做成的一件事沉淀成 skill | 对 DSH 说：**「把刚才的做法沉淀成 skill」**（`which-skill` 转交 `writing-for-agents`，再走完安装和体检） |
| 查某个场景该用什么 | 打开 [SKILLS-CN.md](SKILLS-CN.md)，第 1 部分是 38 个场景的速查表 |
| 知道某类活的完整流程 | 打开 [WORKFLOWS-CN.md](WORKFLOWS-CN.md)，七条端到端流程 |
| 看今天更新了什么 | 打开 `build\REVIEW.md` |

## 仓库里有什么

| 路径 | 作用 |
| --- | --- |
| [SKILLS-CN.md](SKILLS-CN.md) | **快速查询手册**：38 个场景速查表、96 个 skill 全量索引、两位作者的设计思路、DSH 兼容性 |
| [WORKFLOWS-CN.md](WORKFLOWS-CN.md) | **工作流指引**：七条常用流程、容易混淆的 skill 怎么选 |
| `skills\` | **本仓库自己的 skill**：`which-skill`（选型工具）、第三方收录的 `socratic-tutor` 和 `heydamir-unslop`，以及你以后沉淀的 skill。放进来的每个文件夹都会被自动安装；**目录名就是安装后的 skill 名**，和上游同名会直接覆盖它 |
| `patches/` | **7 个本地补丁**：6 个恢复被上游「精简」删坏的正文、1 个适配 DSH，每日更新后自动重放 |
| `patches/candidate/` | 候选补丁的暂存处（当前为空）：放这里不会自动应用，移到上一级才启用 |
| `tools/` | 安装、更新、校验、导出、精简等脚本 |
| `tools/kit_config.json` | 所有机器共用：同名 skill 的改名规则、永不安装的清单 |
| `tools/kit_config.local.example.json` | **每台机器唯一的配置**：上游仓库在哪。复制为 `kit_config.local.json` 后填写，该文件不进仓库 |
| [TODO.md](TODO.md) | **待办与遗留项**：等你决定的事、已知限制、维护提醒 |
| `update.cmd` | 更新入口，定时任务和手动更新都调它 |

两套上游的 skill 本体**不进**这个仓库——它们属于各自的项目，安装脚本从你的本地 clone 拉取（需要离线副本用 `export_snapshot.py` 导出）。
你自己的 skill 则**就在**仓库里，随仓库走。

## 自己沉淀的 skill 放哪

`skills\<名字>\SKILL.md`。和 `which-skill` 并列，一个文件夹一个 skill：

```
skills\
  which-skill\        选型工具（本仓库自带）
  <你的 skill>\
    SKILL.md        必需
    其它文件        可选：参考资料、脚本、模板
```

**放进来就会自动生效**，不用改任何代码：

- `python tools\install_kit_skills.py` 把 `skills\` 下的每个文件夹装到 `~/.agents/skills\`
- `which-skill` 的检索目录会自动收录它，所以「帮我选个 skill」也能找到你的 skill
- 每日更新任务不会动它（它不属于任何上游），体检会确认已安装的和仓库里的一致
- 在另一台机器上 `git pull` 后运行 `update.cmd --no-fetch` 即可装上

一个最简的 `SKILL.md`：

```markdown
---
name: my-skill
description: 一句话说清做什么、什么时候用。模型靠这句话决定要不要用它。
---

# 标题

具体指令。
```

**要不要加 `disable-model-invocation: true`**：加了，就只能你点名时才用（「用 my-skill …」），不占模型上下文；
不加，模型看到匹配的情形会自己用，但它的描述每一轮都在占上下文。经验法则：**每次都该由你决定何时触发的，加上；
希望 AI 自动就懂的，不加。** 全部 99 个里 84 个加了、15 个没加。

写 skill 本身有现成的帮手：对 DSH 说「用 writing-for-agents 帮我把这件事写成一个 skill」。

什么值得沉淀、什么时候沉淀，见 [TODO.md](TODO.md) 的「沉淀 skill 的方法和时机」。

## 在新电脑上安装

**前置**：Python 3.10+、Git。GitHub 可访问（`github.com` 直连，不是镜像）。

1. clone 两个上游：

   ```bat
   cd /d D:\projects
   git clone https://github.com/cursor/plugins.git plugins
   git clone https://github.com/mattpocock/skills.git skills
   ```

2. clone 本仓库：

   ```bat
   cd /d D:\projects
   git clone https://github.com/xian2000/xianggxd-skills.git
   cd xianggxd-skills
   ```

3. 告诉工具这两个 clone 在哪（**每台机器只做这一次**）。二选一：

   - 把 `tools\kit_config.local.example.json` 复制为 `tools\kit_config.local.json`，填上路径。这个文件不进仓库，只属于这台机器。
   - 或者设环境变量：`setx DSH_SKILLS_UPSTREAM_ROOT "E:\code\upstream"`（该目录下放 `plugins\` 和 `skills\`）

   没做这一步时，脚本会用一句中文提示告诉你怎么做，而不是报一堆错。

4. 安装并体检：

   ```bat
   python tools\install_skills.py
   python tools\build_catalog.py
   python tools\install_kit_skills.py
   python tools\verify_kit.py
   ```

   `verify_kit.py` 输出 `RESULT: ALL PASS` 即安装正确（数量、补丁、与上游一致性、正文完整性、目录、配置）。

5. **重启 DSH 或新开会话**。新 skill 只在会话启动时扫描。

没有网络时，用另一台机器导出的快照：`python tools\export_snapshot.py --zip`，把 zip 拷过来解压，把 `skills\` 下的目录复制到 `%USERPROFILE%\.agents\skills\`。

## 多台机器怎么协同

GitHub 仓库是唯一真相：

- **一台主机器**跑每日更新：拉上游、打补丁，**内容有变化就自动提交并推送**到本仓库。
- **其它机器**只需 `git pull`，然后运行 `update.cmd --no-fetch`（不联网：安装、打补丁、体检）。
- 每台机器不同的东西（上游 clone 在哪、这台机器精简掉了哪些 skill）放在 `tools\kit_config.local.json`，**不进仓库**，互不干扰。

自动推送是保守的：内容没变就不提交，所以不会出现空提交；更新报告说有事项需要你审查时（补丁冲突、本地与上游不一致等）**不推送**，只在本机提醒你。永远不用 force push。


## 定时更新的行为

`update.cmd` 由 **DSH 的定时任务**触发（不是 Windows 计划任务），所以 DSH 要开着才会跑。每天到点执行一次；如果当时关机，下次打开 DSH 后**补跑一次**——错过多天也只补最近的一次，对「检查更新」来说正好。

任务绑定在创建它的那个会话上，结果会报回该会话，不要删掉那个会话。

**关机错过了**：下次打开 DSH 后补跑一次；错过多天也只补最近的一次，对「检查更新」没有影响。

**不必每天跑**：两家上游更新不频繁，想改成每周一次就改定时任务的规则。

## 已修复的上游问题

pstack 有三轮「精简」提交（2026-10-11、10-15、11-16）把一些 skill 的正文删坏了——留下的内容读起来像被截断，人工调用时 AI 不知道该做什么。

| 补丁 | skill | 问题 |
| --- | --- | --- |
| `0001` | `principle-exhaust-the-design-space` | 规则和适用场景全删，只剩一句「It also applies to…」 |
| `0002` | `principle-migrate-callers-then-delete-legacy-apis` | 规则前三条被删，只剩第四条 |
| `0003` | `setup-pstack` | 不是缺陷：它只写 Cursor 配置，在 DSH 里是空操作，补丁让它不再自动占上下文 |
| `0004` | `principle-guard-the-context-window` | 4 条规则被删 3 条，开头句也没了 |
| `0005` | `principle-laziness-protocol` | 5 条规则被删 3 条，判据 "The test" 也没了 |
| `0006` | `principle-encode-lessons-in-structure` | 3 步 Pattern、机制选择、反模式全没，只剩悬空的第 3 步（`no-prose` 第 2 步要用它） |
| `0007` | `principle-type-system-discipline` | 8 条被删 5 条，含招牌的 "Make illegal states unrepresentable" |

补丁恢复的内容和上游历史上**紧邻删除之前**的版本**逐字节一致**（`verify_kit.py` 每次核对）。原先放在 `patches/candidate/` 的四个同类补丁已于 2026-12-20 全部启用（`0004`–`0007`）；其中 `0004`、`0005` 是重新生成的——之前备好的版本多撤回了作者更早两次有意的删改（#419 删掉 "Don't read what you won't use"、#329 把 "Prime directive" 改写为 "The test"）。还没逐个核对的：第三轮 `2f87c854`（PR #1249）动过的约 20 个 skill，见 TODO.md「待你决定」第 1 条。

Matt 的 36 个没有发现这类问题。

## 每日自动更新

`update.cmd` 做这些事：

1. `git pull --ff-only` 两个上游 clone（不往 clone 里写任何东西）
2. 安装**新增**的 skill
3. 重放 `patches/` 里的补丁
4. 重建 `which-skill` 的目录
5. 扫描全部 skill 的正文完整性
6. 生成 `build\REVIEW.md`
7. 本目录是 git 仓库且内容有变化时：提交并推送到 `origin`（有待审查事项时跳过）

**它不会做的事**：覆盖你本地改动过的 skill、删除任何 skill、强行应用打不上的补丁。

有需要你决定的事时，`REVIEW.md` 第一行会写「有事项需要你审查」，并列明每一项：

- **补丁冲突**：上游改了被打补丁的文件 → 已安装版本保持原样，需要你人工合并
- **本地与上游不一致**：确认要换成上游版本时运行 `update.cmd --accept-updates`（先备份到 `build\backup\`）
- **上游删除了某个 skill** → 本地副本保留，由你决定
- **正文疑似残缺** → 和上面那几个同类的问题

在 DSH 里建定时任务，让它每天执行一次：

```
cd /d <仓库路径> && MSYS_NO_PATHCONV=1 cmd.exe /c "update.cmd"
```

然后读取 `build\REVIEW.md` 并汇报。（`MSYS_NO_PATHCONV=1` 和 `/c` 不能省，否则 cmd 不会真正执行脚本。）

手动更新：直接双击或在终端运行 `update.cmd`。

## 工具一览

| 脚本 | 作用 |
| --- | --- |
| `verify_kit.py` | **一键体检**，19 项断言 |
| `update_skills.py` | 更新器本体（`--no-fetch` 只重放补丁，`--accept-updates` 接受上游版本） |
| `write_review.py` | 把更新结果写成给人看的 `REVIEW.md` |
| `build_catalog.py` | 从已安装的 skill 生成 `which-skill` 用的目录（`--check` 检查是否过期） |
| `install_kit_skills.py` | 安装 `which-skill`，并把目录和手册打包进去 |
| `install_skills.py` | 首次安装上游 skill 并打补丁（`--dry-run` 预览） |
| `scan_skill_bodies.py` | 扫描正文是否被截断 |
| `list_context_skills.py` | 列出哪些 skill 自动可见、哪些需点名 |
| `compare_matt.py` | 对比 Matt 的上游与已安装版本 |
| `plan_install.py` | 计算安装计划 |
| `export_snapshot.py` | 导出离线快照（`--zip`） |
| `kit_paths.py` | 所有脚本读配置的唯一入口（合并共享配置与本机配置） |
| `sync_repo.py` | 内容有变化才提交并推送；有待审查事项时不推 |
| `skill_deps.py` | 列出 skill 之间的依赖关系（谁引用谁） |
| `prune_skills.py` | **按清单删除不用的 skill**（先预览，可恢复，被依赖的会拒绝）；清单在 `tools/optional_skills.json` |
| `write_review.py` 之外的 `verify_kit.py` | — |

## 兼容性

pstack 是为 Cursor / Claude Code 设计的，约三分之一的 skill 依赖 Cursor 专有功能，在 DSH 里会落空。能完整用的是：视频里讲到的那 7 个纯提示词 skill、24 条 `principle-*`、`poteto-tdd`。完整清单见 SKILLS-CN.md 第 5 部分。

`disable-model-invocation` 是 Cursor / Claude Code 的字段，意为「只允许用户手动调用」。**DSH 遵守它**（已实测：模型无法调用带此标记的 skill，也看不到其描述）。

## 致谢与许可

两套 skill 分别是 Lauren Tan 和 Matt Pocock 的工作，均为 MIT 许可证，版权归原作者。本仓库只包含工具、文档和补丁。
