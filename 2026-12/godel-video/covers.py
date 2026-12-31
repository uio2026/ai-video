"""The covers, printed on the same press. python covers.py writes out/cover.jpg and out/cover-vertical.jpg."""
import math, subprocess, sys
from PIL import Image
import press as P
TALL = 'tall' in sys.argv; NEW = next((k for k in sys.argv[1:] if k in ('4x3', '3x4')), None)     # python covers.py 4x3 3x4 draws only those
P.setup(*({'4x3': (1440, 1080), '3x4': (1080, 1440)}[NEW] if NEW else (1080, 1920) if TALL else (1920, 1080))); P.PIC = P.H
from scenes import G, NOPROOF
from press import at, clerk, dot, fill, poly, rect, stamp, text


def rays(x, y, r=2600):
    for i in range(24): a = i * math.tau / 24; poly([(x, y), (x + r * math.cos(a), y + r * math.sin(a)), (x + r * math.cos(a + .13), y + r * math.sin(a + .13))], 'orange')
def draw():
    P.begin(); fill('gold'); L = (('THIS', 'black'), ('SENTENCE', 'black'), ('HAS NO', 'red'), ('PROOF', 'black'))
    if NEW == '4x3':
        dot(1110, 480, 318, 'blue'); rect(-50, 890, 1540, 250, 'orange')
        for i, (z, c) in enumerate(L): text(z, 70, 215 + 172 * i, 184, c, 1, 'heavy', 'l', sp=0)
        text('此句无法证明', 70, 1018, 94, 'black', 1, 'zhb', 'l', sp=14); G(1150, 938, .5, ['?'], w=390, h=280, size=212, hatup=40, arms=((-240, -60), (240, -280)))
    elif NEW:
        dot(540, 1016, 316, 'blue')
        for i, (z, c) in enumerate(L): text(z, 540, 190 + 158 * i, 160, c, 1, 'heavy', sp=0)
        rect(-50, 1262, 1200, 230, 'orange'); text('此句无法证明', 540, 1392, 96, 'black', 1, 'zhb', sp=16)
        G(540, 1300, .5, ['?'], w=400, h=285, size=216, hatup=40, arms=((-246, -60), (246, -285)))
    elif TALL:
        dot(540, 1290, 450, 'blue')
        for i, (z, c) in enumerate(L): text(z, 540, 235 + 190 * i, 178, c, 1, 'heavy', sp=0)
        rect(-50, 1680, 1200, 300, 'orange'); text('此句无法证明', 540, 1862, 116, 'black', 1, 'zhb', sp=18)
        G(540, 1722, .5, ['?'], w=520, h=370, size=280, hatup=46, arms=((-310, -80), (310, -370)))
    else:
        dot(1450, 470, 400, 'blue'); rect(-50, 880, 2020, 250, 'orange')
        for i, (z, c) in enumerate(L): text(z, 90, 235 + 196 * i, 212, c, 1, 'heavy', 'l', sp=0)
        text('此句无法证明', 90, 1020, 104, 'black', 1, 'zhb', 'l', sp=16); G(1500, 930, .5, ['?'], w=460, h=330, size=250, hatup=40, arms=((-280, -70), (280, -330)))
    return P.finish(seed=4., slip=1.3)


if __name__ == '__main__':
    if len(sys.argv) > 2: [subprocess.run([sys.executable, __file__, k], check=True) for k in sys.argv[1:]]; sys.exit()
    out = f'out/cover-{NEW}.jpg' if NEW else 'out/cover-vertical.jpg' if TALL else 'out/cover.jpg'; im = Image.fromarray(draw()[..., :3].copy()); im.save(P.HERE / out, quality=94, subsampling=0); print(out, im.size)
    if not TALL and not NEW: [subprocess.run([sys.executable, __file__, k], check=True) for k in ('tall', '4x3', '3x4')]
