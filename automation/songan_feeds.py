#!/usr/bin/env python3
"""송안일보 rss.xml·sitemap.xml 생성 + 루트 절대경로 링크를 상대경로로 정리. 사용: songan_feeds.py <songan-demo 폴더>"""
import sys, os, re, glob, html, datetime
D = sys.argv[1].rstrip('/')
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from siteconf import base as _b
BASE = _b('songan')
E = html.escape
# 1) 링크 정리 (루트 절대경로 → 상대경로)
for f in glob.glob(f'{D}/**/*.html', recursive=True):
    depth = os.path.relpath(f, D).count(os.sep)
    pre = '../' * depth
    s = open(f, encoding='utf8').read(); o = s
    s = re.sub(r'<link rel="manifest" href="/manifest.webmanifest">\n?', '', s)
    s = s.replace('href="/rss.xml"', f'href="{pre}rss.xml"').replace('href="/sitemap"', f'href="{pre}sitemap.xml"').replace('href="/ads-inquiry"', f'href="{pre}contact.html"')
    if s != o: open(f, 'w', encoding='utf8').write(s)

# 0) 이미지 없는 기사에 기본 OG 이미지 연결 (구글 뉴스 권장: image 필수)
DEF = BASE + '/static/og-default.png'
for f in glob.glob(f'{D}/article/*.html'):
    s = open(f, encoding='utf8').read()
    if 'og:image"' not in s:
        s = s.replace('<meta property="og:title"', f'<meta property="og:image" content="{DEF}">\n<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n<meta name="twitter:image" content="{DEF}">\n<meta property="og:title"', 1)
    if '"image"' not in s: s = s.replace('"datePublished"', f'"image":["{DEF}"],"datePublished"', 1)
    open(f, 'w', encoding='utf8').write(s)

# 0-1) 공유 버튼 주소 바로잡기: 템플릿 복제 때 경로 없이 호스트만 남은 인코딩 주소(…github.io%2Farticle%2F9)를 현재 사이트 주소로 교체
from urllib.parse import quote
_SH = re.compile(r'https%3A%2F%2F[^%&"]+%2Farticle%2F(\d+)')
for f in glob.glob(f'{D}/article/*.html'):
    s = open(f, encoding='utf8').read(); t = _SH.sub(lambda m: quote(BASE, safe='') + '%2Farticle%2F' + m.group(1), s)
    if t != s: open(f, 'w', encoding='utf8').write(t)
# 2) 기사 목록
arts = []
for f in glob.glob(f'{D}/article/*.html'):
    s = open(f, encoding='utf8').read()
    n = os.path.basename(f)[:-5]
    t = re.search(r'<h1>(.*?)</h1>', s, re.S); d = re.search(r'<meta name="description" content="(.*?)"', s)
    p = re.search(r'"datePublished":"([^"]+)"', s)
    if t and p: arts.append((p.group(1), n, re.sub('<.*?>', '', t.group(1)).strip(), html.unescape(d.group(1)) if d else ''))
arts.sort(reverse=True)

# 3) 사이트 내 검색: 검색창이 가리키던 /search(없는 주소)를 실제 search.html + search-index.json 으로 연결
import json as _json
_idx = [{'u': f'article/{n}.html', 't': t, 'd': d[:160], 'p': p} for p, n, t, d in arts]
open(f'{D}/search-index.json', 'w', encoding='utf8').write(_json.dumps(_idx, ensure_ascii=False, separators=(',', ':')))
_tpl = open(f'{D}/about.html', encoding='utf8').read()
_body = ('<h1>기사 검색</h1><form class="search" action="search.html" method="get" role="search" style="display:flex!important;gap:6px"><input type="search" id="q" name="q" placeholder="기사 검색" aria-label="기사 검색" maxlength="60" style="flex:1"><button type="submit">검색</button></form>'
  '<p id="msg"></p><ul id="res"></ul><script>(function(){var q=new URLSearchParams(location.search).get("q")||"";var i=document.getElementById("q");i.value=q;if(!q)return;'
  'fetch("search-index.json").then(function(r){return r.json()}).then(function(a){var k=q.toLowerCase().split(/\\s+/).filter(Boolean);'
  'var h=a.filter(function(x){var t=(x.t+" "+x.d).toLowerCase();return k.every(function(w){return t.indexOf(w)>-1})});'
  'var e=function(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;","\\"":"&quot;"}[c]})};'
  'document.getElementById("msg").textContent=h.length?h.length+"건":"검색 결과가 없습니다.";'
  'document.getElementById("res").innerHTML=h.slice(0,50).map(function(x){return "<li><a href=\\""+x.u+"\\">"+e(x.t)+"</a><br><small>"+e(x.d)+"</small></li>"}).join("")})})()</script>')
import re as _re
_o = _re.sub(r'(<article class="article page">).*?(</article>)', lambda m: m.group(1) + _body + m.group(2), _tpl, count=1, flags=_re.S)
_o = _re.sub(r'<title>.*?</title>', '<title>기사 검색 - 송안일보</title>', _o, count=1)
_o = _re.sub(r'<script type="application/ld\+json">.*?</script>', '', _o, flags=_re.S)
_o = _re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex,follow">', _o)
_o = _re.sub(r'<link rel="canonical"[^>]*>', '', _o)
open(f'{D}/search.html', 'w', encoding='utf8').write(_o)
# 검색창: 존재하지 않는 /search → search.html, 데모 CSS 가 숨기던 .search 복원, SearchAction 주소 수정
for f in glob.glob(f'{D}/**/*.html', recursive=True):
    t = open(f, encoding='utf8').read(); n = t.replace('action="/search"', f'action="{BASE}/search.html"').replace('.search,.stg-bar', '.stg-bar').replace(f'{BASE}/search?q=', f'{BASE}/search.html?q=')
    if n != t: open(f, 'w', encoding='utf8').write(n)

def rfc(iso): return datetime.datetime.fromisoformat(iso).strftime('%a, %d %b %Y %H:%M:%S %z')
items = ''.join(f'<item><title>{E(t)}</title><link>{BASE}/article/{n}.html</link><guid>{BASE}/article/{n}.html</guid><pubDate>{rfc(p)}</pubDate><description>{E(d)}</description></item>' for p, n, t, d in arts[:30])
open(f'{D}/rss.xml', 'w', encoding='utf8').write(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>송안일보</title><link>{BASE}/</link><description>송안일보 최신 기사</description><language>ko</language>{items}</channel></rss>')
pages = ['index.html', 'about.html', 'contact.html', 'corrections.html', 'editorial-policy.html', 'ethics.html', 'privacy.html', 'reader-committee.html', 'youth.html', 'region.html', 'staff.html'] + [os.path.relpath(x, D) for x in sorted(glob.glob(f'{D}/section/*.html'))]
urls = ''.join(f'<url><loc>{BASE}/{x if x != "index.html" else ""}</loc></url>' for x in pages if os.path.exists(f'{D}/{x}'))
urls += ''.join(f'<url><loc>{BASE}/article/{n}.html</loc><lastmod>{p[:10]}</lastmod></url>' for p, n, t, d in arts)
open(f'{D}/sitemap.xml', 'w', encoding='utf8').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')

# 3) 구글 뉴스 사이트맵 (최근 48시간 기사만)
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
PRESS = lambda n: (lambda t: any(k in re.sub(r'\(출처:[^)]*\)','',t) for k in ('보도자료','뉴스와이어')) and '편집국 작성' not in t)(open(f'{D}/article/{n}.html', encoding='utf8').read())
recent = [a for a in arts if not PRESS(a[1]) and (now - datetime.datetime.fromisoformat(a[0])).total_seconds() <= 48*3600]
nitems = ''.join(f'<url><loc>{BASE}/article/{n}.html</loc><news:news><news:publication><news:name>송안일보</news:name><news:language>ko</news:language></news:publication><news:publication_date>{p}</news:publication_date><news:title>{E(t)}</news:title></news:news></url>' for p, n, t, d in recent)
open(f'{D}/sitemap-news.xml', 'w', encoding='utf8').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">{nitems}</urlset>')
print('feeds ok: articles', len(arts), '뉴스사이트맵', len(recent))
