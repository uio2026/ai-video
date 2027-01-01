"""The four covers, each composed for its shape: one daisy, very large, and the four rings. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from look import *
def photo(k, w, h, size, x, y):
    """A photograph laid on a cover: size is its width as a part of the cover's, x and y where its left upper corner lies. The green ground behind the flower is carried on to the edges."""
    a = image(k).astype('f4'); q = int(size * w); a = cv2.resize(a, (q, int(q * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA); l, t = int(x * w), int(y * h); l0, t0 = max(l, 0), max(t, 0); a = a[max(-t, 0):, max(-l, 0):]; r0, b0 = max(w - l0 - a.shape[1], 0), max(h - t0 - a.shape[0], 0)
    o = cv2.copyMakeBorder(a, t0, b0, l0, r0, cv2.BORDER_REPLICATE)[:h, :w]; soft = cv2.GaussianBlur(o, (0, 0), 60); m = np.zeros((h, w), 'f4'); m[t0:t0 + a.shape[0], l0:l0 + a.shape[1]] = 1.; m = cv2.GaussianBlur(cv2.erode(m, np.ones((61, 61), 'u1'), borderType=cv2.BORDER_CONSTANT, borderValue=1.), (0, 0), 18)[..., None]; return o * m + soft * (1 - m)
def text(a, L, shade=None):
    h, w = a.shape[:2]
    if shade: Y, X = np.mgrid[0:h, 0:w]; a = a * (1 - shade(X / w, Y / h))[..., None]
    def d(c, p):
        for tx, x, y, size, wght, al, align in L: write(c, tx, x, y, size, p(al), wght, align)
    c, m = text_block(w, h, d, True); return np.clip(a * (1 - m) + c, 0, 255).astype('u1')
A, B, Z = 'Flowers', 'from the Outside In', '花：从外向里看'
C = {'16x9': ('out/cover.jpg', lambda: text(photo('daisy', 1920, 1080, .66, .40, -.02), [(A, 74, 400, 232, 800, 1., 0.), (B, 86, 520, 84, 700, 1., 0.), (Z, 86, 630, 76, 800, 1., 0.)])),
     '4x3': ('out/cover-4x3.jpg', lambda: text(photo('daisy', 1440, 1080, .84, .22, .22), [(A, 60, 246, 250, 800, 1., 0.), (B, 74, 352, 76, 700, 1., 0.), (Z, 74, 446, 68, 800, 1., 0.)])),
     '3x4': ('out/cover-3x4.jpg', lambda: text(photo('daisy', 1080, 1440, 1.16, -.10, .165), [(A, 540, 250, 250, 800, 1., .5), (B, 540, 1300, 84, 700, 1., .5), (Z, 540, 1396, 74, 800, 1., .5)])),
     '9x16': ('out/cover-vertical.jpg', lambda: text(photo('daisy', 1080, 1920, 1.62, -.33, .17), [(A, 540, 380, 256, 800, 1., .5), (B, 540, 1650, 92, 700, 1., .5), (Z, 540, 1766, 84, 800, 1., .5)]))}
if __name__ == '__main__':
    (HERE / 'out').mkdir(exist_ok=True)
    for k in sys.argv[1:] or C: f, make = C[k]; Image.fromarray(make()).save(HERE / f, quality=94, subsampling=0); print(f)
