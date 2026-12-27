"""Both covers: python covers.py"""
from PIL import Image
from scenes import *
def make(tall):
    st = Stage(3414, 1920) if tall else Stage(1920, 1080); st.begin((960, 540) if tall else (960, 520), 1. if tall else 1.06, 1.)
    if tall: st.sheet(700, palace, 'palace', ang=.35, line=7.); st.sheet(620, boards, 'boards', ang=0.); st.sheet(-20, apron, 'apron', ang=0., amb=.34); st.sheet(-24, lambda P: flames(P, 1.), plain=1, cast=0, edge=0, amb=1.7, foot=0)
    else: house(st, 1., 1., palace)
    x, k = (985, .86) if tall else (1330, 1.02)
    def f(P): P.push(x, 905 if tall else 862, k); wires(P, (-30, 30), -590); diva(P, 'plume' if tall else 'crown', 2.2, 1.2, .5, -1.0, -.25, .1, .9, 0, 1., '5b2a4a' if tall else '7a2436'); strike(P, 1.); P.pop()
    st.sheet(260, f, ang=.9)
    def card(P):
        if tall: wires(P, (780, 1140), 60); slip(P, 945, 176, 520, 300); P.text('Es war', 880, 126, 108); P.text('einmal', 965, 216, 108); P.text('(verbessert)', 975, 266, 52, 'c81e1e', 'Pen'); P.text('从前（修订版）', 945, 312, 38, f='NotoSerifSC', wt=700)
        else: wires(P, (520, 940), 230); slip(P, 730, 440, 690, 420); P.text('Es war einmal', 730, 420, 108); P.text('(verbessert)', 800, 520, 82, 'c81e1e', 'Pen'); P.text('从前（修订版）', 730, 614, 58, f='NotoSerifSC', wt=700)
    st.sheet(120, card, ang=.6, line=7., amb=.62); st.sheet(-60, (lambda P: quill(P, 1105, 262, .42, .62)) if tall else (lambda P: quill(P, 1010, 502, .52, .95)), ang=1.0, amb=.6, line=6.); im = st.shot(1, expo=1.5); im = im[:, 1167:2247] if tall else im
    n = 'cover-vertical.jpg' if tall else 'cover.jpg'; Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=94, subsampling=0); print(n, im.shape)
if __name__ == '__main__': make(False); make(True)
