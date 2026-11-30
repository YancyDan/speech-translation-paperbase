import json
from pathlib import Path
import re
import tempfile
import unittest
from urllib.parse import unquote
from unittest.mock import patch

from build import render_site, write_site
from check import check_dist
from common import ROOT, load_catalog
from library import desk


def embedded_catalog(page):
    return json.loads(re.search(r'id="paper-data">\s*(.*?)</script>', page, re.S)[1])


class PublicationContracts(unittest.TestCase):
    def test_offline_and_public_outputs_are_independent(self):
        records, entries = load_catalog()
        public = render_site(records, entries)
        with tempfile.TemporaryDirectory() as temp:
            materials = Path(temp)
            (materials / 'papers').mkdir()
            paper = entries[0]['id']
            (materials / 'papers' / f'{paper}.pdf').write_bytes(b'%PDF-test')
            desk(materials)
            local = embedded_catalog((materials / 'index.html').read_text())
            self.assertEqual(local[0]['pdf'], f'papers/{paper}.pdf')
            self.assertNotIn('pdf', local[1])
            self.assertTrue((materials / unquote(local[0]['note'])).resolve().samefile(
                ROOT / 'reviews' / f'{paper}.md'))
            self.assertTrue((materials / 'assets/app.js').is_file())
            self.assertEqual((materials / 'papers' / f'{paper}.pdf').read_bytes(), b'%PDF-test')
        self.assertEqual(render_site(records, entries), public)
        for row in embedded_catalog(public['index.html'].decode()):
            self.assertFalse({'pdf', 'note'} & row.keys())

    def test_modified_or_extra_files_fail_publication(self):
        expected = render_site(*load_catalog())
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / 'dist'
            write_site(output, expected)
            check_dist(output, expected)
            (output / 'data/papers.json').write_text('[]')
            with self.assertRaisesRegex(ValueError, 'Stale or modified'):
                check_dist(output, expected)
            write_site(output, expected)
            (output / 'extra.html').touch()
            with self.assertRaisesRegex(ValueError, 'Wrong deployment files'):
                check_dist(output, expected)

    def test_writer_rejects_symlinked_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'private').mkdir()
            (root / 'assets').symlink_to(root / 'private')
            with self.assertRaisesRegex(ValueError, 'linked output'):
                write_site(root, {'assets/app.js': b'test'})
            self.assertFalse((root / 'private/app.js').exists())


class CatalogContracts(unittest.TestCase):
    def test_readable_markdown_links_must_match_catalog(self):
        records, _ = load_catalog()
        record = records[0]
        review = (ROOT / record['review']).read_text()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'data').mkdir()
            (root / 'reviews').mkdir()
            (root / 'data/papers.json').write_text(json.dumps([record]))
            path = root / record['review']
            with patch('common.ROOT', root):
                path.write_text(review)
                load_catalog()
                path.write_text(review.replace(record['source_url'], 'https://example.org/stale'))
                with self.assertRaisesRegex(ValueError, 'source_url'):
                    load_catalog()
                path.write_text(review + '\n**具体方法** 重复字段\n')
                with self.assertRaisesRegex(ValueError, '具体方法'):
                    load_catalog()


if __name__ == '__main__':
    unittest.main()
