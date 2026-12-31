"""The covers: a photograph of the toys (toys/cover_scene.py) and the title. python cover.py writes out/cover.jpg and out/cover-vertical.jpg."""
import os, subprocess as sp, sys
from pathlib import Path
import numpy as np, skia
from PIL import Image
os.chdir(Path(__file__).resolve().parent)
from cards import CREAM, GOLD, P, R, RED, col, fill, font, line, text
def shoot(k): sp.run([os.environ.get('BLENDER', 'blender'), '-b', '--factory-startup', '-P', 'toys/cover_scene.py', '--', k], check=True, capture_output=True)
def title(cv, cx, y, size, w, lead, tall):
    """The sign of the film, on its chains."""
    f = font('AlfaSlabOne', size); L = ['DON’T STOP', 'THE LINE'] if not tall else ['DON’T', 'STOP', 'THE LINE']; h = lead * len(L) + size * 1.18; x0 = cx - w / 2
    for d in (-.40, .40): [cv.drawOval(R.MakeXYWH(cx + d * w - (7 if i % 2 else 11), i * 25 - 12, 14 if i % 2 else 22, 32), line('#c9b88a', 5)) for i in range(int(y / 25) + 1)]
    cv.drawRoundRect(R.MakeXYWH(x0 + 8, y + 14, w, h), 34, 34, skia.Paint(Color=skia.Color(0, 0, 0, 150), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18), AntiAlias=True)); cv.drawRoundRect(R.MakeXYWH(x0, y, w, h), 34, 34, skia.Paint(Shader=skia.GradientShader.MakeLinear([P(0, y), P(0, y + h)], [col('#c93c33'), col('#9c241d')]), AntiAlias=True)); cv.drawRoundRect(R.MakeXYWH(x0 + 16, y + 16, w - 32, h - 32), 22, 22, line(CREAM, 7)); cv.drawRoundRect(R.MakeXYWH(x0 + 30, y + 30, w - 60, h - 60), 14, 14, line(GOLD, 3)); b = y + size * .30
    for s in L: b += lead; g = f if f.measureText(s) < w - 110 else skia.Font(f.getTypeface(), size * (w - 110) / f.measureText(s)); text(cv, s, cx + 5, b - lead * .10 + 6, g, fill('#5c130e')); text(cv, s, cx, b - lead * .10, g, fill(CREAM))
    text(cv, '别停线', cx, y + h - size * .34, font('NotoSansSC', size * .62, 900), fill(GOLD), gap=size * .22); return y + h
def cover(k, out):
    im = skia.Image.open(f'build/cover_{k}.png'); w, h = im.width(), im.height(); s = skia.Surface(w, h); cv = s.getCanvas(); cv.drawImage(im, 0, 0); tall = k == 'tall'
    cv.drawRect(R.MakeWH(w, h), skia.Paint(Shader=skia.GradientShader.MakeLinear([P(0, h * .78), P(0, h)], [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 185)])))
    title(cv, w * .5 if tall else w * .695, 70 if tall else 54, 168 if tall else 142, 900 if tall else 940, 172 if tall else 148, tall); m = w * .5 if tall else w * .695
    y = h - (92 if tall else 56); text(cv, 'A HISTORY OF THE CAR INDUSTRY', m, y - (62 if tall else 52), font('Oswald', 60 if tall else 52, 600), fill(CREAM), gap=3); text(cv, '一部汽车工业史', m, y + 8, font('NotoSansSC', 50 if tall else 42, 700), fill(GOLD), gap=8)
    a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]; Image.fromarray(a).save(out, quality=94, subsampling=0, optimize=True)
if __name__ == '__main__':
    [shoot(k) for k in ('wide', 'tall') if not (Path(f'build/cover_{k}.png').exists() and 'type' in sys.argv)]          # python cover.py type: only the lettering again
    cover('wide', 'out/cover.jpg'); cover('tall', 'out/cover-vertical.jpg')
