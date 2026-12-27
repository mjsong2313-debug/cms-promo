#!/usr/bin/env python3
"""송안일보 지도의 '기사 N건' 표시를 지역 페이지의 실제 기사 수로 맞춘다. 사용: songan_map_counts.py songan-demo"""
import glob, os, re, sys
root = sys.argv[1]
def count(rel):
    s = open(os.path.join(root, 'region', rel), encoding='utf-8').read()
    return len(set(re.findall(r'article/\d+\.html', s[s.find('<main'):s.find('</main>')].split('<aside')[0])))
cache = {}
pat = re.compile(r'(<a href="(?:[./]*region/|\.\./)?((?:seoul|gyeonggi|incheon)/[a-z-]+\.html|[a-z-]+-(?:gu|si|gun)\.html)"[^>]*><title>[^<·]*?)(?: · 기사 \d+건)?(</title>)')
changed = 0
for f in glob.glob(root + '/**/*.html', recursive=True):
    s = open(f, encoding='utf-8').read()
    if 'sudomap' not in s:
        continue
    def fix(m):
        rel = m.group(2) if '/' in m.group(2) else os.path.basename(os.path.dirname(f)) + '/' + m.group(2)
        if rel not in cache:
            cache[rel] = count(rel)
        return m.group(1) + (f' · 기사 {cache[rel]}건' if cache[rel] else '') + m.group(3)
    new = pat.sub(fix, s)
    if new != s:
        open(f, 'w', encoding='utf-8').write(new); changed += 1
print('지도 숫자 갱신', changed, '파일 / 지역', len(cache), '/ 종로', cache.get('seoul/jongno-gu.html'))
