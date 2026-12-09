#!/usr/bin/env python3
"""구글 뉴스봇 점검 보정(멱등): ①작성자 Organization→Person(편집인 송명주) ②송안일보 기사 주소를 .html로 통일."""
import re, glob, json
B='https://mjsong2313-debug.github.io/cms-promo'
def person(site):
    return {"@type":"Person","name":"송명주","jobTitle":"편집인·기자","url":f"{B}/{site}/about.html"}
n=0
# 송안일보: canonical/og:url/JSON-LD 주소에 .html 붙이기
for f in glob.glob('songan-demo/article/*.html'):
    s=o=open(f,encoding='utf8').read()
    s=re.sub(r'(cms-promo/songan-demo/article/\d+)(?=["#<])',r'\1.html',s)
    s=s.replace('"author":{"@type":"NewsMediaOrganization","name":"송안일보","url":"%s/songan-demo/"}'%B,'"author":'+json.dumps(person('songan-demo'),ensure_ascii=False,separators=(',',':')))
    if s!=o: open(f,'w',encoding='utf8').write(s); n+=1
# 명주일보: author Organization → Person
for f in glob.glob('hangyeol-demo/a_*.html'):
    s=o=open(f,encoding='utf8').read()
    s=re.sub(r'"author": \{"@type": "Organization", "name": "[^"]*"\}','"author": '+json.dumps(person('hangyeol-demo'),ensure_ascii=False),s)
    if s!=o: open(f,'w',encoding='utf8').write(s); n+=1
print('seo_fix: 수정',n,'개 파일')
