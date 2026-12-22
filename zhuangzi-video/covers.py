"""Both covers: python covers.py"""
from scenes import *
def art(v):
    s = Sheet(2); t = 2.2
    if not v:
        mountain(s, 1000, 2300, 620, 260, .28, 360, 21); tree(s, 1700, 950, t, 1.25, 1., leaves=.8, seed=23, lean=-.1, depth=4); s.stroke([(120, 940), (900, 962), (1800, 936)], [4, 13, 6], .9, dry=.5); person(s, 1130, 940, t, 'z', 1.75, pose='lie', eyes=0.); grass(s, 640, 946, 12, 110, t, .9)
        for i, ch in enumerate('谁在做梦'): s.text(ch, 300 + 250 * i, 80, 270, 'MaShan', 1.4, 1., wet=.25)
        s.text('Who Is Dreaming?', 670, 470, 116, 'Cormorant', 1.25, 1., vertical=False, wet=.05); butterfly(s, 912, 780, 0., 2.0, .12, rest=1.)
    else:      # painted on the middle of the sheet, 608 units wide
        for i, ch in enumerate('谁在做梦'): s.text(ch, 1130 - 0 * i, 40 + 160 * i, 165, 'MaShan', 1.4, 1., wet=.25)
        mountain(s, 560, 1360, 800, 120, .28, 200, 21); s.stroke([(690, 960), (960, 970), (1240, 958)], [3, 8, 4], .9, dry=.5); person(s, 940, 960, t, 'z', .98, pose='lie', eyes=0.); s.text('Who Is', 838, 130, 74, 'Cormorant', 1.25, 1., vertical=False, wet=.05); s.text('Dreaming?', 838, 206, 74, 'Cormorant', 1.25, 1., vertical=False, wet=.05); butterfly(s, 850, 520, .06, 2.4, .2)
    return s
for name, w, h, v in (('cover.jpg', 1920, 1080, False), ('cover-vertical.jpg', 1080, 1920, True)):
    im = Stage(3416 if v else w, h).draw(art(v), (960, 540, 1.))[..., :3]; im = im[:, 1168:2248] if v else im; Image.fromarray(np.ascontiguousarray(im)).save(HERE / name, quality=93, subsampling=0)
