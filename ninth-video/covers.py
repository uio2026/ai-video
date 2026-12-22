"""Both covers: python covers.py"""
from scenes import *

def wide(b): b.dye = ('red', 'violet', 1.1); house(b, 3., 150, 2, .95, 1., True, n=10); hide(b, [(560, 420), (1360, 420), (1500, 1080), (420, 1080)]); ludwig(b, 470, 640, 1.35, 3., turn=True); hide(b, [(800, 480), (1920, 480), (1920, 1080), (800, 1080)]); b.text('The Applause', 1350, 720, 142, 'white'); b.text('掌声', 1350, 960, 230, 'gold', 'zh')
def tall(b): b.dye = ('red', 'violet', 1.1); b.text('The', 960, 175, 105, 'white'); b.text('Applause', 960, 305, 105, 'white'); b.text('掌声', 960, 475, 150, 'gold', 'zh'); [folk(b, 700 + 130 * i, 560 + 18 * (i % 2), .72, 3., i, 1., False) for i in range(5)]; ludwig(b, 960, 800, .85, 3., turn=True)
def save(im, n): Image.fromarray(np.ascontiguousarray(im[..., :3])).save(HERE / n, quality=93, subsampling=0)
save(Stage().draw(wide, fr=1), 'cover.jpg'); save(Stage(3416, 1920).draw(tall, fr=1)[:, 1168:2248], 'cover-vertical.jpg')
