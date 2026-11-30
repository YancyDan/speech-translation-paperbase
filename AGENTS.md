# PaperBase

- Mac 是主维护工作区。书目唯一来源是 `data/papers.json`，公开分析在 `reviews/Rxx.md`。保持编号稳定，新增时取下一编号。
- 原文按论文编号放在 `../paperbase-materials/papers/`，例如 `R69.pdf`。允许先收录书目和笔记。原始快照在 `../paperbase-materials/archive/legacy/`。
- 跨论文对照、研究计划和未验证的想法在 `../paperbase-materials/research/` 维护。引用论文编号和页码或表号，标明实验方向、指标和可比条件。
- 更新书目后用 `python3 scripts/library.py` 刷新 Mac 阅读台。修改代码后运行 `python3 -m unittest discover -s scripts`、`python3 scripts/build.py` 和 `python3 scripts/check.py --dist`。Pages 仅部署校验后的 `dist/`。
- `../paperbase-materials/` 位于 PaperBase 仓库外，由 Research 的 Git 忽略。PDF、机器路径、Zotero 内部字段、凭据、内部计划和未发表实验记录禁止上传。
