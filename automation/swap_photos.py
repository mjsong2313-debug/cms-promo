#!/usr/bin/env python3
"""그래픽을 실사진으로 교체. 사용: swap_photos.py 지도.json  [{"date","old","new","credit","caption","alt","site"}]"""
import glob,html,json,re,sys
for m in json.load(open(sys.argv[1],encoding='utf8')):
    old=f"assets/news/{m['date']}/{m['old']}.jpg"; new=f"assets/news/{m['date']}/{m['new']}.jpg"
    for f in glob.glob(m['site']+'/**/*',recursive=True):
        if not f.endswith(('.html','.json','.xml','.js')): continue
        s=open(f,encoding='utf8').read()
        if old not in s: continue
        def fig(x):
            if old not in x[0]: return x[0]
            y=re.sub(r'alt="[^"]*"',lambda _:f'alt="{html.escape(m["alt"])}"',x[0])
            return re.sub(r'<figcaption>.*?</figcaption>',lambda _:f'<figcaption>{html.escape(m["caption"])} / 사진={html.escape(m["credit"])}</figcaption>',y)
        s=re.sub(r'<figure[^>]*>.*?</figure>',fig,s,flags=re.S).replace(old,new)
        open(f,'w',encoding='utf8').write(s); print('교체',f)
