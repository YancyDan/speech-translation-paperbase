"""Shared, PDF-independent public catalog validation."""
from pathlib import Path
from urllib.parse import urlsplit
import json
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
REVIEW_SECTIONS = {
    '研究问题与动机': 'motivation',
    '核心方法与架构': 'method',
    '实验设计与主要结论': 'result',
    '局限性与适用边界': 'limitations',
    '研究启发': 'takeaways',
}
SECTION_LABELS = {
    **REVIEW_SECTIONS,
    '具体方法': 'method',
    '局限与项目启发': 'limitations',
}
METADATA_LABELS = {
    '阅读优先级': 'priority',
    '专题': 'group',
    '一句话总结': 'tldr',
    '模型与底座': 'models',
    '数据集与基准': 'datasets',
    '关键词': 'keywords',
}
PUBLIC_FIELDS = {'id','title','authors','year','venue','source_url','project_url','category','arxiv_id','review'}
PRIVATE_PATH = re.compile(
    r'(?:file://|/Users/[^/\s]+|/home[23]?/|(?<![A-Za-z0-9])[A-Za-z]:[\\/]|'
    r'100\.(?:75|116)\.|research/plan\.md|Chen_?48|Ly63|feiyi-xiqu)',
    re.IGNORECASE,
)

PRIORITIES = ('核心', '优先', '参考', '背景', '按需')
EVIDENCE_FIELDS = {'缅语证据类型': 'burmeseKind', '缅语证据': 'burmeseEvidence'}
LINK_LABELS = {'source_url': '论文原文', 'project_url': '代码或项目'}
INLINE_LABELS = METADATA_LABELS | EVIDENCE_FIELDS | SECTION_LABELS
REQUIRED_FIELDS = {'priority', 'group', 'motivation', 'method', 'result', 'limitations'}


def public_url(value):
    if value:
        parsed = urlsplit(value)
        if parsed.scheme != 'https' or not parsed.hostname or parsed.hostname in {'localhost', '127.0.0.1'}:
            raise ValueError('Only public HTTPS source/project URLs are supported')
    return value


def parse_review(text, number):
    fields = {}
    section = None
    body = []

    def save(label, key, value):
        if key in fields or not value.strip():
            raise ValueError(f'{number}: expected one nonempty {label} field')
        fields[key] = value.strip()

    for line in text.splitlines():
        inline = re.fullmatch(r'\*\*([^*]+)\*\*(?:[ \t]+(.*))?', line)
        heading = re.fullmatch(r'#{1,2}[ \t]+(.+)', line)
        is_field = inline and inline[1] in INLINE_LABELS
        if is_field or heading:
            if section:
                save(section, SECTION_LABELS[section], '\n'.join(body))
                section, body = None, []
            if is_field:
                save(inline[1], INLINE_LABELS[inline[1]], inline[2] or '')
            elif line.startswith('## ') or line.startswith('##\t'):
                label = heading[1].strip()
                if label in SECTION_LABELS:
                    section = label
        elif section:
            body.append(line)
    if section:
        save(section, SECTION_LABELS[section], '\n'.join(body))

    for label, key in (METADATA_LABELS | REVIEW_SECTIONS | EVIDENCE_FIELDS).items():
        if key in REQUIRED_FIELDS and key not in fields:
            raise ValueError(f'{number}: expected one {label} field')
        fields.setdefault(key, '')
    fields['relevance'] = fields['limitations']
    if fields['priority'] not in PRIORITIES:
        raise ValueError(f'{number}: invalid reading priority')
    if bool(fields['burmeseKind']) != bool(fields['burmeseEvidence']):
        raise ValueError(f'{number}: Burmese evidence needs both kind and description')
    return fields


def read_review(record):
    number = record['id']
    relative = f'reviews/{number}.md'
    if record['review'] != relative:
        raise ValueError(f'{number}: review must be {relative}')
    path = ROOT / relative
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError(f'{number}: review must be a regular source file')
    text = path.read_text(encoding='utf-8')
    if not text.startswith(f'# {number} · {record["title"]}\n'):
        raise ValueError(f'{number}: review title differs from metadata')
    if PRIVATE_PATH.search(text):
        raise ValueError(f'{number}: local information found in review')
    for key, label in LINK_LABELS.items():
        links = re.findall(r'\[' + label + r'\]\(([^)]+)\)', text)
        expected = [record[key]] if record[key] else []
        if links != expected:
            raise ValueError(f'{number}: {label} must match catalog field {key}')
    return parse_review(text, number)


def load_catalog():
    catalog = ROOT / 'data/papers.json'
    if catalog.is_symlink() or catalog.parent.is_symlink():
        raise ValueError('The catalog must be a regular source file')
    text = catalog.read_text(encoding='utf-8')
    records = json.loads(text)
    if not isinstance(records, list) or not records:
        raise ValueError('The catalog must be a nonempty list')
    if PRIVATE_PATH.search(text):
        raise ValueError('Local information found in catalog')

    ids, titles, entries = set(), set(), []
    for item in records:
        if not isinstance(item, dict) or set(item) != PUBLIC_FIELDS:
            raise ValueError(f'Unexpected metadata fields: {item!r}')
        if not all(isinstance(item[key], str) for key in PUBLIC_FIELDS - {'authors'}):
            raise ValueError(f'{item["id"]}: expected string metadata fields')
        if not isinstance(item['authors'], list) or not all(isinstance(a, str) for a in item['authors']):
            raise ValueError(f'{item["id"]}: authors must be a list of names')
        number, title = item['id'], item['title']
        normalized = re.sub(r'\W+', '', unicodedata.normalize('NFKC', title).casefold())
        if not re.fullmatch(r'R[0-9]{2,}', number) or number in ids:
            raise ValueError(f'Duplicate or invalid paper ID: {number}')
        if not normalized or normalized in titles:
            raise ValueError(f'Duplicate or invalid title: {title}')
        ids.add(number)
        titles.add(normalized)
        entries.append({
            'id': number, 'title': title, 'year': item['year'], 'venue': item['venue'],
            **read_review(item),
            'source': public_url(item['source_url']),
            'project': public_url(item['project_url']),
            'authors': item['authors'],
            'arxiv_id': item['arxiv_id'],
            'category': item['category'],
        })
    if {p.stem for p in (ROOT / 'reviews').glob('R*.md')} != ids:
        raise ValueError('Reviews and catalog IDs differ')
    return records, entries
