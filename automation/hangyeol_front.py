#!/usr/bin/env python3
"""명주일보 첫 화면의 '최신 기사'와 '섹션별 주요뉴스'를 search-index.json 최신 기사로 다시 채운다.
사용: python3 automation/hangyeol_front.py hangyeol-demo"""
import datetime, html, json, pathlib, re, sys

root = pathlib.Path(sys.argv[1])
idx = json.loads((root / 'search-index.json').read_text(encoding='utf-8'))
arts = sorted((a for a in idx if a.get('p')), key=lambda a: (a['p'][:10], a['u']), reverse=True)
esc = lambda s: html.escape(s, quote=False)

def thumb(u):
    f = root / u
    m = f.exists() and re.search(r'<img src="([^"]*(?:assets/news|static/news|korea\.kr/newsWeb|file\.newswire)[^"]*)"', f.read_text(encoding='utf-8'))
    return m.group(1) if m else 'static/og-default.png'

def latest_li(a):
    by = '명주일보' if a['u'].startswith('a_hg') else '정책브리핑'
    return (f'<li><a href="{a["u"]}">{esc(a["t"])}</a><span class="meta"><span class="cat">{esc(a["s"])}</span> '
            f'<time>{a["p"][5:7]}.{a["p"][8:10]}</time> · {by}</span></li>')

# 큰 자리(머리기사·섹션 블록·포토·섹션별 주요뉴스)는 최신순으로 채우되 같은 기사를 두 번 싣지 않는다
def by_of(a):
    return '명주일보' if a['u'].startswith('a_hg') else '정책브리핑'

def real(a):
    return thumb(a['u']) != 'static/og-default.png'

def pic(u, extra):
    src = thumb(u)
    ref = ' referrerpolicy="no-referrer"' if src.startswith('http') else ''
    return f'<img src="{src}" alt=""{ref} {extra} decoding="async">'

def meta_of(a):
    return f'<span class="meta"><span class="cat">{esc(a["s"])}</span> <time>{a["p"][5:7]}.{a["p"][8:10]}</time> · {by_of(a)}</span>'

def front(page):
    used = set()

    def take(n, ok=lambda a: True):
        got = [a for a in arts if a['u'] not in used and ok(a)][:n]
        used.update(a['u'] for a in got)
        return got

    def heroes(m):
        slides = ''.join(
            f'<article class="nw-lead"><a href="{a["u"]}">{pic(a["u"], "width=\"960\" height=\"600\"")}</a><div class="cap">'
            f'<span class="nw-badge">{esc(a["s"])}</span><h2><a href="{a["u"]}">{esc(a["t"])}</a></h2><p>{esc(a["d"])}</p></div></article>'
            for a in take(m.group(2).count('class="nw-lead"'), real))
        return m.group(1) + slides + m.group(3)

    page = re.sub(r'(<!--/cms-slides-->)((?:<article class="nw-lead">.*?</article>)+)()', heroes, page, count=1, flags=re.S)

    def block(m):
        name = m.group(2)
        n = m.group(3).count('<li>')
        lead = take(1, lambda a: a['s'] == name and real(a))
        rest = take(n, lambda a: a['s'] == name)
        if not lead:
            return m.group(0)
        a = lead[0]
        lis = ''.join(f'<li><a href="{x["u"]}">{esc(x["t"])}</a>{meta_of(x)}</li>' for x in rest)
        th = pic(a['u'], 'width="640" height="400" loading="lazy"')
        return (f'{m.group(1)}<div class="nw-bgrid"><div class="nw-bl"><a class="nw-th" href="{a["u"]}" tabindex="-1" aria-hidden="true">{th}</a>'
                f'<h3><a href="{a["u"]}">{esc(a["t"])}</a></h3><p>{esc(a["d"])}</p>{meta_of(a)}</div><ul class="plain nw-bl2">{lis}</ul></div></section>')

    page = re.sub(r'(<section class="block nw-block"><div class="bh"><h2><a href="section_[a-z]+\.html">([^<]+)</a></h2>(?:(?!</section>).)*?)<div class="nw-bgrid">((?:(?!</section>).)*)</section>',
                  block, page, flags=re.S)

    def photos(m):
        cards = ''.join(f'<a class="nw-ph" href="{a["u"]}">{pic(a["u"], "width=\"640\" height=\"400\" loading=\"lazy\"")}<span>{esc(a["t"])}</span></a>'
                        for a in take(m.group(2).count('class="nw-ph"'), real))
        return m.group(1) + cards + '</div>'

    page = re.sub(r'(<div class="nw-pgrid">)((?:<a class="nw-ph".*?</a>)+)</div>', photos, page, count=1, flags=re.S)

    def card2(m):
        top = take(3, lambda a: a['s'] == m.group(2))
        if not top:
            return m.group(0)
        lis = ''.join(f'<li><a href="{a["u"]}">{esc(a["t"])}</a></li>' for a in top)
        th = pic(top[0]['u'], 'width="640" height="400" loading="lazy"')
        return f'{m.group(1)}<a class="nw-th" href="{top[0]["u"]}" tabindex="-1" aria-hidden="true">{th}</a><ul>{lis}</ul></div>'

    return re.sub(r'(<div class="sl-card"><h3><a href="section_[a-z]+\.html">([^<]+)</a>.*?</h3>).*?</ul></div>', card2, page, flags=re.S)

now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
today = f'{now.year}년 {now.month}월 {now.day}일 {"월화수목금토일"[now.weekday()]}요일'

for name in ('index.html', 'home.html'):
    f = root / name
    old = f.read_text(encoding='utf-8')
    new = re.sub(r'(<h2>최신 기사</h2><ul class="plain">).*?(</ul>)',
                 lambda m: m.group(1) + ''.join(map(latest_li, arts[:6])) + m.group(2), old, count=1, flags=re.S)
    new = front(new)
    new = re.sub(r'(<span class="today">)[^<]*(</span>)', lambda m: m.group(1) + today + m.group(2), new, count=1)
    if new != old:
        f.write_text(new, encoding='utf-8')
        print('갱신', name)
