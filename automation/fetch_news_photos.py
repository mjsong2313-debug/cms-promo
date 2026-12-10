#!/usr/bin/env python3
"""공공누리 보도사진 내려받기. assets/news/<날짜>/photos.txt 의 '파일이름 URL' 줄을 받아 같은 폴더에 JPG 로 저장.
정부·지자체(*.go.kr, korea.kr) 주소만 받는다. 이용 허락 확인은 목록에 넣기 전에 한다."""
import glob,io,os,re,sys,urllib.parse,urllib.request
from PIL import Image,ImageOps
fail=0
for lst in glob.glob('assets/news/*/photos.txt'):
    d=os.path.dirname(lst)
    for line in open(lst,encoding='utf8'):
        p=line.split(None,1)
        if len(p)!=2 or line.startswith('#'): continue
        name,url=p[0],p[1].strip()
        out=f'{d}/{name}.jpg'
        if not re.fullmatch(r'[A-Za-z0-9_-]+',name) or os.path.exists(out): continue
        u=urllib.parse.urlsplit(url); host=u.hostname or ''
        if not (host=='korea.kr' or host.endswith(('.korea.kr','.go.kr'))): print('거부',url); fail+=1; continue
        try:
            q=urllib.parse.quote(url,safe=':/?&=%#')
            raw=urllib.request.urlopen(urllib.request.Request(q,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read(30_000_000)
            im=ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB'); im.save(out,quality=92)
            print('OK',out,im.size)
        except Exception as e: print('실패',name,e); fail+=1
sys.exit(1 if fail else 0)
