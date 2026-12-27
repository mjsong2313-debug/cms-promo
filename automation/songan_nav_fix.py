#!/usr/bin/env python3
"""송안일보 기사 상단 메뉴의 현재 위치 표시를 기사 섹션에 맞춘다. 사용: songan_nav_fix.py songan-demo"""
import glob, re, sys
SEC = {'정치': 'politics', '경제': 'economy', '사회': 'society', '문화': 'culture', '스포츠': 'sports', '오피니언': 'opinion'}
n = 0
for f in glob.glob(sys.argv[1] + '/article/*.html'):
    s = open(f, encoding='utf-8').read()
    m = re.search(r'"articleSection":"([^"]+)"', s)
    nav = re.search(r'<nav class="gnb".*?</nav>', s, re.S)
    if not m or not nav:
        continue
    new = nav.group(0).replace(' aria-current="page"', '')
    if m.group(1) in SEC:
        new = new.replace(f'section/{SEC[m.group(1)]}.html"', f'section/{SEC[m.group(1)]}.html" aria-current="page"')
    if new != nav.group(0):
        open(f, 'w', encoding='utf-8').write(s.replace(nav.group(0), new)); n += 1
print('메뉴 표시 고침', n)
