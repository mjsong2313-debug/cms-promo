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

# --- 글자 전용 핀(사진 없음, 12/25 추가): 파일: (큰 제목, 작은 설명) ---
TEXT_PINS={
 'sunrise2027':('NEW YEAR\nSUNRISE\nIN SEOUL','15 official spots, free\nJan 1, 2027'),
 'curamen':('CU RAMEN\nLIBRARY\nIN SEOUL','7 first-timer mistakes\nto avoid'),
 'seven11':('7-ELEVEN\nIN KOREA\n7 MISTAKES','First-timer guide\nIce-cup hack, T-money'),
 'gs25':('GS25\nIN KOREA\n7 MISTAKES','First-timer guide\nExchange kiosks, payment'),
 'jejuwinter':('JEJU IN\nWINTER\n7 TRAPS','Dec 2026 - Feb 2027\nHallasan, ferries, car'),
 'gyeongju':('GYEONGJU\nKTX: 10 KM\nFROM TOWN','7 first-timer traps\nBus, free temples, tombs'),
 'gwanghwamunmarket':('SEOUL\nWINTER\nMARKET','Gwanghwamun, ends Jan 10\nOpens 5:30 PM daily'),
 'nopo':('6 SEOUL\nNOPO SINCE\n1904','Closed days and hours\nto check before you go'),
 'koreagrandsale':('KOREA\nGRAND SALE\n2027','Dec 23 - Feb 13 (53 days)\nCoupons, tax refund tips'),
 'culinarywars':('CULINARY\nCLASS WARS\nSEASON 3','Premieres Jan 5, 2027\n6 booking mistakes to avoid'),
 'hwacheon':('HWACHEON\nICE FISHING\nIN 2027','Jan 9 - Jan 31, 2027\nBooking opens Dec 31, 3 PM'),
 'jagalchi':('JAGALCHI\nMARKET\nBUSAN','Two floors, two bills\n7 things to ask first'),
 'seollal2027':('SEOLLAL\n2027 IN\nSEOUL','Holiday Feb 6 - Feb 9, 2027\nWhat closes, what opens'),
 'lanternwalk':('SEOUL\nLANTERN\nWALK','Free evening loop, 3 stops\nLights to Jan 10 and Jan 31')}
FB=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
for k,(title,sub) in TEXT_PINS.items():
    im=Image.new('RGB',(1000,1500),(15,27,56)); d=ImageDraw.Draw(im)
    d.text((80,110),'SEOUL BY LOCALS',font=FB(34),fill=(214,80,80))
    d.rectangle((80,165,200,170),fill=(214,80,80))
    for i,t in enumerate(title.split('\n')): d.text((80,260+i*150),t,font=FB(122),fill='white')
    for i,t in enumerate(sub.split('\n')): d.text((80,760+i*64),t,font=FB(46),fill=(190,205,230))
    d.polygon([(0,1500),(0,1180),(260,1010),(480,1150),(700,930),(1000,1190),(1000,1500)],fill=(30,58,110))
    d.text((80,1380),'Checked and dated | 2026',font=FB(30),fill=(200,215,240))
    d.text((80,1430),'seoulbylocals.blogspot.com',font=FB(30),fill=(200,215,240))
    im.save(out/f'{k}.jpg',quality=90)
