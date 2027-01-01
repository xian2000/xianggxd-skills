# 来源与本地改动

Damir Sokolovsky（[@heydamir](https://x.com/heydamir)）创作了 [Unslop](https://github.com/heydamir/unslop)。本仓库按 [CC BY 4.0](LICENSE) 收录并改编，保留正文署名。

2026-12-21 收录了上游 2026-12-18 提交 [`7b01aa91a3f0074dadc00d6d4b3d098ab12dcbfd`](https://github.com/heydamir/unslop/tree/7b01aa91a3f0074dadc00d6d4b3d098ab12dcbfd/skills/unslop) 下的 `skills/unslop/` 整个目录，含 `references/`、`scripts/` 和 `agents/openai.yaml`。

pstack 的文本润色工具已占用 `unslop`，`technical-writing` 和 `poteto-mode` 都按这个名字引用它。为让界面工具独立安装、正确调用，本地保留以下差异。

- 安装目录改为 `heydamir-unslop/`，`SKILL.md` 文件头的 `name` 改为 `heydamir-unslop`。正文未改。
- `agents/openai.yaml` 的 `default_prompt` 将 `$unslop` 改为 `$heydamir-unslop`。

套件日常更新只跟踪 pstack 和 Matt。升级这个收录项时，手动比对上游，保留本地改名、默认提示、署名和许可。同步更新本文件的来源提交和日期。
