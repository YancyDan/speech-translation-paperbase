"""Shared, PDF-independent public catalog validation."""
from pathlib import Path
from urllib.parse import urlsplit
import json, re, unicodedata

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {'阅读优先级': 'priority', '专题': 'group', '研究问题与动机': 'motivation', '具体方法': 'method', '实验设计与主要结论': 'result', '局限与项目启发': 'relevance'}
PUBLIC_FIELDS = {'id','title','authors','year','venue','source_url','project_url','category','arxiv_id','review'}
PRIVATE_PATH = re.compile(r'(?:file://|/Users/[^/\s]+|(?<![A-Za-z0-9])[A-Za-z]:[\\/]|100\.(?:75|116)\.)')

def public_url(value):
    if not value: return ''
    parsed = urlsplit(value)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.hostname in {'localhost','127.0.0.1'}:
        raise ValueError('Only public HTTPS source/project URLs are supported')
    return value

def load_catalog():
    records = json.loads((ROOT/'data/papers.json').read_text(encoding='utf-8'))
    if not isinstance(records,list) or not records: raise ValueError('The catalog must be a nonempty list')
    ids, titles, entries = set(), set(), []
    for item in records:
        if set(item) != PUBLIC_FIELDS: raise ValueError(f'Unexpected metadata fields for {item.get("id")}')
        number, title = item['id'], item['title']
        normalized = re.sub(r'\W+', '', unicodedata.normalize('NFKC',title).casefold())
        if not re.fullmatch(r'R\d{2,}',number) or number in ids or normalized in titles: raise ValueError('Duplicate or invalid paper ID/title')
        ids.add(number); titles.add(normalized)
        if not isinstance(item['authors'],list) or not all(isinstance(a,str) for a in item['authors']): raise ValueError('authors must be a list of names')
        review = ROOT/item['review']
        if review.parent != ROOT/'reviews' or review.name != number+'.md': raise ValueError('Review paths must be reviews/Rxx.md')
        text = review.read_text(encoding='utf-8')
        if not text.startswith('# '+number+' · '+title+'\n'): raise ValueError(f'{number}: review title differs from metadata')
        if PRIVATE_PATH.search(text) or PRIVATE_PATH.search(json.dumps(item,ensure_ascii=False)): raise ValueError(f'{number}: local information found in public material')
        fields = {}
        for label, key in FIELDS.items():
            match = re.search(r'^\*\*'+re.escape(label)+r'\*\*\s+(.+)$',text,re.M)
            if not match: raise ValueError(f'{number}: missing {label}')
            fields[key] = match[1].strip()
        if fields['priority'] not in {'核心','优先','参考','背景','按需'}: raise ValueError(f'{number}: invalid reading priority')
        evidence = {}
        for label, key in [('缅语证据类型','burmeseKind'),('缅语证据','burmeseEvidence')]:
            match = re.search(r'^\*\*'+label+r'\*\*\s+(.+)$',text,re.M)
            evidence[key] = match[1].strip() if match else ''
        entries.append({'id':number,'title':title,'year':item['year'],'venue':item['venue'],**fields,**evidence,'source':public_url(item['source_url']),'project':public_url(item['project_url'])})
    for record, entry in zip(records, entries):
        entry['authors'] = record['authors']
    if {p.stem for p in (ROOT/'reviews').glob('R*.md')} != ids: raise ValueError('Reviews and catalog IDs differ')
    return records, entries
