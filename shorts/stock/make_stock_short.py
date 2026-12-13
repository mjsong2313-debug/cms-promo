#!/usr/bin/env python3
"""Vertical short from stock clips/photos + narration + burned-in captions (no music).
Usage: make_stock_short.py spec.json
spec: {voice,out,work,dur,segments:[{src,start,end,ss,note}],captions:[[start,end,text,size]]}"""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
s = json.load(open(sys.argv[1])); w = s["work"]; os.makedirs(w, exist_ok=True)
def run(a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + a, check=True)
X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
parts = []
for i, g in enumerate(s["segments"]):
    d = round(g["end"] * FPS) - round(g["start"] * FPS); p = f"{w}/p{i}.mp4"
    fill = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
    if g["src"].lower().endswith((".jpg", ".png")):
        # wide photo: slow horizontal pan across the frame
        vf = f"scale=-2:{H},crop={W}:{H}:x='(iw-{W})*({g.get('x0',0.3)}+{g.get('dx',0.3)}*n/{d})':y=0,setsar=1"
        run(["-loop", "1", "-framerate", str(FPS), "-i", g["src"], "-vf", vf, "-frames:v", str(d)] + X264 + [p])
    else:
        run(["-ss", str(g.get("ss", 0)), "-i", g["src"], "-vf", f"fps={FPS},{fill}", "-frames:v", str(d), "-an"] + X264 + [p])
    parts.append(p)
open(f"{w}/list.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
run(["-f", "concat", "-safe", "0", "-i", f"{w}/list.txt", "-c", "copy", f"{w}/base.mp4"])
def overlay(name, text, size, y, box=True):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, size)
    lines = text.split("\n"); lh = int(size * 1.35); top = y - lh * len(lines) // 2
    for k, t in enumerate(lines):
        tw = d.textlength(t, font=f); x = (W - tw) / 2; yy = top + k * lh
        if box: d.rounded_rectangle([x - 24, yy - 4, x + tw + 24, yy + lh - 8], 18, fill=(0, 0, 0, 150))
        d.text((x, yy), t, font=f, fill="white", stroke_width=2, stroke_fill="black")
    im.save(f"{w}/{name}.png"); return f"{w}/{name}.png"
ov = [(a, b, overlay(f"c{i}", t, z, 1260)) for i, (a, b, t, z) in enumerate(s["captions"])]
ov += [(g["start"], g["end"], overlay(f"n{i}", g["note"], 30, 1560, box=False)) for i, g in enumerate(s["segments"]) if g.get("note")]
args = ["-i", f"{w}/base.mp4"]; fc = []; last = "0:v"
for k, (a, b, png) in enumerate(ov, 1):
    args += ["-i", png]; fc.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,{a},{b-0.01})'[v{k}]"); last = f"v{k}"
args += ["-i", s["voice"]]
run(args + ["-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", f"{len(ov)+1}:a",
     "-af", "loudnorm=I=-14:TP=-1.5,apad", "-t", str(s["dur"]), "-ar", "44100"] + X264 + ["-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", s["out"]])
print(s["out"])
