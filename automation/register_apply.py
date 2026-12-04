#!/usr/bin/env python3
"""신문사 등록·도메인 확정 후 한 번에 반영하는 스크립트.
1) site_config.json 에 값을 채운다(빈 값은 건드리지 않음)  2) python automation/register_apply.py          → 미리보기(변경 건수만)
3) python automation/register_apply.py --apply   → 실제 반영(백업 후)   [--paper songan|myeongju 로 한 곳만 가능]
반영 내용: 등록번호·등록연월일·전화·이메일·청소년보호책임자 자리표시자 교체 / 도메인 전환(모든 주소·사이트맵·RSS·robots·IndexNow) /
 네이버·구글·빙 소유확인 메타 삽입 / 워크플로 SITE_PUBLISH_URL 갱신 / 사이트맵 재생성 / 점검 실행."""
import sys, os, re, json, glob, argparse, shutil, subprocess, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
ap = argparse.ArgumentParser(); ap.add_argument('--apply', action='store_true'); ap.add_argument('--paper', choices=['songan', 'myeongju']); a = ap.parse_args()
cfg = json.load(open('site_config.json', encoding='utf8'))
TEXT = ('.html', '.xml', '.txt', '.json')

def placeholder_rules(c):
    r = []
    if c['regno']: r.append((r'등록번호 000\b', f"등록번호 {c['regno']}"))
    if c['regdate']: r.append((r'등록연월일 0000\.00\.00', f"등록연월일 {c['regdate']}"))
    if c['phone']: r.append((r'02-0000', c['phone']))
    if c['email']: r += [(r'이메일 000\b', f"이메일 {c['email']}"), (r'이메일: 000\b', f"이메일: {c['email']}"), (r'이메일: 편집국 이메일', f"이메일: {c['email']}")]
    if c['youth_officer']: r.append((r'청소년보호책임자 000\b', f"청소년보호책임자 {c['youth_officer']}"))
    return r

def meta_tags(c):
    t = []
    if c['naver_verification']: t.append(f'<meta name="naver-site-verification" content="{c["naver_verification"]}">')
    if c['google_verification']: t.append(f'<meta name="google-site-verification" content="{c["google_verification"]}">')
    if c['bing_verification']: t.append(f'<meta name="msvalidate.01" content="{c["bing_verification"]}">')
    return t

def process(key):
    c = cfg[key]; d = c['dir']; rules = placeholder_rules(c); metas = meta_tags(c)
    dom = c['domain'].strip().rstrip('/'); old = c['base'].rstrip('/'); new_base = dom if dom and dom != old else None
    changed = {'치환': 0, '주소': 0, '메타': 0}
    files = [f for f in glob.glob(f'{d}/**/*', recursive=True) if f.endswith(TEXT) and os.path.isfile(f)]
    for f in files:
        s = o = open(f, encoding='utf8').read()
        for pat, rep in rules: s = re.sub(pat, rep, s)
        if s != o: changed['치환'] += 1
        o2 = s
        if new_base: s = s.replace(old, new_base)
        if s != o2: changed['주소'] += 1
        if metas and f.endswith(('index.html', 'home.html')) and os.path.dirname(f) == d:
            for m in metas:
                nm = re.search(r'name="([^"]+)"', m).group(1)
                if f'name="{nm}"' not in s: s = s.replace('</head>', m + '\n</head>', 1); changed['메타'] += 1
        if a.apply and s != o: open(f, 'w', encoding='utf8').write(s)
    print(f'[{c["name"]}] 변경 파일 — 자리표시자 {changed["치환"]} / 주소 {changed["주소"]} / 소유확인 메타 {changed["메타"]}')
    left = sum(len(re.findall(r'등록번호 000|02-0000|이메일: ?000|이메일 000|청소년보호책임자 000|등록연월일 0000', open(f, encoding='utf8').read())) for f in files)
    print(f'   아직 남은 자리표시자(config 미입력 항목): {left}건')
    return new_base, old

def main():
    papers = [a.paper] if a.paper else ['songan', 'myeongju']
    if a.apply:
        stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); bk = os.path.join(os.path.dirname(ROOT), 'backup', f'register_{stamp}'); os.makedirs(bk, exist_ok=True)
        for k in papers: shutil.copytree(cfg[k]['dir'], f"{bk}/{cfg[k]['dir']}")
        for f in ('robots.txt', 'site_config.json', '.github/workflows/daily-news.yml'): shutil.copy(f, bk + '/' + os.path.basename(f))
        print('백업:', bk)
    moves = {}
    for k in papers: moves[k] = process(k)
    if not a.apply: print('\n(미리보기) 실제 반영은 --apply'); return
    wf = '.github/workflows/daily-news.yml'; w = open(wf, encoding='utf8').read(); rb = open('robots.txt', encoding='utf8').read()
    for k, (new_base, old) in moves.items():
        if not new_base: continue
        cfg[k]['base'] = new_base
        rb = rb.replace(old, new_base)
        if k == 'myeongju':   # 명주일보 생성기는 SITE_PUBLISH_URL 로 주소를 읽는다
            w = re.sub(r'\n\s+SITE_PUBLISH_URL:.*', '', w)
            w = w.replace('          SLOT:', f'          SITE_PUBLISH_URL: {new_base}\n          SLOT:', 1)
        # 도메인 루트 배포용 robots.txt / CNAME 은 사이트 폴더에 같이 둔다
        host = re.sub(r'^https?://', '', new_base).split('/')[0]
        open(f"{cfg[k]['dir']}/robots.txt", 'w', encoding='utf8').write(f"User-agent: *\nAllow: /\n\nSitemap: {new_base}/sitemap.xml\nSitemap: {new_base}/sitemap-news.xml\n")
        print(f'[{cfg[k]["name"]}] 도메인 전환 {old} → {new_base}  (배포 시 CNAME={host})')
    open(wf, 'w', encoding='utf8').write(w); open('robots.txt', 'w', encoding='utf8').write(rb)
    json.dump(cfg, open('site_config.json', 'w', encoding='utf8'), ensure_ascii=False, indent=2)
    subprocess.run([sys.executable, 'automation/songan_feeds.py', 'songan-demo']); subprocess.run([sys.executable, 'automation/news_sitemap_filter.py']); subprocess.run([sys.executable, 'automation/site_check.py'])
    print('\n다음 단계(사람이 할 일): ① 네이버 서치어드바이저 사이트 등록→소유확인→사이트맵·RSS 제출 ② 구글 서치콘솔 등록→사이트맵 제출 ③ 빙 웹마스터 도구(IndexNow 키 파일은 이미 사이트에 있음)')
main()
