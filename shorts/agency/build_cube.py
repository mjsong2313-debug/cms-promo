import subprocess,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import os
U=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','photos','cube_%d.jpg')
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
P='#ff4d9d';Y='#ffd84d';TAG='K-POP AGENCY GUIDE #7'
def dark():return Image.new('RGB',(W,H),'#0b0b0b')
def full(n):
    im=Image.open(U%n).convert('RGB');r=max(W/im.width,H/im.height)
    im=im.resize((int(im.width*r)+1,int(im.height*r)+1))
    x=im.width-W;y=(im.height-H)//2
    return im.crop((x,y,x+W,y+H))
# 1 hook: the real exit, full screen
b=full(1);d=ImageDraw.Draw(b);y=text(d,'5 MIN FROM THIS EXIT',190,76,Y,9);text(d,"i-dle's agency: CUBE",y+10,68,'white',7);segs.append((b,1.4))
segs.append((card(photo_bg(2),'1. Take LINE 2','SEONGSU STATION (211)',tag=TAG),1.3))
segs.append((card(photo_bg(1),'2. Leave by','EXIT 1',tag=TAG),1.3))
segs.append((card(photo_bg(4),'3. Walk about 5 minutes','Open your map app',tag=TAG,bottom='Station area photo, not the CUBE office'),1.3))
c=dark();d=ImageDraw.Draw(c);y=text(d,'COPY THIS',420,100,P);y=text(d,'83 Achasan-ro',y+50,86);y=text(d,'Seongdong-gu, Seoul',y+10,72);y=text(d,'CUBE ENTERTAINMENT',y+60,56,Y);text(d,'Source: Visit Seoul',y+60,44);segs.append((c,2.2))
c=dark();d=ImageDraw.Draw(c);y=text(d,'IT IS AN OFFICE',460,90,P);y=text(d,'Not a tour spot.',y+60,70);y=text(d,'View from outside.',y+20,70);text(d,'Do not block the entrance.',y+20,56);segs.append((c,1.6))
c=dark();d=ImageDraw.Draw(c);y=text(d,'SO FAR',250,100,P);y=text(d,'#1 HYBE  #2 JYP  #3 YG',y+40,60);y=text(d,'#4 SM  #5 STARSHIP',y+10,60);y=text(d,'#6 FNC  #7 CUBE',y+10,60);y=text(d,'Which group next?',y+90,80,Y);text(d,'Follow @seoulbylocals',y+30,66);text(d,'Info: Visit Seoul (check before you go). Photos: LERK (CC BY-SA 4.0), Crossmr (CC BY-SA 3.0), Wikimedia Commons',1620,34,'white',3);segs.append((c,2.2))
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
