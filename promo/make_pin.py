#!/usr/bin/env python3
"""핀터레스트 핀(1000x1500) 생성. 사용: python3 make_pin.py 출력폴더  (PINS 목록만 수정)"""
import sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
A=Path(__file__).parent.parent/'shorts'/'oy_assets'
PINS={ # 파일: (배경, 큰 제목, 작은 설명)
 'hub':('2.jpg','SEOUL\nTRAVEL\nGUIDES','All our guides on one page'),
 'gimpo':('4.jpg','GIMPO\nAIRPORT\nTO SEOUL','Subway, AREX or bus'),
 'oliveyoung':('1.jpg','OLIVE\nYOUNG\nTOP 10','What global shoppers order'),
 'apps':('3.jpg','APPS TO\nINSTALL\nFOR SEOUL','Official and essential (2026)'),
 'airporthotels':('4.jpg','HOTELS NEAR\nINCHEON &\nGIMPO','Layovers and early flights')}
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
for k,(bg,title,sub) in PINS.items():
    im=ImageOps.fit(Image.open(A/bg).convert('RGB'),(1000,1500)).convert('RGBA')
    o=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(o)
    d.rounded_rectangle((60,720,940,1390),40,fill=(20,8,34,215))
    for i,t in enumerate(title.split('\n')): d.text((500,760+i*140),t,font=F(115),fill=(255,214,64),anchor='ma')
    d.text((500,1205),sub,font=F(44),fill='white',anchor='ma')
    d.text((500,1300),'seoulbylocals.blogspot.com',font=F(38),fill=(255,140,175),anchor='ma')
    d.text((500,1440),'AI-generated scene',font=F(26),fill=(255,255,255,230),anchor='ma',stroke_width=3,stroke_fill=(0,0,0,200))
    Image.alpha_composite(im,o).convert('RGB').save(out/f'{k}.jpg',quality=88)
