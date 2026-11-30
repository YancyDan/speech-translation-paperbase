# Speech LLM & Speech Translation PaperBase

[Open PaperBase on GitHub Pages](https://yancydan.github.io/speech-translation-paperbase/) · [中文](README.md)

PaperBase covers 76 papers on speech language models and speech translation across nine topics, with a dedicated view for papers that report Burmese experimental evidence. Search by title, author, method, or dataset. Each structured review covers the research question, architecture, experiments, limitations, and takeaways.

Open the official paper and available project links from the reader, copy a BibTeX citation, or share a link directly to an entry.

## Contribute a paper

1. Check for duplicates by title and official URL. Add the next stable ID and verified publication details to [data/papers.json](data/papers.json).
2. Add the matching `Rxx.md` in [reviews/](reviews/). Follow the existing review format and cite the metrics, evaluation conditions, and relevant locations in the paper.
3. Run these checks with Python 3.10 or later and open a pull request.

```sh
python3 scripts/check.py && python3 scripts/build.py && python3 scripts/check.py --dist
```

GitHub Actions validates and publishes `dist/`.
