#!/usr/bin/env python3
"""사진 9:16 자동 자르기 도구.
사용: python3 crop916.py <사진폴더 또는 파일> <출력폴더> [--variants 3]
- 가장 볼 것이 많은(윤곽·색 변화가 큰) 세로 구간을 골라 1080x1920 으로 자른다.
- --variants 3 이면 사진 한 장에서 왼쪽/중앙/오른쪽 3컷(서로 다른 구도)을 만든다.
"""
import sys, os, glob, argparse
import cv2, numpy as np

W, H = 1080, 1920

def energy_cols(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = cv2.GaussianBlur(g, (0, 0), 3)
    e = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1))
    sat = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[:, :, 1].astype(np.float32) / 255.0
    return (e / (e.max() + 1e-6) + 0.5 * sat).sum(axis=0)

def crops(img, n=1):
    h, w = img.shape[:2]
    cw = int(round(h * 9 / 16))
    if cw >= w:  # 이미 세로형이거나 폭이 좁으면 위아래를 잘라 맞춘다
        ch = int(round(w * 16 / 9))
        y0 = max(0, (h - ch) // 2)
        return [img[y0:y0 + min(ch, h), :]]
    col = energy_cols(img)
    cs = np.concatenate([[0], np.cumsum(col)])
    best = [(cs[x + cw] - cs[x], x) for x in range(0, w - cw + 1)]
    xs = []
    if n == 1:
        xs = [max(best)[1]]
    else:  # 서로 겹치지 않는 구도 n개
        order = sorted(best, reverse=True)
        for _, x in order:
            if all(abs(x - p) >= cw * 0.6 for p in xs):
                xs.append(x)
            if len(xs) == n:
                break
        xs = sorted(xs)
    return [img[:, x:x + cw] for x in xs]

def cover_resize(c):
    return cv2.resize(c, (W, H), interpolation=cv2.INTER_LANCZOS4 if c.shape[1] < W else cv2.INTER_AREA)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--variants', type=int, default=1)
    a = ap.parse_args()
    files = [a.src] if os.path.isfile(a.src) else sorted(sum([glob.glob(os.path.join(a.src, e)) for e in ('*.jpg', '*.jpeg', '*.png', '*.webp')], []))
    os.makedirs(a.out, exist_ok=True)
    for f in files:
        img = cv2.imdecode(np.fromfile(f, dtype=np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            print('건너뜀(읽기 실패):', f); continue
        for i, c in enumerate(crops(img, a.variants), 1):
            name = os.path.splitext(os.path.basename(f))[0] + (f'_{i}' if a.variants > 1 else '') + '_916.jpg'
            ok, buf = cv2.imencode('.jpg', cover_resize(c), [cv2.IMWRITE_JPEG_QUALITY, 92])
            buf.tofile(os.path.join(a.out, name)); print('저장', name)

if __name__ == '__main__':
    main()
