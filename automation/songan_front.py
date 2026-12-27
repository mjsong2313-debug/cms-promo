#!/usr/bin/env python3
"""송안일보 첫 화면(메인 슬라이드·섹션 블록·지역뉴스 목록·날짜)을 최신 기사로 다시 채운다.
사용: python3 automation/songan_front.py songan-demo"""
import datetime, html, pathlib, re, sys

root = pathlib.Path(sys.argv[1])
KST = datetime.timezone(datetime.timedelta(hours=9))
esc = html.escape

def meta(s, pat):
    m = re.search(pat, s)
    return html.unescape(m.group(1)) if m else ''

arts = []
for f in (root / 'article').glob('*.html'):
    s = f.read_text(encoding='utf-8')
    when = meta(s, r'"datePublished":"([^"]+)"')
    if not when or re.search(r'<meta name="robots" content="noindex', s):
        continue
    dt = datetime.datetime.fromisoformat(when.replace('Z', '+00:00')).astimezone(KST)
    arts.append(dict(id=int(f.stem), dt=dt, t=meta(s, r'<h1>(.*?)</h1>'), d=meta(s, r'<meta name="description" content="([^"]*)"'),
                     sec=meta(s, r'"articleSection":"([^"]+)"'), img=meta(s, r'<figure class="photo"><img[^>]*?src="([^"]+)"')))
arts.sort(key=lambda a: (a['dt'].date(), a['id']), reverse=True)
# 큰 자리에는 실사진 기사를 먼저(수치 그래픽 g_ 는 뒤), 같은 조건이면 최신순
big = lambda pool: sorted(pool, key=lambda a: (a['dt'].date(), bool(a['img']) and '/g_' not in a['img'], bool(a['img']), a['id']), reverse=True)

def stamp(a):
    utc = a['dt'].astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    return f'<time datetime="{utc}">{a["dt"]:%m.%d %H:%M}</time>'

def img(a, extra):
    return f'<img referrerpolicy="no-referrer" src="{esc(a["img"])}" alt="" {extra}>'

def slide(i, a):
    pic = f'<a href="article/{a["id"]}.html" tabindex="-1" aria-hidden="true">{img(a, ("fetchpriority=\"high\"" if not i else "loading=\"lazy\"") + " width=\"960\" height=\"540\"")}</a>' if a['img'] else ''
    state = 'slide on" data-i="0"' if not i else f'slide" data-i="{i}" inert'
    return (f'<article class="{state}>\n      {pic}\n      <div class="cap"><span class="cat">{a["sec"]}</span><h2><a href="article/{a["id"]}.html">{esc(a["t"])}</a></h2>'
            f'<p>{esc(a["d"])}</p></div>\n    </article>')

def card(a, lead=False):
    th = (f'<a class="th " href="article/{a["id"]}.html" tabindex="-1" aria-hidden="true">'
          f'{img(a, "decoding=\"async\" width=\"640\" height=\"400\"" if lead else "decoding=\"async\" loading=\"lazy\"")}</a>') if a['img'] else ''
    sm = f'<p>{esc(a["d"])}</p>' if lead else ''
    return (f'<article class="card {"lead" if lead else ""}">{th}<div class="tx"><h3><a href="article/{a["id"]}.html">{esc(a["t"])}</a></h3>{sm}'
            f'<div class="meta"><span class="cat">{a["sec"]}</span> {stamp(a)}</div></div></article>')

f = root / 'index.html'
s = f.read_text(encoding='utf-8')
hero = big([a for a in arts if a['img']])[:5]
s, n1 = re.subn(r'(<div class="slides">\s*).*?</article>(?=\s*<button)', lambda m: m.group(1) + '\n    '.join(slide(i, a) for i, a in enumerate(hero)), s, count=1, flags=re.S)

def block(m):
    name = re.search(r'\.html">([^<]+)</a></h2>', m.group(1)).group(1)
    top = {a['id'] for a in hero}   # 머리기사에 실은 것은 아래에서 뺀다
    pool = [a for a in arts if a['sec'] == name and a['id'] not in top]
    if not pool:
        return m.group(0)
    lead = big(pool)[0]
    sub = [a for a in pool if a is not lead][:4]
    return f'{m.group(1)}<div class="bgrid">{card(lead, True)}<div class="bsub">{"".join(map(card, sub))}</div></div></section>'

s, n2 = re.subn(r'(<section class="block"[^>]*><div class="bh">(?:(?!</section>).)*?)<div class="bgrid">(?:(?!</section>).)*</section>', block, s, flags=re.S)

def plain(m):
    n = m.group(2).count('<li>')
    lis = ''.join(f'<li><a href="article/{a["id"]}.html">{esc(a["t"])}</a><span class="meta"><span class="cat">{a["sec"]}</span> {stamp(a)}</span></li>' for a in [x for x in arts if x not in hero][:n])
    return m.group(1) + lis + '</ul>'

s, n3 = re.subn(r'(<ul class="plain">)(.*?)</ul>', plain, s, count=1, flags=re.S)
now = datetime.datetime.now(KST)
s = re.sub(r'(<span class="today">)[^<]*', lambda m: f'{m.group(1)}{now.year}년 {now.month}월 {now.day}일 {"월화수목금토일"[now.weekday()]}요일', s, count=1)
f.write_text(s, encoding='utf-8')
print(f'송안 첫 화면: 기사 {len(arts)} / 슬라이드 {n1} / 섹션 {n2} / 목록 {n3}')
