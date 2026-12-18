"""Measure the look of a film: brightness, colourfulness and lit area over evenly spaced frames.

python look.py VIDEO [N]   prints mean luma (0-255), Hasler-Suesstrunk colourfulness and the share of
pixels brighter than near-black (luma > 40), averaged over N frames (default 60).
"""
import sys
import cv2
import numpy as np


def measure(path, n=60):
    cap = cv2.VideoCapture(path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    stats = []
    for i in range(n):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int((i + 0.5) * total / n))
        ok, f = cap.read()
        if not ok:
            continue
        f = cv2.resize(f, (480, 270), interpolation=cv2.INTER_AREA).astype(np.float32)
        b, g, r = f[..., 0], f[..., 1], f[..., 2]
        y = 0.2126 * r + 0.7152 * g + 0.0722 * b
        rg, yb = r - g, 0.5 * (r + g) - b
        c = np.hypot(rg.std(), yb.std()) + 0.3 * np.hypot(rg.mean(), yb.mean())
        stats.append((y.mean(), c, (y > 40).mean() * 100))
    s = np.array(stats).mean(0)
    return {"brightness": round(float(s[0]), 1), "colourfulness": round(float(s[1]), 1), "lit_pct": round(float(s[2]), 1)}


if __name__ == "__main__":
    print(sys.argv[1].replace("\\", "/").split("/")[-1], measure(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 60))
