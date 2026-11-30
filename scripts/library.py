"""Build the Mac reading desk from the catalog and existing PDFs."""
import json
from urllib.parse import quote

from build import build
from common import ROOT, load_catalog

MATERIALS = ROOT.with_name('paperbase-materials')


def desk():
    _, entries = load_catalog()
    pdf_count = 0
    build()
    repo = '../' + quote(ROOT.name, safe='')
    for entry in entries:
        pdf = 'papers/' + entry['id'] + '.pdf'
        if (MATERIALS / pdf).is_file():
            entry['pdf'] = pdf
            pdf_count += 1
        entry['note'] = repo + '/reviews/' + entry['id'] + '.md'
    page = (ROOT / 'web/index.html').read_text(encoding='utf-8')
    for asset in ('assets/style.css', 'assets/app.js', 'reading-guide.html', 'about.html', 'master_table.csv'):
        page = page.replace('="' + asset + '"', '="' + repo + '/dist/' + asset + '"')
    if (MATERIALS / 'research/README.md').is_file():
        page = page.replace('<a href="' + repo + '/dist/about.html">关于文献库</a>',
                            '<a href="research/README.md">研究手记</a>')
    payload = json.dumps(entries, ensure_ascii=False).replace('<', r'\u003c')
    MATERIALS.mkdir(exist_ok=True)
    (MATERIALS / 'index.html').write_text(page.replace('{{PAPER_DATA}}', payload), encoding='utf-8')
    print(f'Mac reading desk: {pdf_count}/{len(entries)} PDFs · {MATERIALS / "index.html"}')


if __name__ == '__main__':
    desk()
