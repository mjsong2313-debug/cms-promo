#!/usr/bin/env python3
"""쿠팡 파트너스 오픈 API로 상품 정보·이미지를 받아 릴스 스펙(JSON)을 만든다.
사전 준비(대표님이 직접): 쿠팡 파트너스 가입 후 발급한 키를 환경변수로 지정
  export COUPANG_ACCESS_KEY=...  COUPANG_SECRET_KEY=...
사용: python3 coupang_fetch.py "부산 호텔" --limit 5 --out specs/busan_hotel.json
주의: 시간당 호출 제한이 있으니(약 30회) 한 번에 적게 부른다. 키는 파일에 저장하지 않는다.
※ 여행·티켓 상품이 오픈 API 검색에 나오는지는 아직 확인하지 못했다. 안 나오면
  쿠팡 파트너스 화면에서 직접 고른 상품의 사진을 images 에 넣고 make_reel.py 만 쓰면 된다.
"""
import os, sys, json, hmac, hashlib, time, argparse, urllib.request, urllib.parse
HOST = 'https://api-gateway.coupang.com'
BASE = '/v2/providers/affiliate_open_api/apis/openapi/v1'

def auth(method, path_query):
    path, _, query = path_query.partition('?')
    dt = time.strftime('%y%m%dT%H%M%SZ', time.gmtime())
    sig = hmac.new(os.environ['COUPANG_SECRET_KEY'].encode(), (dt + method + path + query).encode(), hashlib.sha256).hexdigest()
    return f"CEA algorithm=HmacSHA256, access-key={os.environ['COUPANG_ACCESS_KEY']}, signed-date={dt}, signature={sig}"

def search(keyword, limit):
    pq = BASE + '/products/search?' + urllib.parse.urlencode({'keyword': keyword, 'limit': limit, 'subId': 'reels'})
    req = urllib.request.Request(HOST + pq, headers={'Authorization': auth('GET', pq), 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(req, timeout=30))['data']['productData']

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('keyword'); ap.add_argument('--limit', type=int, default=5); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    if not os.environ.get('COUPANG_ACCESS_KEY'): sys.exit('COUPANG_ACCESS_KEY / COUPANG_SECRET_KEY 환경변수가 필요합니다')
    items = search(a.keyword, a.limit)
    spec = {'id': os.path.splitext(os.path.basename(a.out))[0], 'headline': f'{a.keyword} 추천 {len(items)}선',
            'script': [f"{i+1}번, {p['productName'][:30]}" for i, p in enumerate(items)] + ['가격은 수시로 바뀌니 링크에서 확인하세요'],
            'cta': '나중에 볼 수 있게 저장해 두세요', 'images': [p['productImage'] for p in items],
            'links': [p['productUrl'] for p in items], 'credit': '쿠팡',
            'disclosure': '이 게시물은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.',
            'hashtags': [a.keyword.replace(' ', ''), '여행정보', '추천', '쿠팡파트너스', '꿀팁']}
    json.dump(spec, open(a.out, 'w', encoding='utf8'), ensure_ascii=False, indent=1); print('스펙 저장', a.out)
if __name__ == '__main__': main()
