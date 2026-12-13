#!/usr/bin/env python3
"""호스트 쇼츠 조립: Kling 인트로 클립 + 글자 카드(본편 음성) -> 1080x1920 30fps h264+aac(44.1k stereo).
사용: python3 make_host_short.py spec.json
spec.json 예:
{"intro_video":"host_intro2_raw.mp4","rest_audio":"rest3.mp3","out":"out.mp4","thumb":"thumb.jpg",
 "thumb_text":["TAX REFUND","AT OLIVE YOUNG"],"work":"build_x",
 "cards":[{"top":"15,000 won","sub":"per receipt","tag":"Check first","w":3},{"top":"Bring your passport","w":2}]}
cards[].w = 길이 비중(없으면 글자 수). 길이 합은 본편 음성 길이에 맞춘다. 음악은 넣지 않는다(플랫폼 라이브러리 사용).
키·비밀값 없음. 음성 생성은 tts2.py, 인트로 클립은 Kling Avatar(수동)."""
import json,os,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def run(c):subprocess.run(c,shell=True,check=True)
def dur(p):return float(subprocess.run(f'ffprobe -v error -show_entries format=duration -of csv=p=0 "{p}"',shell=True,capture_output=True,text=True).stdout)
def font(s):return ImageFont.truetype(FB,s)
def wrap(d,t,f,mw):
    o=[];c=''
    for w in t.split():
        if d.textlength((c+' '+w).strip(),font=f)<=mw:c=(c+' '+w).strip()
        else:o.append(c);c=w
    o.append(c);return o
def text(d,t,y,size,fill='white',stroke=6):
    f=font(size)
    for l in wrap(d,t,f,W-120):
        w=d.textlength(l,font=f);d.text(((W-w)/2,y),l,font=f,fill=fill,stroke_width=stroke,stroke_fill='black');y+=int(size*1.2)
    return y
def card(c):
    im=Image.new('RGB',(W,H),'#14002b');d=ImageDraw.Draw(im)
    y=text(d,c['top'],640,100,'#ff4d9d')
    if c.get('sub'):text(d,c['sub'],y+20,70)
    if c.get('tag'):
        f=font(40);d.rounded_rectangle((60,1740,60+d.textlength(c['tag'],font=f)+40,1810),12,fill=(0,0,0),outline='#ff4d6d',width=4);d.text((80,1750),c['tag'],font=f,fill='white')
    return im
def main(sp):
    s=json.load(open(sp));wd=s.get('work','build_host');os.makedirs(wd,exist_ok=True)
    ra=s['rest_audio'];T=dur(ra);cs=s['cards']
    ws=[c.get('w',len(c['top'])+len(c.get('sub',''))) for c in cs];tot=sum(ws)
    lst=open(f'{wd}/l.txt','w')
    for i,c in enumerate(cs):
        t=T*ws[i]/tot;n=max(1,round(t*FPS));p=f'{wd}/c{i}.png';card(c).save(p)
        z=f"1+0.06*on/{n}" if i%2==0 else f"1.06-0.06*on/{n}"
        run(f'ffmpeg -y -loglevel error -loop 1 -i {p} -vf "zoompan=z=\'{z}\':d={n}:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p" -frames:v {n} -c:v libx264 -preset veryfast -crf 20 {wd}/c{i}.mp4')
        lst.write(f"file 'c{i}.mp4'\n")
    lst.close()
    run(f'ffmpeg -y -loglevel error -f concat -safe 0 -i {wd}/l.txt -c copy {wd}/cards_v.mp4')
    run(f'ffmpeg -y -loglevel error -i {wd}/cards_v.mp4 -i {ra} -map 0:v -map 1:a -c:v copy -c:a aac -ar 44100 -ac 2 -shortest {wd}/cards_a.mp4')
    run(f'ffmpeg -y -loglevel error -i {s["intro_video"]} -vf "scale={W}:{H},setsar=1,fps={FPS},format=yuv420p" -c:v libx264 -preset veryfast -crf 20 -c:a aac -ar 44100 -ac 2 {wd}/intro_v.mp4')
    run(f'ffmpeg -y -loglevel error -i {wd}/intro_v.mp4 -i {wd}/cards_a.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 20 -c:a aac -ar 44100 -ac 2 {s["out"]}')
    if s.get('thumb'):
        run(f'ffmpeg -y -loglevel error -ss 1.0 -i {wd}/intro_v.mp4 -frames:v 1 {wd}/t.png')
        im=Image.open(f'{wd}/t.png').convert('RGB');d=ImageDraw.Draw(im);y=1180
        for k,l in enumerate(s.get('thumb_text',[])):y=text(d,l,y,110,'#ffd84d' if k==0 else 'white',8)
        im.save(s['thumb'],quality=92)
    print(s['out'],round(dur(s['out']),2),'s')
if __name__=='__main__':main(sys.argv[1])
