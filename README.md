# Speech Translation PaperBase

中英缅低资源语音翻译文献分析与阅读网站。收录 68 篇文献：64 篇低资源语音翻译研究和 4 篇背景研究。

**网站：** https://yancydan.github.io/speech-translation-paperbase/

## 内容与维护

- `data/papers.json`：公开书目信息、原文链接和稳定编号。
- `reviews/Rxx.md`：动机、方法、实验与局限；支持主题、优先级和缅甸语证据检索。
- `web/`：页面模板、样式和交互逻辑。
- `scripts/`：纯 Python 标准库检查与构建，无需安装前端依赖。
- `dist/`：构建产物，由 GitHub Actions 部署，不提交 Git。
- `local/`：本机资料区，始终被 Git 忽略；源 PDF 不进入仓库或网站。

## 本地预览

需要 Python 3.10 或更新版本。在本仓库目录执行：

```sh
python scripts/check.py
python scripts/build.py
python scripts/check.py --dist
python -m http.server 8768 --bind 127.0.0.1 --directory dist
```

打开 http://127.0.0.1:8768/ 。

## 更新文献

编辑 `data/papers.json` 和对应 `reviews/Rxx.md`；编号和文件名保持一致。新增文献填写作者、年份、来源及四项分析，正文中的数值应标明论文版本、页码和实验条件。运行检查后提交到 `main`，网站自动更新。

本机 PDF 按论文标题存于 `local/papers/`，标题、编号、文件路径及 SHA-256 对照保存在 `local/pdf-index.json`。调整本地 PDF 后可运行 `python scripts/check.py --local-pdfs` 检查。`local/archive/` 留存重组前的索引、笔记及内部资料，不参加发布。

## 发布范围

公开的是原创阅读分析、书目信息和网页源码。论文原文通过各条目的官方入口访问；本站不托管源 PDF。内部实验状态、研究计划、机器路径和 Zotero 记录不随公开版发布。

GitHub Pages 使用 `.github/workflows/pages.yml`：检查、构建、检查公开产物、部署。工作流只上传 `dist/`，并在上传前检查文件白名单。公开内容的编辑以本仓库为准；PDF 的本机维护不会自动回传到其他电脑。
