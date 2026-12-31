"""The four covers: python covers.py"""
import sys
import scenes
from scenes import *
from PIL import Image
def cover(tall):
    v = View(T['tone'].start + 3.6); v.hud = 0; q = math.radians
    if tall: scenes.RW, scenes.RH = 1080, 1920; v.size = (14.0, 14.0 * 16 / 9); solid(v, 2, 2.3, .3, 4.5, .46, -1.02, .62, .08, 1.4)
    else: v.size = (26., 26. * 9 / 16); solid(v, 2, 2.5, 5.6, -.5, .46, -.98, .62, .10, 1.4)
    i = Ink(v.size, 1.6)
    if tall: i.text('ONE', 0, -7.6, 2.6, wt=800, track=.10); i.text('LIGHT-DAY', 0, -5.2, 2.38, wt=800, track=.02); i.text('一光日', .2, -2.15, 2.7, 'up', 'NotoSansSC', 900, .5, .45)
    else: i.text('ONE', -10.9, -2.55, 3.1, wt=800, align=0., track=.10); i.text('LIGHT-', -10.9, .15, 3.1, wt=800, align=0., track=.06); i.text('DAY', -10.9, 2.85, 3.1, wt=800, align=0., track=.10); i.text('一光日', -10.9, 5.35, 2.15, 'up', 'NotoSansSC', 900, 0., .38)
    v.ink = i.done(); v.Q[13] = .20; v.top = 4.; D = 36.5 if tall else 34.5; v.medal(D, .30, 0, .5 if tall else 0., 0., 38 if not tall else 21.5); v.lamp((-.75, .42, -.52), 10.5, .24); v.over = .8; v.ampl = .22; v.v = 9.; v.field = .5; v.spark = (4.2 if tall else 3.5, .1, 9. if tall else 6.0); v.glow = 3.2; v.trail = .45; v.lens.update(expo=1.3, vign=.5)
    w, h_ = (1080, 1920) if tall else (1920, 1080); v.cam['fov'] = (v.cam['fov'][0], v.cam['fov'][0] * h_ / w); im = Stage(w, h_).view(v, 9); n = 'out/cover-vertical.jpg' if tall else 'out/cover.jpg'; Image.fromarray(im).save(HERE / n, quality=94, subsampling=0); print(n, im.shape)
def cover_new(tall):
    """4:3 and 3:4; the sizes are in the units of the relief."""
    v = View(T['tone'].start + 3.6); v.hud = 0; w, h_ = (1080, 1440) if tall else (1440, 1080); scenes.RW, scenes.RH = w, h_; v.size = (15., 20.) if tall else (20.4, 15.3)
    if tall: solid(v, 2, 2.0, .3, 4.3, .46, -1.02, .62, .08, 1.4)
    else: solid(v, 2, 2.05, 4.5, -1.1, .46, -.98, .62, .10, 1.4)
    i = Ink(v.size, 1.6)
    if tall: i.text('ONE', 0, -7.3, 2.6, wt=800, track=.10); i.text('LIGHT-DAY', 0, -5.0, 2.5, wt=800, track=.02); i.text('一光日', .2, -2.4, 2.3, 'up', 'NotoSansSC', 900, .5, .42)
    else: i.text('ONE', -8.7, -2.3, 2.6, wt=800, align=0., track=.10); i.text('LIGHT-', -8.7, .0, 2.6, wt=800, align=0., track=.06); i.text('DAY', -8.7, 2.3, 2.6, wt=800, align=0., track=.10); i.text('一光日', -8.7, 4.55, 1.9, 'up', 'NotoSansSC', 900, 0., .34)
    v.ink = i.done(); v.Q[13] = .20; v.top = 4.; v.medal(36.5 if tall else 34.5, .30, 0, .3 if tall else 0., 0., 23. if tall else 30.5); v.lamp((-.75, .42, -.52), 10.5, .24); v.over = .8; v.ampl = .22; v.v = 9.; v.field = .5; v.spark = (4.2 if tall else 2.9, .1, 8.0 if tall else 6.2); v.glow = 3.2; v.trail = .45; v.lens.update(expo=1.3, vign=.5)
    v.cam['fov'] = (v.cam['fov'][0], v.cam['fov'][0] * h_ / w); im = Stage(w, h_).view(v, 9); n = 'out/cover-3x4.jpg' if tall else 'out/cover-4x3.jpg'; Image.fromarray(im).save(HERE / n, quality=94, subsampling=0); print(n, im.shape)
if __name__ == '__main__':      # python covers.py 4x3 3x4 draws only those
    ALL = {'16x9': (cover, False), '9x16': (cover, True), '4x3': (cover_new, False), '3x4': (cover_new, True)}; [ALL[k][0](ALL[k][1]) for k in sys.argv[1:] or ALL]
