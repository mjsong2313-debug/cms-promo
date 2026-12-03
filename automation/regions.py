# 한글 지역명 -> (prov, prov_ko, slug, ko). slug 는 songan-demo/region/<prov>/<slug>.html 과 일치해야 한다.
SEOUL = {'종로':'jongno-gu','중구':'jung-gu','용산':'yongsan-gu','성동':'seongdong-gu','광진':'gwangjin-gu','동대문':'dongdaemun-gu','중랑':'jungnang-gu','성북':'seongbuk-gu','강북':'gangbuk-gu','도봉':'dobong-gu','노원':'nowon-gu','은평':'eunpyeong-gu','서대문':'seodaemun-gu','마포':'mapo-gu','양천':'yangcheon-gu','강서':'gangseo-gu','구로':'guro-gu','금천':'geumcheon-gu','영등포':'yeongdeungpo-gu','동작':'dongjak-gu','관악':'gwanak-gu','서초':'seocho-gu','강남':'gangnam-gu','송파':'songpa-gu','강동':'gangdong-gu'}
INCHEON = {'중구':'jung-gu','동구':'dong-gu','미추홀':'michuhol-gu','연수':'yeonsu-gu','남동':'namdong-gu','부평':'bupyeong-gu','계양':'gyeyang-gu','서구':'seo-gu','강화':'ganghwa-gun','옹진':'ongjin-gun'}
GG = {'수원':'suwon-si','성남':'seongnam-si','의정부':'uijeongbu-si','안양':'anyang-si','부천':'bucheon-si','광명':'gwangmyeong-si','평택':'pyeongtaek-si','동두천':'dongducheon-si','안산':'ansan-si','고양':'goyang-si','과천':'gwacheon-si','구리':'guri-si','남양주':'namyangju-si','오산':'osan-si','시흥':'siheung-si','군포':'gunpo-si','의왕':'uiwang-si','하남':'hanam-si','용인':'yongin-si','파주':'paju-si','이천':'icheon-si','안성':'anseong-si','김포':'gimpo-si','화성':'hwaseong-si','광주':'gwangju-si','양주':'yangju-si','포천':'pocheon-si','여주':'yeoju-si','연천':'yeoncheon-gun','가평':'gapyeong-gun','양평':'yangpyeong-gun'}
def locate(text):
    import re
    t=text or ''
    def pick(tbl,prov,ko,need_prefix=False):
        for name,slug in tbl.items():
            if re.search((ko+r'\s*' if need_prefix else '')+name+r'(구|군)',t):
                return dict(prov=prov,prov_ko=ko,city=slug,city_ko=name+('군' if slug.endswith('-gun') else '구'))
    if '인천' in t:
        r=pick(INCHEON,'incheon','인천',True)
        return r or dict(prov='incheon',prov_ko='인천')
    for name,slug in GG.items():
        if re.search(name+r'(시|군)',t) and not (name=='광주' and '광주광역' in t):
            return dict(prov='gyeonggi',prov_ko='경기',city=slug,city_ko=name+('군' if slug.endswith('-gun') else '시'))
    r=pick({k:v for k,v in SEOUL.items() if k!='중구'},'seoul','서울') or (pick({'중':'jung-gu'},'seoul','서울',True))
    if r: return r
    if '서울' in t: return dict(prov='seoul',prov_ko='서울')
    if '경기' in t: return dict(prov='gyeonggi',prov_ko='경기')
    return None
