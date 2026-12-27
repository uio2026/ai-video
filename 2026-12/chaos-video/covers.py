"""Both covers: python covers.py"""
from scenes import *
def draw(name, w, h, c, p, pen, focus):
    s = set_(); plotter(s, *pen, True, 'red'); cup(s, *(2560, 1230) if w > h else (1880, 1500), .7, 1.25); im = Stage(w, h, 16).draw(out(s, p, c, focus))[..., :3]; Image.fromarray(np.ascontiguousarray(im)).save(HERE / name, quality=93, subsampling=0)
A = WING(M.attractor()[::2])
p = Sheet(); q = (A - (1536, 900)) * .66 + (790, 850); p.line(q, 'blue', 4); p.text('.506', 1390, 640, 330, 'black'); p.text('127', 1390 + 198 * 4, 640, 330, 'red'); p.text('Point Five Oh Six', 1420, 900, 146, 'black', 'slab'); p.text('点五零六', 1420, 1110, 170, 'red', 'zh'); p.ring(2330, 1330, seed=2)
draw('cover.jpg', 1920, 1080, view(1560, 850, 2.85, .86), p, (1345, 720), 2.7)
p = Sheet(); q = (A - (1536, 900)) * .60 + (1536, 1000); p.line(q, 'blue', 4); p.text('.506', 1536 - 420, 330, 200, 'black'); p.text('127', 1536 - 420 + 480, 330, 200, 'red'); p.text('Point Five Oh Six', 1536, 480, 92, 'black', 'slab', 'ms'); p.text('点五零六', 1536, 600, 100, 'red', 'zh', 'ms'); p.ring(1290, 1520, seed=2)
draw('cover-vertical.jpg', 1080, 1920, view(1536, 850, 3.0, .92, fov=32), p, (2130, 560), 2.9)
