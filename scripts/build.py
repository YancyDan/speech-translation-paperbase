"""Build the public website from the catalog and reviews."""
import csv
import html
import io
import json
import os
import tempfile
from common import PRIORITIES, ROOT, REVIEW_SECTIONS, load_catalog

DIST = ROOT / 'dist'


def render_site(records, entries, research_link=False):
    template = (ROOT / 'web/index.html').read_text(encoding='utf-8')
    payload = json.dumps(entries, ensure_ascii=False, indent=2).replace('<', r'\u003c')
    about = '<a href="research/README.md">研究手记</a>' if research_link else '<a href="about.html">关于文献库</a>'
    sections = '\n      '.join(
        f'<section class="chapter"><h3>{html.escape(label)}</h3><p data-field="{key}"></p></section>'
        for label, key in REVIEW_SECTIONS.items()
    )
    slots = {
        '{{ABOUT_LINK}}': about,
        '{{PRIORITIES}}': html.escape(json.dumps(PRIORITIES, ensure_ascii=False), quote=True),
        '{{REVIEW_SECTIONS}}': sections,
        '{{PAPER_DATA}}': payload,
    }
    for slot, value in slots.items():
        if template.count(slot) != 1:
            raise ValueError(f'Reader template requires exactly one {slot}')
        template = template.replace(slot, value)
    page = template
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
        section='<article id="'+e['id']+'"><h2>'+html.escape(e['id']+' · '+e['title'])+'</h2><p>'+html.escape(e['year']+' · '+e['venue']+' · '+e['priority'])+'</p><p><a href="'+html.escape(e['source'],quote=True)+'" target="_blank" rel="noopener">论文原文</a></p>'
        for label,key in REVIEW_SECTIONS.items():
            section+='<h3>'+label+'</h3><p>'+html.escape(e[key])+'</p>'
        sections.append(section+'</article>')
    files['reading-guide.html'] = document('逐篇文献分析', ''.join(sections)).encode()
    count=sum(r['category']=='Low_Resource_Speech_Translation' for r in records)
    about=f'<p>收录 {len(records)} 篇文献，其中 {count} 篇关注低资源语音翻译，其余为语音模型背景与诊断研究。研究语种侧重中文、英语和缅甸语。</p><h2>阅读方式</h2><p>按主题、阅读优先级或缅甸语证据筛选。各条目分别记录问题、方法、实验结论与局限；数值和页码以对应论文版本为准。</p><h2>原文与维护</h2><p>通过条目的论文原文和代码入口访问官方来源；本站不托管源 PDF。内容由维护者持续整理。</p><p><a href="https://github.com/YancyDan/speech-translation-paperbase">GitHub 仓库</a> · <a href="master_table.csv">下载文献总表</a></p>'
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
