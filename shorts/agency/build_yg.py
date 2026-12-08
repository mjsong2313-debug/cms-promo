import subprocess,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
U='/mnt/user-data/uploads/Downloads/yg_%d.jpg'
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
b=solid('#0b0b0b');d=ImageDraw.Draw(b);y=text(d,'HOW TO GET TO',520,100);y=text(d,"BLACKPINK'S AGENCY",y+10,84,'#ff4d9d');y=text(d,'YG',y+10,150,'#ff4d9d');text(d,'by subway',y+20,80);segs.append((b,1.3))
segs.append((card(photo_bg(4),'1. Take Subway','LINE 2 or LINE 6'),1.3))
segs.append((card(photo_bg(3),'2. Get off at','HAPJEONG STATION'),1.3))
segs.append((card(photo_bg(2),'3. Take','EXIT 8',bottom='Station entrance photo, follow the Exit 8 signs'),1.3))
segs.append((card(photo_bg(5),'4. Walk','ABOUT 540 m'),1.3))
segs.append((card(photo_bg(1),'YG Headquarters','Hapjeong, Mapo-gu',bottom='2012 photo of the older YG building. It looks different today'),1.6))
fc=solid('#0b0b0b');d=ImageDraw.Draw(fc);y=text(d,'SAVE THIS ADDRESS',420,90,'#ff4d9d');y=text(d,'7 Huiujeong-ro 1-gil, Mapo-gu, Seoul',y+40,70);text(d,'Route info: Visit Seoul',y+40,52,'#ffd84d');segs.append((fc,2.0))
c=solid('#0b0b0b');d=ImageDraw.Draw(c);y=text(d,'NEXT: aespa & NCT',560,92);y=text(d,'agency route',y,92,'#ff4d9d');y=text(d,'Follow @seoulbylocals',y+40,66,'#ffd84d');text(d,'Photos: LERK (CC BY-SA 4.0), Rachel Chia (CC BY-SA 3.0)',1700,36,'white',3);segs.append((c,1.8))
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
