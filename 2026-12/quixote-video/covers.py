"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def wide(b):
    printed(b, 90, 70, 1740, 28, a=.13); gy = ground(b, 930, ph=.6, a=.6); b.on('page'); b.text('THE WRONG', 960, 200, 160, 'ink', 'sc'); b.text('Don Quixote', 960, 400, 220, 'ink', 'rm'); b.text('冒牌堂吉诃德', 1012, 756, 122, 'rust', 'zh'); b.on('up'); knight(b, 360, gy(360) + 24, 1.92, 1.05, .8, lance=-.12, look=-.1); falseq(b, 1610, gy(1610) + 24, 2.15, 1.3, d=-1, talk=1.)
def tall(b):
    printed(b, 60, 70, 960, 54, 26, 34, a=.13); b.on('page'); b.text('THE WRONG', 540, 220, 146, 'ink', 'sc'); b.text('Don Quixote', 540, 400, 184, 'ink', 'rm'); b.text('冒牌堂吉诃德', 540, 560, 140, 'rust', 'zh'); gy = ground(b, 1790, ph=.6, a=.6, w=1160); gy2 = ground(b, 1210, ph=1.4, a=.35, w=1160, n=4); b.on('up'); knight(b, 400, 1238, 2.3, 1.05, .8, lance=-.16, look=-.1); falseq(b, 660, 1822, 2.5, 1.3, d=-1, talk=1.)
def wide_4x3(b):
    printed(b, 70, 70, 1300, 28, a=.13); gy = ground(b, 940, ph=.6, a=.6, w=1500); b.on('page'); b.text('THE WRONG', 720, 185, 150, 'ink', 'sc'); b.text('Don Quixote', 720, 372, 208, 'ink', 'rm'); b.text('冒牌堂吉诃德', 690, 516, 96, 'rust', 'zh'); b.on('up'); knight(b, 330, gy(330) + 24, 1.62, 1.05, .8, lance=-.12, look=-.1); falseq(b, 1180, gy(1180) + 24, 1.80, 1.3, d=-1, talk=1.)
def tall_3x4(b):
    printed(b, 60, 60, 960, 40, 26, 34, a=.13); b.on('page'); b.text('THE WRONG', 540, 180, 142, 'ink', 'sc'); b.text('Don Quixote', 540, 350, 182, 'ink', 'rm'); b.text('冒牌堂吉诃德', 540, 486, 118, 'rust', 'zh'); gy = ground(b, 1330, ph=.6, a=.6, w=1160); gy2 = ground(b, 1010, ph=1.4, a=.35, w=1160, n=4); b.on('up'); knight(b, 330, 1036, 1.72, 1.05, .8, lance=-.16, look=-.1); falseq(b, 720, 1362, 2.0, 1.3, d=-1, talk=1.)
if __name__ == '__main__':
    if WANT('4x3'): Image.fromarray(np.ascontiguousarray(Stage(1440, 1080, 1440, 1080).draw(wide_4x3, 5, 1., 1.3)[..., :3])).save(HERE / 'out/cover-4x3.jpg', quality=94, subsampling=0)
    if WANT('3x4'): Image.fromarray(np.ascontiguousarray(Stage(1080, 1440, 1080, 1440).draw(tall_3x4, 5, 1., 1.3)[..., :3])).save(HERE / 'out/cover-3x4.jpg', quality=94, subsampling=0)
    if not WANT('16x9') and not WANT('9x16'): sys.exit()
    Image.fromarray(np.ascontiguousarray(Stage().draw(wide, 5, 1., 1.3)[..., :3])).save(HERE / 'out/cover.jpg', quality=94, subsampling=0); Image.fromarray(np.ascontiguousarray(Stage(1080, 1920, 1080, 1920).draw(tall, 5, 1., 1.3)[..., :3])).save(HERE / 'out/cover-vertical.jpg', quality=94, subsampling=0)
