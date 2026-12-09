#!/usr/bin/env python3
"""명주일보(hangyeol-demo) 구글 뉴스 사이트맵을 기사 파일에서 매번 새로 만든다.
규칙: ①최근 48시간 기사만 ②보도자료 전재 기사 제외(구글 뉴스는 원문 그대로 옮긴 기사를 막고 네이버는 유사도 높은 기사를 자체기사로 보지 않음).
일반 sitemap.xml과 기사 페이지는 그대로 두므로 색인에는 영향 없음."""
import re, os, sys, glob, json, html, datetime
D = 'hangyeol-demo'; B = 'https://mjsong2313-debug.github.io/cms-promo/hangyeol-demo'
if not os.path.isdir(D): sys.exit(0)
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
items = []; dropped = 0; old = 0
for f in glob.glob(f'{D}/a_*.html'):
    raw = open(f, encoding='utf8').read()
    m = re.search(r'"datePublished":\s*"([^"]+)"', raw); h = re.search(r'"headline":\s*"((?:[^"\\]|\\.)*)"', raw)
    if not (m and h): continue
    try: dt = datetime.datetime.fromisoformat(m.group(1))
    except ValueError: continue
    if dt.tzinfo is None: dt = dt.replace(tzinfo=datetime.timezone(datetime.timedelta(hours=9)))
    if (now - dt).total_seconds() > 48*3600 or dt > now + datetime.timedelta(hours=1): old += 1; continue
    body = re.sub(r'\(출처:[^)]*\)', '', raw)  # 끝의 출처 표기는 제외하고 본문에 전재 표지가 남은 기사만 뺀다
    if any(k in body for k in ('보도자료', '뉴스와이어')) and '편집국 작성' not in raw: dropped += 1; continue
    title = json.loads('"' + h.group(1) + '"')
    items.append((dt, os.path.basename(f), title))
items.sort(reverse=True)
body = ''.join(f'<url><loc>{B}/{n}</loc><news:news><news:publication><news:name>명주일보</news:name><news:language>ko</news:language></news:publication><news:publication_date>{dt.isoformat()}</news:publication_date><news:title>{html.escape(t, quote=False)}</news:title></news:news></url>' for dt, n, t in items)
open(f'{D}/sitemap-news.xml', 'w', encoding='utf8').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">' + body + '</urlset>\n')
print(f'명주 뉴스 사이트맵: 48시간 내 {len(items)}건, 보도자료 전재 {dropped}건 제외, 48시간 초과 {old}건')
