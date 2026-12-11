#!/usr/bin/env python3
"""정책브리핑 보도자료 원문 수집 → automation/src/<YYYYMMDD>/<newsId>.json
목록(pageIndex)에서 newsId·제목·부처·날짜를 읽고, 상세 페이지의 첨부 PDF 를 받아 텍스트로 저장한다.
사진은 받지 않는다(정책브리핑은 사진 저작권을 갖지 않음). 사용: python3 srcpack.py <시작페이지> <끝페이지> [최대건수]"""
import html, json, os, re, subprocess, sys, tempfile, time, urllib.request

UA = {'User-Agent': 'Mozilla/5.0'}
BASE = 'https://www.korea.kr'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')


def get(url, binary=False):
    raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
    return raw if binary else raw.decode('utf-8', 'ignore')


def list_page(n):
    t = get(f'{BASE}/briefing/pressReleaseList.do?pageIndex={n}')
    items = []
    for m in re.finditer(r'pressReleaseView\.do\?newsId=(\d+)[^"\']*["\'][^>]*>(.*?)</a>', t, re.S):
        title = re.sub(r'<[^>]+>|\s+', ' ', html.unescape(m.group(2))).strip()
        if title and not any(i['id'] == m.group(1) for i in items):
            items.append({'id': m.group(1), 'title': title})
    return items


def pdf_text(url):
    raw = get(url, True)
    if not raw.startswith(b'%PDF'):
        return None
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(raw); f.flush()
        r = subprocess.run(['pdftotext', '-layout', f.name, '-'], capture_output=True, text=True)
        return r.stdout


def one(item):
    v = get(f'{BASE}/briefing/pressReleaseView.do?newsId={item["id"]}')
    d = re.search(r'(20\d\d)[.\-](\d\d)[.\-](\d\d)', re.sub(r'<[^>]+>', ' ', v))
    date = ''.join(d.groups()) if d else time.strftime('%Y%m%d')
    ym = re.search(r'<meta[^>]+og:description[^>]+content="([^"]*)"', v)
    dept = re.search(r'(?:부처|기관)[^<]{0,12}<[^>]+>\s*([가-힣·]{2,15})', v)
    text = None
    for fid in list(dict.fromkeys(re.findall(r'download\.do\?fileId=(\d+)&(?:amp;)?tblKey=GMN', v)))[:8]:
        try:
            text = pdf_text(f'{BASE}/common/download.do?fileId={fid}&tblKey=GMN')
        except Exception:
            text = None
        if text and len(text.strip()) > 200:
            break
    item.update(date=date, dept=dept.group(1) if dept else '', meta=html.unescape(ym.group(1)) if ym else '',
                text=(text or '').strip()[:9000])
    return item


def main():
    a, b = int(sys.argv[1]), int(sys.argv[2])
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 60
    n = 0
    for p in range(a, b + 1):
        for it in list_page(p):
            if n >= cap:
                return
            try:
                it = one(it)
            except Exception as e:
                print('실패', it['id'], e); continue
            d = os.path.join(OUT, it['date']); os.makedirs(d, exist_ok=True)
            fn = os.path.join(d, it['id'] + '.json')
            if os.path.exists(fn):
                continue
            json.dump(it, open(fn, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
            print('OK', it['date'], it['id'], len(it['text']), it['title'][:40]); n += 1
            time.sleep(0.5)


main()
