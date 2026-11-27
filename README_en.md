# Speech Translation PaperBase

Literature analysis for low-resource speech translation, focused on Chinese, English and Burmese. The catalog includes 68 reviewed papers: 64 topic papers and 4 background papers.

**Website:** https://yancydan.github.io/speech-translation-paperbase/

## Content and maintenance

Public metadata is in `data/papers.json`; stable per-paper notes are in `reviews/Rxx.md`. Web sources are under `web/`; PDF-independent Python tools are under `scripts/`. Generated `dist/` and machine-local `local/` are ignored by Git.

## Local preview

Use Python 3.10+; no third-party Python or frontend dependencies are required.

```sh
python scripts/check.py
python scripts/build.py
python scripts/check.py --dist
python -m http.server 8768 --bind 127.0.0.1 --directory dist
```

## Updating papers

Edit metadata and the matching review together. Keep IDs stable and cite source versions, pages and experimental conditions. After checks pass, push to `main` to update the site. Local PDFs are title-named under `local/papers/`; the ignored `local/pdf-index.json` records IDs and hashes. Verify local PDFs with `python scripts/check.py --local-pdfs`.

## Publication scope

Only public metadata, reading analysis and web sources are published. PDFs, archived machine-specific records and internal research materials remain under ignored `local/`. The deployment workflow uploads only the checked `dist/` artifact. Original papers remain accessible through their official source links.
