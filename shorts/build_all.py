import glob,os
def pick_music(name):
    # 편마다 다른 곡: /home/claude/music/*.mp3 를 사용 기록(used.txt) 기준으로 안 쓴 곡부터 배정
    fs=sorted(glob.glob('/home/claude/music/*.mp3')); u='/home/claude/music/used.txt'
    used=open(u).read().split('\n') if os.path.exists(u) else []
    m={l.split('|')[0]:l.split('|')[1] for l in used if '|' in l}
    if name in m: return m[name]
    cnt={f:0 for f in fs}
    for v in m.values():
        if v in cnt: cnt[v]+=1
    f=min(fs,key=lambda x:cnt[x]); open(u,'a').write(f'{name}|{f}\n'); return f
import subprocess,sys
sys.path.insert(0,'.')
from lib import *
import lib
lib.U='/mnt/user-data/uploads/Downloads/shp_%d.jpg'
CREDITS='Photos: Wikimedia Commons (CC BY / BY-SA / CC0): Plekhanov, Sim1992, J. T. Garcia, D. B. Oh, LandAndTree, Sgroey, hyolee2, Striker9498, S. Viinamaki'
def hook(l1,l2):
    b=solid('#14002b');d=ImageDraw.Draw(b);y=text(d,l1,640,110,'#ff4d9d');text(d,l2,y+20,84);return b
def cta():
    c=solid('#14002b');d=ImageDraw.Draw(c);y=text(d,'More Korea travel',620,92);y=text(d,'checks',y,92,'#ff4d9d');text(d,'Follow @seoulbylocals',y+40,66,'#ffd84d')
    text(d,'Photos: Wikimedia Commons, CC BY / BY-SA / CC0 (credits in description)',1700,34,'white',3);return c
def P(n,top,sub,tag='Real photo',t=1.3):
    return (card(photo_bg(n),top,sub,bottom=tag),t)
V={
'taxi':[(hook('TAXI IN SEOUL','No Kakao account?'),1.6),P(3,'1. Install','k.ride (Kakao Mobility)'),P(1,'2. Sign up with','phone + Google/Apple/email'),P(4,'3. Add a card','issued abroad. Charged after the ride'),P(2,'BONUS','Chat via auto-translation'),P(3,'Terms change','Check the app store first'),(cta(),2.0)],
'kiosk':[(hook('FOREIGN CARD','AT SEOUL SUBWAY?'),1.6),P(5,'WORKS','Single tickets + Climate Card','Overseas Visa / Mastercard'),P(5,'WHERE','273 stations, Lines 1-8','New machines since Mar 17, 2026'),P(5,'CASH ONLY','Prepaid card top-ups'),P(7,'NOT YET','Tapping a foreign card at the gate','Seoul is aiming for 2027'),(cta(),2.0)],
'luggage':[(hook("DON'T CARRY",'YOUR BAGS!'),1.6),P(11,'SEOUL STATION','Need to store your bags?','Seoul Station'),P(10,'T-Luggage','Basement level 1','Seoul Station passage'),P(9,'Stores bags for the day','or delivers to the airport','Illustration: station lockers, Busan'),P(11,'Book with the QR code','at the kiosk','Seoul Station'),P(10,'Hours: 9 AM - 10 PM','Prices not listed. Check first','Seoul Station passage'),(cta(),2.0)],
'tmoney':[(hook('LEFTOVER','T-MONEY?'),1.6),P(8,'REFUND','Many convenience stores','T-money reader on a bus'),P(6,'Small balance only','about 20,000 won or less','Subway deposit refund machine'),P(8,'FEE','about 500 won','T-money reader on a bus'),P(6,'NOT REFUNDED','The card price itself','Subway deposit refund machine'),P(8,'TIP','Rules change. Ask first','T-money reader on a bus'),(cta(),2.0)],
'maps':[(hook('GOOGLE MAPS','IN KOREA?'),1.6),P(12,'WORKS','Places, reviews','Illustrative photo, not Korea'),P(7,'MISSING','No walking or driving directions','Seoul subway'),P(12,'TRY NAVER MAP','English + walking directions','Illustrative photo, not Korea'),P(10,'TIP','Save both apps before your flight','Seoul Station passage'),(cta(),2.0)],
}
for name,segs in V.items():
    lst=open(f'seg/{name}.txt','w')
    for i,(im,t) in enumerate(segs):
        p=f'seg/{name}{i}.png';im.save(p);o=f'seg/{name}{i}.mp4';n=int(t*30)
        z="1+0.06*on/%d"%n if i%2==0 else "1.06-0.06*on/%d"%n
        subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-i',p,'-vf',f"zoompan=z='{z}':d={n}:s=1080x1920:fps=30,format=yuv420p",'-t',str(t),'-c:v','libx264','-preset','veryfast','-crf','20',o],check=True)
        lst.write(f"file '{name}{i}.mp4'\n")
    lst.close()
    subprocess.run(f'ffmpeg -y -loglevel error -f concat -safe 0 -i seg/{name}.txt -c copy seg/{name}_s.mp4',shell=True,check=True)
    d=float(subprocess.run(f'ffprobe -v error -show_entries format=duration -of csv=p=0 seg/{name}_s.mp4',shell=True,capture_output=True,text=True).stdout)
    subprocess.run(f'ffmpeg -y -loglevel error -i seg/{name}_s.mp4 -ss 8 -i {pick_music(name)} -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -af "afade=t=in:d=0.3,afade=t=out:st={d-1.2:.1f}:d=1.2,volume=0.9" -t {d} out/{name}.mp4',shell=True,check=True)
    print(name,d,subprocess.run(f'ffprobe -v error -show_entries stream=codec_type -of csv=p=0 out/{name}.mp4',shell=True,capture_output=True,text=True).stdout.split())
