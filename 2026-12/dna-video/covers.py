"""Both covers: python covers.py"""
from scenes import *
def wide(b):
    bg(b, 'teal', None); [b.box(0, y, 1920, 30, 'cream', 0) for y in (20, 1030)]; person(b, 480, 590, 1., 1.42, 'red', sleeves=3, wave=.25, look=(.9, -.5)); b.text('TWO', 1380, 300, 240, 'cream'); b.text('METRES', 1380, 510, 240, 'cream'); b.text('OF WOOL', 1380, 720, 240, 'gold'); b.text('两米毛线', 1380, 950, 200, 'cream', 'zh')
def tall(b): bg(b, 'teal', None); b.text('TWO', 960, 175, 170, 'cream'); b.text('METRES', 960, 315, 158, 'cream'); b.text('OF WOOL', 960, 452, 142, 'gold'); person(b, 925, 820, 1., .86, 'red', sleeves=3, wave=.0, look=(.9, -.5)); b.box(640, 960, 640, 130, 'red', 0); b.text('两米毛线', 960, 1062, 116, 'cream', 'zh')
def save(im, n): Image.fromarray(np.ascontiguousarray(im[..., :3])).save(HERE / n, quality=93, subsampling=0)
save(Stage().draw(wide, fr=1), 'cover.jpg'); save(Stage(3416, 1920).draw(tall, fr=1)[:, 1168:2248], 'cover-vertical.jpg')
