"""The four covers, each composed for its shape from the film's own church. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from look import *
X = 60.
def title(x, y=-.24, wide=2.80):
    """The title in three lines of the same width, its top at x, and the Chinese title below."""
    I = Inlay(X - 4.2, X + 4.2, -3.2, 3.2, 4096)
    for tx in ('THE SUN', 'WOULD LIKE', 'A WORD'):
        f = font('Cinzel', 100, wght=700); z = wide / ((f.measureText(tx) + 4. * (len(tx) - 1)) / 100); x -= z * .72; I.text(tx, x, y, z, IVORY, 1, 0., 700, .04); x -= .17
    f = font('NotoSerifSC', 100, wght=800); z = wide / (f.measureText('太阳有话要说') / 100); I.cv.save(); I.cv.translate(y, x - z * .82); I.cv.scale(-z / 100, -z / 100); I.cv.drawString('太阳有话要说', 0, 0, f, I.paint(BRASS)); I.cv.restore(); return I
C = {'16x9': ('out/cover.jpg', (1920, 1080), lambda: dict(eye=(X - 3.6, -.95, 3.7), look=(X + .02, -.95, 0), fov=45, light=(X + .10, .85), beam=.4, inlay=title(X + 1.18))),
     '4x3': ('out/cover-4x3.jpg', (1440, 1080), lambda: dict(eye=(X - 3.7, -1.1, 3.9), look=(X + .05, -1.1, 0), fov=47, light=(X + .30, .60), beam=.4, inlay=title(X + 1.18))),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), lambda: dict(eye=(X - 4.3, -1.35, 5.0), look=(X + .35, -1.35, 0), fov=51, light=(X + 1.95, -.95), beam=.4, inlay=title(X + 1.0))),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), lambda: dict(eye=(X - 5.0, -1.45, 5.2), look=(X + .75, -1.45, 0), fov=54, light=(X + 2.1, -.95), beam=.5, inlay=title(X + 1.1)))}
if __name__ == '__main__':
    for k in sys.argv[1:] or C:
        n, size, f = C[k]; Image.fromarray(church(**f(), size=(size[0] * 1, size[1]), spp=16, down=.9, time=3.)).save(HERE / n, quality=93, subsampling=0); print(n)
