from pathlib import Path
import os,re,base64,html,zipfile,hashlib
os.chdir(Path(__file__).resolve().parent.parent)
def inline(x):
    x=html.escape(x)
    x=re.sub(r'\[([^]]+)\]\((https?://[^)]+)\)',r'<a href="\2">\1</a>',x)
    return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',x)
def render(name):
    out=[];table=False
    for line in (Path('report')/name).read_text(encoding='utf8').splitlines()+['']:
        if not line.startswith('|') and table: out.append('</table>');table=False
        if not line:continue
        if line.startswith('|'):
            if re.match(r'^\|[- :|]+$',line): continue
            tag='td' if table else 'th'
            if not table:out.append('<table>');table=True
            out.append('<tr>'+''.join(f'<{tag}>{inline(s.strip())}</{tag}>' for s in line.strip('|').split('|'))+'</tr>')
        elif line.startswith('!['):
            title,path=re.match(r'!\[(.+?)\]\((.+)\)',line).groups()
            data=base64.b64encode((Path('report')/path).read_bytes()).decode()
            out.append(f'<figure><img src="data:image/svg+xml;base64,{data}" alt="{title}"><figcaption>{title}</figcaption></figure>')
        elif line.startswith('#'):
            h=len(line)-len(line.lstrip('#'))
            out.append(f'<h{h}>{inline(line[h:])}</h{h}>')
        else:out.append('<p>'+inline(line)+'</p>')
    return '\n'.join(out)
start="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>RQ1 · UK renewable power</title><style>
body{max-width:940px;margin:3em auto;padding:0 5%;font:16px/1.8 "Segoe UI","Microsoft YaHei",sans-serif;color:#19344b}h1{font-size:1.85em;line-height:1.45;border-top:4px solid #08777e;padding-top:.6em}h2{font-size:1.35em;color:#006c76;margin-top:1.7em}a{color:#006b94}nav{font-weight:600;letter-spacing:1px}nav a{margin-right:25px}figure{margin:22px 0}img{display:block;width:100%}figcaption{color:#376077;font-size:.9em}table{border-collapse:collapse;font-size:.93em;width:100%}td,th{padding:7px 9px;border-bottom:1px solid #cfdee3;text-align:left}th{background:#153d56;color:white}tr:nth-child(odd) td{background:#edf5f7}section{margin:42px 0}#en{font-family:Georgia,serif}p{overflow-wrap:anywhere}@media print{section{break-before:page}table,figure{break-inside:avoid}h2{break-after:avoid}nav{display:none}body{font-size:11pt}th{color:#173c4d}}</style><body><nav>BENV0093　/　RQ1　　<a href="#cn">空间分析</a><a href="#en">English draft</a><a href="#refs">文献与数据核验</a></nav>"""
s=start+''.join('<section id="'+i+'">'+render(n)+'</section>' for i,n in [('cn','RQ1_CN.md'),('en','RQ1_EN.md'),('refs','Evidence_CN.md')])+'</body></html>'
assert s.count('<figure>')==4 and s.count('<table>')==s.count('</table>') and '65.8%' in s
Path('RQ1.html').write_text(s,encoding='utf8')
paths=[Path('RQ1.html'),Path('README.md'),Path('reproduce.ps1'),Path('checks/versions.txt'),Path('checks/validation.txt'),Path('checks/cross_check.txt')]
for name in ['data','figures','code','report','tables','gis']:
    paths.extend(sorted(p for p in Path(name).iterdir() if p.is_file()))
manifest=Path('checks/SHA256SUMS.txt')
manifest.write_text('\n'.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.as_posix() for p in paths),encoding='utf8')
paths.append(manifest)
with zipfile.ZipFile('RQ1_full.zip','w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
    for p in paths:z.write(p)
with zipfile.ZipFile('RQ1_full.zip') as z:
    assert z.testzip() is None and len(z.namelist())==len(paths)
print('PASS',len(paths),'files. Report chars',len(s),'ZIP bytes',Path('RQ1_full.zip').stat().st_size)

