"""올리브영 글로벌 Top Orders 쇼츠 2편(10~6, 5~1). 상품 사진 없음, AI 배경 장면. 무음 출력.
사용: python3 oy_top10.py <출력폴더>   (순위·가격이 바뀌면 ITEMS·DATE만 수정)"""
import sys,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
HERE=Path(__file__).parent; OUT=Path(sys.argv[1]); OUT.mkdir(parents=True,exist_ok=True)
DATE='Dec 13, 2026'; W,H,FPS=1080,1920,30
ITEMS=[ # rank, brand, name, price
(1,'MEDIHEAL','Essential Mask Sheet\n10ea + 1','from US$13.50'),
(2,'Centellian24','Madeca Cream\n50ml Double','US$39.89'),
(3,'JUNGSAEMMOOL','Essential Skin\nNuder Cushion','US$36.00'),
(4,'Anua','PDRN Capsule 100\nSerum Double','from US$45.88'),
(5,'BIODANCE','Eye Patch 60P\nDouble','US$33.83'),
(6,'celimax','Retinal Shot Booster\n15ml Set','US$17.37'),
(7,'Dr. Althea','345 Relief Cream\nSet','from US$18.54'),
(8,'lilyeve','Exosome Brush\nAmpoule Set','from US$35.24'),
(9,'freshian','Egg-like\nCream Blush','US$22.46'),
(10,'numbuzin','No.5 Glutathione\nSerum Duo','from US$26.75')]
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
PINK=(255,92,140,255); WHITE=(255,255,255,255); YEL=(255,214,64,255)
def photo(n):
    im=cv2.imread(str(HERE/'oy_assets'/f'{n}.jpg')); s=max(W*1.12/im.shape[1],H*1.12/im.shape[0])
    return cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
def layer(lines,panel=None):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    if panel: d.rounded_rectangle(panel,40,fill=(20,8,34,205))
    for text,y,size,col in lines:
        for k,t in enumerate(text.split('\n')):
            f=F(size)
            while d.textlength(t,font=f)>W-140: size-=4; f=F(size)
            d.text((W/2,y+k*size*1.25),t,font=f,fill=col,anchor='ma',stroke_width=max(3,size//16),stroke_fill=(20,8,34,255))
    d.text((W/2,1590),'AI-generated scene · not the product',font=F(30),fill=(255,255,255,230),anchor='ma',stroke_width=3,stroke_fill=(0,0,0,200))
    a=np.array(im); return cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2BGR),a[...,3:].astype(np.uint16)
def scene(p,lay,dur,zin,out):
    rgb,a=lay; ys,xs=np.nonzero(a[...,0]); y0,y1=ys.min(),ys.max()+1
    fg=rgb[y0:y1].astype(np.uint16)*a[y0:y1]; inv=255-a[y0:y1]; n=int(dur*FPS)
    for i in range(n):
        t=i/(n-1); z=1+0.10*(t if zin else 1-t)
        M=np.float32([[z,0,W/2-z*p.shape[1]/2],[0,z,H/2-z*p.shape[0]/2]])
        fr=cv2.warpAffine(p,M,(W,H),flags=cv2.INTER_LINEAR)
        fr[y0:y1]=((fr[y0:y1].astype(np.uint16)*inv+fg)//255).astype(np.uint8)
        out.write(fr.tobytes())
P={n:photo(n) for n in range(1,5)}
def build(name,ranks,hook,outro,bg):
    path=OUT/f'{name}.mp4'
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','24','-pix_fmt','yuv420p',str(path)],stdin=subprocess.PIPE)
    scene(P[bg[0]],layer(hook),2.0,True,e.stdin)
    for i,r in enumerate(ranks):
        _,brand,prod,price=ITEMS[r-1]
        scene(P[bg[i+1]],layer([(f'#{r}',930,170,YEL),(brand,1140,80,PINK),(prod,1250,58,WHITE),(price,1430,72,YEL),(f'checked {DATE}',1525,30,WHITE)],(60,900,1020,1575)),2.6,i%2==0,e.stdin)
    scene(P[bg[-1]],layer(outro),2.6,False,e.stdin)
    e.stdin.close(); assert e.wait()==0; print(path,path.stat().st_size)
build('oy_part1',[10,9,8,7,6],[('OLIVE YOUNG',230,110,WHITE),('TOP 10',370,190,YEL),('what people order now',600,58,WHITE),('Part 1: #10 to #6',690,70,PINK)],
      [('#5 to #1',420,150,YEL),('is in Part 2',620,80,WHITE),('Follow for Seoul tips',760,60,PINK)],[1,2,3,1,2,3,4])
build('oy_part2',[5,4,3,2,1],[('OLIVE YOUNG',230,110,WHITE),('TOP 5',370,210,YEL),('what people order now',620,58,WHITE),('Part 2: #5 to #1',710,70,PINK)],
      [('Prices change!',380,100,YEL),('Ordering from the US?\nUse us.oliveyoung.com',560,58,WHITE),('Follow for Seoul tips',780,60,PINK)],[2,1,4,3,2,1,4])
