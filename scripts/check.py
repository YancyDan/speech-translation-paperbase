"""Validate public source, optional local PDF integrity, and deployment contents."""
import argparse, csv, hashlib, json, re, subprocess
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from common import ROOT, PRIVATE_PATH, load_catalog

def check(local_pdfs=False, dist=False):
    records,entries=load_catalog()
    for folder in ('data','reviews','web'):
        for p in (ROOT/folder).rglob('*'):
            if not p.is_file(): continue
            if p.suffix.lower()=='.pdf':raise ValueError('PDF found in public source')
            if PRIVATE_PATH.search(p.read_text(encoding='utf-8')):raise ValueError('Private path found: '+p.relative_to(ROOT).as_posix())
    if (ROOT/'.git').exists():
        tracked=subprocess.check_output(['git','ls-files','--cached','-z'],cwd=ROOT).decode().split('\0')
        for name in filter(None,tracked):
            if name.startswith(('local/','dist/')) or name.lower().endswith(('.pdf','.pem','.key','.zip','.tar')) or '/.env' in '/'+name:raise ValueError('Forbidden tracked file: '+name)
    if local_pdfs:
        index=json.loads((ROOT/'local/pdf-index.json').read_text(encoding='utf-8'))
        if {r['id'] for r in index}!={r['id'] for r in records}:raise ValueError('Local PDF index differs from catalog')
        for row in index:
            p=ROOT/'local'/row['path']
            if p.parent!=ROOT/'local/papers' or not p.is_file():raise ValueError('Missing local PDF for '+row['id'])
            if hashlib.sha256(p.read_bytes()).hexdigest()!=row['sha256']:raise ValueError('PDF hash mismatch for '+row['id'])
        print(f'Local-only PDF hashes verified: {len(index)}')
    if dist:
        output=ROOT/'dist'
        page=(output/'index.html').read_text(encoding='utf-8')
        items=json.loads(re.search(r'id="paper-data">(.*?)</script>',page,re.S)[1])
        if len(items)!=len(entries) or any('pdf' in e for e in items):raise ValueError('Invalid public embedded catalog')
        class Links(HTMLParser):
            def handle_starttag(self,tag,attrs):
                for k,v in attrs:
                    if k not in {'href','src'} or not v:continue
                    u=urlsplit(v)
                    if u.scheme:
                        if u.scheme!='https':raise ValueError('Non-public URL in deployment')
                    elif u.path:
                        if u.path.startswith('/') or not (output/unquote(u.path)).is_file():raise ValueError('Broken or root-relative deployment link: '+v)
        parser=Links()
        for p in output.rglob('*'):
            if p.is_symlink() or p.suffix.lower()=='.pdf':raise ValueError('Forbidden deployment file')
            if p.is_file():
                text=p.read_text(encoding='utf-8-sig')
                if PRIVATE_PATH.search(text):raise ValueError('Local information in deployment')
                if p.suffix=='.html':parser.feed(text)
        with (output/'master_table.csv').open(encoding='utf-8-sig',newline='') as f:
            if len(list(csv.DictReader(f)))!=len(entries):raise ValueError('CSV row count mismatch')
        print('Deployment whitelist, relative links, HTML catalog and CSV verified')
    print(f'Public catalog valid: {len(entries)} reviews; {sum(bool(e["burmeseKind"]) for e in entries)} Burmese-evidence entries')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--local-pdfs',action='store_true');p.add_argument('--dist',action='store_true');args=p.parse_args()
    check(local_pdfs=args.local_pdfs,dist=args.dist)
