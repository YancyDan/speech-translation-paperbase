# Speech LLM & Speech Translation PaperBase

[Maintenance guide in Chinese](README.md) · [Public reading site](https://yancydan.github.io/speech-translation-paperbase/)

The Mac checkout is the primary workspace. Each catalog entry in `data/papers.json` links a stable paper ID to its source and a Markdown analysis in `reviews/`. The Burmese view collects papers with Burmese experimental evidence. Local full texts live in `papers/`, and cross-paper research notes live in `research/`.

Run `python3 scripts/library.py` with Python 3.10+ and open `.preview/index.html` to search papers and open PDFs on the Mac. Drop PDFs into `papers/` with their paper IDs as filenames, such as `R69.pdf`, and rebuild the reading desk. Run `python3 scripts/build.py` followed by `python3 scripts/check.py --dist` to check the public build. Pages publishes only `dist/`.
