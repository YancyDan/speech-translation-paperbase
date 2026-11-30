import json
from pathlib import Path
import re
import tempfile
import unittest
from urllib.parse import unquote
from unittest.mock import patch

from build import render_site, write_site
from check import check_dist
from common import PRIVATE_PATH, ROOT, load_catalog, parse_review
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
            preview = materials / '.preview'
            local = embedded_catalog((preview / 'index.html').read_text())
            self.assertEqual(local[0]['pdf'], f'../papers/{paper}.pdf')
            self.assertNotIn('pdf', local[1])
            self.assertTrue((preview / unquote(local[0]['note'])).resolve().samefile(
                ROOT / 'reviews' / f'{paper}.md'))
            self.assertTrue((preview / 'assets/app.js').is_file())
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
    def test_rich_review_keeps_blocks_and_legacy_alias(self):
        review = """# R69 · Example

**阅读优先级** 核心
**专题** Speech–Text Alignment
**一句话总结** Study summary
**模型与底座** Whisper
**数据集与基准** FLEURS
**关键词** alignment

## 研究问题与动机
First paragraph.

Second **paragraph**.

## 核心方法与架构
- **Encode** audio.
- Align text.
## 实验设计与主要结论
Evaluation results.
## 局限性与适用边界
One benchmark.
## 研究启发
Repeat independently.

**缅语证据类型** 真实语音翻译
**缅语证据** See Table 2.
"""
        fields = parse_review(review, 'R69')
        self.assertEqual(fields['motivation'], 'First paragraph.\n\nSecond **paragraph**.')
        self.assertEqual(fields['method'], '- **Encode** audio.\n- Align text.')
        self.assertEqual(fields['result'], 'Evaluation results.')
        self.assertEqual(fields['limitations'], 'One benchmark.')
        self.assertEqual(fields['relevance'], fields['limitations'])
        self.assertEqual(fields['takeaways'], 'Repeat independently.')
        self.assertEqual(fields['tldr'], 'Study summary')
        self.assertEqual(fields['models'], 'Whisper')
        self.assertEqual(fields['datasets'], 'FLEURS')
        self.assertEqual(fields['keywords'], 'alignment')
        self.assertEqual(fields['burmeseEvidence'], 'See Table 2.')
        with self.assertRaisesRegex(ValueError, '具体方法'):
            parse_review(review + '\n**具体方法** Duplicate alias\n', 'R69')

    def test_rich_markup_and_fields_are_published_safely(self):
        records, entries = load_catalog()
        entries[0]['tldr'] = 'Summary'
        entries[0]['method'] = 'First paragraph.\n\n- **Encode** <audio>\n- </script>\n\nSecond paragraph.'
        files = render_site(records, entries)
        guide = files['reading-guide.html'].decode()
        self.assertIn(
            '<p>First paragraph.</p><ul><li><strong>Encode</strong> &lt;audio&gt;</li>'
            '<li>&lt;/script&gt;</li></ul><p>Second paragraph.</p>', guide)
        row = embedded_catalog(files['index.html'].decode())[0]
        self.assertEqual(row['method'], entries[0]['method'])
        self.assertEqual(row['tldr'], 'Summary')
        self.assertTrue({'models', 'datasets', 'keywords', 'motivation', 'result',
                         'limitations', 'takeaways', 'arxiv_id', 'category'} <= row.keys())

    def test_private_server_paths_and_identifiers(self):
        for value in ('/home2/yli/checkpoints', '/home/ly/models', '/home3/user',
                      'research/plan.md', 'Chen_48', 'Chen48', 'Ly63', 'feiyi-xiqu'):
            with self.subTest(value=value):
                self.assertRegex(value, PRIVATE_PATH)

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
