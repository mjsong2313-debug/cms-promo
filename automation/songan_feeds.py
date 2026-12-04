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
def rfc(iso): return datetime.datetime.fromisoformat(iso).strftime('%a, %d %b %Y %H:%M:%S %z')
items = ''.join(f'<item><title>{E(t)}</title><link>{BASE}/article/{n}.html</link><guid>{BASE}/article/{n}.html</guid><pubDate>{rfc(p)}</pubDate><description>{E(d)}</description></item>' for p, n, t, d in arts[:30])
open(f'{D}/rss.xml', 'w', encoding='utf8').write(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>송안일보</title><link>{BASE}/</link><description>송안일보 최신 기사</description><language>ko</language>{items}</channel></rss>')
pages = ['index.html', 'about.html', 'contact.html', 'corrections.html', 'editorial-policy.html', 'ethics.html', 'privacy.html', 'reader-committee.html', 'youth.html', 'region.html', 'staff.html'] + [os.path.relpath(x, D) for x in sorted(glob.glob(f'{D}/section/*.html'))]
urls = ''.join(f'<url><loc>{BASE}/{x if x != "index.html" else ""}</loc></url>' for x in pages if os.path.exists(f'{D}/{x}'))
urls += ''.join(f'<url><loc>{BASE}/article/{n}.html</loc><lastmod>{p[:10]}</lastmod></url>' for p, n, t, d in arts)
open(f'{D}/sitemap.xml', 'w', encoding='utf8').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')

# 3) 구글 뉴스 사이트맵 (최근 48시간 기사만)
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
PRESS = lambda n: (lambda t: any(k in t for k in ('보도자료','뉴스와이어')) and '편집국 작성' not in t)(open(f'{D}/article/{n}.html', encoding='utf8').read())
recent = [a for a in arts if not PRESS(a[1]) and (now - datetime.datetime.fromisoformat(a[0])).total_seconds() <= 48*3600]
nitems = ''.join(f'<url><loc>{BASE}/article/{n}.html</loc><news:news><news:publication><news:name>송안일보</news:name><news:language>ko</news:language></news:publication><news:publication_date>{p}</news:publication_date><news:title>{E(t)}</news:title></news:news></url>' for p, n, t, d in recent)
open(f'{D}/sitemap-news.xml', 'w', encoding='utf8').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">{nitems}</urlset>')
print('feeds ok: articles', len(arts), '뉴스사이트맵', len(recent))
