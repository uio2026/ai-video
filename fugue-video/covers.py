"""Both covers. python covers.py"""
from scenes import *
def lettering(im, items):
    h, w = im.shape[:2]; o = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(o)
    for tx, f, z, x, y, c in items: d.text((x, y), tx, font=font(f, z), fill=(*c, 255), anchor='ms')
    o = np.asarray(o).astype('f4'); m = o[..., 3:] / 255; g = cv2.GaussianBlur(m[..., 0], (0, 0), 26)[..., None]; x = im[..., :3].astype('f4') * (1 - np.clip(g * 1.5, 0, .62)); return np.clip(x + (o[..., :3] - x) * m + .5, 0, 255).astype('u1')
def scene(tall):
    def f(o):
        S = Set(); table(S); w = .78 if tall else 1.; king(S, (-w, 0, 0), turn=.4, lean=-.05); bach(S, (w, 0, 0), turn=-.45, look=(-1, -1), nod=.10, lean=.05); [S.ball((x * w, BALL * 1.5, z), BALL * 1.5, c, rz(i * 1.3) @ rx(i)) for i, (x, z, c) in enumerate(((0, .55, 'gold'), (-.55, .95, 'red'), (.62, 1.0, 'blue'), (-1.35, .85, 'green'), (1.45, .8, 'violet'), (.1, 1.25, 'pearl')))]
        T = tracks('hook')[0]; b = T.bars.copy(); k = T.on < 8; b = b[k]; b[:, 0] = (b[:, 0] - 3.9) * .52; b[:, 2] = -1.5; b[:, 12] *= .52; b[:, 1] += .15; S.block('box', b); p = np.array([row((q[0], q[1] / 2, q[2]), (.0075, q[1] / 2, .0075), 'brass', mat='metal', rough=.25) for q in b], 'f4'); S.block('cyl', p)
        return S, (view((0, 1.35, 7.6), (0, 1.72, 0), (0, .9, .1), fov=38, lens=.05, radius=3.4) if tall else view((0, 1.35, 5.2), (0, 1.02, 0), (0, .8, .1), fov=32, lens=.06, radius=3.2))
    return f
G, G2 = (255, 224, 146), (255, 206, 112)
if __name__ == '__main__':
    a = Stage(1920, 1080, 96).draw(scene(False)); Image.fromarray(np.ascontiguousarray(lettering(a, [("The King's Unfair Tune", 'cap', 132, 960, 168, G), ('国王的难题', 'zh', 84, 960, 286, G2)]))).save(HERE / 'cover.jpg', quality=94, subsampling=0)
    a = Stage(1080, 1920, 96).draw(scene(True)); Image.fromarray(np.ascontiguousarray(lettering(a, [("The King's", 'cap', 156, 540, 240, G), ('Unfair', 'cap', 176, 540, 420, G), ('Tune', 'cap', 176, 540, 600, G), ('国王的难题', 'zh', 112, 540, 770, G2)]))).save(HERE / 'cover-vertical.jpg', quality=94, subsampling=0)
