# 语音大模型与语音翻译文献库 · PaperBase

[打开 GitHub Pages 文献库](https://yancydan.github.io/speech-translation-paperbase/) · [English](README_en.md)

PaperBase 收录 76 篇语音大模型与语音翻译论文，设有 9 个专题，以及按原文实验证据筛选的缅甸语视图。可按题名、作者、方法或数据集检索。逐篇导读梳理研究动机、方法架构、实验结果、适用边界和研究启发。

从论文详情打开官方来源和可用的项目链接，复制 BibTeX，或分享直达论文的链接。

## 贡献新条目

1. 按题名和官方链接查重。在 [data/papers.json](data/papers.json) 使用下一个稳定编号，填写经核验的出版信息和公开链接。
2. 在 [reviews/](reviews/) 添加对应的 `Rxx.md`。沿用已有导读的结构，注明指标、测试条件与可核验的原文位置。
3. 使用 Python 3.10 或以上版本校验后提交 PR。

```sh
python3 scripts/check.py && python3 scripts/build.py && python3 scripts/check.py --dist
```

GitHub Actions 校验并发布 `dist/`。
