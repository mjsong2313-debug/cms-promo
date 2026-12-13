#!/usr/bin/env python3
"""JYP route short v2: every shot moves; no photo that contradicts the caption. Silent output (add platform music)."""
import os, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(HERE, "..", "photos")
OUT = sys.argv[1] if len(sys.argv) > 1 else "jyp_v2.mp4"
F = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"; W, H, FPS = 1080, 1920, 30
PINK, YEL = "#ff4d9d", "#ffd84d"
def font(s): return ImageFont.truetype(F, s)
def text(d, t, y, size, fill="white", stroke=6):
    f = font(size); lines = []; cur = ""
    for w in t.split():
        n = (cur + " " + w).strip()
        if d.textlength(n, font=f) <= W - 120: cur = n
        else: lines.append(cur); cur = w
    for l in lines + [cur]:
        d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=fill, stroke_width=stroke, stroke_fill="black"); y += int(size * 1.25)
    return y
def layer(draw):
    im = Image.new("RGBA", (W, H)); draw(ImageDraw.Draw(im)); a = np.array(im)
    bgr = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2BGR); al = a[..., 3:4].astype(np.uint16)
    return bgr.astype(np.uint16) * al, 255 - al
def over(frame, lay, dy=0):
    pm, inv = lay
    if dy:
        M = np.float32([[1, 0, 0], [0, 1, dy]])
        pm = cv2.warpAffine(pm, M, (W, H)); inv = cv2.warpAffine(inv, M, (W, H), borderValue=255)[..., None]
    return ((pm + frame.astype(np.uint16) * inv) // 255).astype(np.uint8)
def photo(n, x0, x1, z0, z1):
    """full-screen photo, pans from x0 to x1 (0..1) while zooming z0->z1"""
    im = cv2.imread(f"{P}/jyp_{n}.jpg"); h, w = im.shape[:2]; base = max(W / w, H / h)
    def at(t):
        s = base * (z0 + (z1 - z0) * t); x = x0 + (x1 - x0) * t
        M = np.float32([[s, 0, -(w * s - W) * x], [0, s, -(h * s - H) * 0.5]])
        return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)
    return at
def shade(fr): return cv2.convertScaleAbs(fr, alpha=0.72)
def solid(rgb):
    def at(t):
        fr = np.full((H, W, 3), rgb[::-1], np.uint8)
        for k in range(-2, 12):   # moving diagonal stripes
            x = int(k * 220 + t * 260)
            cv2.line(fr, (x, 0), (x - 700, H), tuple(int(c) + 14 for c in rgb[::-1]), 70, cv2.LINE_AA)
        return fr
    return at
def head(top, sub=None, tag=None):
    def f(d):
        y = text(d, top, 190, 88)
        if sub: text(d, sub, y + 10, 64, YEL)
        if tag: text(d, tag, 1500, 40)
    return f
shots = []  # (seconds, background(t), [(layer, delay_seconds)], extra(frame,t))
def add(sec, bg, layers, extra=None, dim=True): shots.append((sec, bg, layers, extra, dim))
add(1.7, photo(6, .5, .5, 1.0, 1.16), [
    (layer(lambda d: text(d, "HOW TO GET TO", 200, 96)), 0),
    (layer(lambda d: text(d, "JYP", 330, 220, PINK, 9)), 0),
    (layer(lambda d: text(d, "TWICE & STRAY KIDS", 1400, 74, YEL)), .25),
    (layer(lambda d: text(d, "by subway", 1520, 64)), .45)])
add(1.4, photo(1, .05, .65, 1.0, 1.1), [(layer(head("1. Take Subway", "LINE 8 (pink)")), 0)])
add(1.5, photo(4, .15, .85, 1.02, 1.12), [(layer(head("2. Get off at", "GANGDONG-GU OFFICE (812)")), 0)])
def arrow(fr, t):
    y = int(1330 - 70 * (t * 2.2 % 1))
    cv2.arrowedLine(fr, (540, y + 150), (540, y - 60), (77, 216, 255), 34, cv2.LINE_AA, tipLength=.45)
    return fr
def sign(d):
    d.rounded_rectangle((200, 470, 880, 1050), 48, fill="#ffd200", outline="black", width=12)
    for s, y, sz in (("EXIT", 510, 150), ("2", 660, 300)):
        d.text(((W - d.textlength(s, font=font(sz))) / 2, y), s, font=font(sz), fill="black")
add(1.8, solid((20, 0, 43)), [(layer(lambda d: text(d, "3. Go out at", 250, 92)), 0), (layer(sign), .15),
    (layer(lambda d: text(d, "About 500 m on foot", 1560, 64, YEL)), .5)], arrow, False)
PTS = [(220, 1440), (540, 1060), (840, 660)]
def route(fr, t):
    p = min(1, t / .75); segs = [(PTS[0], PTS[1]), (PTS[1], PTS[2])]; tip = PTS[0]
    for i, (a, b) in enumerate(segs):
        q = max(0, min(1, p * 2 - i))
        if q > 0:
            tip = (int(a[0] + (b[0] - a[0]) * q), int(a[1] + (b[1] - a[1]) * q))
            cv2.line(fr, a, tip, (77, 216, 255), 18, cv2.LINE_AA)
    for pt in (PTS[0], PTS[2]):
        cv2.circle(fr, pt, 38, (157, 77, 255), -1, cv2.LINE_AA); cv2.circle(fr, pt, 38, (255, 255, 255), 6, cv2.LINE_AA)
    cv2.circle(fr, tip, 24, (255, 255, 255), -1, cv2.LINE_AA)
    return fr
def labels(d):
    text(d, "THE ROUTE", 190, 92)
    d.text((290, 1415), "Exit 2", font=font(56), fill="white"); d.text((620, 560), "JYP", font=font(72), fill="white")
    text(d, "Simplified drawing. Check a map app.", 1600, 40)
add(1.7, solid((14, 27, 44)), [(layer(labels), 0)], route, False)
add(1.9, photo(6, .5, .5, 1.3, 1.0), [(layer(head("JYP Center", "205 Gangdong-daero", "Outside only. Not open to the public.")), 0)])
add(2.2, photo(1, .65, .1, 1.05, 1.18), [
    (layer(lambda d: text(d, "More K-pop agency routes", 420, 88)), 0),
    (layer(lambda d: text(d, "Follow @seoulbylocals", 820, 68, YEL)), .3),
    (layer(lambda d: text(d, "Photos: LERK, Mobius6, Explicit (CC BY-SA 4.0). Cropped, text added. Route: Visit Seoul", 1420, 34, "white", 3)), 0)])
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-c:v", "libx264", "-preset", "slow", "-b:v", "2200k", "-maxrate", "3000k", "-bufsize", "4M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for sec, bg, layers, extra, dim in shots:
    n = round(sec * FPS)
    for i in range(n):
        t = i / (n - 1); fr = bg(t)
        if dim: fr = shade(fr)
        if extra: fr = extra(fr, t)
        for lay, delay in layers:
            k = (i / FPS - delay) / .18
            if k >= 0: fr = over(fr, lay, int(40 * (1 - min(1, k))) if i or delay else 0)
        enc.stdin.write(fr.tobytes())
enc.stdin.close(); sys.exit(enc.wait())
