#!/usr/bin/env python3
"""수치 그래픽(news_card.py)을 쓴 기사를 두 신문에서 삭제. --apply 없으면 목록만."""
import glob,json,os,re,sys
from PIL import Image
def graphic(path):
    try: im=Image.open(path).convert('RGB')
    except Exception: return False
    w,h=im.size
    if (w,h)!=(960,540): return False
    near=lambda p,c:all(abs(a-b)<14 for a,b in zip(im.getpixel(p),c))
    return near((20,300),(15,39,71)) and near((480,5),(242,177,52))
G={p for p in glob.glob('assets/news/*/*.jpg') if graphic(p)}
def main_image(s):
    m=re.search(r'<figure[^>]*>.*?</figure>',s,re.S) or re.search(r'<meta property="og:image"[^>]*>',s)
    x=m and re.search(r'assets/news/\d+/[^"?]+\.jpg',m[0])
    return x[0] if x else None
dead={}
for site,pat,pre in (('songan-demo','article/*.html','article/'),('hangyeol-demo','a_*.html','')):
    dead[site]=[pre+os.path.basename(f) for f in glob.glob(f'{site}/{pat}') if main_image(open(f,encoding='utf8').read()) in G]
    print(site,len(dead[site]),'건')
if '--apply' not in sys.argv: sys.exit()
for site,d in dead.items():
    names=[os.path.basename(x) for x in d]
    if not names: continue
    stems='|'.join(re.escape(n[:-5]) for n in names)
    lead=r'(?:\.\./)*(?:article/)' if site=='songan-demo' else r''
    hit=re.compile((r'article/(?:%s)(?:\.html)?(?=["\'?#<\\ ]|$)' if site=='songan-demo' else r'(?<![\w-])(?:%s)(?:\.html)?(?=["\'?#<\\ ]|$)')%stems)
    for f in d: os.remove(f'{site}/{f}')
    for f in glob.glob(site+'/**/*',recursive=True):
        if not f.endswith(('.html','.xml','.json')): continue
        s=open(f,encoding='utf8').read()
        if not hit.search(s): continue
        o=s
        if f.endswith('.json'):
            j=json.loads(s)
            if isinstance(j,list): s=json.dumps([x for x in j if not hit.search(json.dumps(x,ensure_ascii=False))],ensure_ascii=False,separators=(',',':'))
        else:
            tags=('url','item') if f.endswith('.xml') else ('article','li')
            for t in tags:
                s=re.sub(r'<%s\b[^>]*>(?:(?!<%s\b).)*?</%s>\n?'%(t,t,t),lambda m:'' if hit.search(m[0]) else m[0],s,flags=re.S)
            s=re.sub(r'<a\b[^>]*>(?:(?!<a\b).)*?</a>',lambda m:'' if hit.search(m[0]) else m[0],s,flags=re.S)
        if s!=o: open(f,'w',encoding='utf8').write(s)
    left=[f for f in glob.glob(site+'/**/*',recursive=True) if f.endswith(('.html','.xml','.json')) and hit.search(open(f,encoding='utf8').read())]
    print(site,'남은 참조',len(left),left[:8])
