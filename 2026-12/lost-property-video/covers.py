"""The four covers. python covers.py"""
import sys
from film import *
import cv2
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def made(p): p.parent.mkdir(exist_ok=True); return p
def draw(name, w, h, camera, items, cx, t=64.2):
    q = flight(t) | dict(fall=.55, flash=0.); p = q['uP']; pos, look, fov = camera; q |= cam(p + V(*pos), p + V(*look), fov); q['LP'] = q['LP'].copy(); q['LP'][1] = (*(p + V(-1.2, .3, -2.6)), 4.2)
    q |= kitty(q['cat'][:3], -1.45, look=.25, up=-.05, tail=.5, ears=0., paw=(.02, .125, 0)); im = Stage(w, h, 16).draw(lambda o: q)[..., :3].astype('f4')
    m = text(w, h, items, cx)[..., 3]; g = cv2.GaussianBlur(m, (0, 0), 18) / 255; m = m / 255; im *= 1 - (.45 * np.minimum(g * 1.6, 1))[..., None]; im += (np.array([255, 250, 240], 'f4') - im) * m[..., None]
    Image.fromarray(np.clip(im + .5, 0, 255).astype('u1')).save(made(HERE / name), quality=93, subsampling=0)
if WANT('16x9'): draw('out/cover.jpg', 1920, 1080, ((.15, -.55, -2.9), (.72, -.62, 0), 38), [('Lost', 'en', 230, .36, 0), ('Property', 'en', 230, .57, 0), ('失物招领', 'zh', 104, .72, 46)], .29)
if WANT('4x3'): draw('out/cover-4x3.jpg', 1440, 1080, ((.15, -.55, -3.1), (.58, -.62, 0), 41), [('Lost', 'en', 182, .375, 0), ('Property', 'en', 182, .545, 0), ('失物招领', 'zh', 88, .665, 38)], .305)
if WANT('3x4'): draw('out/cover-3x4.jpg', 1080, 1440, ((.1, -.45, -3.1), (.0, -.08, 0), 51), [('Lost', 'en', 216, .152, 0), ('Property', 'en', 216, .290, 0), ('失物招领', 'zh', 100, .378, 46)], .5)
if WANT('9x16'): draw('out/cover-vertical.jpg', 1080, 1920, ((.1, -.45, -3.1), (.0, -.20, 0), 56), [('Lost', 'en', 230, .125, 0), ('Property', 'en', 230, .235, 0), ('失物招领', 'zh', 112, .315, 50)], .5)
