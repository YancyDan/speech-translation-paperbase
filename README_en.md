# PaperBase research library

[Maintenance guide in Chinese](README.md) · [Public reading site](https://yancydan.github.io/speech-translation-paperbase/)

The Mac checkout is the primary workspace. Each catalog entry in `data/papers.json` links a stable paper ID to its source and a Markdown analysis in `reviews/`. Local full texts live in `../paperbase-materials/papers/`; cross-paper research notes live in `../paperbase-materials/research/`.

Run `python3 scripts/library.py` with Python 3.10+ and open `../paperbase-materials/index.html` to search papers and open PDFs on the Mac. Drop PDFs into `../paperbase-materials/papers/` with their paper IDs as filenames, such as `R69.pdf`, and rebuild the reading desk. Run `python3 scripts/build.py` followed by `python3 scripts/check.py --dist` to check the public build. Pages publishes only `dist/`.
