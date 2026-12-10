#!/usr/bin/env python3
"""정적 기사(songan-demo/article, hangyeol-demo/a_*.html) -> 엔진 import.js용 JSON (사진 URL·설명·출처 포함)."""
import re, json, html, os, glob
def ex(path):
    s = open(path, encoding='utf8').read()
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    if not m: return None
    j = json.loads(m.group(1)); g = j.get('@graph', [j]); a = next((x for x in g if x.get('@type') == 'NewsArticle'), None)
    if not a: return None
    art = re.search(r'<article.*?</article>', s, re.S).group(0)
    fig = re.search(r'<figure class="photo".*?</figure>', art, re.S)
    img = alt = cred = ''
    if fig:
        f = fig.group(0)
        mm = re.search(r'src="([^"]+)"', f); img = html.unescape(mm.group(1)) if mm else ''
        mm = re.search(r'alt="([^"]*)"', f); alt = html.unescape(mm.group(1)) if mm else ''
        mm = re.search(r'<figcaption>.*?<span>(.*?)</span>', f, re.S); cred = html.unescape(re.sub(r'<[^>]+>', '', mm.group(1))).strip() if mm else ''
    b = re.sub(r'<header.*?</header>', '', art, flags=re.S); b = re.sub(r'<figure.*?</figure>', '', b, flags=re.S)
    ps = [html.unescape(re.sub(r'<[^>]+>', '', p)).strip() for p in re.findall(r'<p[^>]*>(.*?)</p>', b, re.S)]
    ps = [p for p in ps if p]
    return dict(title=a['headline'], body='\n\n'.join(ps), published_at=a['datePublished'][:19].replace('T', ' '), summary=a.get('description', ''),
                category=a.get('articleSection', ''), old_url=os.path.basename(path), origin='release', image=img, image_alt=alt, image_credit=cred)
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
for name, pat in (('songan', 'songan-demo/article/*.html'), ('myeongju', 'hangyeol-demo/a_*.html')):
    out = [x for x in map(ex, sorted(glob.glob(os.path.join(root, pat)))) if x and len(x['body']) > 80]
    json.dump(out, open(os.path.join(here, name + '.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    print(name, len(out), 'photos:', sum(1 for x in out if x['image']))
