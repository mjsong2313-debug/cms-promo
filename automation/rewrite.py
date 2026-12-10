#!/usr/bin/env python3
"""수집한 보도자료(JSON)의 본문을 편집국 기사로 새로 쓴다. 키가 없으면 아무것도 바꾸지 않고 통과(지금과 동일).
사용: rewrite.py in.json   (제자리 수정)
환경: ANTHROPIC_API_KEY (필수, 없으면 통과) / REWRITE_MODEL (기본 claude-sonnet-5-5) / REWRITE_API_URL (기본 Anthropic Messages API)
안전장치(순서대로):
 1) 프롬프트: 제공된 사실만 사용, 숫자·고유명사 창작 금지, 원문 문장 복사 금지, 출처 표기, 확인 못한 것은 쓰지 않음
 2) 유사도 검사(similarity.py): 원문과 겹치는 문장이 40% 초과면 1회 재시도, 그래도 넘으면 보도자료 그대로 두고 '보도자료'로 표시(자체기사로 세지 않음)
 3) 숫자 검사: 원문에 없는 숫자가 새 기사에 나오면 폐기(사실 창작 방지)"""
import sys, os, re, json, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from similarity import overlap_ratio
KEY = os.environ.get('ANTHROPIC_API_KEY', '').strip()
MODEL = (os.environ.get('REWRITE_MODEL') or 'claude-sonnet-5-5')
URL = (os.environ.get('REWRITE_API_URL') or 'https://api.anthropic.com/v1/messages')
PROMPT = """당신은 지역·종합 인터넷신문 편집국 기자입니다. 아래 '원자료'(보도자료)의 사실만으로 기사를 새로 쓰세요.
규칙:
- 원자료에 없는 숫자·날짜·이름·장소·인용은 절대 쓰지 않는다. 모르면 쓰지 않는다.
- 원자료 문장을 그대로 옮기지 말고 문장 구조와 순서를 새로 짠다(리드→핵심 사실→배경·의미 순).
- 첫 문장에 핵심(누가·무엇을·언제)을 쓴다. 문체는 간결한 한국어 신문 문체(~했다, ~이다).
- 마지막 문단에 '{source} 자료를 바탕으로 작성했다'는 출처 문장을 한 줄 넣는다.
- 제목은 원자료 제목과 다른 표현으로 40자 이내.
JSON만 출력: {{"title":"","summary":"80자 이내 한 문장","body":"문단은 \\n\\n로 구분"}}
[원자료 제목] {title}
[원자료 본문]
{body}"""
def call(title, body, source):
    if os.environ.get('REWRITE_MOCK'): return json.loads(os.environ['REWRITE_MOCK'])
    d = json.dumps({'model': MODEL, 'max_tokens': 1500, 'messages': [{'role': 'user', 'content': PROMPT.format(title=title, body=body[:3500], source=source)}]}).encode()
    r = urllib.request.Request(URL, d, {'content-type': 'application/json', 'x-api-key': KEY, 'anthropic-version': '2023-06-01'})
    t = json.load(urllib.request.urlopen(r, timeout=90))['content'][0]['text']
    return json.loads(re.search(r'\{.*\}', t, re.S).group(0))
nums = lambda s: set(re.findall(r'\d[\d,.]*', s))
def main(p):
    items = json.load(open(p, encoding='utf8')); done = kept = 0
    if not KEY and not os.environ.get('REWRITE_MOCK'):
        # 대표 결정(12/10): 보도자료 원문 그대로의 게재는 줄이고 편집국이 다시 쓴 기사 중심으로 간다. 키가 없으면 원문 게재를 건너뛴다(RAW_PASS=1 이면 예전처럼 통과).
        if os.environ.get('RAW_PASS') == '1': print('rewrite: API 키 없음 → 원문 그대로 통과(보도자료 표기 유지)'); return
        json.dump([], open(p, 'w', encoding='utf8')); print(f'rewrite: API 키 없음 → 원문 {len(items)}건 게재 건너뜀(직접 작성 기사만 게재)'); return
    cap = int(os.environ.get('REWRITE_MAX') or 4)   # 한 번에 새로 쓰는 기사 수 상한(대량 생성 오인 방지, 구글 scaled content 정책)
    for it in items:
        if done >= cap: kept += 1; continue
        src = it['source'].replace(' 보도자료', ''); orig = it['body']; ok = False
        for _ in range(2):
            try: n = call(it['title'], orig, src)
            except Exception as e: print('rewrite 실패:', e, file=sys.stderr); break
            if nums(n['body']) - nums(orig + it['title']): print('  숫자 불일치 → 재시도'); continue
            r = overlap_ratio(orig, n['body'])
            if r <= 0.4: ok = True; break
            print(f'  유사 {r:.0%} 초과 → 재시도')
        if ok:
            it.update(title=n['title'][:60], summary=n['summary'][:120], body=n['body'], source=f'{src} 자료를 바탕으로 편집국 작성'); done += 1
        else: kept += 1
    json.dump(items, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(f'rewrite: 새로 씀 {done}건 / 원문 유지 {kept}건')
main(sys.argv[1])
