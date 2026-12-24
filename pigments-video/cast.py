"""The shopkeeper, the customer, their pots, and the other things that are painted more than once."""
from easel import *
KK, CK = 1.46, 1.52                                                                # how large the shopkeeper and the customer are drawn
def pot(E, x, y, paint, k=1., style='jar', body='ochre', level=1., name=None, namep=None):
    """A pot of paint standing on y."""
    E.push(x, y, k)
    if style == 'shell': E.shape(S([(-52, -8), (-44, -30), (0, -40), (44, -30), (52, -8), (20, 6), (-20, 6)]), body); E.fill(S([(-36, -20), (0, -32), (36, -20), (18, -8), (-18, -8)]), paint)
    elif style == 'bowl': E.shape(S([(-46, -44), (46, -44), (34, -10), (14, 0), (-14, 0), (-34, -10)], k=.4), body); E.shape(oval(0, -46, 46, 12), body); level > 0 and E.fill(oval(0, -46, 39 * level, 9 * level), paint)
    elif style == 'tube': E.shape(Z([(-20, 0), (20, 0), (16, -86), (-16, -86)]), 'leadwhite:4 soot:.25'); E.shape(box(-11, -104, 22, 18, 3), 'soot'); E.fill(box(-17, -62, 34, 34), paint)
    else: E.shape(S([(-34, -78), (34, -78), (44, -44), (36, 0), (-36, 0), (-44, -44)], k=.6), body); level > 0 and E.fill(S([(-33, -66), (33, -66), (40, -40), (34, -8), (-34, -8), (-40, -40)], k=.6), paint, level); E.shape(oval(0, -78, 34, 9), body); level > 0 and E.fill(oval(0, -78, 27, 6), paint, level); E.line_([(-27, -52), (-30, -34), (-27, -18)], next(p for p in ('chalk', 'leadwhite', 'titanium') if p in E.pal), 4, .5)
    if name: E.text(name, 0, 30, 21, namep)
    E.pop()
def shelf(E, x, y, w, wood, items, k=1., style='jar', body='ochre', gap=None):
    n = len(items); g = gap or w / max(n, 1); E.shape(box(x, y, w, 20), wood)
    for i, p in enumerate(items): p and pot(E, x + g * (i + .5), y, p, k, style, body)
def face(E, st, look, talk, mood, blink):
    """Eyes, brows and mouth on a head round 0, 0. mood: -1 cross, 0 plain, 1 pleased."""
    d = 'soot'
    for sx in (-20, 20): E.fill(oval(sx + 9 * look, -8, 5.5, 1.2 if blink else 7), d); E.line_([(sx - 12 + 9 * look, -27 - 5 * mood * (1 if sx > 0 else 1) + (4 * mood if sx * look > 0 else 0)), (sx + 9 * look, -31 - 6 * max(mood, 0)), (sx + 12 + 9 * look, -27 + 5 * mood)], d, 4.5)
def keeper(E, x, y, st, u=0., talk=0., arm=0., look=1, mood=0., arm2=0., bow=0.):
    """Behind his counter; y is its top. arm lifts his right hand, arm2 the left one."""
    E.push(x, y + 60 * bow, st.get('k', KK)); br = 2 * math.sin(u * 2.2); sk, cl, ap = st['skin'], st['kcloth'], st['apron']
    hx, hy = lerp(112, 235, arm), lerp(-14, -205, arm); E.shape(S([(-100, 20), (-122, -110), (-78, -205 - br), (0, -222 - br), (78, -205 - br), (122, -110), (100, 20)]), cl); E.shape(S([(-62, 20), (-66, -120), (-40, -165), (40, -165), (66, -120), (62, 20)], k=.35), ap)
    for sgn, (ax, ay) in ((-1, (lerp(-112, -225, arm2), lerp(-14, -190, arm2))), (1, (hx, hy))): e = ((sgn * 95 + ax) / 2 + sgn * 34, (-160 + ay) / 2 + 26); E.line_([(sgn * 88, -165 - br), e, (ax, ay)], E.line, 50); E.line_([(sgn * 88, -165 - br), e, (ax, ay)], cl, 40); E.shape(oval(ax, ay, 21, 18), sk)
    E.push(5 * look, -292 - br + 3 * abs(math.sin(u * 9)) * talk); st.get('khat0', lambda E: None)(E); E.shape(oval(-58, 4, 13, 18), sk); E.shape(oval(58, 4, 13, 18), sk); E.shape(S([(-56, 0), (-46, -52), (0, -70), (46, -52), (56, 0), (44, 46), (0, 62), (-44, 46)]), sk); face(E, st, look, talk, mood, (u % 3.7) < .13)
    if talk > .05: E.fill(oval(8 * look, 36, 15, 3 + 12 * talk), 'soot')
    E.shape(S([(8 * look, 13), (40 + 8 * look, 20), (60 + 8 * look, 8 - 8 * max(mood, 0)), (44 + 8 * look, 32), (8 * look, 28), (-44 + 8 * look, 32), (-60 + 8 * look, 8 - 8 * max(mood, 0)), (-40 + 8 * look, 20)]), st.get('hair', 'soot'), 4); E.shape(S([(8 * look - 15, 8), (8 * look, -12), (8 * look + 17, 8), (8 * look, 18)]), st.get('nose', sk), 4); st.get('khat', lambda E: None)(E); E.pop(); E.pop()
def customer(E, x, y, st, u=0., talk=0., point=0., mood=0., look=-1, lean=0.):
    """She stands on y and looks left."""
    E.push(x, y, st.get('ck', CK), lean * .05); br = 1.5 * math.sin(u * 2.); sk = st['skin']; st.get('back', lambda E: None)(E)
    dress = st.get('shape') or [(-46, -322), (0, -334), (46, -322), (60, -225), (72, -120), (112, 0), (-112, 0), (-72, -120), (-58, -225)]
    E.line_([(66, -300), (102, -236), (76, -176)], E.line, 42); E.line_([(66, -300), (102, -236), (76, -176)], st['dress'], 33)      # the arm with the basket
    E.shape(S(dress, k=.55), st['dress']); st.get('trim', lambda E: None)(E)
    E.push(78, -170); b = st.get('bag', 'ochre:2 umber'); E.draw(S([(-34, 6), (0, -58), (34, 6)], False), None, 6); E.shape(S([(-46, 4), (46, 4), (38, 52), (-38, 52)], k=.4), b); [E.line_([(-42 + 2 * i, 4 + 16 * i), (42 - 2 * i, 4 + 16 * i)], None, 2.5, .8) for i in (1, 2)]; E.pop()
    h = (lerp(-88, -205, point), lerp(-215, -300, point)); e = (lerp(-92, -128, point), lerp(-272, -262, point)); E.line_([(-34, -302), e, h], E.line, 42); E.line_([(-34, -302), e, h], st['dress'], 33); E.shape(oval(*h, 16, 14), sk); point > .5 and E.line_([h, (h[0] - 34, h[1] - 5)], sk, 11)
    E.push(-6, -408 - br + 3 * abs(math.sin(u * 9)) * talk, 1., -.06 * mood); E.shape(S([(-16, 40), (18, 40), (24, 92), (-24, 92)], k=.3), sk); st.get('hair0', lambda E: None)(E)
    E.shape(S([(-50, -4), (-40, -50), (2, -62), (44, -46), (50, 0), (34, 42), (-6, 56), (-38, 38)]), sk); E.shape(S([(-46, -16), (-80, 10), (-76, 21), (-44, 18)], k=.4), sk); E.fill(S([(-50, -10), (-30, -14), (-30, 16), (-46, 14)]), sk)      # a nose with opinions
    bl = (u % 4.3) < .13; [E.fill(oval(sx, -10, 5, 1.2 if bl else 7), 'soot') for sx in (-28, 2)]; [E.line_([(sx - 11, -30 - 4 * mood), (sx, -35 - 6 * max(mood, 0)), (sx + 11, -30 + 5 * mood)], 'soot', 4) for sx in (-28, 2)]
    E.shape(oval(-24, 35, 11, 3 + 11 * talk), 'soot', 2) if talk > .05 else E.line_([(-38, 33 - 4 * mood), (-24, 36 + 2 * mood), (-10, 32 - 5 * mood)], 'soot', 4.5); st.get('hat', lambda E: None)(E); E.pop(); E.pop()
def wild(E): E.shape(S([(-44, -34), (-58, -70), (-20, -84), (6, -104), (34, -82), (70, -66), (64, -20), (72, 26), (50, 40), (44, -10), (20, -44), (-14, -46)]), 'umber')
def fur(E): [E.line_([(x, y), (x - 5, y + 26)], 'soot', 4, .8) for x, y in ((-40, -240), (-10, -260), (26, -236), (-30, -190), (12, -180), (44, -170), (-50, -120), (-12, -110), (30, -104), (66, -90), (-60, -50), (-20, -46), (24, -40), (74, -30))]
def wig(E): E.shape(S([(-46, -18), (-44, -62), (4, -78), (54, -58), (66, 10), (62, 74), (28, 78), (30, 6), (16, -26), (-20, -30)], k=.4), 'soot'); E.line_([(-46, -34), (0, -50), (58, -34)], 'orpiment', 9, smooth=True)
def collar(E): [E.draw(S([(-46, -322), (0, -296 + 11 * i), (46, -322)], False), p, 11) for i, p in enumerate(('orpiment', 'malachite', 'redochre'))]
def veil(E): E.shape(S([(-44, -28), (-34, -70), (10, -84), (58, -60), (72, 10), (84, 96), (40, 100), (46, 20), (30, -30), (-10, -48)]), 'leadwhite')
def cap(E): E.shape(S([(-52, -22), (-50, -58), (0, -84), (54, -60), (62, -10), (50, 24), (44, -20), (0, -46)]), 'leadwhite'); E.draw(S([(-52, -22), (0, -42), (52, -8)], False), 'vermilion' if 'vermilion' in E.pal else 'carmine', 7)
def bonnet(E): E.shape(S([(-56, -6), (-62, -62), (-10, -96), (60, -74), (78, 0), (58, 52), (44, 40), (44, -10), (20, -44), (-24, -46)]), 'ochre:3 leadwhite'); E.draw(S([(52, 48), (10, 70), (-20, 62)], False), 'carmine', 7); E.shape(oval(20, -84, 20), 'carmine', 4)
def modern(E): E.shape(S([(-50, -22), (-46, -66), (6, -84), (60, -56), (70, 20), (58, 48), (44, 30), (42, -14), (10, -40), (-24, -40)]), 'umber:2 soot'); E.shape(box(-44, -20, 30, 24, 8), 'titanium', 4) if 0 else [E.draw(oval(sx, -10, 16, 15), 'soot', 3.5) for sx in (-28, 3)]
def curlwig(E): [E.shape(oval(s * 58, y, 20, 17), 'leadwhite:5 soot:.2', 4) for s in (-1, 1) for y in (-28, 4, 34)]; E.shape(S([(-60, -34), (-46, -70), (0, -90), (46, -70), (60, -34), (30, -52), (-30, -52)]), 'leadwhite:5 soot:.2', 4)
def florcap(E): E.shape(S([(-60, -30), (-52, -76), (0, -96), (60, -80), (92, -40), (60, -34), (0, -44)]), 'vermilion')
def tophat(E): E.shape(box(-72, -52, 144, 12, 5), 'soot'); E.shape(S([(-44, -52), (-48, -136), (48, -136), (44, -52)], k=.2), 'soot')
SKIN = 'chalk:3 ochre:1.2 redochre:.8'
ERA = dict(
 cave=dict(skin='redochre:1 ochre:1 chalk:1.5', kcloth='umber', apron='ochre:2 redochre', dress='umber:2 redochre', hat=wild, trim=fur, bag='ochre', hair='soot', shape=[(-46, -322), (0, -330), (46, -322), (62, -225), (76, -120), (98, -10), (60, 4), (30, -12), (0, 6), (-34, -12), (-64, 4), (-94, -10), (-72, -120), (-58, -225)]),
 egypt=dict(skin='redochre:2 ochre:1 chalk:1', kcloth='redochre:2 ochre:1 chalk:1', apron='chalk', dress='chalk:6 ochre:.3', hat=wig, trim=collar, bag='ochre', khat=lambda E: E.shape(S([(-58, -14), (-50, -62), (0, -78), (50, -62), (58, -14), (66, 30), (48, 24), (44, -22), (0, -38), (-44, -22), (-48, 24), (-66, 30)], k=.4), 'soot'), shape=[(-44, -322), (0, -330), (44, -322), (56, -225), (62, -120), (74, 0), (-74, 0), (-60, -120), (-54, -225)]),
 florence=dict(skin='leadwhite:4 ochre:1 vermilion:.5', kcloth='malachite:2 soot:.6', apron='leadwhite:3 umber:.4', dress='vermilion:3 umber:.5', hat=veil, bag='ochre:2 umber', khat=florcap, trim=lambda E: E.draw(S([(-58, -232), (0, -218), (60, -232)], False), 'leadtin', 9)),
 berlin=dict(skin='leadwhite:4 ochre:1 carmine:.09', kcloth='umber:2 soot:.6', apron='leadwhite:3 ochre:.5', dress='ochre:2 umber:.6 leadwhite', hat=cap, bag='ochre:2 umber', khat0=curlwig, khat=curlwig, trim=lambda E: (E.shape(S([(-40, -318), (0, -262), (40, -318)], k=.2), 'leadwhite'), E.line_([(-90, -60), (0, -46), (92, -60)], 'carmine', 7))),
 london=dict(skin='leadwhite:4 ochre:1 carmine:.09', kcloth='soot:2 umber', apron='leadwhite:3 ochre:.5', dress='carmine:2 umber:1 leadwhite:.6', hat=bonnet, bag='umber:2 ochre', shape=[(-44, -322), (0, -332), (44, -322), (50, -228), (112, -150), (168, 0), (-168, 0), (-110, -150), (-48, -228)], trim=lambda E: [E.draw(S([(-60 - 28 * i, -190 + 52 * i), (0, -176 + 54 * i), (60 + 28 * i, -190 + 52 * i)], False), 'leadwhite:2 carmine:.3', 7) for i in range(3)], khat=lambda E: E.shape(S([(-52, -30), (-40, -66), (0, -76), (40, -66), (52, -30), (0, -40)]), 'soot')),
 now=dict(skin='titanium:4 ochre:1 carmine:.09', kcloth='soot:1 titanium:1.2', apron='soot:2 titanium:.5', dress='ochre:2 titanium:1.4 umber:.3', hat=modern, bag='titanium:3 soot:.1', shape=[(-46, -322), (0, -332), (46, -322), (62, -225), (78, -120), (86, 0), (-86, 0), (-76, -120), (-60, -225)], trim=lambda E: (E.line_([(0, -322), (-4, -10)], None, 4), [E.fill(oval(-14, -260 + 58 * i, 5), 'soot') for i in range(4)])))
def counter(E, x, y, w, h, top, front, panels=3):
    E.shape(box(x, y, w, h), front); [E.draw(box(x + 26 + i * (w - 26) / panels, y + 44, (w - 26) / panels - 26, h - 74, 4), None, 4, .7) for i in range(panels)]; E.shape(box(x - 22, y - 8, w + 44, 28, 5), top)
def animal(E, x, y, k, kind, u, paint):
    """A donkey or a camel on its way to the right, with a load of stone."""
    E.push(x, y, k); g = math.sin(u * 5)
    for i, lx in enumerate((-58, -40, 46, 62)): a = .32 * g * (1 if i % 2 else -1); E.line_([(lx, -96), (lx + 60 * math.sin(a) * .5, -46), (lx + 96 * math.sin(a), 0)], None, 22); E.line_([(lx, -96), (lx + 60 * math.sin(a) * .5, -46), (lx + 96 * math.sin(a), 0)], paint, 14)
    if kind == 'camel': E.shape(S([(-86, -110), (-70, -160), (-34, -168), (-6, -222), (24, -168), (66, -160), (92, -178), (112, -252), (138, -266), (172, -250), (170, -234), (140, -230), (120, -150), (80, -92), (0, -84), (-70, -88)]), paint); E.fill(oval(140, -252, 4), 'soot'); E.line_([(-86, -140), (-104, -90)], None, 7)
    else: E.shape(S([(-90, -110), (-80, -152), (0, -152), (62, -156), (98, -204), (106, -240), (118, -206), (128, -238), (134, -200), (166, -172), (160, -154), (124, -156), (92, -104), (0, -84), (-76, -88)]), paint); E.fill(oval(130, -184, 4), 'soot'); E.line_([(-88, -140), (-108, -96), (-104, -80)], None, 7)
    E.shape(S([(-52, -156), (-58, -108), (-10, -98), (0, -150)], k=.4), 'ochre'); E.shape(S([(4, -152), (6, -100), (50, -104), (46, -156)], k=.4), 'ochre'); [E.shape(oval(a, -160 + b, 17, 13), 'ultramarine') for a, b in ((-40, 0), (-14, -4), (16, -2), (38, 0))]; E.pop()
def ship(E, x, y, k, u, hull, sail, load=None):
    E.push(x, y, k, .05 * math.sin(u * 1.3)); [E.shape(S([(mx, -330 + dy), (mx + 116 * q, -320 + dy), (mx + 140 * q, -190 + dy), (mx, -180 + dy), (mx + 18, -255 + dy)], k=.5), sail) for mx, dy, q in ((-100, 30, .8), (30, 0, 1.), (150, 60, .6))]; [E.line_([(mx, 0), (mx, -360 + d)], None, 9) for mx, d in ((-100, 26), (30, -10), (150, 50))]
    if load: [E.shape(box(-150 + 58 * i, -52, 50, 46, 8), load, 4) for i in range(6)]
    E.shape(S([(-230, -90), (-200, -20), (180, -20), (262, -78), (226, 30), (150, 66), (-150, 66), (-210, 20)], k=.4), hull); [E.line_([(-196 + 6 * i, 4 + 20 * i), (222 - 16 * i, 4 + 20 * i)], None, 3, .6) for i in range(3)]; E.pop()
def waves(E, y0, y1, n, paint, crest, u, amp=16, sp=1.):
    for i in range(n): y = lerp(y0, y1, i / max(n - 1, 1)); ph = u * sp * (1 + .2 * i) + i * 1.9; P = [(x, y + amp * (1 + .5 * i / n) * math.sin(x / (120 + 18 * i) + ph)) for x in range(-40, 2001, 40)]; E.fill(Z(P + [(2000, 1120), (-40, 1120)]), paint if isinstance(paint, str) else paint[i % len(paint)]); E.line_(P, crest, 5, .8)
def paper(E, x, y, w, h, r, paint='chalk:4 ochre:.6', lines=6, seed=1):
    E.push(x, y, 1., r); E.shape(S([(-w / 2, -h / 2), (w / 2, -h / 2 + 4), (w / 2 - 3, h / 2), (-w / 2 + 4, h / 2 - 3)], k=.12), paint, 4); R = np.random.default_rng(seed); [E.line_([(-w * .38, -h * .34 + i * h * .7 / lines), (-w * .38 + w * R.uniform(.4, .76), -h * .34 + i * h * .7 / lines)], None, 3.5, .75) for i in range(lines)]; E.pop()
