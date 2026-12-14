#!/usr/bin/env python3
"""#8 P NATION (PSY) route short. Original moving sign graphics only (no photos). Silent: add platform music."""
import subprocess, sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1] if len(sys.argv) > 1 else "pnation.mp4"
F = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"; W, H, FPS = 1080, 1920, 30
PINK, YEL, ORANGE = "#ff4d9d", "#ffd84d", "#ef7c1c"
def font(s): return ImageFont.truetype(F, s)
def text(d, t, y, size, fill="white", stroke=6):
    f = font(size); lines = []; cur = ""
    for w in t.split():
        n = (cur + " " + w).strip()
        if d.textlength(n, font=f) <= W - 110: cur = n
        else: lines.append(cur); cur = w
    for l in lines + [cur]:
        d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=fill, stroke_width=stroke, stroke_fill="black"); y += int(size * 1.25)
    return y
def center(d, t, cx, cy, size, fill):
    d.text((cx, cy), t, font=font(size), fill=fill, anchor="mm")
def bg(rgb, t):
    im = Image.new("RGB", (W, H), rgb); d = ImageDraw.Draw(im)
    hi = tuple(min(255, c + 22) for c in rgb)
    for k in range(-2, 12):
        x = k * 220 + (t * 260) % 220; d.line([(x, 0), (x - 700, H)], fill=hi, width=70)
    for i in range(18):   # moving equalizer bars
        h = 60 + 150 * abs(math.sin(t * 7 + i * 0.9))
        d.rounded_rectangle((i * 60 + 6, H - h, i * 60 + 48, H + 20), 14, fill=PINK if i % 2 else YEL)
    return im
def pop(im, draw, t, delay=0, rise=60):
    if t < delay: return
    k = min(1, (t - delay) / 0.22); lay = Image.new("RGBA", (W, H)); draw(ImageDraw.Draw(lay))
    im.paste(lay, (0, int(rise * (1 - k) ** 2)), lay)
def hook(t):
    im = bg((18, 0, 36), t)
    pop(im, lambda d: text(d, "GANGNAM STYLE", 240, 104, YEL, 9), t + .2)
    pop(im, lambda d: text(d, "PSY has his own agency", 390, 62), t + .2)
    def badge(d):
        r = 300 + 14 * math.sin(t * 12); d.ellipse((540 - r, 920 - r, 540 + r, 920 + r), fill=PINK, outline="white", width=14)
        center(d, "P NATION", 540, 920, 96, "white")
    pop(im, badge, t + .2)
    pop(im, lambda d: text(d, "How to get there by subway", 1360, 58), t, .35)
    return im
def line3(t):
    im = bg((24, 12, 4), t)
    pop(im, lambda d: text(d, "1. Take Subway", 230, 90), t)
    def sign(d):
        d.line((0, 900, W, 900), fill=ORANGE, width=70)
        for x in (180, 540, 900): d.ellipse((x - 42, 858, x + 42, 942), fill="white", outline=ORANGE, width=16)
        x = -200 + 750 * min(1, t / 1.3)
        d.rounded_rectangle((x - 180, 730, x + 180, 850), 40, fill="white")
        for i in range(3): d.rounded_rectangle((x - 140 + i * 100, 755, x - 70 + i * 100, 805), 10, fill=(40, 40, 60))
        d.ellipse((390, 1050, 690, 1350), fill=ORANGE); center(d, "3", 540, 1200, 190, "white")
        center(d, "LINE 3 (orange)", 540, 1440, 66, YEL)
    pop(im, sign, t)
    return im
def station(t):
    im = bg((4, 16, 34), t)
    pop(im, lambda d: text(d, "2. Get off at", 230, 90), t)
    def sign(d):
        d.rounded_rectangle((80, 700, 1000, 1140), 220, fill="white", outline=ORANGE, width=36)
        center(d, "Sinsa", 540, 880, 190, "black"); d.text((540, 1040), "신사", font=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 90), fill="black", anchor="mm")
    pop(im, sign, t, .1)
    def pin(d):
        y = 1330 + 40 * math.sin(t * 9)
        d.ellipse((470, y, 610, y + 140), fill=PINK); d.polygon([(482, y + 105), (598, y + 105), (540, y + 230)], fill=PINK)
        d.ellipse((512, y + 42, 568, y + 98), fill="white")
    pop(im, pin, t, .3)
    return im
def address(t):
    im = bg((12, 12, 12), t)
    pop(im, lambda d: text(d, "3. Paste into your map app", 250, 80, PINK), t)
    def box(d):
        d.rounded_rectangle((70, 700, 1010, 1180), 40, fill="white")
        center(d, "21 Nonhyeon-ro", 540, 830, 92, "black"); center(d, "151-gil", 540, 945, 92, "black")
        center(d, "Gangnam-gu, Seoul", 540, 1080, 62, (60, 60, 60))
    pop(im, box, t, .1)
    pop(im, lambda d: text(d, "SCREENSHOT THIS", 1290 + int(12 * math.sin(t * 10)), 78, YEL), t, .5)
    return im
def rules(t):
    im = bg((34, 4, 20), t)
    pop(im, lambda d: text(d, "IT IS AN OFFICE", 430, 94, PINK), t)
    pop(im, lambda d: text(d, "Not a tour spot.", 640, 72), t, .2)
    pop(im, lambda d: text(d, "Look from outside.", 760, 72), t, .4)
    pop(im, lambda d: text(d, "Keep your voice down.", 880, 62, YEL), t, .6)
    pop(im, lambda d: text(d, "Info: visitgangnam.net, pnation.com. Check before you go.", 1400, 38), t, .2)
    return im
def nxt(t):
    im = bg((0, 22, 30), t)
    pop(im, lambda d: text(d, "K-POP AGENCY #8", 260, 82, PINK), t)
    pop(im, lambda d: text(d, "HYBE  JYP  YG  SM STARSHIP  FNC  CUBE", 520, 58), t, .15)
    pop(im, lambda d: text(d, "Which one next?", 900, 100, YEL), t, .35)
    pop(im, lambda d: text(d, "Follow @seoulbylocals", 1200, 70), t, .55)
    return im
SHOTS = [(1.6, hook), (1.5, line3), (1.5, station), (2.3, address), (2.0, rules), (1.9, nxt)]
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for sec, fn in SHOTS:
    for i in range(int(sec * FPS)): p.stdin.write(fn(i / FPS).tobytes())
p.stdin.close(); p.wait()
