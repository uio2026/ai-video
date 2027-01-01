"""Which picture is seen when, and how the camera moves, tied to the spoken words.

A beat is one view. P shows a photograph, F a film clip, R the plan of a flower on the pale ground. cam = ((second, x, y, width), ...) is the
centre of the window in the picture, from 0 to 1, and how much of its width it shows. ring=i opens the view through the ring i of the plan.
"""
from look import *
from notes import N
def val(v, u): return v(u) if callable(v) else v
def P(t, k, a=(.5, .5, 1.), b=None, d=7., **o):
    """A picture. a, b: the window at the start and after d seconds; without b it comes a little closer."""
    b = b or (a[0], a[1], a[2] * .88); return dict(dict(t=t, k=k, cam=((t, *a), (t + d, *b)), push=(.005, 0., .018), dis=.4, note=N.get(k), ink=False), **o)
def F(t, k, start=0., speed=1., a=(.5, .5, 1.), b=None, d=7., **o): return P(t, None, a, b or a, d, **{**dict(film=(k, start, speed), note=N.get(k), push=(0., 0., 0.)), **o})
def R(t, f, **o):
    """The plan of a flower: f gives, for the seconds since the beat began, what rings() needs, and words to write."""
    return P(t, None, d=9., **{**dict(plan=f, note=None, ink=True, dis=.5), **o})
NAMES = (('Sepals', '萼片', 'When?', '什么时候开？'), ('Petals', '花瓣', 'For whom?', '给谁看？'), ('Stamens', '雄蕊', 'How do you meet?', '怎样见面？'), ('Carpels', '心皮', 'What comes of it?', '结果会怎样？'))
CX, CY, CR = 1290, 430, 345                                                            # where the big plan stands
def chapter(i, when=0., ask=1.6):
    """The plan with one ring lit, its name, and its question."""
    def f(u): g = ss(0, .9, u); lit = [lerp(.10, 1., g) if j == i else .10 for j in range(4)]; return dict(x=CX, y=CY, R=CR, lit=lit, turn=.05 * u, beads=lerp(1., 1.75, g) if i > 1 else 1., text=((str(i + 1), 150, 300, 220, 800, ss(.1, .6, u), RINGD[i]), (NAMES[i][0], 156, 430, 104, 700, ss(.2, .7, u), INK), (NAMES[i][1], 158, 505, 54, 600, ss(.3, .8, u), INK), (NAMES[i][2], 156, 625, 62, 600, ss(ask, ask + .5, u), RINGD[i]), (NAMES[i][3], 158, 690, 42, 500, ss(ask + .1, ask + .6, u), RINGD[i])))
    return f
RADII = (.62, .52, .385, .16)
def ground(R=None):
    a, c = canvas(W, H); c.clear(skia.Color4f(*(v / 255 for v in hexc(PALE)), 1.)); g = skia.Paint(Shader=skia.GradientShader.MakeRadial((W * .62, H * .36), 1150, [skia.ColorSetARGB(255, 252, 253, 249), skia.ColorSetARGB(0, 238, 243, 234)])); c.drawPaint(g); return a, c
def plan_image(q):
    a, c = ground(); q = dict(q); text = q.pop('text', ()); many = q.pop('many', None); rays, see = q.pop('rays', ()), q.pop('see', 1.); c.save(); c.translate(CX, CY); [petal(c, r0, r1, a_, .165, '#f3dfe8', min(see * 3, 1)) for a_, r0, r1 in rays]; c.restore()
    for z in many or ([q] if q else []): z = dict(z); rings(c, z.pop('x', CX), z.pop('y', CY), z.pop('R', CR), **z)
    for tx, x, y, size, wght, al, col in text: al > .003 and write(c, tx, x, y, size, fill(col, al), wght)
    return np.ascontiguousarray(a[..., :3])
# the families: how many parts there are in each ring
LILY, GRASS, CROSS, ROSE, PEA, MINT, ALL = dict(counts=(3, 3, 6, 3), same=True), dict(counts=(0, 0, 3, 1)), dict(counts=(4, 4, 6, 1), tint='#b78be0'), dict(counts=(5, 5, 26, 1)), dict(counts=(5, 5, 10, 1), joined=1), dict(counts=(5, 5, 4, 1), joined=2, tint='#a55ccc'), dict()
def crowd(u, n=44):
    """Many small plans that come together in one round head, and then the white ones open round them."""
    o = []; g = ss(0, 3.0, u); h = ss(1.6, 3.8, u)
    for i in range(n): r = 29 * math.sqrt(i + .4) * lerp(2.5, 1., g); a = i * 2.39996 + .03 * u; o.append(dict(x=CX + r * math.cos(a), y=CY + r * math.sin(a), R=33, counts=(0, 5, 5, 1), line=False, tint='#f2b21f', turn=a, grow=(1, ss(.015 * i, .015 * i + .5, u), ss(.015 * i, .015 * i + .5, u), ss(.015 * i, .015 * i + .5, u))))
    return dict(many=o, rays=[(2 * math.pi * i / 21 + .03 * u + (.05 if i % 2 else 0), 150, lerp(190, 372 - 14 * (i % 3), ss(.03 * i, .03 * i + .7, h * 1.4))) for i in range(21)] if h > 0 else [], see=h)

# ---------------------------------------------------------------- the beats
Z_ = lambda s: (lambda i, k=0: s.c(i, k) - .26)
def row(t0, t1, keys, **o):
    """Several pictures, each for the same time."""
    d = (t1 - t0) / len(keys); return [P(t0 + i * d, k, *v, d=d + 1., **{**dict(dis=.16), **o}) for i, (k, *v) in enumerate(keys)]
@lru_cache(None)
def plan(sid):
    s = timeline()['by'][sid]; c, e, w, Z = s.c, s.e, s.w, Z_(s); full = (.5, .5, 1.); n_ = lambda i: len(s.lines[i]['caps']); T = s.dur + .5
    if sid == 'daisy': return [P(0, 'daisyaka', full, (.48, .5, .92), 5), P(Z(0, 1), 'daisyaka', (.48, .5, .92), (.46, .5, .84), 5, dis=.01), P(Z(1), 'daisyaka', (.47, .5, .74), (.44, .5, .44), 5), P(Z(1, 1), 'daisy2', (.5, .40, 1.), (.5, .32, .54), 9), P(Z(2), 'daisy', full, (.42, .36, .62), 6), P(Z(2, 1), 'daisytop', full, (.5, .5, .74), 5), P(Z(3), 'daisylow', full, (.5, .45, .62), 5), P(Z(3, 1), 'daisy2', (.5, .36, .62), (.46, .28, .36), 7), P(Z(4), 'daisyaka', (.46, .5, .50), full, 5)]
    if sid == 'title': return [F(0, 'plumeria', 2., 2.6, a=(.38, .5, .76), b=(.39, .5, .78), title=True, note=None, dis=.5)]
    if sid == 'plan':
        k = [w(0, q) for q in ('Sepals', 'Petals', 'Stamens', 'Carpels')]
        def four(u): g = [ss(t - .15, t + .55, u) for t in k]; return dict(x=CX, y=CY, R=CR, lit=[.0 + g[i] for i in range(4)], grow=g, turn=.03 * u, text=[(NAMES[i][0], 150, 270 + 130 * i, 84, 700, g[i], RINGD[i]) for i in range(4)] + [(NAMES[i][1], 560, 268 + 130 * i, 46, 600, g[i], RINGD[i]) for i in range(4)])
        def inward(u): i = min(int(u / .8), 3); return dict(x=lerp(CX, 960, ss(0, 1.5, u)), y=CY, R=lerp(CR, 400, ss(0, 1.5, u)), lit=[1. if j == i or u > 3.6 else .12 for j in range(4)], turn=.03 * (u + 8))
        return [R(0, four), R(Z(1), inward, dis=.3), P(Z(2), 'dogrose', full, (.5, .5, .8), 4), P(w(2, 'lily') - .6, 'lily', full, (.5, .5, .74), 6, inset=LILY), P(Z(2, 1), 'grasscloseup', full, (.5, .5, .62), 5, inset=GRASS), F(Z(3), 'arumflies', 4., 1., a=(.52, .52, .74), b=(.52, .55, .56)), P(Z(3, 1), 'daisy', full, (.5, .45, .74), 6)]
    if sid == 'sepals': return [R(0, chapter(0, ask=99)), P(Z(0, 1) - 1.6, 'poppybud', full, (.5, .45, .70), 7, ring=0), P(Z(1), 'poppyprogress', full, (.45, .42, .62), 5), P(Z(1, 1), 'poppyhalf', full, (.52, .48, .56), 6), R(Z(2), chapter(0, ask=.2)), P(Z(2, 1), 'appleblossom', full, (.5, .5, .74), 5, ring=0), F(Z(3), 'mirabilis', 0., 3.), P(Z(3, 1), 'chrysleaf', full, (.5, .5, .74), 4), P(Z(3, 2), 'chrys', (.5, .5, 1.), (.5, .5, .74), 5), P(Z(4), 'greenwheat', full, (.5, .6, .62), 6), P(Z(4, 1), 'cherry', full, (.45, .5, .66), 6),
        P(Z(5), 'chrysleaf', (.45, .45, .62), (.5, .5, .44), 5), P(Z(5, 1), 'iris', (.5, .4, 1.), (.5, .30, .70), 5), F(Z(6), 'hippeastrum', 0., 1.6), P(Z(6, 1), 'chrys2', full, (.5, .5, .70), 5), F(Z(6, 1) + 3.6, 'antares', 2., 4.), P(Z(7), 'haid', (.5, .42, 1.), (.5, .36, .70), 5), F(Z(7, 1), 'night', 4., 16., a=(.66, .42, .74), b=(.66, .42, .62)), P(Z(8), 'bamboo', full, (.5, .5, .70), 6), P(Z(8, 1), 'bamboo2', full, (.5, .5, .74), 7)]
    if sid == 'petals': return [R(0, chapter(1, ask=c(0, 1))), F(Z(1), 'strawbee', 0., 1., a=(.5, .60, .80), b=(.5, .56, .66), ring=1), P(Z(1, 1), 'sunset', full, (.5, .5, .74), 6), F(Z(2), 'nomia', 2.), P(Z(2, 1), 'mimulus', (.27, .5, .56), (.27, .45, .50), 5), P(Z(2, 2), 'mimulus', (.5, .5, 1.), (.5, .5, .95), 7), P(Z(3), 'mimulus', (.74, .48, .50), (.72, .50, .30), 5), P(Z(3, 1), 'buttercup', full, (.5, .5, .92), 6),
        F(Z(4), 'hummer3', 3., 1., a=(.44, .44, .80), b=(.42, .42, .74)), P(Z(4, 1), 'carib', full, (.48, .46, .70), 5), P(Z(4, 1) + 3.2, 'brilliant', (.5, .46, 1.), (.5, .48, .72), 5), P(Z(5), 'datura', full, (.58, .5, .66), 5), P(Z(5, 1), 'hawkphoto', full, (.45, .42, .74), 4), F(Z(5, 1) + 2., 'hawk2', 1., 1., a=(.6, .5, .8), b=(.6, .5, .7)), P(Z(6), 'evenia', full, (.5, .5, .70), 5), P(Z(6, 1), 'evenia', (.5, .45, .66), (.5, .45, .42), 7), P(Z(6, 2), 'evenia', (.5, .5, .46), (.5, .5, .38), 5, dis=.01), P(Z(7), 'arum', (.5, .5, 1.), (.5, .42, .70), 6), P(Z(7, 1), 'arumcut', full, (.5, .5, .74), 5), F(Z(7, 2), 'arumflies', 14., 1., a=(.52, .55, .62), b=(.52, .56, .50)),
        P(Z(8), 'rafflesia', (.5, .66, 1.), (.48, .72, .82), 5), P(Z(8) + 3.6, 'rafflesia2', full, (.5, .5, .74), 4), P(Z(8, 1), 'rafflesia3', full, (.5, .5, .70), 5), F(Z(9), 'butterfly', 0., 1., a=(.62, .40, .70), b=(.66, .36, .56)), P(Z(9, 1), 'beeorchid3', (.5, .58, 1.), (.5, .60, .78), 5), P(Z(10), 'beeorchid2', (.5, .56, 1.), (.5, .70, .66), 5), F(Z(10, 1), 'beeorchid', 0., 2.6, a=(.52, .40, .74), b=(.52, .40, .66)), P(Z(11), 'darwin', (.5, .30, 1.), (.44, .23, .72), 5), P(Z(11, 1), 'comet2', full, (.55, .45, .74), 6), P(Z(12), 'cometplate', (.5, .55, 1.), (.5, .70, .86), 5), P(Z(12, 1), 'comet', full, (.5, .45, .8), 5), P(Z(13), 'moth', full, (.5, .5, .70), 5), P(Z(13, 1), 'moth2', (.5, .82, 1.), (.5, .30, 1.), 4.5),
        P(Z(14), 'grasses', full, (.5, .5, .66), 5), P(Z(14, 1), 'grassflower', full, (.5, .5, .70), 6, inset=GRASS), P(Z(15), 'pollenstorm', full, (.5, .5, .74), 5), P(Z(15, 1), 'pinewind', full, (.5, .5, .74), 6)]
    if sid == 'stamens':
        sem = [('sem1',), ('sem8',), ('sem9', (.5, .46, .9))]
        return [R(0, chapter(2, ask=c(0, 1))), P(Z(0, 1) + 2.6, 'lilystamens', full, (.5, .5, .7), 5, ring=2), P(Z(1) + 1.6, 'daisysem', full, (.5, .5, .66), 5), P(Z(1, 1), 'sem6', (.5, .44, .88), (.5, .44, .70), 7)] + row(Z(2), Z(2, 1), sem) + [P(Z(2, 1), 'sem3', (.5, .46, .92), (.5, .46, .66), 3.5, dis=.16), P(Z(2, 1) + 2.8, 'sem7', (.5, .44, .9), (.5, .46, .70), 4, dis=.16), P(Z(3), 'sage2', full, (.55, .42, .74), 5), P(Z(3, 1), 'sage2', (.62, .40, .66), (.64, .30, .46), 6, dis=.3), P(Z(4), 'tomato', full, (.66, .36, .56), 4), F(Z(4, 1), 'buzzclip', 0., 1., a=(.58, .55, .70), b=(.58, .58, .50)), P(Z(4, 1) + 2.9, 'buzzphoto', full, (.5, .5, .74), 5),
            P(Z(5), 'geranium1', full, (.5, .5, .74), 6), P(Z(5, 1), 'geranium1', (.5, .5, .60), (.5, .5, .48), 3.6), P(Z(5, 1) + 3.2, 'geranium2', (.5, .5, .74), (.5, .5, .54), 5), P(Z(6), 'primrose', full, (.5, .5, .74), 4), P(Z(6) + 2.1, 'pin', full, (.5, .5, .70), 3.5), P(Z(6) + 3.9, 'thrum', full, (.5, .5, .70), 4), P(Z(6, 1), 'primrose', (.5, .5, .62), (.45, .5, .44), 5), P(Z(6, 2), 'darwin2', (.5, .36, 1.), (.48, .28, .72), 7)]
    if sid == 'carpels': return [R(0, chapter(3, ask=c(0, 1))), P(Z(1) + .2, 'pistil', (.5, .18, 1.), (.5, .80, 1.), 6, ring=3), F(Z(1, 1), 'tubes', 0., 7., a=(.5, .60, .9), b=(.5, .62, .8)), P(Z(2), 'silk2', full, (.5, .5, .66), 5), P(Z(2) + 3.0, 'silk', full, (.5, .5, .62), 5), P(Z(2, 1), 'cob', (.5, .5, 1.), (.5, .45, .70), 5), F(Z(3), 'fertil', 5.4, 1., a=(.5, .5, 1.), b=(.5, .5, .9), ink=True), P(Z(3, 1), 'wheatears', full, (.5, .5, .66), 6), P(Z(4), 'strawflower', full, (.30, .74, .56), 6), P(Z(4, 1), 'cherries', full, (.5, .5, .74), 6), P(Z(5), 'appletop', full, (.44, .26, .50), 6), P(Z(5, 1), 'applecut', (.5, .5, 1.), (.46, .565, .46), 6), P(Z(6), 'strawberry', full, (.5, .5, .62), 6), P(Z(6, 1), 'fig', full, (.5, .5, .60), 7)]
    if sid == 'origin': return [P(0, 'ferns2', full, (.5, .6, .70), 5.5), P(Z(0, 1), 'cycads', full, (.5, .5, .7), 4), P(Z(1), 'montsechia', (.5, .5, 1.), (.5, .45, .66), 6), P(Z(1, 1), 'darwin', (.44, .25, .74), (.40, .21, .50), 6), P(Z(2), 'archae', full, (.45, .46, .60), 7), P(Z(2, 1), 'darwintree', (.5, .5, 1.), (.5, .42, .80), 7), P(Z(3), 'magnolia', full, (.5, .5, .74), 5), P(Z(3, 1), 'first', (.53, .46, .86), (.53, .44, .70), 8, dis=.8), P(Z(4), 'amborella', full, (.5, .5, .66), 6), P(Z(4, 1), 'amborella', (.5, .36, .50), (.52, .30, .30), 7, dis=.3), P(Z(5), 'tree', (.5, .5, 1.), (.5, .5, .90), 5), P(Z(5, 1), 'terraces', full, (.45, .6, .62), 5)]
    if sid == 'families': return [R(0, lambda u: dict(x=CX, y=CY, R=CR, lit=[1.] * 4, turn=.03 * u, text=()), dis=.4), P(Z(0, 1), 'lily', (.5, .5, .92), (.5, .5, .74), 5, inset=LILY), P(Z(0, 2), 'iris', (.5, .32, .96), (.5, .28, .74), 6, inset=LILY), P(Z(1), 'cardamine', full, (.5, .45, .66), 7, inset=CROSS), P(Z(2), 'dogrose', full, (.5, .5, .74), 5, inset=ROSE), P(Z(2, 1), 'cherry', full, (.5, .45, .62), 2.4, inset=ROSE), P(Z(2, 1) + 1.6, 'strawflower', full, (.5, .5, .74), 4, inset=ROSE, dis=.2), P(Z(3), 'pea', (.5, .5, 1.), (.5, .5, .78), 8, inset=PEA), P(Z(3, 1), 'lamium', (.42, .18, .9), (.22, .16, .46), 7, inset=MINT), F(Z(4), 'zinnia', 4., 1.5, a=(.56, .56, .84), b=(.56, .56, .70)), R(Z(4, 1), crowd)]
    if sid == 'used':
        return [P(0, 'market', full, (.5, .5, .74), 4), P(Z(0, 1) - .1, 'florets', (.24, .5, .38), (.5, .5, .36), 5), P(Z(1), 'saffron', (.5, .56, 1.), (.55, .68, .56), 5), P(Z(1, 1), 'saffronpick', full, (.5, .45, .74), 3.5), P(Z(1, 1) + 2.8, 'saffrondry', full, (.5, .5, .66), 4), P(Z(2), 'wheatflower', full, (.5, .5, .66), 5), P(Z(2, 1), 'terraces', full, (.5, .5, .74), 5), P(Z(3), 'vanilla', full, (.5, .5, .74), 6), P(Z(3, 1), 'vanillapods', (.5, .5, 1.), (.5, .45, .74), 4) if n_(3) > 2 else None, P(Z(3, n_(3) - 1), 'vanillahand2', full, (.5, .40, .70), 6), P(Z(4), 'albius', (.5, .36, 1.), (.5, .26, .80), 5), P(Z(4, 1), 'albius', (.5, .22, .66), (.5, .21, .50), 6, dis=.3), P(Z(5), 'vanillahand3', full, (.5, .36, .70), 4), P(Z(5) + 3.4, 'vanillabeans', full, (.5, .5, .74), 5),
            P(Z(6), 'dogrose', (.5, .5, .9), (.5, .5, .8), 3), P(Z(6, 1), 'dogrose', (.5, .5, .74), (.5, .5, .56), 4), P(Z(6, 1) + 2.9, 'centifolia', (.5, .36, .84), (.5, .34, .52), 4), R(Z(6, n_(6) - 1), lambda u: dict(x=960, y=CY, R=CR, counts=(5, 5 + int(20 * ss(.8, 3.4, u)), int(26 * (1 - ss(.8, 3.4, u))), 1), turn=.05 * u)), P(Z(7), 'centifolia', (.5, .345, .50), (.5, .34, .36), 5), P(Z(7, 1), 'kanzan', full, (.5, .5, .72), 5), P(Z(8), 'lotus', full, (.5, .5, .72), 5.5), P(Z(8, 1), 'poppies', full, (.5, .6, .62), 5), P(Z(8, 2), 'carnation', full, (.5, .55, .66), 3.5), P(Z(8, 2) + 2.6, 'mural', full, (.5, .56, .66), 5), P(Z(9), 'market', (.4, .55, .74), (.5, .5, .50), 6), P(Z(9, 1), 'chrys2', full, (.5, .5, .74), 3.2), F(Z(9, 1) + 1.4, 'zinnia', 36., 1., a=(.60, .50, .80), b=(.62, .46, .70))]
    if sid == 'quiz':
        q = [(1, 'foxglove', (.5, .55, 1.), (.5, .68, .66), ALL), (3, 'datura2', (.5, .42, .9), (.53, .34, .48), ALL), (5, 'hazel', full, (.5, .5, .66), dict(counts=(0, 0, 8, 1))), (7, 'centropogon', full, (.5, .5, .78), ALL), (9, 'sunhead', full, (.5, .5, .5), None)]; o = [R(0, lambda u: dict(x=CX, y=CY, R=CR, lit=[.5 + .5 * math.sin(u * 2.2 - i) for i in range(4)], turn=.05 * u, text=(('Who is it for?', 150, 420, 92, 700, ss(c(0, 1) - .1, c(0, 1) + .4, u), INK), ('给谁看？', 154, 500, 54, 600, ss(c(0, 1), c(0, 1) + .5, u), INK))))]
        ans = {1: F(Z(2), 'waspmint', 0., 1., a=(.5, .64, .72), b=(.48, .68, .60)), 3: F(Z(4), 'hawk', 15., 1., a=(.5, .5, .9), b=(.5, .5, .74)), 5: P(Z(6), 'hazel2', full, (.5, .5, .74), 5), 7: F(Z(8), 'hummer3', 14., 1., a=(.44, .44, .80), b=(.42, .42, .74)), 9: F(Z(10), 'zinnia', 16., 1.5, a=(.56, .56, .74), b=(.56, .56, .84))}
        for j, (l, k, a, b, r) in enumerate(q): o += [P(Z(l), k, a, b, Z(l + 1) - Z(l) + .5, number=str(j + 1), note=None), ans[l]]
        return o
    if sid == 'back': return [P(0, 'bouguereau', (.5, .68, 1.), (.62, .76, .78), 5), P(Z(0, 1), 'daisyaka', full, (.5, .5, .80), 6, pick=w(0, 'loves') - Z(0, 1)), P(Z(1), 'daisy', (.55, .5, .80), (.62, .52, .52), 5), P(Z(1, 1), 'daisytop', full, (.5, .5, .62), 7), P(Z(2), 'daisyfield', full, (.5, .6, .6), 4), F(Z(2, 1), 'salsify', 8.5, -1.6, a=(.5, .47, .72), b=(.5, .42, .60), once=True), F(Z(2, 2), 'salsify', 2.4, 1.9, a=(.5, .42, .60), b=(.5, .47, .72), once=True, dis=.3), P(Z(3), 'daisyaka', full, (.44, .5, .56), 7.5, note=None)]
    if sid == 'end': return [P(0, 'daisy', (.45, .42, .72), full, 8, note=None, dis=.8)]
def beats():
    """Every beat of the film with its time, in order."""
    o = []
    for s in timeline()['S']:
        for b in sorted((b for b in plan(s.id) if b), key=lambda b: b['t']): o.append(dict(b, at=s.start + max(b['t'], 0.), cam=tuple((s.start + q[0], *q[1:]) for q in b['cam']), sid=s.id, s0=s.start))
    return o
_b = None
def all_beats():
    global _b
    if _b is None: _b = beats()
    return _b
def cam_at(cam, t):
    (t0, *a), (t1, *b) = cam[0], cam[-1]; u = glide((t - t0) / (t1 - t0)); x = [lerp(p, q, u) for p, q in zip(a, b)]; x[2] = math.exp(lerp(math.log(a[2]), math.log(b[2]), u)); return x            # the size changes evenly to the eye
def view(slot, b, t):
    u = t - b['at']; cam = cam_at(b['cam'], t); v = clamp(u / max(b['cam'][-1][0] - b['cam'][0][0], 1e-3), 0, 1.4) - .5
    if 'plan' in b: return draw_image(slot, plan_image(b['plan'](u)))
    if 'film' in b: k, a, sp_ = b['film']; return draw_clip(slot, k, u, cam, a, sp_, b.get('once', False))
    return draw_plate(slot, b['k'], cam, tuple(q * v * 2 for q in b['push']))
def add_ons(im, b, t, out):
    """What lies on a picture: the plan in the corner, the number of a question, the title."""
    u = t - b['at']
    if b.get('inset'):
        a, c = canvas(W, H); g = ss(.25, .9, u) * out; x, y, r = 1650, 262, 196
        if g > 0: sh = fill('#0a1511', .35 * g); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)); c.drawCircle(x, y + 6, r + 4, sh); c.drawCircle(x, y, r + 14, fill(PALE, .96 * g)); rings(c, x, y, r * .95, lit=[g] * 4, grow=[ss(.3 + .25 * i, 1.0 + .25 * i, u) for i in range(4)], line=False, **b['inset']); im = blend_on(im, a)
    if b.get('number'): big(im, [(b['number'], 110, 330, 300, 800, 1., 0.)], ss(.15, .5, u) * out, True)
    if b.get('title'): s = timeline()['by']['title']; g = ss(.4, .9, u) * (1 - ss(s.dur - .5, s.dur, u)); big(im, [('Flowers', 92, 430, 208, 800, 1., 0.), ('from the Outside In', 102, 535, 76, 600, 1., 0.), ('花：从外向里看', 104, 632, 60, 700, .97, 0.)], g, True)
    return im
def picture_at(t, words_=True):
    B = all_beats(); i = max(j for j, b in enumerate(B) if b['at'] <= t + 1e-6); b = B[i]; p_ = B[i - 1] if i else b; nx = B[i + 1] if i + 1 < len(B) else None; span = 1.15 if 'ring' in b else b['dis']; q = t - b['at']; u = ss(0, 1, q / span) if i and span > .02 else 1.; hole, rim, mid, col = -1., 0., (.5, .5), '#ffffff'
    if 'ring' in b and q < span: j = b['ring']; z = q / span; z = z * z * z * (z * (6 * z - 15) + 10); r0 = CR * RADII[j] / H * ss(0, .12, q); hole = lerp(r0, 1.75, z ** 1.5); rim = lerp(.008, .05, z); mid = (lerp(CX / W, .5, z), 1 - lerp(CY / H, .5, z)); col = RING[j]
    view(0, b, t); mixing = q < span and i > 0; mixing and view(1, p_, t); light = float(not b['ink']) * u + (float(not p_['ink']) * (1 - u) if mixing else 0.)
    s = at(t); talk = max([ss(l['start'] - .5, l['start'] - .05, t) * (1 - ss(l['end'] + .2, l['end'] + .7, t)) for l in s.lines] or [0.]); end = timeline()['duration']; fade = ss(0, .6, t) * (1 - ss(end - 1.0, end - .1, t))
    im = finish(u, fade, light * (.45 + .55 * talk), light * 1.5 if b['note'] else 0., t, hole, rim, mid, col)
    if not words_: return im
    im = add_ons(im, b, t, 1. if nx is None or nx.get('inset') is b.get('inset') else 1 - ss(nx['at'] - .3, nx['at'], t))
    if b['note']:
        same = i and p_['note'] == b['note']; more = nx and nx['note'] == b['note']; note(im, *b['note'], (1. if same else ss(b['at'] + .25, b['at'] + .6, t)) * (1. if more or not nx else 1 - ss(nx['at'] - .25, nx['at'], t)) * fade, not b['ink'])
    return caption(im, t, light > .5 if hole < 0 else q / span > .40)
