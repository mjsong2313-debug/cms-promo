import subprocess,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import os
U=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','photos','bn_%d.jpg')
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
segs.append((card(photo_bg(2),'BUSAN\'S HAENYEO VILLAGE','Yeongdo island',tag='Female sea divers'),1.4))
c=Image.new('RGB',(W,H),'#0b0b0b');d=ImageDraw.Draw(c);y=text(d,'1. Busan Station',420,96,P);y=text(d,'Green Line City Tour bus',y+30,70);text(d,'Runs Wed-Sun. Check the official schedule',y+40,50,Y);segs.append((c,1.8))
c=Image.new('RGB',(W,H),'#0b0b0b');d=ImageDraw.Draw(c);y=text(d,'THE STOPS',330,100,P);y=text(d,'Huinnyeoul Culture Village',y+40,64);y=text(d,'Sky Observatory',y+10,64);y=text(d,'Yeongdo Haenyeo Village',y+10,64,Y);text(d,'Taejongdae',y+10,64);segs.append((c,2.0))
segs.append((card(photo_bg(1),'Huinnyeoul Culture Village','Seaside alley walk',bottom='A seaside alley on Yeongdo island'),1.5))
c=Image.new('RGB',(W,H),'#0b0b0b');d=ImageDraw.Draw(c);y=text(d,'HAENYEO VILLAGE',400,100,P);y=text(d,'1F of the Haenyeo Culture Exhibition Hall',y+30,62);text(d,'Seafood market + street food',y+30,66,Y);segs.append((c,2.0))
c=Image.new('RGB',(W,H),'#0b0b0b');d=ImageDraw.Draw(c);y=text(d,'INSIDE THE HALL',420,100,P);y=text(d,'Hear the sumbi, a haenyeo\'s breath after a dive',y+30,62);text(d,'Try a VR dive',y+30,66,Y);segs.append((c,2.0))
segs.append((card(photo_bg(3),'THEN TAEJONGDAE','8 min drive from the hall',bottom='Free entry. Check access and hours before you go'),1.8))
c=Image.new('RGB',(W,H),'#0b0b0b');d=ImageDraw.Draw(c);y=text(d,'SAVE THIS',360,100,P);y=text(d,'Yeongdo Haenyeo Culture Exhibition Hall (1F)',y+40,62);y=text(d,'65-5 Dongsam-dong, Yeongdo-gu, Busan',y+20,56);y=text(d,'Check hours on your map app',y+40,56,Y);text(d,'Follow @seoulbylocals',y+30,66);text(d,'Info: Visit Korea, Busan City Tour. Photos: Choi2451 (CC0), Cheolsoo87 (CC BY-SA 4.0)',1690,32,'white',3);segs.append((c,2.4))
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
