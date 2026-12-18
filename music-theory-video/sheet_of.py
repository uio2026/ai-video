"""python sheet_of.py VIDEO OUT.jpg [N] - a contact sheet of N evenly spaced frames (4 columns)."""
import sys
import cv2
import numpy as np
path, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 12
cap = cv2.VideoCapture(path)
total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
tiles = []
for i in range(n):
    cap.set(cv2.CAP_PROP_POS_FRAMES, int((i + 0.5) * total / n))
    ok, f = cap.read()
    tiles.append(cv2.resize(f, (480, 270), interpolation=cv2.INTER_AREA) if ok else np.zeros((270, 480, 3), np.uint8))
rows = [np.hstack(tiles[i:i + 4]) for i in range(0, n, 4)]
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
