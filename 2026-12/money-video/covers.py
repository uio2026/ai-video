"""The covers: one more banknote of the sea bed. python covers.py writes out/cover.jpg and out/cover-vertical.jpg."""
import subprocess, sys
from PIL import Image
import engrave as E
TALL = 'tall' in sys.argv; E.NH = 948; NEW = next((k for k in sys.argv[1:] if k in ('4x3', '3x4')), None)     # python covers.py 4x3 3x4 draws only those
if TALL: E.W, E.H, E.NX, E.NW, E.NH = 1080, 1920, 96, 888, 1788
if NEW: E.W, E.H, E.NX, E.NW, E.NH = {'4x3': (1440, 1080, 96, 1248, 948), '3x4': (1080, 1440, 96, 888, 1308)}[NEW]
import scenes as S
from note import Note


def draw():
    n = Note('sea', 1955 / 30, '1', 'STONE'); w = E.W / 2; k = 4.
    if NEW == '4x3': n.print(S.bed(k, (.2, 1.75, 5.9), (0, 1.62, 0), 36, (-1.0, .88, .1, 1.0, .30, -.22, 0), (1.20, 1.05, .8, .78, S.PI * 1.60))); n.text('The Stone at the', w, 218, 112, sp=1); n.text('Bottom of the Sea', w, 352, 134, 1, 'num', sp=1); n.text('海底的石币', w, 452, 78, 1, 'zh', sp=14)
    elif NEW: n.print(S.bed(k, (.9, 1.9, 7.2), (.32, 1.62, 0), 44, (-.05, .95, 0, 1.12, .30, -.22, 0), (1.35, .72, 1.9, .74, S.PI * 1.60))); n.text('The Stone', w, 270, 126, sp=1); n.text('at the Bottom', w, 396, 100, sp=1); n.text('of the Sea', w, 532, 126, 1, sp=1); n.text('海底的石币', w, 1290, 100, 1, 'zh', sp=14)
    elif TALL:
        n.print(S.bed(k, (.9, 1.9, 7.6), (.35, 1.75, 0), 52, (-.05, .95, 0, 1.2, .30, -.22, 0), (1.35, .72, 1.9, .80, S.PI * 1.60))); n.text('The Stone', w, 330, 150, sp=1); n.text('at the Bottom', w, 480, 118, sp=1); n.text('of the Sea', w, 640, 150, 1, sp=1); n.text('海底的石币', w, 1740, 128, 1, 'zh', sp=14)
    else: n.print(S.bed(k, (.5, 1.75, 5.9), (.1, 1.62, 0), 36, (-1.35, .95, .1, 1.18, .32, -.22, 0), (1.75, 1.12, .8, .92, S.PI * 1.60))); n.text('The Stone at the', w, 222, 138, sp=1); n.text('Bottom of the Sea', w, 382, 166, 1, 'num', sp=1); n.text('海底的石币', w, 492, 84, 1, 'zh', sp=14)
    return n.finish()


if __name__ == '__main__':
    if len(sys.argv) > 2: [subprocess.run([sys.executable, __file__, k], check=True) for k in sys.argv[1:]]; sys.exit()
    out = f'out/cover-{NEW}.jpg' if NEW else 'out/cover-vertical.jpg' if TALL else 'out/cover.jpg'; im = Image.fromarray(draw()[..., [2, 1, 0]].copy()); im.save(E.HERE / out, quality=94, subsampling=0); print(out, im.size)
    if not TALL and not NEW: [subprocess.run([sys.executable, __file__, k], check=True) for k in ('tall', '4x3', '3x4')]
