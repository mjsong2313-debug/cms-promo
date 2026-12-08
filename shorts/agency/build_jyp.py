import subprocess,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
U='/mnt/user-data/uploads/Downloads/jyp_%d.jpg'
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
# 1 hook
b=solid('#14002b');d=ImageDraw.Draw(b);y=text(d,'HOW TO GET TO',520,100);y=text(d,'TWICE & STRAY KIDS',y+10,84,'#ff4d9d');y=text(d,'AGENCY: JYP',y+10,110,'#ff4d9d');text(d,'by subway',y+20,80);segs.append((b,1.6))
# 2 platform
segs.append((card(photo_bg(1),'1. Take Subway','LINE 8 (pink)'),1.3))
segs.append((card(photo_bg(4),'2. Get off at','GANGDONG-GU OFFICE (812)'),1.3))
# 3 exit2
segs.append((card(photo_bg(2),'3. Take','EXIT 2',bottom='Real station exit photo (not Exit 2)'),1.3))
# 5 map
m=solid('#0e1b2c');d=ImageDraw.Draw(m);text(d,'THE ROUTE',150,96)
pts=[(200,1500),(540,1100),(860,700)]
d.line(pts,fill='#ffd84d',width=16,joint='curve')
for i,(p,l) in enumerate(zip([pts[0],pts[1],pts[2]],['Exit 2','',  'JYP'])):
    d.ellipse((p[0]-34,p[1]-34,p[0]+34,p[1]+34),fill='#ff4d9d',outline='white',width=6)
    f=font(52);d.text((p[0]+50 if i<2 else p[0]-190,p[1]-90 if i==2 else p[1]-30),l,font=f,fill='white',stroke_width=4,stroke_fill='black')
text(d,'About 500 m on foot',1620,70,'#ffd84d');text(d,'Schematic. Check a map app for the exact route',1760,44,'#9ab',3)
segs.append((m,1.6))
# 6 illustration
ill=Image.new('RGB',(W,H));d=ImageDraw.Draw(ill)
for yy in range(H):
    c=int(40+90*yy/H);d.line((0,yy,W,yy),fill=(c//2,c//2,c+40))
for i,(x,w,h) in enumerate([(60,220,900),(300,260,1150),(600,200,820),(830,200,1000)]):
    d.rectangle((x,1400-h,x+w,1400),fill=(30+i*8,35,70));
    for r in range(1400-h+30,1380,60):
        for cx in range(x+20,x+w-30,50):d.rectangle((cx,r,cx+22,r+30),fill=(255,230,130) if (r+cx)%7<4 else (50,55,90))
d.rectangle((0,1400,W,H),fill=(25,25,40));d.line((0,1560,W,1560),fill=(90,90,110),width=8)
text(d,'The JYP area',150,92)
f=font(44);t='AI-GENERATED ILLUSTRATION';d.rounded_rectangle((60,1740,60+d.textlength(t,font=f)+40,1810),12,fill='black',outline='#ff4d6d',width=4);d.text((80,1752),t,font=f,fill='white');text(d,'Not a real photo',1640,50)
segs.append((ill,1.4))
# 7 facts
fc=solid('#14002b');d=ImageDraw.Draw(fc);y=text(d,'GOOD TO KNOW',380,96,'#ff4d9d');y=text(d,'205 Gangdong-daero, Gangdong-gu',y+30,64);y=text(d,'Office building: NOT open to the public',y+30,64,'#ffd84d');text(d,'Take photos from outside only',y+30,56);segs.append((fc,2.0))
# 8 cta
c=solid('#14002b');d=ImageDraw.Draw(c);y=text(d,'More K-pop agency',560,92);y=text(d,'routes coming',y,92,'#ff4d9d');y=text(d,'Follow @seoulbylocals',y+40,66,'#ffd84d');text(d,'Photos: LERK, Mobius6 (CC BY-SA 4.0). Distance: Visit Seoul',1700,36,'white',3);segs.append((c,2.0))
lst=open('list.txt','w')
for i,(im,t) in enumerate(segs):
    p=f'seg/{i}.png';im.save(p)
    o=f'seg/{i}.mp4';n=int(t*30)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-i',p,'-vf',f"zoompan=z='1+0.06*on/{n}':d={n}:s=1080x1920:fps=30,format=yuv420p",'-t',str(t),'-c:v','libx264','-preset','veryfast','-crf','20',o],check=True)
    lst.write(f"file '{o}'\n")
lst.close()
subprocess.run('ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy silent.mp4',shell=True,check=True)
print(subprocess.run('ffprobe -v error -show_entries format=duration -of csv=p=0 silent.mp4',shell=True,capture_output=True,text=True).stdout)
