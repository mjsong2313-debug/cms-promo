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

def card(m):
    name = m.group(2)
    top = [a for a in arts if a['s'] == name][:3]
    if not top:
        return m.group(0)
    src = thumb(top[0]['u'])
    ref = ' referrerpolicy="no-referrer"' if src.startswith('http') else ''
    lis = ''.join(f'<li><a href="{a["u"]}">{esc(a["t"])}</a></li>' for a in top)
    return (f'{m.group(1)}<a class="nw-th" href="{top[0]["u"]}" tabindex="-1" aria-hidden="true">'
            f'<img src="{src}" alt=""{ref} width="640" height="400" loading="lazy" decoding="async"></a><ul>{lis}</ul></div>')

now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
today = f'{now.year}년 {now.month}월 {now.day}일 {"월화수목금토일"[now.weekday()]}요일'

for name in ('index.html', 'home.html'):
    f = root / name
    old = f.read_text(encoding='utf-8')
    new = re.sub(r'(<h2>최신 기사</h2><ul class="plain">).*?(</ul>)',
                 lambda m: m.group(1) + ''.join(map(latest_li, arts[:6])) + m.group(2), old, count=1, flags=re.S)
    new = re.sub(r'(<div class="sl-card"><h3><a href="section_[a-z]+\.html">([^<]+)</a>.*?</h3>).*?</ul></div>',
                 card, new, flags=re.S)
    new = re.sub(r'(<span class="today">)[^<]*(</span>)', lambda m: m.group(1) + today + m.group(2), new, count=1)
    if new != old:
        f.write_text(new, encoding='utf-8')
        print('갱신', name)
