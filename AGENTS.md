# Speech Translation PaperBase

此目录是公开网站仓库。本文件更新本仓库内的维护规则；同级备份及其他研究目录不受影响。

- 公开元数据唯一入口是 `data/papers.json`，逐篇分析在 `reviews/Rxx.md`。保留稳定编号，新增文献用下一个编号。
- `web/` 为网页源码；`scripts/build.py` 从公开资料生成 `dist/`，不依赖 PDF。
- `local/` 仅限本机，存放按论文标题命名的 PDF、PDF 索引和迁移前原始资料。始终被 Git 忽略，禁止上传。
- 禁止公开本机路径、Zotero 内部字段、私钥、令牌、内部研究计划或未发表实验记录。
- 更改后运行 `python scripts/check.py`、`python scripts/build.py`、`python scripts/check.py --dist`。本机涉及 PDF 整理时额外运行 `python scripts/check.py --local-pdfs`。
- 发布只上传 `dist/` 的白名单文件；绝不把仓库根目录或 `local/` 作为 Pages artifact。
- 原始 `manifest.json` 等存于 `local/archive/` 保持来源可追溯。当前公开字段和流程以本文件及 README 为准。
