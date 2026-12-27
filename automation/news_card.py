#!/usr/bin/env python3
raise SystemExit("그래픽 사용 금지(대표 12/27 지시): 기사에는 실사진만 씁니다. 사진이 없으면 올리지 않습니다.")
"""직접 쓴 기사용 그래픽(대표사진). 사용: news_card.py 출력.jpg 신문명 제목 '항목|값' ..."""
import sys
from PIL import Image,ImageDraw,ImageFont
out,paper,title,*rows=sys.argv[1:]
F=lambda s,w='Bold':ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc',s,index=1)
im=Image.new('RGB',(960,540),'#0f2747'); d=ImageDraw.Draw(im)
d.rectangle([0,0,960,12],fill='#f2b134'); d.text((56,48),title,font=F(46),fill='white')
for i,r in enumerate(rows):
    k,v=r.split('|'); y=145+i*112
    d.rounded_rectangle([56,y,904,y+96],14,fill='white'); d.text((84,y+30),k,font=F(28,'Regular'),fill='#334'); d.text((876,y+18),v,font=F(42),fill='#0f2747',anchor='ra')
d.text((904,500),paper+' 그래픽',font=F(20,'Regular'),fill='#b8c4d8',anchor='ra'); im.save(out,quality=90)
