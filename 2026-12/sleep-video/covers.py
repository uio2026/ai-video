"""Both covers: python covers.py"""
from PIL import Image
from scenes import *
def make(tall):
    w, h_ = (1080, 1920) if tall else (1920, 1080); st = Store(w, h_); st.f = 1; c = st.c; c.clear(0); L = lamps(st, dim=dict(shop=.5, door=.5), lift=-1.); F = staff(3.3, lift=(0, -1, -.50, 'lift', 'cap', .12, 0, .4)); C = cam((-.1 if tall else -1.75, -.95, 9.9 if tall else 8.8), (-.1 if tall else -1.75, -1.02, 0), 38. if tall else 62., .03)
    k = look(C[0], C[1], C[2], w / h_); st.draw(1, C, F, L, t=3.3, lift=-1., lids=1., flut=1., amb=.55, n=24, expo=1.15, R=k['R'], U=k['U'], fov=k['fov']); im = st.read(st.out[1])
    if tall: slip(c, 560, 1500, .76, -.04, (('You', '您'), ('the night staff', '夜班全体'), (('Your aunt is a horse.', ''),), (1, 2))); T_ = lambda tx, y, z, f, col, wt=None: text(c, tx, 540, y, font(f, z, wt), hexc(col), .5); T_('WHILE YOU', 190, 146, 'Limelight', 'f6d9a8'); T_('WERE OUT', 330, 146, 'Limelight', 'f6d9a8'); T_('您不在的时候', 440, 84, 'NotoSansSC', 'f2a3b0', 700)
    else: slip(c, 520, 560, 1.0, -.05, (('You', '您'), ('the night staff', '夜班全体'), (('Your aunt is a horse.', ''), ('', '你姨妈是一匹马。')), (1, 2)))
    st.sf.flushAndSubmit(); o, a = st.a[..., :3].astype('u2'), st.a[..., 3:].astype('u2'); im = (o + im.astype('u2') * (255 - a) // 255).clip(0, 255).astype('u1'); n = 'cover-vertical.jpg' if tall else 'cover.jpg'; Image.fromarray(im).save(HERE / n, quality=94, subsampling=0); print(n, im.shape)
if __name__ == '__main__': make(False); make(True)
