#!/usr/bin/env python3
"""명주일보(hangyeol-demo) 뉴스 사이트맵에서 보도자료 전재 기사를 뺀다.
이유: 구글 뉴스는 원본을 그대로 옮기거나 단어만 바꾼 기사를 뉴스에서 막도록 요구하고, 네이버는 문장 유사도가 높은 기사를 자체기사로 보지 않는다.
일반 sitemap.xml과 기사 페이지는 그대로 두므로 색인에는 영향 없음."""
import re, os, sys
D = 'hangyeol-demo'
p = f'{D}/sitemap-news.xml'
if not os.path.exists(p): sys.exit(0)
s = open(p, encoding='utf8').read(); out = []; dropped = 0
for m in re.finditer(r'<url>.*?</url>', s, re.S):
    u = m.group(0); loc = re.search(r'<loc>.*/([^/<]+\.html)</loc>', u)
    f = f'{D}/{loc.group(1)}' if loc else None
    raw = open(f, encoding='utf8').read() if f and os.path.exists(f) else ''
    if any(k in raw for k in ('보도자료', '뉴스와이어')) and '편집국 작성' not in raw: dropped += 1; continue
    out.append(u)
head = s[:s.index('<url>')] if '<url>' in s else s.replace('</urlset>', '')
open(p, 'w', encoding='utf8').write(head + '\n'.join(out) + '\n</urlset>\n')
print('명주 뉴스 사이트맵: 보도자료 전재', dropped, '건 제외, 남음', len(out))
