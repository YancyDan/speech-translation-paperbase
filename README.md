# PaperBase 研究文献库

[打开 Mac 阅读台](../paperbase-materials/index.html) · [研究手记](../paperbase-materials/research/README.md) · [公开网站](https://yancydan.github.io/speech-translation-paperbase/)

在阅读台输入题名、作者或编号，点一篇论文即可读分析、开本地 PDF 或访问官方来源。找实验对标时，例如输入 `FLEURS`，把检索范围切到「实验与数据集」。跨论文的比较、未验证的想法和研究计划从研究手记进入。

## 一篇论文放在哪里

| 内容 | 维护位置 |
| --- | --- |
| 题名、作者、年份和官方来源 | [data/papers.json](data/papers.json)，每篇一个稳定编号 |
| 阅读分析、方法、实验条件、局限和引用页码 | [reviews/](reviews/)，每篇一份 `R编号.md` |
| 本地全文 | `../paperbase-materials/papers/`，通过阅读台或编号打开 |
| 对多篇论文的比较和自己的想法 | `../paperbase-materials/research/`，按研究问题写 Markdown 并引用论文编号 |

`../paperbase-materials/archive/legacy/` 保存迁移前快照，供追溯旧记录。`web/` 和 `scripts/` 用于维护阅读工具，`dist/` 是自动生成的公开网站。GitHub Pages 只接收构建后的公开内容。

## 收录和更新

1. 按标题或官方链接查重。在书目追加下一个编号，复制一份已有笔记到 `reviews/`，填写同一编号、题名和各栏内容。数值标明页码、数据集、语向和指标。
2. 有全文时直接放进 `../paperbase-materials/papers/`，文件名用论文编号，例如 `R69.pdf`。
3. 更新书目、笔记或 PDF 后运行 `python3.12 scripts/library.py` 刷新 Mac 阅读台。直接用浏览器打开 `../paperbase-materials/index.html`，无需启动服务器。

改动发布工具时运行 `python3 scripts/build.py` 和 `python3 scripts/check.py --dist`。隔离 worktree 可用 `library.py --materials 路径` 在单独目录验证阅读台。

工程边界、变更记录和待决事项见 [架构记录](ARCHITECTURE.md)。

工具使用 Python 3.10 或以上版本和标准库。Mac 是主工作区。仅克隆公开仓库时，运行 `python3 scripts/build.py` 即可生成公开阅读页。
