import subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
S="/mnt/user-data/uploads/Desktop/영어쇼츠_유튜브/업로드용_압축"
D=os.path.dirname(os.path.abspath(__file__))
M={ # id: (clip, line1, line2)
'foFGVdcNqsM':(43,'BOSINGAK BELL','DEC 31 CEREMONY'),'_GiwoAa7_k0':(42,'HADONGKWAN','BIB GOURMAND BEEF SOUP'),
'3gOFfjtbpiU':(41,'MYEONGDONG GYOJA','KALGUKSU + DUMPLINGS'),'l3gVopwkHzA':(40,'GAESEONG MANDU','NEAR INSADONG'),
'1My3M5PyxLI':(39,'URAEOK','COLD NOODLES'),'Vhhfw-iGqDk':(38,'TONGIN MARKET','COIN LUNCHBOX MOVED'),
'TPk9o7APEhs':(37,'NORYANGJIN MARKET','HOURS + AUCTIONS'),'1alo33zgPYg':(36,'NAMDAEMUN MARKET','CLOSED SUNDAYS'),
'KjgxdfFA1qw':(35,'GWANGJANG MARKET','FOOD ALLEY OPEN'),'QMszYKmv4WA':(34,'SEOUL TO INCHEON','BY SUBWAY'),
'bjVQOybIJ34':(33,'SEOLLAL 2027','FEB 6-8 HOLIDAY'),'1gtUAHOVM3Q':(32,'SEOUL TO GYEONGJU','KTX TIME + FARE'),
'MUdPaOtQ1S4':(31,'NAMI ISLAND','DAY TRIP COSTS'),'T4DUlOheGkc':(30,'TAXI WITHOUT KAKAO','USE K.RIDE'),
'KXHlTAtQ5WE':(29,'HANGANG BUS','WINTER SCHEDULE'),'rkIzkJ0UcyM':(28,'GOOGLE MAPS IN KOREA','WHAT WORKS'),
'tpg99m4rWe4':(27,'SEOUL STATION LUGGAGE','STORE OR SHIP'),'hcVcgUe08K0':(26,'SUBWAY KIOSK','FOREIGN CARD?'),
'S3dy_hIrktk':(25,'T-MONEY REFUND','~20,000 WON OR LESS'),'nRjVqaOWEqU':(24,'HWACHEON ICE FESTIVAL','JAN 9-31'),
'b85Hz8Y1w8w':(23,'CITY HALL NIGHT VIEW','FREE, LONGER HOURS'),'m8PEgLne6BE':(22,'PANMUNJOM','CLOSED TO TOURISTS'),
'furY9r8xl4Y':(21,'HWASEONG FORTRESS','WALLS FREE'),'gyXnuUwTPl8':(20,'ILCHULBONG','6 AM - 6 PM'),
'0c_0Y7XqbJM':(19,'HALLASAN WINTER','ENTRY FROM 5 AM'),'46U6VNPUmKs':(18,'SEOUL TO JEJU','ABOUT 1H 15M'),
'LnDMOF1GRH0':(17,'BUSAN FIREWORKS','HOTEL PRICES'),'zfuerXJpRkA':(16,'GAMCHEON VILLAGE','FREE ENTRY'),
'D3C4mqBRVzA':(15,'JAGALCHI MARKET','5 AM - 10 PM'),'A_dwDGIDERc':(14,'HAEUNDAE LIGHTS','NOV 28 - JAN 10'),
'2769R3FBo8A':(13,'GWANGALLI DRONES','FREE SATURDAYS'),'YCS5d9ecTkI':(12,'BUSAN SUBWAY','1,600 WON'),
'uHw3Bq4sP9o':(8,'PALACE ENTRY FEES','GYEONGBOKGUNG 3,000 WON'),'y84sBVuffkk':(3,'AIRPORT TAXI','FIXED FARES'),
'xnvhwTohs1I':(6,'SEOUL N-BUS','23:00 - 06:00'),'mTKrER9rnfI':(10,'HAN RIVER PICNIC','MATS ALLOWED'),
'VODFoEdc7tg':(11,'SEOUL TO BUSAN KTX','ABOUT 54,000 WON'),'SacAh5C2ULU':(7,'INSTANT TAX REFUND','UNDER 1,000,000 WON'),
'NUNrmLdOIho':(9,'HOTEL BILLS','+10-21% FEES'),'5MH2_hoqmh8':(5,'SEOUL TAXI FARE','4,800 WON BASE'),
'FbpLNkBzZzc':(2,'3 NUMBERS TO SAVE','1330 - 1345 - 1339'),'t24CyLm3LAQ':(4,'CLIMATE CARD','PRICES + COVERAGE'),
}
B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def fit(d,t,size,maxw):
    while size>40:
        f=ImageFont.truetype(B,size)
        if d.textlength(t,font=f)<=maxw:return f
        size-=4
    return ImageFont.truetype(B,40)
def make(i,clip,l1,l2):
    fr=f'{D}/out/_f{clip:02d}.jpg'
    if not os.path.exists(fr):
        subprocess.run(['ffmpeg','-y','-loglevel','error','-ss','2','-i',f'{S}/short{clip:02d}.mp4','-frames:v','1',fr],check=True)
    im=Image.open(fr).convert('RGB')           # 720x1280
    im=im.crop((66,160,654,1205)).resize((1080,1922))  # drop top label + footer bar
    im=im.crop((0,0,1080,1920))
    ov=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(ov)
    for y in range(1100,1920):
        a=int(235*min(1,(y-1100)/500));d.line((0,y,1080,y),fill=(10,10,25,a))
    im=Image.alpha_composite(im.convert('RGBA'),ov);d=ImageDraw.Draw(im)
    f1=fit(d,l1,120,980);f2=fit(d,l2,84,980)
    def c(t,f,y,col):
        w=d.textlength(t,font=f);x=(1080-w)/2
        for dx,dy in((-4,-4),(4,-4),(-4,4),(4,4)):d.text((x+dx,y+dy),t,font=f,fill='black')
        d.text((x,y),t,font=f,fill=col)
    c(l1,f1,1560,'white');c(l2,f2,1730,'#ffd84d')
    im.convert('RGB').save(f'{D}/out/{i}.jpg',quality=88)
if __name__=='__main__':
    ids=sys.argv[1:] or list(M)
    for i in ids:make(i,*M[i])
    print(len(ids),'done')
