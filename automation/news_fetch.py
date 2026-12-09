#!/usr/bin/env python3
"""보도자료 RSS → 기사 JSON (AI 토큰 0). 중복 제거는 state/seen.json.
사용: news_fetch.py songan|myeongju --max 6 --out out.json [--slot am|pm]
 songan: 서울·경기·인천 지역 기사만 / myeongju: 그 외 전국 기사.
 선택: SUMMARY_API_URL(+SUMMARY_API_KEY, SUMMARY_MODEL) = OpenAI 호환(로컬 Ollama 등) 요약기. 없으면 앞 문장 발췌.
"""
import time,sys,os,re,json,hashlib,argparse,datetime,html,urllib.request,xml.etree.ElementTree as ET,email.utils
sys.path.insert(0,os.path.dirname(__file__)); from regions import locate
HERE=os.path.dirname(os.path.abspath(__file__)); KST=datetime.timezone(datetime.timedelta(hours=9))
ap=argparse.ArgumentParser(); ap.add_argument('paper'); ap.add_argument('--max',type=int,default=5); ap.add_argument('--out',required=True); ap.add_argument('--slot',default='am'); ap.add_argument('--feeds',default=f'{HERE}/feeds.json'); ap.add_argument('--no-mark',action='store_true')
a=ap.parse_args(); T0=time.time()
UA={'User-Agent':'Mozilla/5.0 (compatible; news-bot)'}
def get(url,t=12): return urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=t).read()
seen_p=f'{HERE}/state/seen.json'; seen=set(json.load(open(seen_p))) if os.path.exists(seen_p) else set()
strip=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',s or ''))).strip()
SEC=[('스포츠',r'야구|축구|농구|배구|골프|올림픽|선수|대회 우승|리그'),('정치',r'국회|대통령|정당|의원|선거|국정'),('경제',r'매출|투자|계약|출시|주가|수출|금융|은행|보험|기업|펀드|시장|판매|M&A|특허|인증'),('문화',r'공연|전시|출간|영화|음악|도서|축제|웹툰|미술|박물관|콘서트'),('사회',r'.')]
def section(t): return next(s for s,p in SEC if re.search(p,t))
def body_of(link,fallback):
    try:
        import trafilatura
        txt=trafilatura.extract(trafilatura.fetch_url(link) or '') or ''
    except Exception: txt=''
    paras=[p.strip() for p in re.split(r'\n+',txt) if len(p.strip())>25] or [fallback]
    out,n=[],0
    for p in paras:
        if n>1100: break
        out.append(p); n+=len(p)
    return '\n\n'.join(out)
def photo_of(raw):
    m=re.search(r'https?://file\.newswire\.co\.kr/data/datafile2/thumb(?:_\d+)?/[^"\'\s<>)]+\.(?:jpe?g|png)',raw,re.I)
    return re.sub(r'^http:','https:',re.sub(r'/thumb(?:_\d+)?/','/thumb_640/',m.group(0))) if m else ''
def summarize(title,body):
    url=os.environ.get('SUMMARY_API_URL')
    if url:
        try:
            d=json.dumps({'model':os.environ.get('SUMMARY_MODEL','local'),'messages':[{'role':'user','content':f'다음 기사를 한 문장(80자 이내, 사실만)으로 요약:\n{title}\n{body[:1500]}'}]}).encode()
            r=urllib.request.Request(url,d,{'Content-Type':'application/json','Authorization':'Bearer '+os.environ.get('SUMMARY_API_KEY','x')})
            return json.load(urllib.request.urlopen(r,timeout=40))['choices'][0]['message']['content'].strip()[:120]
        except Exception as e: print('요약 API 실패, 발췌로 대체:',e,file=sys.stderr)
    s=re.split(r'(?<=[.다])\s',body.replace('\n',' '))[0]; return s[:110]
items=[]
for f in json.load(open(a.feeds))['feeds']:
    try: root=ET.fromstring(get(f['url']))
    except Exception as e: print('피드 실패',f['name'],e,file=sys.stderr); continue
    its=list(root.iter('item'))
    if f.get('need_body'): its=its[:6]   # 군 소식은 본문을 하나씩 열어야 해서 피드당 최신 6건만(실행 시간 제한)
    for it in its:
        g=lambda k:(it.findtag(k) if hasattr(it,'findtag') else it.findtext(k)) or ''
        link=it.findtext('link') or ''; title=strip(it.findtext('title')); desc=strip(it.findtext('description'))
        h=hashlib.sha1((link or title).encode()).hexdigest()[:16]
        if h in seen or not title: continue
        txt = title + ' ' + desc
        if len(re.findall(r'[가-힣]', txt)) < 0.3 * max(1, len(re.sub(r'[\s\W\d_]', '', txt))): continue   # 한글 아닌 외신·영문 보도자료는 한국어 신문에 싣지 않는다(언어 불일치 방지)
        if f.get('need_body') and time.time()-T0>150: continue   # 군 소식 수집은 총 150초까지만
        if f.get('need_body'):   # 군 소식(구글뉴스 목록): 원문 주소로 풀고 본문 300자 미만이면 쓸 재료가 없으므로 건너뜀
            try:
                from googlenewsdecoder import gnewsdecoder; link=gnewsdecoder(link).get('decoded_url') or link
            except Exception: pass
            pn=strip(it.findtext('source')) or f['name']; desc=body_of(link,'')
            if len(desc)<300: continue
            title=re.sub(r'\s*[-–]\s*'+re.escape(pn)+r'\s*$','',title)
        loc=locate(title+' '+desc)
        if (a.paper=='songan')!=bool(loc): continue
        try: pub=email.utils.parsedate_to_datetime(it.findtext('pubDate')).astimezone(KST)
        except Exception: pub=datetime.datetime.now(KST)
        items.append((pub,h,(pn+' 보도 종합') if f.get('need_body') else f['name'],link,title,desc,loc,photo_of(ET.tostring(it,encoding='unicode'))))
items.sort(key=lambda x:x[0],reverse=True); out=[]
base=60 if a.slot=='am' else 70
used={}
items.sort(key=lambda x:not x[7])   # 사진 있는 자료 먼저(같은 조건이면 최신순 유지)
for pub,h,src,link,title,desc,loc,img in items[:a.max]:
    b=body_of(link,desc); sec=section(title+' '+desc)
    e={'section':sec,'title':title[:60],'summary':summarize(title,b),'body':b,'published_at':pub.isoformat(timespec='seconds'),'source':src if src.endswith('종합') else f'{src} 보도자료'}
    if img: e.update({'image':img,'image_alt':title[:100],'image_credit':f'{src} 제공'})
    if a.paper=='songan': e.update(loc)
    else:
        d=pub.strftime('%y%m%d'); used.setdefault(d,set())
        n=next((k for k in list(range(base,100))+list(range(1,base)) if k not in used[d] and not os.path.exists(f'{HERE}/../hangyeol-demo/a_hg{d}{k:02d}.html')),None)
        if n is None: continue
        used[d].add(n); e.update({'n':n,'agency':src})
    out.append(e); seen.add(h)
json.dump(out,open(a.out,'w',encoding='utf8'),ensure_ascii=False,indent=1)
if not a.no_mark: os.makedirs(os.path.dirname(seen_p),exist_ok=True); json.dump(sorted(seen)[-5000:],open(seen_p,'w'))
print(f'{a.paper}: {len(out)}건')
