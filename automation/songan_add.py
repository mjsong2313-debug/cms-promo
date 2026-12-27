#!/usr/bin/env python3
"""송안일보 정적 사이트에 기사를 추가한다 (article/N.html + 홈/섹션/지역 목록 갱신).
사용: songan_add.py <songan-demo 폴더> <articles.json>
JSON 항목: {section(정치|경제|사회|문화|스포츠|오피니언), title, summary, body(문단 사이 빈 줄),
 published_at(ISO+09:00), source(선택), prov:'seoul|gyeonggi|incheon', prov_ko, city:'mapo-gu', city_ko}
"""
import sys,re,json,html,glob,os,datetime,urllib.parse
D=sys.argv[1].rstrip('/'); items=json.load(open(sys.argv[2],encoding='utf8'))
SEC={'정치':'politics','경제':'economy','사회':'society','문화':'culture','스포츠':'sports','오피니언':'opinion'}
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from siteconf import base as _b
BASE=_b('songan')
rd=lambda p:open(f'{D}/{p}',encoding='utf8').read()
def wr(p,s): open(f'{D}/{p}','w',encoding='utf8').write(s)
E=html.escape
nums=[int(re.match(r'(\d+)\.html',os.path.basename(f)).group(1)) for f in glob.glob(f'{D}/article/*.html')]
tpl=rd('article/38.html'); nid=max(nums)
def card(a,pre,tag,lead=False):
    h='h2' if tag=='row' else 'h3'
    sm=f'<p>{E(a["summary"])}</p>' if tag=='row' else ''
    th=(f'<a class="th " href="{pre}article/{a["id"]}.html" tabindex="-1" aria-hidden="true"><img referrerpolicy="no-referrer" src="{E(a["image"])}" alt="" decoding="async" loading="lazy"></a>') if a.get('image') else ''
    return (f'<article class="card {tag}">{th}<div class="tx"><{h}><a href="{pre}article/{a["id"]}.html">{E(a["title"])}</a></{h}>{sm}'
            f'<div class="meta"><span class="cat">{a["section"]}</span> <time datetime="{a["utc"]}">{a["disp"]}</time></div></div></article>')
for a in items:
    nid+=1; a['id']=nid
    dt=datetime.datetime.fromisoformat(a['published_at']); a['disp']=dt.strftime('%m.%d %H:%M')
    a['utc']=(dt.astimezone(datetime.timezone.utc)).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    url=f'{BASE}/article/{nid}'
    s=tpl
    old_title=re.search(r'<h1>(.*?)</h1>',s).group(1)
    old_desc=re.search(r'<meta name="description" content="(.*?)">',s).group(1)
    # JSON-LD 먼저 (따옴표 이스케이프 없는 일반 문자열 치환)
    s=s.replace(old_title,E(a['title'],quote=False)).replace(old_desc,E(a['summary']))
    s=s.replace(f'{BASE}/article/38',url)
    s=s.replace('2026-11-11T09:00:00+09:00',a['published_at']).replace('2026-11-11T00:00:00.000Z',a['utc'])
    s=s.replace('2026.11.11 09:00',dt.strftime('%Y.%m.%d %H:%M'))
    s=s.replace('"articleSection":"오피니언"',f'"articleSection":"{a["section"]}"').replace('content="오피니언"',f'content="{a["section"]}"')
    s=s.replace('%2Farticle%2F38','%2Fcms-promo%2Fsongan-demo%2Farticle%2F'+str(nid))
    s=re.sub(r'text=[^"]*?"',lambda m:'text='+urllib.parse.quote(a['title'])+'"',s)
    s=re.sub(r'<meta property="og:image" content="[^"]*">\n','',s)
    s=re.sub(r'"image":\["[^"]*"\],','',s)
    s=re.sub(r'<figure class="photo">.*?</figure>','',s,flags=re.S)
    paras=[p.strip() for p in re.split(r'\n\s*\n',a['body']) if p.strip()]
    src=a.get('source','송안일보 편집국')
    body='\n'.join(f'<p>{E(p)}</p>' for p in paras)+f'\n<p>(출처: {E(src)}, {dt.strftime("%Y-%m-%d")})</p>'
    s=re.sub(r'<div class="body">.*?</div>',lambda m:f'<div class="body">{body}</div>',s,count=1,flags=re.S)
    s=re.sub(r'<section class="related">.*?</section>','',s,flags=re.S)
    # 위치(crumbs/JSON-LD breadcrumb)
    prov,city=a.get('prov'),a.get('city')
    crumb=f'<a href="../index.html">홈</a> › <a href="../section/{SEC[a["section"]]}.html">{a["section"]}</a>'
    if prov: crumb=f'<a href="../index.html">홈</a> › <a href="../region/{prov}.html">{a["prov_ko"]}</a>'+(f' › <a href="../region/{prov}/{city}.html">{a["city_ko"]}</a>' if city else '')
    s=re.sub(r'(<nav class="crumbs"[^>]*>).*?(</nav>)',lambda m:m.group(1)+crumb+m.group(2),s,count=1,flags=re.S)
    ld=[{"@type":"ListItem","position":1,"name":"홈","item":BASE+"/"}]
    if prov:
        ld.append({"@type":"ListItem","position":2,"name":a['prov_ko'],"item":f"{BASE}/region/{prov}"})
        if city: ld.append({"@type":"ListItem","position":3,"name":a['city_ko'],"item":f"{BASE}/region/{prov}/{city}"})
    else: ld.append({"@type":"ListItem","position":2,"name":a['section'],"item":f"{BASE}/section/{SEC[a['section']]}"})
    s=re.sub(r'"itemListElement":\[.*?\]\}\]\}',lambda m:'"itemListElement":'+json.dumps(ld,ensure_ascii=False,separators=(',',':'))+'}]}',s,count=1,flags=re.S)
    if a.get('image'):
        img=a['image']; alt=E(a.get('image_alt') or a['title']); cr=E(a.get('image_credit') or '')
        fig=f'<figure class="photo"><img referrerpolicy="no-referrer" src="{E(img)}" alt="{alt}" fetchpriority="high"><figcaption>{alt} / 사진={cr}</figcaption></figure>'
        s=s.replace('<div class="body">',fig+'<div class="body">',1)
        s=s.replace('</head>',f'<meta property="og:image" content="{E(img)}">\n</head>',1)
        s=s.replace('"datePublished"','"image":['+json.dumps(img)+'],"datePublished"',1)
    wr(f'article/{nid}.html',s)
    # 섹션 목록
    p=f'section/{SEC[a["section"]]}.html'; t=rd(p)
    t=t.replace('<div class="listing">','<div class="listing">'+card(a,'../','row'),1); wr(p,t)
    # 지역 목록
    for rp,pre in ([(f'region/{prov}.html','../')]+([(f'region/{prov}/{city}.html','../../')] if city else [])) if prov else []:
        if os.path.exists(f'{D}/{rp}'):
            t=rd(rp); t=t.replace('class="listing">','class="listing">'+card(a,pre,'row'),1); wr(rp,t)
    # 홈 섹션 블록: 서브목록 맨 앞에 추가, 맨 뒤 1건 제거
    t=rd('index.html'); h=f'<a href="section/{SEC[a["section"]]}.html">{a["section"]}</a></h2>'
    i=t.find(h); k=t.find('<div class="bsub">',i); e=t.find('</section>',i)
    if i>0 and 0<k<e:
        t=t[:k+18]+card(a,'','').replace('class="card "','class="card "',1)+t[k+18:]
        e=t.find('</section>',i); sub=t[k:e]
        arts=[m.start() for m in re.finditer('<article class="card',sub)]
        if len(arts)>4: sub=sub[:arts[-1]]+'</div></div>'; t=t[:k]+sub+t[e:]
        wr('index.html',t)
    print('added',nid,a['title'])

# 첫 화면(메인·섹션 대표 기사·지역뉴스·날짜)을 최신 기사로 다시 채운다
import subprocess, sys
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'songan_front.py'), D], check=True)

# 템플릿(38번, 오피니언)의 메뉴 표시가 따라오지 않게 섹션에 맞춰 고친다
import subprocess, sys as _s, pathlib as _p
subprocess.run([_s.executable, str(_p.Path(__file__).with_name('songan_nav_fix.py')), _s.argv[1]], check=True)
