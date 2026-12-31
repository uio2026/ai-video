"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def art(v):
    s = Set(); tk = (1, .4, .8, .3, .9, .1, .7, .5); office(s, 1.3, tk if not v else (0, 0, 0, 0, 0, 0, 1, .5), None if v else chalk('blank', lambda d, w, h: None)); detective(s, (0, -.1, -.42 if not v else -.30), .12, 1.3, ((-.42, .15, .42), (.42, .15, .42)), tilt=-.04); return s
def draw(name, w, h, c, lamp, items, focus):
    im = Stage(w, h, 16).draw(dict(set=art(h > w), cam=c, T=1.3, focus=focus, lamp=lamp))[..., :3].astype('f4'); o = Image.new('L', (w, h)); d = ImageDraw.Draw(o); e_ = Image.new('RGB', (w, h)); e = ImageDraw.Draw(e_)
    for tx, f, z, x, y, col in items: d.text((x, y), tx, font=font(f, z), fill=255, anchor='ms'); e.text((x, y), tx, font=font(f, z), fill=col, anchor='ms', stroke_width=3, stroke_fill=col)
    m = np.asarray(o).astype('f4') / 255; g = np.clip(cv2.GaussianBlur(m, (0, 0), 18) * 2.4, 0, .88)[..., None]; im = im * (1 - g); im += (np.asarray(e_).astype('f4') - im) * m[..., None]; Image.fromarray(np.clip(im + .5, 0, 255).astype('u1')).save(HERE / name, quality=93, subsampling=0)
A_, B_ = (246, 243, 234), (246, 176, 40)      # the only colour is in the title
if WANT('16x9'): draw('out/cover.jpg', 1920, 1080, cam((0, .66, 3.05), (0, .60, 0), 34), LAMP, [('The Room with No Windows', 'noir', 112, 960, 146, A_), ('没有窗的房间', 'zh', 92, 960, 1010, B_)], 3.1)
if WANT('4x3'): draw('out/cover-4x3.jpg', 1440, 1080, cam((0, .66, 3.05), (0, .74, 0), 36), LAMP, [('The Room', 'noir', 124, 720, 142, A_), ('with No Windows', 'noir', 124, 720, 268, A_), ('没有窗的房间', 'zh', 88, 720, 1026, B_)], 3.1)
if WANT('3x4'): draw('out/cover-3x4.jpg', 1080, 1440, cam((0, .75, 3.6), (0, .95, 0), 42), LAMP, [('The Room', 'noir', 158, 540, 196, A_), ('with No', 'noir', 158, 540, 348, A_), ('Windows', 'noir', 158, 540, 500, A_), ('没有窗的房间', 'zh', 108, 540, 1362, B_)], 3.5)
if WANT('9x16'): draw('out/cover-vertical.jpg', 1080, 1920, cam((0, .75, 3.6), (0, .86, 0), 46), LAMP, [('The Room', 'noir', 170, 540, 250, A_), ('with No', 'noir', 170, 540, 420, A_), ('Windows', 'noir', 170, 540, 590, A_), ('没有窗的房间', 'zh', 118, 540, 1780, B_)], 3.5)
