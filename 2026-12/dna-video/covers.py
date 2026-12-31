"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def wide(b):
    bg(b, 'teal', None); [b.box(0, y, 1920, 30, 'cream', 0) for y in (20, 1030)]; person(b, 480, 590, 1., 1.42, 'red', sleeves=3, wave=.25, look=(.9, -.5)); b.text('TWO', 1380, 300, 240, 'cream'); b.text('METRES', 1380, 510, 240, 'cream'); b.text('OF WOOL', 1380, 720, 240, 'gold'); b.text('两米毛线', 1380, 950, 200, 'cream', 'zh')
def tall(b): bg(b, 'teal', None); b.text('TWO', 960, 175, 170, 'cream'); b.text('METRES', 960, 315, 158, 'cream'); b.text('OF WOOL', 960, 452, 142, 'gold'); person(b, 925, 820, 1., .86, 'red', sleeves=3, wave=.0, look=(.9, -.5)); b.box(640, 960, 640, 130, 'red', 0); b.text('两米毛线', 960, 1062, 116, 'cream', 'zh')
def save(im, n): Image.fromarray(np.ascontiguousarray(im[..., :3])).save(HERE / n, quality=93, subsampling=0)
def wide_4x3(b):
    bg(b, 'teal', None); [b.box(0, y, 1920, 30, 'cream', 0) for y in (20, 1030)]; person(b, 520, 710, 1., 1.08, 'red', sleeves=3, wave=.25, look=(.9, -.5)); b.text('TWO', 1290, 290, 190, 'cream'); b.text('METRES', 1290, 465, 186, 'cream'); b.text('OF WOOL', 1290, 635, 166, 'gold'); b.text('两米毛线', 1290, 860, 160, 'cream', 'zh')
def tall_3x4(b): bg(b, 'teal', None); b.text('TWO', 960, 180, 184, 'cream'); b.text('METRES', 960, 332, 184, 'cream'); b.text('OF WOOL', 960, 482, 176, 'gold'); person(b, 915, 830, 1., .84, 'red', sleeves=3, wave=.0, look=(.9, -.5)); b.box(500, 960, 920, 130, 'red', 0); b.text('两米毛线', 960, 1062, 120, 'cream', 'zh')
if WANT('4x3'): save(Stage().draw(wide_4x3, fr=1)[:, 240:1680], 'out/cover-4x3.jpg')
if WANT('3x4'): save(Stage(2560, 1440).draw(tall_3x4, fr=1)[:, 740:1820], 'out/cover-3x4.jpg')
if WANT('16x9'): save(Stage().draw(wide, fr=1), 'out/cover.jpg')
if WANT('9x16'): save(Stage(3416, 1920).draw(tall, fr=1)[:, 1168:2248], 'out/cover-vertical.jpg')
