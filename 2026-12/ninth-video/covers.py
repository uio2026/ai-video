"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those

def wide(b): b.dye = ('red', 'violet', 1.1); house(b, 3., 150, 2, .95, 1., True, n=10); hide(b, [(560, 420), (1360, 420), (1500, 1080), (420, 1080)]); ludwig(b, 470, 640, 1.35, 3., turn=True); hide(b, [(800, 480), (1920, 480), (1920, 1080), (800, 1080)]); b.text('The Applause', 1350, 720, 142, 'white'); b.text('掌声', 1350, 960, 230, 'gold', 'zh')
def tall(b): b.dye = ('red', 'violet', 1.1); b.text('The', 960, 175, 105, 'white'); b.text('Applause', 960, 305, 105, 'white'); b.text('掌声', 960, 475, 150, 'gold', 'zh'); [folk(b, 700 + 130 * i, 560 + 18 * (i % 2), .72, 3., i, 1., False) for i in range(5)]; ludwig(b, 960, 800, .85, 3., turn=True)
def save(im, n): Image.fromarray(np.ascontiguousarray(im[..., :3])).save(HERE / n, quality=93, subsampling=0)
def wide_4x3(b): b.dye = ('red', 'violet', 1.1); house(b, 3., 150, 2, .95, 1., True, n=10); hide(b, [(420, 420), (980, 420), (1180, 1080), (200, 1080)]); ludwig(b, 610, 650, 1.32, 3., turn=True); hide(b, [(905, 480), (1920, 480), (1920, 1080), (905, 1080)]); b.text('The', 1290, 610, 128, 'white'); b.text('Applause', 1290, 760, 128, 'white'); b.text('掌声', 1290, 965, 190, 'gold', 'zh')
def tall_3x4(b): b.dye = ('red', 'violet', 1.1); b.text('The', 960, 165, 118, 'white'); b.text('Applause', 960, 312, 134, 'white'); b.text('掌声', 960, 482, 150, 'gold', 'zh'); [folk(b, 625 + 168 * i, 585 + 18 * (i % 2), .80, 3., i, 1., False) for i in range(5)]; ludwig(b, 960, 850, .95, 3., turn=True)
if WANT('4x3'): save(Stage().draw(wide_4x3, fr=1)[:, 240:1680], 'out/cover-4x3.jpg')
if WANT('3x4'): save(Stage(2560, 1440).draw(tall_3x4, fr=1)[:, 740:1820], 'out/cover-3x4.jpg')
if WANT('16x9'): save(Stage().draw(wide, fr=1), 'out/cover.jpg')
if WANT('9x16'): save(Stage(3416, 1920).draw(tall, fr=1)[:, 1168:2248], 'out/cover-vertical.jpg')
