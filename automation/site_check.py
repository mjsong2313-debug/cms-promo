#!/usr/bin/env python3
"""명주일보(hangyeol-demo)·송안일보(songan-demo) 정적 사이트 점검. 읽기 전용.
사용: python automation/site_check.py [hangyeol-demo songan-demo]
점검: 깨진 내부 링크/자원, 빈 title·description, 한결일보 잔재, 기사 중복·날짜 이상, 사이트맵 불일치, RSS."""
import os, re, sys, json, collections
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote
from xml.etree import ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES_BASE = "https://mjsong2313-debug.github.io/cms-promo/"


class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.links = []; s.title = ""; s._t = False; s.meta = {}; s.h1 = 0; s.text = []
    def handle_starttag(s, tag, a):
        a = dict(a)
        if tag == "title": s._t = True
        if tag == "h1": s.h1 += 1
        if tag == "meta":
            k = a.get("name") or a.get("property")
            if k: s.meta[k] = a.get("content", "")
        for k in ("href", "src"):
            if a.get(k): s.links.append((tag, a[k]))
        if tag == "link" and a.get("rel") == "canonical": s.meta["canonical"] = a.get("href", "")
    def handle_endtag(s, tag):
        if tag == "title": s._t = False
    def handle_data(s, d):
        if s._t: s.title += d
        s.text.append(d)


def check(site):
    base = os.path.join(ROOT, site)
    prefix = "/cms-promo/%s/" % site
    files = [os.path.join(dp, f) for dp, _, fs in os.walk(base) for f in fs]
    htmls = [f for f in files if f.endswith(".html")]
    issues = collections.defaultdict(list)
    titles = collections.defaultdict(list)
    for f in htmls:
        rel = os.path.relpath(f, base)
        raw = open(f, encoding="utf-8", errors="replace").read()
        p = P(); p.feed(raw)
        t = p.title.strip()
        if not t: issues["빈 title"].append(rel)
        titles[t].append(rel)
        if not p.meta.get("description", "").strip(): issues["description 없음"].append(rel)
        if "한결" in raw: issues["한결 문자열 포함"].append(rel)
        if p.h1 != 1 and rel.startswith("a_") or (p.h1 != 1 and "article" in rel): issues["h1 개수 이상"].append(rel)
        for tag, l in p.links:
            u = urlparse(l)
            if u.scheme in ("http", "https", "mailto", "tel", "javascript", "data") or l.startswith("#") or not l.strip():
                continue
            path = unquote(u.path)
            if path.startswith(prefix): tgt = os.path.join(base, path[len(prefix):])
            elif path.startswith("/"): tgt = os.path.join(ROOT, path.lstrip("/"))  # 루트 상대: Pages에서는 깨짐
            else: tgt = os.path.normpath(os.path.join(os.path.dirname(f), path))
            if path.startswith("/") and not path.startswith(prefix):
                issues["루트 절대경로(프로젝트 경로 밖)"].append("%s -> %s" % (rel, l)); continue
            if os.path.isdir(tgt): tgt = os.path.join(tgt, "index.html")
            if not os.path.exists(tgt): issues["깨진 내부 링크/자원"].append("%s -> %s" % (rel, l))
    for t, fs in titles.items():
        if t and len(fs) > 1 and not all(x.startswith(("section", "region")) for x in fs):
            issues["title 중복"].append("%s : %s" % (t[:50], ", ".join(fs[:3])))
    # 사이트맵
    sm = os.path.join(base, "sitemap.xml")
    if os.path.exists(sm):
        try:
            locs = [e.text for e in ET.parse(sm).getroot().iter() if e.tag.endswith("loc")]
            for loc in locs:
                if not loc: continue
                path = unquote(urlparse(loc).path)
                tgt = os.path.join(base, path[len(prefix):]) if path.startswith(prefix) else None
                if tgt is None: issues["사이트맵 URL이 Pages 경로 아님"].append(loc)
                elif not os.path.exists(tgt if not os.path.isdir(tgt) else os.path.join(tgt, "index.html")):
                    issues["사이트맵 → 없는 파일"].append(loc)
        except Exception as e:
            issues["사이트맵 파싱 오류"].append(str(e))
    else:
        issues["sitemap.xml 없음"].append(site)
    rss = os.path.join(base, "rss.xml")
    if os.path.exists(rss):
        try: ET.parse(rss)
        except Exception as e: issues["rss.xml 파싱 오류"].append(str(e))
    print("\n=== %s  (html %d개, 전체 파일 %d개)" % (site, len(htmls), len(files)))
    if not issues: print("이상 없음")
    for k, v in issues.items():
        print("- %s: %d건" % (k, len(v)))
        for x in v[:5]: print("    ", x)
    return issues



def extra(site):
    """블로그 점검 기준 추가 항목: 필수 게재사항 자리표시자, 구조화 데이터 누락, 주간 자체기사 비율(보도자료 구분)."""
    import datetime
    base = os.path.join(ROOT, site)
    arts = [f for f in os.listdir(base) if f.startswith("a_") and f.endswith(".html")] if site.startswith("hangyeol") else \
           [os.path.join("article", f) for f in os.listdir(os.path.join(base, "article")) if f.endswith(".html")]
    weeks = collections.defaultdict(lambda: [0, 0]); miss = collections.Counter()
    for a in arts:
        raw = open(os.path.join(base, a), encoding="utf-8", errors="replace").read()
        m = re.search(r'"datePublished"\s*:\s*"([^"]+)"', raw)
        if not m: miss["datePublished 없음"] += 1; continue
        if not re.search(r'"dateModified"', raw): miss["dateModified 없음"] += 1
        if not re.search(r'"image"', raw): miss["image 없음"] += 1
        press = ("보도자료" in raw or "뉴스와이어" in raw) and "편집국 작성" not in raw
        y, w, _ = datetime.date.fromisoformat(m.group(1)[:10]).isocalendar()
        weeks[(y, w)][0 if press else 1] += 1
    print("\n--- %s 추가 점검" % site)
    for k, v in miss.items(): print("  구조화 데이터 누락 %s: %d건" % (k, v))
    home = open(os.path.join(base, "index.html"), encoding="utf-8", errors="replace").read()
    ph = [x for x in ("등록번호 000", "전화 02-0000", "이메일 000", "청소년보호책임자 000", "등록연월일 0000") if x in home]
    if ph: print("  필수 게재사항 자리표시자 남음(실제 값 필요):", ", ".join(ph))
    for (y, w), (pr, own) in sorted(weeks.items())[-4:]:
        tot = pr + own
        print("  %d년 %d주: 전체 %d건 중 자체기사 %d건 (%.0f%%) %s" % (y, w, tot, own, 100.0 * own / tot, "" if own / tot >= 0.3 else "← 신문법 시행령 30% 미달"))


if __name__ == "__main__":
    sites = sys.argv[1:] or ["hangyeol-demo", "songan-demo"]
    bad = 0
    for s in sites: bad += len(check(s)); extra(s)
    sys.exit(1 if bad else 0)
