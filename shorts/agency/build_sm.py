import subprocess,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import os
U=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','photos','sm_%d.jpg')
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
W,H=1080,1920
def font(s):return ImageFont.truetype(F,s)
def wrap(d,t,f,maxw):
    out=[];cur=''
    for w in t.split():
        if d.textlength((cur+' '+w).strip(),font=f)<=maxw:cur=(cur+' '+w).strip()
        else:out.append(cur);cur=w
    out.append(cur);return out
def text(d,t,y,size,fill='white',stroke=6):
    f=font(size)
    for l in wrap(d,t,f,W-120):
        w=d.textlength(l,font=f);d.text(((W-w)/2,y),l,font=f,fill=fill,stroke_width=stroke,stroke_fill='black');y+=int(size*1.2)
    return y
def photo_bg(n,crop=None):
    im=Image.open(U%n).convert('RGB')
    if crop:im=im.crop(crop)
    bg=im.resize((W,H)).filter(ImageFilter.GaussianBlur(30))
    r=min(W/im.width,1.0*H*0.62/im.height) if im.width>im.height else H*0.78/im.height
    if im.width>im.height:r=W/im.width
    else:r=min(W/im.width,H*0.78/im.height)
    s=im.resize((int(im.width*r),int(im.height*r)))
    bg.paste(s,((W-s.width)//2,(H-s.height)//2));return bg
def card(bg,top,sub=None,tag=None,bottom=None):
    d=ImageDraw.Draw(bg)
    y=text(d,top,170,92)
    if sub:text(d,sub,y+10,56,'#ffd84d')
    if tag:
        f=font(40);d.rounded_rectangle((60,1740,60+d.textlength(tag,font=f)+40,1810),12,fill=(0,0,0,200),outline='#ff4d6d',width=4);d.text((80,1750),tag,font=f,fill='white')
    if bottom:text(d,bottom,1560,50,'white',4)
    return bg
def solid(c1):return Image.new('RGB',(W,H),c1)
segs=[]
P='#ff4d9d';Y='#ffd84d'
segs.append((card(photo_bg(3),'YOU CAN GO INSIDE','aespa & NCT agency: SM'),1.3))
segs.append((card(photo_bg(4),'1. Suin-Bundang Line','SEOUL FOREST STATION'),1.3))
segs.append((card(photo_bg(1),'2. Official guide:','EXIT 5',bottom='Photo shows Exit 1. Follow the signs to Exit 5'),1.4))
segs.append((card(photo_bg(3),'Station signs also say','D TOWER = EXIT 4',bottom='SM is at 83-21 Wangsimni-ro. Check your map app'),1.6))
c=Image.new('RGB',(W,H),'#0b0b0b');d=ImageDraw.Draw(c);y=text(d,'GO DOWN TO',480,100);y=text(d,'B1',y+10,260,P);text(d,'KWANGYA@SEOUL, SM store',y+30,66,Y);segs.append((c,1.4))
c=Image.new('RGB',(W,H),'#0b0b0b');d=ImageDraw.Draw(c);y=text(d,'FREE ENTRY',460,120,P);y=text(d,'10:30 - 20:00 daily',y+30,84);text(d,'Closed on Lunar New Year and Chuseok',y+30,56,Y);segs.append((c,1.8))
c=Image.new('RGB',(W,H),'#0b0b0b');d=ImageDraw.Draw(c);y=text(d,'SAVE THIS',380,100,P);y=text(d,'83-21 Wangsimni-ro, Seongdong-gu, Seoul (B1)',y+40,70);y=text(d,'Which agency next?',y+80,72,Y);text(d,'Follow @seoulbylocals',y+20,66);text(d,'Info: Visit Seoul. Photos: LERK, CartoonChess (CC BY-SA 4.0)',1690,34,'white',3);segs.append((c,2.2))
os.chdir(os.environ.get('OUT','.'))
os.makedirs('seg',exist_ok=True)
lst=open('list.txt','w')
for i,(im,t) in enumerate(segs):
    p=f'seg/{i}.png';im.save(p)
    o=f'seg/{i}.mp4';n=int(t*30)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-i',p,'-vf',f"zoompan=z='1+0.06*on/{n}':d={n}:s=1080x1920:fps=30,format=yuv420p",'-t',str(t),'-c:v','libx264','-preset','veryfast','-crf','20',o],check=True)
    lst.write(f"file '{o}'\n")
lst.close()
subprocess.run('ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy silent.mp4',shell=True,check=True)
print(subprocess.run('ffprobe -v error -show_entries format=duration -of csv=p=0 silent.mp4',shell=True,capture_output=True,text=True).stdout)
