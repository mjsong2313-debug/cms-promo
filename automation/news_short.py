#!/usr/bin/env python3
"""기사 → 쇼츠(9:16, 무음, ~14초) 자동 제작. 음성 없음, AI 생성 이미지 없음(기사에 붙은 사진·그래픽만 사용).
사용: python automation/news_short.py [--max 2] [--hours 30] [--out shorts/news]
출력: <out>/<YYYYMMDD>/<paper>_<id>.mp4 + <out>/meta.jsonl(업로더용) + <out>/done.json(중복 방지)
음악은 올릴 때 플랫폼 라이브러리에서 고른다(편마다 다른 곡)."""
import re, os, sys, glob, json, html, datetime, subprocess, urllib.request, tempfile, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = sys.argv; arg = lambda k, d: A[A.index(k)+1] if k in A else d
MAX = int(arg('--max', 2)); HOURS = int(arg('--hours', 30)); OUT = arg('--out', 'shorts/news')
B = 'https://mjsong2313-debug.github.io/cms-promo'
SITES = [('송안일보', 'songan-demo', 'songan-demo/article/*.html', 'songan-demo/article/{}'), ('명주일보', 'hangyeol-demo', 'hangyeol-demo/a_*.html', 'hangyeol-demo/{}')]
W, H = 1080, 1920
def F(s, w='Bold'):
    import glob as g
    c = g.glob(f'/usr/share/fonts/**/NotoSansCJK*-{w}.*', recursive=True) or g.glob('/usr/share/fonts/**/NotoSansCJK*-Bold.*', recursive=True) or g.glob('/usr/share/fonts/**/*CJK*.*', recursive=True)
    if not c: raise SystemExit('한글 글꼴 없음')
    try: return ImageFont.truetype(c[0], s, index=1)
    except Exception: return ImageFont.truetype(c[0], s)
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
os.makedirs(OUT, exist_ok=True); dp = f'{OUT}/done.json'
done = set(json.load(open(dp))) if os.path.exists(dp) else set()

def meta(raw):
    m = re.search(r'"datePublished":\s*"([^"]+)"', raw); h = re.search(r'"headline":\s*"((?:[^"\\]|\\.)*)"', raw)
    d = re.search(r'<meta name="description" content="([^"]*)"', raw); im = re.search(r'"image":\s*\[?\s*"([^"]+)"', raw)
    if not (m and h): return None
    try: dt = datetime.datetime.fromisoformat(m.group(1))
    except ValueError: return None
    if dt.tzinfo is None: dt = dt.replace(tzinfo=datetime.timezone(datetime.timedelta(hours=9)))
    return dict(dt=dt, title=json.loads('"'+h.group(1)+'"'), desc=html.unescape(d.group(1)) if d else '', img=im.group(1) if im else '')

def photo(u, site):
    if not u: return None
    try:
        if u.startswith('http'):
            if u.startswith(B):  # 우리 사이트의 이미지는 저장소 파일을 직접 쓴다
                p = u.replace(B + '/', '')
                return Image.open(p).convert('RGB') if os.path.exists(p) else None
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
            data = urllib.request.urlopen(req, timeout=15).read(); t = tempfile.NamedTemporaryFile(suffix='.img', delete=False); t.write(data); t.close()
            return Image.open(t.name).convert('RGB')
        for p in (u, f'{site}/{u}', u.lstrip('/')):
            if os.path.exists(p): return Image.open(p).convert('RGB')
    except Exception as e: print('사진 실패', u[:60], e)
    return None

def cover(im, w, h, dy=0.5):
    r = max(w/im.width, h/im.height); im = im.resize((int(im.width*r)+1, int(im.height*r)+1))
    x = (im.width-w)//2; y = int((im.height-h)*dy); return im.crop((x, y, x+w, y+h))

def wrap(d, t, f, mw, maxl):
    out, cur = [], ''
    for ch in t:
        if d.textlength(cur+ch, font=f) > mw: out.append(cur); cur = ch.lstrip()
        else: cur += ch
    if cur: out.append(cur)
    return out[:maxl]

def facts(desc):
    ss = [s.strip() for s in re.split(r'(?<=[.다요])\s+', desc) if s.strip()]
    ok = [s for s in ss if 8 <= len(s) <= 70]; return ok[:3] if ok else ss[:1]

def frames(paper, ph, title, fl, dt, tmp):
    if ph.width/ph.height > 1.2:  # 가로 사진·그래픽은 글자가 잘리지 않게 폭에 맞춰 놓고 뒤는 흐린 배경
        bg = cover(ph, W, H).filter(ImageFilter.GaussianBlur(40)); fg = ph.resize((W, int(ph.height*W/ph.width)))
        bg.paste(fg, (0, 560 - 0 + (700-fg.height)//2 if fg.height < 700 else 260))
    else: bg = cover(ph, W, H)
    s1 = bg.copy(); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for y in range(900, H): od.line([(0, y), (W, y)], fill=(0, 0, 0, min(230, int((y-900)*0.35))))
    s1 = Image.alpha_composite(s1.convert('RGBA'), ov); d = ImageDraw.Draw(s1)
    d.rounded_rectangle((60, 90, 60+d.textlength(paper, font=F(44))+56, 170), 14, fill=(200, 30, 45, 255)); d.text((88, 100), paper, font=F(44), fill='white')
    lines = wrap(d, title, F(72), W-120, 4); y = H-120-len(lines)*92
    for l in lines: d.text((60, y), l, font=F(72), fill='white', stroke_width=2, stroke_fill=(0, 0, 0)); y += 92
    s1.convert('RGB').save(f'{tmp}/s1.png')
    blur = bg.filter(ImageFilter.GaussianBlur(28)).convert('RGBA'); blur = Image.alpha_composite(blur, Image.new('RGBA', (W, H), (0, 0, 0, 150))); d = ImageDraw.Draw(blur)
    d.text((70, 260), '핵심만', font=F(54), fill=(255, 200, 60)); y = 400
    for f_ in fl:
        ls = wrap(d, f_, F(58, 'Medium'), W-190, 5); d.ellipse((70, y+22, 94, y+46), fill=(255, 200, 60))
        for l in ls: d.text((120, y), l, font=F(58, 'Medium'), fill='white'); y += 80
        y += 60
    blur.convert('RGB').save(f'{tmp}/s2.png')
    e = Image.new('RGB', (W, H), (18, 22, 34)); d = ImageDraw.Draw(e)
    d.text((W//2, 760), paper, font=F(96), fill='white', anchor='mm'); d.text((W//2, 900), '기사 전문은 프로필 링크에서', font=F(48, 'Medium'), fill=(255, 200, 60), anchor='mm')
    d.text((W//2, 1010), dt.strftime('%Y.%m.%d 보도'), font=F(40, 'Medium'), fill=(190, 195, 205), anchor='mm')
    d.text((W//2, H-150), '사진·자료 출처는 기사 본문 참조', font=F(34, 'Medium'), fill=(150, 155, 165), anchor='mm'); e.save(f'{tmp}/s3.png')

def render(tmp, out):
    cmd = ['ffmpeg', '-y', '-loglevel', 'error']; fcs = []; 
    for i, (n, sec) in enumerate([(1, 5), (2, 6), (3, 3)]):
        cmd += ['-loop', '1', '-framerate', '30', '-t', str(sec), '-i', f'{tmp}/s{n}.png']
        z = "1+0.0007*on" if n != 2 else "1.1-0.0007*on"
        fcs.append(f"[{i}:v]scale=1188:2112,zoompan=z='{z}':d=1:s={W}x{H}:fps=30,format=yuv420p[v{i}]")
    cmd += ['-filter_complex', ';'.join(fcs)+';[v0][v1][v2]concat=n=3:v=1:a=0[o]', '-map', '[o]', '-an', '-c:v', 'libx264', '-crf', '21', '-preset', 'veryfast', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)

made = 0; mf = open(f'{OUT}/meta.jsonl', 'a', encoding='utf8')
for paper, site, pat, urlf in SITES:
    cand = []
    for f in glob.glob(pat):
        raw = open(f, encoding='utf8').read(); m = meta(raw)
        if not m or (now-m['dt']).total_seconds() > HOURS*3600 or m['dt'] > now+datetime.timedelta(hours=1): continue
        key = f'{site}/{os.path.basename(f)}'
        if key in done: continue
        m.update(key=key, f=f, own=m['img'].startswith(B) or not m['img'].startswith('http')); cand.append(m)
    cand.sort(key=lambda x: (not x['own'], -x['dt'].timestamp()))  # 우리가 쓴 사진·그래픽 기사 우선
    n = 0
    for m in cand:
        if n >= MAX: break
        ph = photo(m['img'], site)
        if ph is None or min(ph.size) < 400: print('건너뜀(사진 없음/작음):', m['title'][:30]); continue
        day = m['dt'].strftime('%Y%m%d'); os.makedirs(f'{OUT}/{day}', exist_ok=True)
        name = f"{site.split('-')[0]}_{re.sub(r'[^0-9A-Za-z]', '', os.path.basename(m['f']).split('.')[0])}.mp4"; out = f'{OUT}/{day}/{name}'
        with tempfile.TemporaryDirectory() as tmp:
            frames(paper, ph, m['title'], facts(m['desc']), m['dt'], tmp); render(tmp, out)
        url = f"{B}/{urlf.format(os.path.basename(m['f']))}"
        mf.write(json.dumps({'file': f'{day}/{name}', 't': m['title'][:95], 'd': f"{m['desc']}\n\n기사 전문: {url}\n{paper} · 사진·자료 출처는 기사 본문 참조"}, ensure_ascii=False)+'\n')
        done.add(m['key']); n += 1; made += 1; print('제작:', out)
json.dump(sorted(done), open(dp, 'w'), ensure_ascii=False)
print('news_short: 제작', made, '편')
