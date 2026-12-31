"""The four covers, each with its own camera. python covers.py 4x3 3x4 draws only those."""
import pathlib, sys
import numpy as np, skia
from PIL import Image
import shots
from shots import *
from sets import font, ck, pen, text
HERE = pathlib.Path(__file__).resolve().parent; (HERE / 'out').mkdir(exist_ok=True)


def scene(S, tall):
    """Otis in the open booth with his arms wide; behind the glass next door, nobody. The other one is on the monitor."""
    h = W.hall; S.t = 1.; h.light(S, at=(0, 1, -2), size=13); h.put(S, door={7: 1.}, lamps={7: ('on', 'none')}, flash={7: .10}, near=False, name=False, moon=((-1.5, 41, -90), 9.) if tall else ((-14, 36, -90), 9.))
    o = Pose(x=0, z=-2.9, yaw=0 if tall else -.12, face='puzzled', look=(-.35, .15), hr=(-.60, 1.36, .30), hl=(.60, 1.42, .28), pl='open', pr='open', nl=(0, .1, 1), nr=(0, .3, 1), dr=(-.5, .5, .5), lean=-.06); r = W.otis.draw(S, o); S.put(W.gift, tr(*(r['M'] @ [*(np.array(o.hr) + [0, .10, .06]), 1])[:3]) @ rot('z', .1)); fill(S, (o.x + .7, 1.9, -.9), (.72, .66, .66), 4.4)


def title(im, tall, new=False):
    h, w = im.shape[:2]; s = skia.Surface(w, h); c = s.getCanvas(); c.drawImage(skia.Image.fromarray(np.dstack([im, np.full((h, w), 255, 'u1')]).copy(), colorType=skia.kRGBA_8888_ColorType), 0, 0); R = 'Righteous.ttf'
    def big(q, x, y, z, a=0.):
        f = font(R, z)
        for d, col_ in ((z * .055, '#3a1730'), (0, '#fff3df')): text(c, q, x + d, y + d, f, col_, a)
    if new and tall:
        g = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 640)], [0xd0101a38, 0x00101a38])); c.drawRect(skia.Rect(0, 0, w, 640), g); big('YOU HAVE', 540, 188, 164, .5); big('ARRIVED', 540, 352, 182, .5); f = font('ZCOOLKuaiLe.ttf', 92)
        for d, k in ((5, '#3a1730'), (0, '#ffd98a')): text(c, '您已到达', 540 + d, 464 + d, f, k, .5)
    elif new:
        g = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(860, 0)], [0xee0e1734, 0x000e1734])); c.drawRect(skia.Rect(0, 0, 860, h), g); big('YOU HAVE', 62, 385, 134); big('ARRIVED', 62, 528, 153); f = font('ZCOOLKuaiLe.ttf', 94)
        for d, k in ((5, '#3a1730'), (0, '#ffd98a')): text(c, '您已到达', 68 + d, 652 + d, f, k)
    elif tall:
        g = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 760)], [0xd0101a38, 0x00101a38])); c.drawRect(skia.Rect(0, 0, w, 760), g); big('YOU HAVE', 540, 250, 186, .5); big('ARRIVED', 540, 440, 206, .5); f = font('ZCOOLKuaiLe.ttf', 118)
        for d, k in ((5, '#3a1730'), (0, '#ffd98a')): text(c, '您已到达', 540 + d, 590 + d, f, k, .5)
    else:
        g = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(1120, 0)], [0xee0e1734, 0x000e1734])); c.drawRect(skia.Rect(0, 0, 1120, h), g); big('YOU HAVE', 84, 400, 172); big('ARRIVED', 84, 580, 196); f = font('ZCOOLKuaiLe.ttf', 116)
        for d, k in ((5, '#3a1730'), (0, '#ffd98a')): text(c, '您已到达', 90 + d, 735 + d, f, k)
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]


def main():
    E = Engine(1920, 1080, 2); shots.W = World(E)
    globals()['W'] = shots.W; want = sys.argv[1:] or ['4x3', '3x4', 'first']
    for k, w, h, cam, tall in (('4x3', 1440, 1080, ((-.35, 1.25, .95), (-1.20, 1.60, -4.3), 40), False), ('3x4', 1080, 1440, ((.25, 1.15, 1.75), (0, 2.08, -4.3), 48), True)):
        if k in want: V = Engine(w, h, 2, share=E); S = Stage(1.); S.cam(*cam); scene(S, tall); Image.fromarray(title(V.render(S), tall, True)).save(HERE / f'out/cover-{k}.jpg', quality=93, subsampling=0)
    if 'first' not in want: return
    S = Stage(1.); S.cam((-.35, 1.25, .80), (-1.42, 1.60, -4.3), 38); scene(S, False); Image.fromarray(title(E.render(S), False)).save(HERE / 'out/cover.jpg', quality=93, subsampling=0)
    V = Engine(1080, 1920, 2, share=E); S = Stage(1.); S.cam((.25, 1.15, 1.75), (0, 1.95, -4.3), 58); scene(S, True); Image.fromarray(title(V.render(S), True)).save(HERE / 'out/cover-vertical.jpg', quality=93, subsampling=0)


if __name__ == '__main__': main()
