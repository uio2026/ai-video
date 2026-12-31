"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def art(v, t=2.0):
    s = Set(); compartment(s, t); T0['t'] = 40
    if not v:
        alice(s, (-1.02, 0, .10), .5, (.85, -.1), k=1.05, lean=-.06); bob(s, (1.06, 0, .10), -.5, (-.85, -.1), k=1.05, lean=.06); evewrites(s, (.02, -.02, -.46), 0, 2.3, (0, .1), 1.04, .62)
        jar(s, (-.44, 0, .34), MA, .7, 1.15); jar(s, (.44, 0, .34), MB, .7, 1.15); padlock(s, (0, .075, .42), 1.0)
    else:
        alice(s, (-.36, 0, .22), .45, (.85, 0), k=.86, lean=-.05); bob(s, (.40, 0, .22), -.45, (-.85, 0), k=.86, lean=.05); eve(s, (0, 0, -.42), 0, (0, -.1), k=1.35, horn=.55)
    return s
def draw(name, w, h, v, c, items):
    im = Stage(w, h, 16).draw(dict(set=art(v), cam=c, ride=40., T=2., focus=2.6))[..., :3].astype('f4'); o = Image.new('L', (w, h)); d = ImageDraw.Draw(o); o2 = Image.new('RGB', (w, h)); e = ImageDraw.Draw(o2)
    for tx, f, z, y, col in items: d.text((w / 2, y), tx, font=font(f, z), fill=255, anchor='ms'); e.text((w / 2, y), tx, font=font(f, z), fill=col, anchor='ms', stroke_width=3, stroke_fill=col)
    m = np.asarray(o).astype('f4') / 255; g = np.clip(cv2.GaussianBlur(m, (0, 0), 14) * 2.2, 0, .85)[..., None]; im = im * (1 - g); im += (np.asarray(o2).astype('f4') - im) * m[..., None]; Image.fromarray(np.clip(im + .5, 0, 255).astype('u1')).save(HERE / name, quality=93, subsampling=0)
CR, GO = (255, 240, 212), (250, 204, 92)
if WANT('16x9'): draw('out/cover.jpg', 1920, 1080, False, cam((0, .62, 3.0), (0, .56, 0), 32), [('Everyone Is Listening', 'deco', 158, 178, CR), ('隔 墙 有 耳', 'zh', 92, 300, GO)])
if WANT('4x3'): draw('out/cover-4x3.jpg', 1440, 1080, False, cam((0, .62, 3.0), (0, .66, 0), 39), [('Everyone Is Listening', 'deco', 122, 172, CR), ('隔 墙 有 耳', 'zh', 84, 284, GO)])
if WANT('3x4'): draw('out/cover-3x4.jpg', 1080, 1440, True, cam((0, .70, 3.2), (0, .86, 0), 40), [('Everyone', 'deco', 180, 206, CR), ('Is Listening', 'deco', 158, 372, CR), ('隔 墙 有 耳', 'zh', 92, 486, GO)])
if WANT('9x16'): draw('out/cover-vertical.jpg', 1080, 1920, True, cam((0, .70, 3.2), (0, .74, 0), 44), [('Everyone', 'deco', 196, 250, CR), ('Is Listening', 'deco', 166, 432, CR), ('隔 墙 有 耳', 'zh', 108, 580, GO)])
