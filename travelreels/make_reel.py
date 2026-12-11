#!/usr/bin/env python3
"""여행·숙소 릴스 자동 제작기 (무료 도구만 사용).
사용: python3 make_reel.py specs/샘플.json out/
스펙(JSON): name, headline, script[](한 줄=한 장면), images[](경로/URL), cta, disclosure, credit, hashtags[]
산출: <out>/<id>.mp4 (1080x1920, 약 20~40초), <out>/<id>_caption.txt
음성: edge-tts(ko-KR-SunHiNeural) -> 실패하면 gTTS. 자막은 영상에 굽는다. 화면 효과는 서서히 확대(켄 번즈).
"""
import sys, os, json, re, asyncio, subprocess, tempfile, urllib.request, hashlib
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crop916 import crops, cover_resize, W, H

FPS = 30
FONTS = ['/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', '/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc',
         'C:/Windows/Fonts/malgunbd.ttf', '/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf']
VOICE = 'ko-KR-SunHiNeural'

def font(sz):
    for p in FONTS:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz, index=0) if p.endswith('.ttc') else ImageFont.truetype(p, sz)
    raise SystemExit('한글 글꼴을 찾지 못했습니다')

def load_img(src, cache):
    if src.startswith('http'):
        p = os.path.join(cache, hashlib.md5(src.encode()).hexdigest() + '.img')
        if not os.path.exists(p):
            req = urllib.request.Request(src, headers={'User-Agent': 'travelreels/1.0'})
            open(p, 'wb').write(urllib.request.urlopen(req, timeout=30).read())
        src = p
    img = cv2.imdecode(np.fromfile(src, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None: raise SystemExit('사진을 읽지 못했습니다: ' + src)
    return img

def dur(path):
    o = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path])
    return float(o.decode().strip())

def tts(text, out):
    try:
        import edge_tts
        async def go():
            await edge_tts.Communicate(text, VOICE, rate='+8%').save(out)
        asyncio.run(asyncio.wait_for(go(), 40))
        if os.path.getsize(out) > 1000: return 'edge'
    except Exception as e:
        print('edge-tts 실패 -> gTTS:', type(e).__name__)
    from gtts import gTTS
    gTTS(text, lang='ko').save(out); return 'gtts'

def wrap(draw, text, f, maxw):
    lines, cur = [], ''
    for ch in text:
        if draw.textlength(cur + ch, font=f) > maxw and cur:
            lines.append(cur); cur = ch
        else: cur += ch
    lines.append(cur); return lines

def caption_layer(text, big=False):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = font(78 if big else 62); lines = wrap(d, text, f, W - 140)
    lh = int(f.size * 1.35); y = (H // 2 + 220) if not big else (H // 2 - lh * len(lines) // 2)
    for ln in lines:
        w = d.textlength(ln, font=f); x = (W - w) / 2
        for dx, dy in ((4, 4), (-3, 3), (3, -3), (0, 5)):
            d.text((x + dx, y + dy), ln, font=f, fill=(0, 0, 0, 200))
        d.text((x, y), ln, font=f, fill=(255, 255, 255, 255)); y += lh
    return np.array(lay)

def blend(frame, lay):
    a = lay[:, :, 3:4].astype(np.float32) / 255.0
    return (frame * (1 - a) + lay[:, :, [2, 1, 0]] * a).astype(np.uint8)

def main():
    spec_p, out = sys.argv[1], sys.argv[2]
    sp = json.load(open(spec_p, encoding='utf8')); os.makedirs(out, exist_ok=True)
    rid = sp.get('id') or os.path.splitext(os.path.basename(spec_p))[0]
    tmp = tempfile.mkdtemp(); cache = os.path.join(tmp, 'c'); os.makedirs(cache)
    lines = ([sp['headline']] if sp.get('headline') else []) + sp['script'] + ([sp['cta']] if sp.get('cta') else [])
    imgs = []
    for s in sp['images']:
        img = load_img(s, cache); imgs += crops(img, 1)   # 사진마다 가장 볼만한 9:16 구간
    if len(imgs) < 3: raise SystemExit('사진이 3장 이상 필요합니다')
    # 음성: 한 줄씩 만들어 길이에 맞춰 장면 길이를 정한다
    seg = []; engine = ''
    for i, ln in enumerate(lines):
        p = os.path.join(tmp, f'v{i}.mp3'); engine = tts(ln, p); seg.append((ln, p, dur(p)))
    raw = os.path.join(tmp, 'v.raw'); cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    # 음성 이어붙이기
    lst = os.path.join(tmp, 'a.txt'); open(lst, 'w').write(''.join(f"file '{p}'\nfile '{os.path.join(tmp,'gap.mp3')}'\n" for _, p, _ in seg))
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono', '-t', '0.25', '-q:a', '9', os.path.join(tmp, 'gap.mp3')])
    audio = os.path.join(tmp, 'all.m4a')
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-af', 'loudnorm=I=-16:TP=-1.5,silenceremove=start_periods=0', '-ar', '44100', '-c:a', 'aac', '-b:a', '160k', audio])
    video = os.path.join(out, rid + '.mp4')
    enc = subprocess.Popen(cmd + ['-i', audio, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', video], stdin=subprocess.PIPE)
    n = 0
    for i, (ln, _, d) in enumerate(seg):
        base = cover_resize(imgs[i % len(imgs)]); lay = caption_layer(ln, big=(i == 0 or i == len(seg) - 1))
        frames = max(int((d + 0.25) * FPS), 12); zin = (i % 2 == 0)
        for k in range(frames):
            t = k / max(frames - 1, 1); z = 1.0 + 0.10 * (t if zin else 1 - t)
            cw, ch = int(W / z), int(H / z); x0, y0 = (W - cw) // 2, (H - ch) // 2
            fr = cv2.resize(base[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR)
            enc.stdin.write(blend(fr, lay).tobytes()); n += 1
    enc.stdin.close(); enc.wait()
    tags = ' '.join('#' + h.lstrip('#') for h in sp.get('hashtags', [])[:5])
    cap = f"{sp.get('headline','')}\n\n{sp.get('caption_body','')}\n\n{sp.get('cta','')}\n\n{sp.get('disclosure','')}\n{('사진 출처: ' + sp['credit']) if sp.get('credit') else ''}\n\n{tags}\n"
    open(os.path.join(out, rid + '_caption.txt'), 'w', encoding='utf8').write(cap)
    print(f'완료: {video} ({n/FPS:.1f}초, 음성 {engine}, 장면 {len(seg)}개)')

if __name__ == '__main__':
    main()
