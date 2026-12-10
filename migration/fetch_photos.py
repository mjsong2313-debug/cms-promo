#!/usr/bin/env python3
"""migration/<site>.json 의 사진 URL을 내려받아 migration/photos/<site>/ 에 저장하고
<site>.local.json(image=/uploads/migrated/<site>/파일) 과 photo_report.csv 를 만든다. 네트워크가 열린 곳(GitHub Actions·PC·서버)에서 실행."""
import json, os, sys, urllib.request, urllib.parse, hashlib, csv, time
here = os.path.dirname(os.path.abspath(__file__))
MAGIC = {b'\xff\xd8\xff': 'jpg', b'\x89PNG': 'png', b'RIFF': 'webp', b'GIF8': 'gif'}
rep = [['site', 'no', 'result', 'bytes', 'url']]
for site in sys.argv[1:] or ['songan', 'myeongju']:
    items = json.load(open(os.path.join(here, site + '.json'), encoding='utf8'))
    d = os.path.join(here, 'photos', site); os.makedirs(d, exist_ok=True)
    for i, it in enumerate(items, 1):
        u = it.get('image')
        if not u: continue
        res, n = 'fail', 0
        for attempt in range(3):
            try:
                host = urllib.parse.urlparse(u)
                req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; MigrationBot/1.0)', 'Referer': f'{host.scheme}://{host.netloc}/'})
                data = urllib.request.urlopen(req, timeout=40).read(); n = len(data)
                ext = next((e for m, e in MAGIC.items() if data.startswith(m)), None)
                if not ext or n < 5000: res = 'not-image-or-tiny'; break
                fn = f'{i:03d}-{hashlib.md5(u.encode()).hexdigest()[:8]}.{ext}'
                open(os.path.join(d, fn), 'wb').write(data)
                it['image'] = f'/uploads/migrated/{site}/{fn}'; res = 'ok'; break
            except Exception as e:
                res = 'err:' + type(e).__name__; time.sleep(2)
        if res != 'ok': it['image'] = ''  # 못 받은 사진은 비워 둠(원본 URL은 .json 에 남아 있음)
        rep.append([site, i, res, n, u]); time.sleep(0.3)
    json.dump(items, open(os.path.join(here, site + '.local.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
csv.writer(open(os.path.join(here, 'photo_report.csv'), 'w', newline='', encoding='utf-8-sig')).writerows(rep)
print('ok', sum(1 for r in rep if r[2] == 'ok'), 'fail', sum(1 for r in rep[1:] if r[2] != 'ok'))
