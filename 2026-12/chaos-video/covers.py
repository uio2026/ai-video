"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def draw(name, w, h, c, p, pen, focus, mug=None):
    s = set_(); plotter(s, *pen, True, 'red'); cup(s, *(mug or ((2560, 1230) if w > h else (1880, 1500))), .7, 1.25); im = Stage(w, h, 16).draw(out(s, p, c, focus))[..., :3]; Image.fromarray(np.ascontiguousarray(im)).save(HERE / name, quality=93, subsampling=0)
A = WING(M.attractor()[::2])
p = Sheet(); q = (A - (1536, 900)) * .66 + (790, 850); p.line(q, 'blue', 4); p.text('.506', 1390, 640, 330, 'black'); p.text('127', 1390 + 198 * 4, 640, 330, 'red'); p.text('Point Five Oh Six', 1420, 900, 146, 'black', 'slab'); p.text('点五零六', 1420, 1110, 170, 'red', 'zh'); p.ring(2330, 1330, seed=2)
if WANT('16x9'): draw('out/cover.jpg', 1920, 1080, view(1560, 850, 2.85, .86), p, (1345, 720), 2.7)
p = Sheet(); q = (A - (1536, 900)) * .60 + (1536, 1000); p.line(q, 'blue', 4); p.text('.506', 1536 - 420, 330, 200, 'black'); p.text('127', 1536 - 420 + 480, 330, 200, 'red'); p.text('Point Five Oh Six', 1536, 480, 92, 'black', 'slab', 'ms'); p.text('点五零六', 1536, 600, 100, 'red', 'zh', 'ms'); p.ring(1290, 1520, seed=2)
if WANT('9x16'): draw('out/cover-vertical.jpg', 1080, 1920, view(1536, 850, 3.0, .92, fov=32), p, (2130, 560), 2.9)
p = Sheet(); q = (A - (1536, 900)) * .50 + (1130, 1225); p.line(q, 'blue', 4); p.text('.506', 760, 420, 330, 'black'); p.text('127', 760 + 198 * 4, 420, 330, 'red'); p.text('Point Five Oh Six', 1540, 600, 146, 'black', 'slab', 'ms'); p.text('点五零六', 1540, 775, 150, 'red', 'zh', 'ms'); p.ring(1700, 1420, seed=2)
if WANT('4x3'): draw('out/cover-4x3.jpg', 1440, 1080, view(1560, 850, 2.85, .86), p, (2700, 560), 2.7, (2130, 1210))
p = Sheet(); q = (A - (1536, 900)) * .50 + (1536, 925); p.line(q, 'blue', 4); p.text('.506', 1536 - 420, 330, 200, 'black'); p.text('127', 1536 - 420 + 480, 330, 200, 'red'); p.text('Point Five Oh Six', 1536, 460, 92, 'black', 'slab', 'ms'); p.text('点五零六', 1536, 574, 98, 'red', 'zh', 'ms'); p.ring(1240, 1250, seed=2)
if WANT('3x4'): draw('out/cover-3x4.jpg', 1080, 1440, view(1536, 715, 3.0, .92, fov=24.6), p, (2130, 560), 2.9, (1860, 1265))
