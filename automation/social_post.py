#!/usr/bin/env python3
"""새로 게재된 기사 링크를 SNS 에 자동 게시. 키가 없는 채널은 건너뜀(아무 일도 안 일어남). 실패해도 게재에 영향 없음.
사용: social_post.py   (git 직전 커밋에서 추가된 기사만, 신문당 최대 SOCIAL_MAX 건)
채널과 필요한 값(GitHub Secrets):
 텔레그램: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID_SONGAN, TELEGRAM_CHAT_ID_MYEONGJU   (BotFather 로 봇 생성 후 채널 관리자로 추가)
 스레드  : THREADS_USER_ID, THREADS_TOKEN  (Meta 앱 필요; 신문별로 따로 쓰려면 _SONGAN/_MYEONGJU 접미사)
 X       : X_BEARER_USER_TOKEN (OAuth2 user token, 게시 1건당 비용 발생 가능 → 기본 꺼짐, X_ENABLE=1 일 때만)
정책: 보도자료 원문 전재 기사는 게시하지 않고 '편집국 작성' 기사만 올린다(SOCIAL_INCLUDE_PRESS=1 로 변경 가능). 하루 과다 게시 방지를 위해 한 번에 SOCIAL_MAX(기본 2)건."""
import os, re, json, subprocess, sys, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from siteconf import base
SITES = {'songan': ('songan-demo', r'^songan-demo/article/\d+\.html$', '송안일보', 'SONGAN'), 'myeongju': ('hangyeol-demo', r'^hangyeol-demo/a_[A-Za-z0-9_]+\.html$', '명주일보', 'MYEONGJU')}
MAX = int(os.environ.get('SOCIAL_MAX') or 2); INC = os.environ.get('SOCIAL_INCLUDE_PRESS') == '1'
env = lambda k, sfx: os.environ.get(f'{k}_{sfx}') or os.environ.get(k) or ''
def post_json(url, data, headers=None):
    r = urllib.request.Request(url, json.dumps(data).encode(), {'Content-Type': 'application/json', **(headers or {})})
    return urllib.request.urlopen(r, timeout=20).status
changed = subprocess.run(['git', 'diff', '--name-only', '--diff-filter=A', 'HEAD~1', 'HEAD'], capture_output=True, text=True).stdout.split()
for key, (d, pat, name, sfx) in SITES.items():
    sent = 0
    for f in [x for x in changed if re.match(pat, x)]:
        if sent >= MAX: break
        h = open(f, encoding='utf8').read()
        if 'noindex' in h: continue
        press = ('보도자료' in h or '뉴스와이어' in h) and '편집국 작성' not in h
        if press and not INC: continue
        t = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S); title = re.sub(r'<[^>]+>', '', t.group(1)).strip() if t else name
        url = base(key) + '/' + f[len(d) + 1:]; text = f'[{name}] {title}\n{url}'
        tg_tok, tg_chat = os.environ.get('TELEGRAM_BOT_TOKEN'), env('TELEGRAM_CHAT_ID', sfx)
        if tg_tok and tg_chat:
            try: print(key, '텔레그램', post_json(f'https://api.telegram.org/bot{tg_tok}/sendMessage', {'chat_id': tg_chat, 'text': text}))
            except Exception as e: print(key, '텔레그램 실패', e)
        th_id, th_tok = env('THREADS_USER_ID', sfx), env('THREADS_TOKEN', sfx)
        if th_id and th_tok:
            try:
                q = urllib.parse.urlencode({'media_type': 'TEXT', 'text': text, 'access_token': th_tok})
                c = json.load(urllib.request.urlopen(urllib.request.Request(f'https://graph.threads.net/v1.0/{th_id}/threads?{q}', method='POST'), timeout=20))
                q2 = urllib.parse.urlencode({'creation_id': c['id'], 'access_token': th_tok})
                print(key, '스레드', urllib.request.urlopen(urllib.request.Request(f'https://graph.threads.net/v1.0/{th_id}/threads_publish?{q2}', method='POST'), timeout=20).status)
            except Exception as e: print(key, '스레드 실패', e)
        x_tok = env('X_BEARER_USER_TOKEN', sfx)
        if x_tok and os.environ.get('X_ENABLE') == '1':
            try: print(key, 'X', post_json('https://api.x.com/2/tweets', {'text': text[:270]}, {'Authorization': 'Bearer ' + x_tok}))
            except Exception as e: print(key, 'X 실패', e)
        sent += 1
    print(key, 'SNS 처리 기사', sent, '건' if sent else '(없음 또는 키 없음)')
