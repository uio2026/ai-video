"""The four covers, each composed for its shape from the portraits. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from look import *
def crop(k, w, h, x, y, wide):
    """A window of the picture, 'wide' of its width, round (x, y)."""
    im = image(k); H_, W_ = im.shape[:2]; cw = wide * W_; ch = cw * h / w; x0, y0 = clamp(x * W_ - cw / 2, 0, max(W_ - cw, 0)), clamp(y * H_ - ch / 2, 0, max(H_ - ch, 0)); M = np.array([[w / cw, 0, -x0 * w / cw], [0, h / ch, -y0 * h / ch]], 'f4'); return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_AREA if cw > w else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype('f4')
def shade(a, top, foot, left=0.):
    h, w = a.shape[:2]; y = np.linspace(0, 1, h, dtype='f4')[:, None, None]; x = np.linspace(0, 1, w, dtype='f4')[None, :, None]; s = lambda p, q, v: np.clip((v - p) / (q - p), 0, 1) ** 2 * (3 - 2 * np.clip((v - p) / (q - p), 0, 1)); return a * (1 - top * s(.42, 0., y)) * (1 - foot * s(.55, 1., y)) * (1 - left * s(.6, 0., x))
def text(a, L):
    h, w = a.shape[:2]
    def d(c, p):
        for tx, x, y, size, wght, al, align in L: write(c, tx, x, y, size, p(al), wght, align)
    c, m = text_block(w, h, d, True); return np.clip(a * (1 - m) + c, 0, 255).astype('u1')
R1, R2, R3, Z1, Z2 = 'Екатерина', 'Великая', 'в десяти портретах', '叶卡捷琳娜大帝', '十幅肖像'
C = {'16x9': ('out/cover.jpg', lambda: text(shade(crop('mirror', 1920, 1080, .385, .325, .76), .25, .78, .18), [(R1, 84, 196, 168, 800, 1., 0.), (R2, 84, 364, 168, 800, 1., 0.), (R3, 90, 1000, 74, 500, 1., 0.), (f'{Z1}：{Z2}', 1836, 1000, 62, 600, .96, 1.)])),
     '4x3': ('out/cover-4x3.jpg', lambda: text(shade(crop('mirror', 1440, 1080, .405, .335, .68), .25, .85, .1), [(R1, 60, 168, 138, 800, 1., 0.), (R2, 60, 308, 138, 800, 1., 0.), (R3, 64, 930, 72, 500, 1., 0.), (f'{Z1}：{Z2}', 64, 1022, 62, 600, .96, 0.)])),
     '3x4': ('out/cover-3x4.jpg', lambda: text(shade(crop('pair', 1080, 1440, .655, .385, .36), .0, .92), [(R1, 540, 1052, 156, 800, 1., .5), (R2, 540, 1196, 156, 800, 1., .5), (R3, 540, 1290, 66, 500, 1., .5), (f'{Z1}：{Z2}', 540, 1376, 60, 600, .96, .5)])),
     '9x16': ('out/cover-vertical.jpg', lambda: text(shade(crop('pair', 1080, 1920, .655, .405, .36), .0, .90), [(R1, 540, 1382, 166, 800, 1., .5), (R2, 540, 1540, 166, 800, 1., .5), (R3, 540, 1640, 72, 500, 1., .5), (Z1, 540, 1752, 84, 700, .98, .5), (Z2, 540, 1842, 66, 500, .94, .5)]))}
if __name__ == '__main__':
    (HERE / 'out').mkdir(exist_ok=True)
    for k in sys.argv[1:] or C: f, make = C[k]; Image.fromarray(make()).save(HERE / f, quality=94, subsampling=0); print(f)
