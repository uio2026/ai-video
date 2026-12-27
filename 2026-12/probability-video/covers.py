"""Both covers: the picture without its cabinet. python covers.py"""
import tube, scenes
from scenes import *
def title_(b, x, y, k):
    with b.at(x, y, k, rot=-.05): b.text('Behind', 0, 0, 210, 'white', 'big', out='dark', drop='rust'); b.text('Door Three', 0, 200, 210, 'yellow', 'big', out='dark', drop='rust'); b.text('三号门后', 0, 360, 130, 'white', 'zh', out='dark', ow=.10, drop='rust')
def back_(b, w, h, cx, cy):
    b.box(0, 0, w, h, 'brown'); [b.ell(cx, cy, 1700 - i * 118, c=c) for i, c in enumerate(('rust', 'orange', 'mustard', 'cream', 'mustard', 'orange', 'rust', 'brown'))]; b.ell(cx, cy, 1700 - 8 * 118, c='dark')
def wide(b): back_(b, 1920, 1080, 960, 1500); b.box(0, 930, 1920, 150, 'rust'); b.box(0, 922, 1920, 14, 'mustard'); door(b, 1610, 936, 400, 640, 3, 1., lambda: goat(b, 1610, 850, 1.36, 1.2, (-.5, 0), happy=1), 1, .4); host(b, 1180, 900, 1.12, 1., .8, (.8, 0), (170, -90), .8); title_(b, 505, 300, .70)
def tall(b): back_(b, 1080, 1920, 540, 2250); b.box(0, 1700, 1080, 220, 'rust'); b.box(0, 1692, 1080, 14, 'mustard'); door(b, 740, 1706, 480, 800, 3, 1., lambda: goat(b, 740, 1590, 1.66, 1.2, (-.5, 0), happy=1), 1, .4); host(b, 300, 1650, 1.24, 1., .8, (.8, 0), (176, -90), .8); title_(b, 540, 330, .72)
if __name__ == '__main__':
    dark = np.zeros((8, 8, 4), 'u1'); dark[..., :3] = (30, 18, 12); dark[..., 3] = 255
    Image.fromarray(np.ascontiguousarray(Stage(1920, 1080, 1920, 1080, dark, (-46., -30., 2012., 1140.)).draw(wide, 5, 1., 1.)[..., :3])).save(HERE / 'cover.jpg', quality=94, subsampling=0); Image.fromarray(np.ascontiguousarray(Stage(1080, 1920, 1080, 1920, dark, (-30., -46., 1140., 2012.)).draw(tall, 5, 1., 1.)[..., :3])).save(HERE / 'cover-vertical.jpg', quality=94, subsampling=0)
