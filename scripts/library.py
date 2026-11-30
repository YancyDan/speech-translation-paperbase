"""Build an offline reading desk beside the checkout."""
import argparse
import os
from pathlib import Path
from urllib.parse import quote

from build import render_site, write_site
from common import ROOT, load_catalog


def desk(materials):
    materials = materials.resolve()
    if materials == ROOT or materials.is_relative_to(ROOT):
        raise ValueError('Mac materials must be outside the repository')
    records, entries = load_catalog()
    pdf_count = 0
    for entry in entries:
        pdf = 'papers/' + entry['id'] + '.pdf'
        if (materials / pdf).is_file():
            entry['pdf'] = pdf
            pdf_count += 1
        review = ROOT / 'reviews' / (entry['id'] + '.md')
        entry['note'] = quote(Path(os.path.relpath(review, materials)).as_posix())

    research_link = (materials / 'research/README.md').is_file()
    files = render_site(records, entries, research_link)
    for public_only in ('.nojekyll', 'data/papers.json'):
        del files[public_only]
    write_site(materials, files)
    print(f'Mac reading desk: {pdf_count}/{len(entries)} PDFs · {materials / "index.html"}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--materials', type=Path, default=ROOT.with_name(ROOT.name + '-materials'))
    desk(parser.parse_args().materials)
