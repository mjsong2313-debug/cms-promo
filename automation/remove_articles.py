#!/usr/bin/env python3
"""지정한 기사를 삭제하고 목록·사이트맵의 참조를 지운다. 사용: remove_articles.py songan-demo/article/1.html hangyeol-demo/a_x.html ..."""
import glob,json,os,re,sys
dead={}
for p in sys.argv[1:]:
    site,f=p.split('/',1); dead.setdefault(site,[]).append(f)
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
