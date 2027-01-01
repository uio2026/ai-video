"""The four covers, each composed for its shape: the egg that won the contract, standing on its knocked-in end. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from look import *
def shot(k, w, h, cam=(.5, .5, 1.)):
    """An egg picture cut for a cover: cam is the centre and the width of the window."""
    c = still(k)[0].astype('f4'); H_, W_ = c.shape[:2]; cw = cam[2] * W_; ch = cw * h / w; x0, y0 = clamp(cam[0] * W_ - cw / 2, 0, W_ - cw), clamp(cam[1] * H_ - ch / 2, 0, max(H_ - ch, 0)); c = c[int(y0):int(y0 + ch), int(x0):int(x0 + cw)]; c = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA if cw > w else cv2.INTER_CUBIC); c = c * (1 + c * .10) / (1 + c * .30) * 1.19; return np.clip(c, 0, 1) ** (1 / 2.2) * 255
def text(a, L, light=True):
    h, w = a.shape[:2]
    def d(c, p):
        for tx, x, y, size, wght, al, align in L: write(c, tx, x, y, size, p(al), wght, align)
    c, m = text_block(w, h, d, light); return np.clip(a * (1 - m) + c, 0, 255).astype('u1')
A, A1, A2, B, Z = 'The Renaissance', 'The', 'Renaissance', 'in a Dozen Eggs', '一打鸡蛋里的文艺复兴'
C = {'16x9': ('out/cover.jpg', lambda: text(shot('e01', 1920, 1080, (.475, .5, .95)), [(A1, 84, 250, 150, 600, 1., 0.), (A2, 80, 404, 176, 600, 1., 0.), (B, 86, 532, 122, -600, 1., 0.), (Z, 88, 650, 78, 700, 1., 0.)])),
     '4x3': ('out/cover-4x3.jpg', lambda: text(shot('cov43', 1440, 1080, (.5, .47, .75)), [(A, 720, 158, 172, 600, 1., .5), (B, 720, 282, 124, -600, 1., .5), (Z, 720, 384, 78, 700, 1., .5)])),
     '3x4': ('out/cover-3x4.jpg', lambda: text(shot('cov34', 1080, 1440, (.5, .49, .70)), [(A1, 540, 130, 110, 600, 1., .5), (A2, 540, 282, 186, 600, 1., .5), (B, 540, 418, 134, -600, 1., .5), (Z, 540, 528, 86, 700, 1., .5)])),
     '9x16': ('out/cover-vertical.jpg', lambda: text(shot('cov916', 1080, 1920, (.5, .46, .66)), [(A1, 540, 300, 120, 600, 1., .5), (A2, 540, 462, 192, 600, 1., .5), (B, 540, 606, 138, -600, 1., .5), (Z, 540, 724, 90, 700, 1., .5)]))}
if __name__ == '__main__':
    (HERE / 'out').mkdir(exist_ok=True)
    for k in sys.argv[1:] or C: f, make = C[k]; Image.fromarray(make()).save(HERE / f, quality=94, subsampling=0); print(f)
