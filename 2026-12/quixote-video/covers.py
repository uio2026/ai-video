"""Both covers. python covers.py"""
from scenes import *
def wide(b):
    printed(b, 90, 70, 1740, 28, a=.13); gy = ground(b, 930, ph=.6, a=.6); b.on('page'); b.text('THE WRONG', 960, 200, 160, 'ink', 'sc'); b.text('Don Quixote', 960, 400, 220, 'ink', 'rm'); b.text('冒牌堂吉诃德', 1012, 756, 122, 'rust', 'zh'); b.on('up'); knight(b, 360, gy(360) + 24, 1.92, 1.05, .8, lance=-.12, look=-.1); falseq(b, 1610, gy(1610) + 24, 2.15, 1.3, d=-1, talk=1.)
def tall(b):
    printed(b, 60, 70, 960, 54, 26, 34, a=.13); b.on('page'); b.text('THE WRONG', 540, 220, 146, 'ink', 'sc'); b.text('Don Quixote', 540, 400, 184, 'ink', 'rm'); b.text('冒牌堂吉诃德', 540, 560, 140, 'rust', 'zh'); gy = ground(b, 1790, ph=.6, a=.6, w=1160); gy2 = ground(b, 1210, ph=1.4, a=.35, w=1160, n=4); b.on('up'); knight(b, 400, 1238, 2.3, 1.05, .8, lance=-.16, look=-.1); falseq(b, 660, 1822, 2.5, 1.3, d=-1, talk=1.)
if __name__ == '__main__':
    Image.fromarray(np.ascontiguousarray(Stage().draw(wide, 5, 1., 1.3)[..., :3])).save(HERE / 'cover.jpg', quality=94, subsampling=0); Image.fromarray(np.ascontiguousarray(Stage(1080, 1920, 1080, 1920).draw(tall, 5, 1., 1.3)[..., :3])).save(HERE / 'cover-vertical.jpg', quality=94, subsampling=0)
