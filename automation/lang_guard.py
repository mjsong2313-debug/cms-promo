#!/usr/bin/env python3
"""두 신문 후처리(매 게재 후 실행).
1) 한글 비율이 낮은 기사(영문 외신 보도자료 등)는 noindex 처리하고 sitemap·news sitemap·rss 에서 뺀다(언어 불일치로 색인 품질을 깎지 않게).
2) 명주일보 SearchAction 주소를 실제 검색 페이지(search.html?q=)로 바로잡는다."""
import re, glob, os
SITES = {'songan-demo': 'article/*.html', 'hangyeol-demo': 'a_*.html'}
for d, pat in SITES.items():
    bad = []
    for f in glob.glob(f'{d}/{pat}'):
        s = open(f, encoding='utf8').read()
        t = (re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S) or re.search(r'<title>(.*?)</title>', s, re.S))
        m = re.search(r'<meta name="description" content="([^"]*)"', s)
        txt = re.sub(r'<[^>]+>', '', (t.group(1) if t else '') + ' ' + (m.group(1) if m else ''))
        core = re.sub(r'[\s\W\d_]', '', txt)
        if core and len(re.findall(r'[가-힣]', txt)) < 0.3 * len(core):
            bad.append(os.path.relpath(f, d))
            n = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex,follow">', s)
            if n != s: open(f, 'w', encoding='utf8').write(n)
    for x in ('sitemap.xml', 'sitemap-news.xml', 'rss.xml'):
        p = f'{d}/{x}'
        if not (os.path.exists(p) and bad): continue
        s = o = open(p, encoding='utf8').read()
        for b in bad:
            s = re.sub(r'<url>(?:(?!</url>).)*?' + re.escape(b) + r'(?:(?!</url>).)*?</url>', '', s, flags=re.S)
            s = re.sub(r'(?:<!--cms-rss-' + re.escape(b) + r'-->\s*)?<item>(?:(?!</item>).)*?' + re.escape(b) + r'(?:(?!</item>).)*?</item>', '', s, flags=re.S)
        if s != o: open(p, 'w', encoding='utf8').write(s)
    print(d, '외국어 기사 noindex·목록 제외:', len(bad))
p = 'hangyeol-demo/index.html'
if os.path.exists(p):
    s = open(p, encoding='utf8').read(); n = re.sub(r'(hangyeol-demo)/home\.html\?q=\{search_term_string\}', r'\1/search.html?q={search_term_string}', s)
    if n != s: open(p, 'w', encoding='utf8').write(n); print('명주일보 SearchAction 수정')
