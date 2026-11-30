"""Build the offline reading desk from the checkout's Mac materials."""
import argparse
import os
from pathlib import Path
from urllib.parse import quote

from build import render_site, write_site
from common import ROOT, load_catalog


def desk(materials):
    materials = materials.resolve()
    output = materials / '.preview'

    def reader_link(path):
        return quote(Path(os.path.relpath(path, output)).as_posix())

    records, entries = load_catalog()
    pdf_count = 0
    for entry in entries:
        pdf = materials / 'papers' / (entry['id'] + '.pdf')
        if pdf.is_file():
            entry['pdf'] = reader_link(pdf)
            pdf_count += 1
        review = ROOT / 'reviews' / (entry['id'] + '.md')
        entry['note'] = reader_link(review)

    research = materials / 'research/README.md'
    files = render_site(records, entries, reader_link(research) if research.is_file() else None)
    for public_only in ('.nojekyll', 'data/papers.json'):
        del files[public_only]
    write_site(output, files)
    print(f'Mac reading desk: {pdf_count}/{len(entries)} PDFs · {output / "index.html"}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--materials', type=Path, default=ROOT)
    desk(parser.parse_args().materials)
