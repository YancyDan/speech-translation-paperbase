"""Build the public website from the catalog and reviews."""
import csv
import html
import io
import json
import os
import re
import tempfile
from common import METADATA_LABELS, PRIORITIES, ROOT, REVIEW_SECTIONS, load_catalog

DIST = ROOT / 'dist'


def inline_markup(text):
    return re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', html.escape(text))


def review_markup(text):
    blocks = []
    lines = []
    tag = None

    def flush():
        if tag == 'ul':
            blocks.append('<ul>' + ''.join(f'<li>{inline_markup(line)}</li>' for line in lines) + '</ul>')
        elif tag == 'p':
            blocks.append(f'<p>{inline_markup(" ".join(lines))}</p>')
        lines.clear()

    for raw in text.splitlines():
        line = raw.strip()
        next_tag = None if not line else 'ul' if line.startswith('- ') else 'p'
        if next_tag != tag:
            flush()
            tag = next_tag
        if tag:
            lines.append(line[2:] if tag == 'ul' else line)
    flush()
    return ''.join(blocks)


def render_site(records, entries, research_link=None):
    template = (ROOT / 'web/index.html').read_text(encoding='utf-8')
    payload = json.dumps(entries, ensure_ascii=False, indent=2).replace('<', r'\u003c')
    about = '<a href="about.html">关于</a>'
    if research_link:
        about = f'<a href="{html.escape(research_link, quote=True)}">研究手记</a>'
    sections = '\n      '.join(
        f'<section class="chapter" data-field="{key}"><h3>{html.escape(label)}</h3><div></div></section>'
        for label, key in REVIEW_SECTIONS.items()
    )
    slots = {
        '{{ABOUT_LINK}}': about,
        '{{PRIORITIES}}': html.escape(json.dumps(PRIORITIES, ensure_ascii=False), quote=True),
        '{{REVIEW_SECTIONS}}': sections,
        '{{PAPER_DATA}}': payload,
    }
    for slot in slots:
        if template.count(slot) != 1:
            raise ValueError(f'Reader template requires exactly one {slot}')
    page = re.sub(r'\{\{[A-Z_]+\}\}', lambda match: slots[match[0]], template)
    files = {
        'index.html': page.encode(),
        'assets/style.css': (ROOT / 'web/assets/style.css').read_bytes(),
        'assets/app.js': (ROOT / 'web/assets/app.js').read_bytes(),
        'data/papers.json': (json.dumps(records, ensure_ascii=False, indent=2) + '\n').encode(),
    }
    table = io.StringIO(newline='')
    columns = ['id','title','authors','year','venue','category','topic','priority','source_url','project_url']
    writer = csv.DictWriter(table,fieldnames=columns); writer.writeheader()
    by_id = {r['id']:r for r in records}
    for entry in entries:
        record = by_id[entry['id']]
        writer.writerow({'id':entry['id'],'title':entry['title'],'authors':'; '.join(record['authors']),'year':entry['year'],'venue':entry['venue'],'category':record['category'],'topic':entry['group'],'priority':entry['priority'],'source_url':entry['source'],'project_url':entry['project']})
    files['master_table.csv'] = ('\ufeff' + table.getvalue()).encode()
    def document(title,body):
        return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+html.escape(title)+' · PaperBase</title><link rel="stylesheet" href="assets/style.css"><body><main class="shell document"><p><a href="index.html">返回文献库</a></p><h1>'+html.escape(title)+'</h1>'+body+'</main></body></html>'
    sections=[]
    for e in entries:
        title = html.escape(e['id'] + ' · ' + e['title'])
        meta = html.escape(' · '.join((e['year'], e['venue'], e['priority'])))
        section = f'<article id="{e["id"]}"><h2>{title}</h2><p>{meta}</p>'
        if e['source']:
            source = html.escape(e['source'], quote=True)
            section += f'<p><a href="{source}" target="_blank" rel="noopener">论文原文</a></p>'
        for label, key in (METADATA_LABELS | REVIEW_SECTIONS).items():
            if key not in {'priority', 'group'} and e[key]:
                section += f'<h3>{html.escape(label)}</h3>{review_markup(e[key])}'
        sections.append(section+'</article>')
    files['reading-guide.html'] = document('逐篇总览', ''.join(sections)).encode()
    about = (
        f'<p>语音大模型与语音翻译文献库（Speech LLM &amp; Speech Translation PaperBase）'
        f'收录 {len(records)} 篇文献。缅甸语专题收录在原文中提供缅甸语实验证据的论文。</p>'
        '<h2>阅读方式</h2><p>按专题、年份或阅读优先级查找论文。条目汇总研究问题、方法、实验和局限，'
        '数值和页码以对应论文版本为准。</p>'
        '<h2>原文与维护</h2><p>各条目提供官方原文链接，并在有代码或项目入口时显示相应链接。</p>'
        '<p><a href="https://github.com/YancyDan/speech-translation-paperbase">GitHub 仓库</a>'
        ' · <a href="master_table.csv">下载文献总表</a></p>'
    )
    files['about.html'] = document('关于文献库', about).encode()
    files['.nojekyll'] = b''
    return files


def write_site(output, files):
    if output.is_symlink():
        raise ValueError(f'Refusing a linked output directory: {output}')
    for name in files:
        path = output / name
        if path.is_symlink() or any(parent.is_symlink() for parent in path.parents
                                    if parent.is_relative_to(output)):
            raise ValueError(f'Refusing a linked output path: {path}')
    for name, data in files.items():
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            tmp_path = path.parent / os.path.basename(tmp.name)
            try:
                tmp.write(data)
                tmp.close()
                tmp_path.chmod(0o644)
                tmp_path.replace(path)
            finally:
                tmp_path.unlink(missing_ok=True)


def build():
    records, entries = load_catalog()
    files = render_site(records, entries)
    unexpected = [p for p in DIST.rglob('*')
                  if p.is_symlink() or (p.is_file() and
                     p.name != '.DS_Store' and p.relative_to(DIST).as_posix() not in files)]
    if unexpected:
        raise ValueError(f'Unexpected deployment files: {unexpected}')
    write_site(DIST, files)
    for metadata in DIST.rglob('.DS_Store'):
        metadata.unlink()
    print(f'Built {len(entries)} public reviews and {len(files)} deployment files.')


if __name__ == '__main__':
    build()
