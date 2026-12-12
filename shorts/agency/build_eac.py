# Korea e-Arrival Card 글자카드 (무음). 출처: e-arrivalcard.go.kr 안내 (2026-12-12 확인)
# 실행: OUT=ready/eac_work python3 agency/build_eac.py
import os,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','photos','eac_%d.jpg')
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
W,H=1080,1920;P='#ff4d9d';Y='#ffd84d'
def text(d,t,y,size,fill='white'):
    f=ImageFont.truetype(F,size)
    while d.textlength(t,font=f)>W-100: size-=2;f=ImageFont.truetype(F,size)
    d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=fill,stroke_width=5,stroke_fill='black');return y+int(size*1.3)
def bg(n):
    im=Image.open(R%n).convert('RGB');r=max(W/im.width,H/im.height)
    im=im.resize((int(im.width*r)+1,int(im.height*r)+1));x=(im.width-W)//2;y=(im.height-H)//2
    return ImageEnhance.Brightness(im.crop((x,y,x+W,y+H))).enhance(0.45)
def card(n,lines,y=520,foot='Photo: Incheon Airport'):
    b=bg(n);d=ImageDraw.Draw(b)
    for t,s,c in lines: y=text(d,t,y,s,c)+20
    text(d,foot,1620,34);return b
segs=[
(card(1,[('FLYING TO KOREA?',92,P),('Fill this in',84,'white'),('before you land',84,'white')]),1.8),
(card(2,[('e-Arrival Card',100,Y),('FREE and online',70,'white'),('No paper arrival card',60,'white'),('if you submit it',60,'white')]),2.2),
(card(3,[('WHEN?',96,P),('From 3 days before arrival',62,'white'),('(Korea time)',54,'white')]),2.0),
(card(1,[('VALID FOR',80,'white'),('72 HOURS',130,Y),('after you submit',62,'white')]),1.8),
(card(2,[('VALID K-ETA?',90,P),('You can skip it',70,'white'),('Entering on a visa?',54,Y),('Then file it',54,Y)]),2.2),
(card(3,[('OFFICIAL SITE',80,P),('www.e-arrivalcard.go.kr',64,Y),('Watch out for fake sites',54,'white')]),2.2),
(card(1,[('SAVE THIS',96,Y),('Follow @seoulbylocals',62,'white'),('Rules can change. Check first.',48,'white')],
  foot='Info: e-arrivalcard.go.kr (checked Dec 12, 2026)'),2.0),
]
d=ImageDraw.Draw(segs[-1][0]);text(d,'Photos: Arne Müseler (CC BY-SA 3.0 DE),',1690,28);text(d,'Wikimedia Commons user (CC BY 4.0)',1730,28)
os.chdir(os.environ.get('OUT','.'));os.makedirs('seg',exist_ok=True)
with open('list.txt','w') as lst:
    for i,(im,t) in enumerate(segs):
        im.save(f'seg/{i}.png');n=int(t*30)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-i',f'seg/{i}.png','-vf',f"zoompan=z='1+0.04*on/{n}':d={n}:s=1080x1920:fps=30,format=yuv420p",'-t',str(t),'-c:v','libx264','-preset','veryfast','-crf','23',f'seg/{i}.mp4'],check=True)
        lst.write(f"file 'seg/{i}.mp4'\n")
subprocess.run('ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -an -c copy ../eac_tt.mp4',shell=True,check=True)
