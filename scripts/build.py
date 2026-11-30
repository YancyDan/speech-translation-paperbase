"""Build the public website from the catalog and reviews."""
from pathlib import Path
import csv, html, io, json
from common import ROOT, load_catalog

def build():
    records, entries = load_catalog()
    output = ROOT/'dist'
    if output.is_symlink(): raise ValueError('Refusing a linked output directory')
    output.mkdir(exist_ok=True)
    (output/'assets').mkdir(exist_ok=True)
    (output/'data').mkdir(exist_ok=True)
    template = (ROOT/'web/index.html').read_text(encoding='utf-8')
    if template.count('{{PAPER_DATA}}') != 1: raise ValueError('Missing unique catalog placeholder')
    payload = json.dumps(entries,ensure_ascii=False,indent=2).replace('<',r'\u003c')
    (output/'index.html').write_text(template.replace('{{PAPER_DATA}}',payload),encoding='utf-8')
    for name in ('style.css','app.js'):
        (output/'assets'/name).write_bytes((ROOT/'web/assets'/name).read_bytes())
    (output/'data/papers.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    table = io.StringIO(newline='')
    columns = ['id','title','authors','year','venue','category','topic','priority','source_url','project_url']
    writer = csv.DictWriter(table,fieldnames=columns); writer.writeheader()
    by_id = {r['id']:r for r in records}
    for entry in entries:
        record = by_id[entry['id']]
        writer.writerow({'id':entry['id'],'title':entry['title'],'authors':'; '.join(record['authors']),'year':entry['year'],'venue':entry['venue'],'category':record['category'],'topic':entry['group'],'priority':entry['priority'],'source_url':entry['source'],'project_url':entry['project']})
    (output/'master_table.csv').write_text('\ufeff'+table.getvalue(),encoding='utf-8',newline='')
    def document(title,body):
        return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+html.escape(title)+' · PaperBase</title><link rel="stylesheet" href="assets/style.css"><body><main class="shell document"><p><a href="index.html">返回文献库</a></p><h1>'+html.escape(title)+'</h1>'+body+'</main></body></html>'
    sections=[]
    for e in entries:
        section='<article id="'+e['id']+'"><h2>'+html.escape(e['id']+' · '+e['title'])+'</h2><p>'+html.escape(e['year']+' · '+e['venue']+' · '+e['priority'])+'</p><p><a href="'+html.escape(e['source'],quote=True)+'" target="_blank" rel="noopener">论文原文</a></p>'
        for label,key in [('研究问题与动机','motivation'),('具体方法','method'),('实验设计与主要结论','result'),('局限与项目启发','relevance')]:
            section+='<h3>'+label+'</h3><p>'+html.escape(e[key])+'</p>'
        sections.append(section+'</article>')
    (output/'reading-guide.html').write_text(document('逐篇文献分析',''.join(sections)),encoding='utf-8')
    count=sum(r['category']=='Low_Resource_Speech_Translation' for r in records)
    about=f'<p>收录 {len(records)} 篇文献，其中 {count} 篇关注低资源语音翻译，其余为语音模型背景与诊断研究。研究语种侧重中文、英语和缅甸语。</p><h2>阅读方式</h2><p>按主题、阅读优先级或缅甸语证据筛选。各条目分别记录问题、方法、实验结论与局限；数值和页码以对应论文版本为准。</p><h2>原文与维护</h2><p>通过条目的论文原文和代码入口访问官方来源；本站不托管源 PDF。内容由维护者持续整理。</p><p><a href="https://github.com/YancyDan/speech-translation-paperbase">GitHub 仓库</a> · <a href="master_table.csv">下载文献总表</a></p>'
    (output/'about.html').write_text(document('关于文献库',about),encoding='utf-8')
    (output/'.nojekyll').write_text('',encoding='utf-8')
    expected={'index.html','assets/style.css','assets/app.js','data/papers.json','master_table.csv','reading-guide.html','about.html','.nojekyll'}
    for metadata in output.rglob('.DS_Store'):
        metadata.unlink()
    actual={p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file()}
    if actual!=expected: raise ValueError('Unexpected deployment files: '+str(actual-expected))
    print(f'Built {len(entries)} public reviews and {len(expected)} deployment files; no PDF dependency.')

if __name__=='__main__': build()
