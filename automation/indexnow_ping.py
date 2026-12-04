#!/usr/bin/env python3
"""새 기사 주소를 IndexNow(빙·네이버 등)로 알린다. 푸시·Pages 배포 후 실행. 실패해도 게재에는 영향 없음.
사용: indexnow_ping.py   (git 직전 커밋에서 추가된 기사 html만 전송)"""
import subprocess, json, os, re, urllib.request, hashlib
HOST = 'mjsong2313-debug.github.io'
SITES = {'songan-demo': r'^songan-demo/article/\d+\.html$', 'hangyeol-demo': r'^hangyeol-demo/a_[A-Za-z0-9_]+\.html$'}
changed = subprocess.run(['git', 'diff', '--name-only', '--diff-filter=A', 'HEAD~1', 'HEAD'], capture_output=True, text=True).stdout.split()
for site, pat in SITES.items():
    urls = [f'https://{HOST}/cms-promo/{f}' for f in changed if re.match(pat, f)]
    if not urls: print(site, '새 기사 없음'); continue
    key = hashlib.sha256((site + 'cms-promo-indexnow').encode()).hexdigest()[:32]
    kf = f'{site}/{key}.txt'
    if not os.path.exists(kf): print(site, '키 파일 없음 → 건너뜀'); continue
    body = json.dumps({'host': HOST, 'key': key, 'keyLocation': f'https://{HOST}/cms-promo/{site}/{key}.txt', 'urlList': urls}).encode()
    req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body, headers={'Content-Type': 'application/json; charset=utf-8'})
    try: print(site, len(urls), '건 전송, 응답', urllib.request.urlopen(req, timeout=20).status)
    except Exception as e: print(site, '전송 실패', e)
