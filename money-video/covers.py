"""The covers: one more banknote of the sea bed. python covers.py writes cover.jpg and cover-vertical.jpg."""
import subprocess, sys
from PIL import Image
import engrave as E
TALL = 'tall' in sys.argv; E.NH = 948
if TALL: E.W, E.H, E.NX, E.NW, E.NH = 1080, 1920, 96, 888, 1788
import scenes as S
from note import Note


def draw():
    n = Note('sea', 1955 / 30, '1', 'STONE'); w = E.W / 2; k = 4.
    if TALL:
        n.print(S.bed(k, (.9, 1.9, 7.6), (.35, 1.75, 0), 52, (-.05, .95, 0, 1.2, .30, -.22, 0), (1.35, .72, 1.9, .80, S.PI * 1.60))); n.text('The Stone', w, 330, 150, sp=1); n.text('at the Bottom', w, 480, 118, sp=1); n.text('of the Sea', w, 640, 150, 1, sp=1); n.text('海底的石币', w, 1740, 128, 1, 'zh', sp=14)
    else: n.print(S.bed(k, (.5, 1.75, 5.9), (.1, 1.62, 0), 36, (-1.35, .95, .1, 1.18, .32, -.22, 0), (1.75, 1.12, .8, .92, S.PI * 1.60))); n.text('The Stone at the', w, 222, 138, sp=1); n.text('Bottom of the Sea', w, 382, 166, 1, 'num', sp=1); n.text('海底的石币', w, 492, 84, 1, 'zh', sp=14)
    return n.finish()


if __name__ == '__main__':
    out = 'cover-vertical.jpg' if TALL else 'cover.jpg'; im = Image.fromarray(draw()[..., [2, 1, 0]].copy()); im.save(E.HERE / out, quality=94, subsampling=0); print(out, im.size)
    if not TALL: subprocess.run([sys.executable, __file__, 'tall'], check=True)
