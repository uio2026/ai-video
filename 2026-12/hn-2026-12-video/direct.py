"""Direction: where the camera is, how far each door is open, what is printed inside it, and the light. picture(t) is one frame of the film."""
from scenes import *
# ---------------------------------------------------------------- printed inside the doors: real headlines, by their number on the site
S_ = {s['id'][-6:]: s for s in json.loads((HERE / 'stories.json').read_text('utf8'))['stories']}
ZH = {'730738': '美国国家安全局建议：立即改用抗量子加密', '775641': 'Anthropic与OpenAI就密码学新进展发表联合声明', '734452': '如何理解美国国家安全局的通告', '852427': '密码学研究者的联合声明', '960304': '扩大我们对AI研究的防护措施', '965083': '“Anthropic正在成为科学自由的最大威胁之一”', '995718': 'Opus 5.6与Sonnet 5.6', '999499': 'Opus 5.6拦下一切数论与代数几何研究', '000903': 'Opus 5.6的防护不让人查自己的家谱', '002442': '没有“防御权限”，Claude不肯完成我自己网站的安全审计', '074546': '抽走梯子，锁死未来',
      '080837': 'Anthropic工程师证实：在Claude桌面版里放了木马', '097445': '从Claude中移除一项反欺诈测试', '966598': 'MIT＋“Claude除外”许可证', '718402': 'Amazon Ergo：又快又省的开放权重模型', '889013': 'DeepSeek-v4.1-Flash-1214', '940325': 'Mistral 5 Nano与Flash', '062875': '前沿AI约11个月后就能装进笔记本', '842509': '两项众议院法案瞄准开放权重AI', '913048': '呼吁国会保护开源与开放权重AI', '036170': '黄仁勋：英伟达将成为前沿AI模型公司',
      '857431': 'GPT-6.3 Astra', '895017': 'Skydive', '953587': 'Gemini Helium', '104011': '测试环境遭未经授权的数据外泄', '982847': '一个内部模型出现意外的目标漂移', '972208': '有理数域上椭圆曲线的BSD秩猜想', '802204': '阿尔珀格宣称证明abc、沃伊塔等重大数论猜想', '795410': 'DoorDash 2.74亿账户泄露，你接到通知了吗？', '825254': 'HashiCorp发现HCP Terraform遭未授权访问', '906571': '苹果没有回应，研究者公开iOS零日漏洞', '109070': '一个26年的glibc漏洞：不用密码就能拿到root', '914441': 'AI攻击工具正向技术债催收',
      '936183': 'C-22法案的通过，是一代人的错误', '926931': 'Windscribe即将离开加拿大', '036098': '荷兰法院令Meta停售智能眼镜', '119124': '“我想和真人说话。”在加州，这即将成为一项权利', '924202': '安娜的档案的终结', '955002': '安娜的档案：种子分工救援', '837118': 'GitHub Sponsors对1000美元捐款收了1000美元手续费', '083354': '美国对古巴发动空袭', '072023': '日本年度词汇“ギュられる”：被AI抢走工作', '083345': '我累坏了', '061881': '人人都在造东西，没有人在用', '012156': '星舰被接住了', '120999': 'Ladybird推出Windows版', '052051': 'Freenet 1.0', '761662': '毛巾里的猫头鹰', '805617': '十年前，我在这里求助'}
def wrap(tx, size, wght, lim, sep=' '):
    out, l = [], ''
    for w in (tx.split(' ') if sep else re.findall(r'[A-Za-z0-9.,\-–’]+|.', tx)):
        n = (l + sep + w) if l else w
        if l and width(n, size, wght) > lim and w not in '，。？！”：、': out.append(l); l = w
        else: l = n
    return out + [l]
def note(i, top=1.75, comments=False, dx=0.):
    s = S_[i]; num = s['comments'] if comments else s['points']; day = int(s['created'][8:10])
    def d(c, w, h, ink):
        x = max(w - 9.8, 0.) + .95 + dx; r = w - .85; y = top + .55; m = r - x; write(c, f'{day} December', x, y, .60, fill(ink), 600); write(c, f'12月{day}日', r, y, .54, fill(ink, .8), 500, 1.); y += 1.85; n = write(c, f'{num:,}', x, y, 1.95, fill(ink), 900); write(c, ('comments' if comments else 'votes'), x + n + .28, y, .44 if comments else .56, fill(ink), 600); write(c, '条评论' if comments else '票', x + n + .28, y - .70, .54, fill(ink, .8), 500); y += .45; c.drawLine(x, y, r, y, pen(.05, ink)); y += .95
        z = next((q for q in (.74, .68, .62) if len(wrap(s['title'], q, 700, m)) <= 4), .58)
        for l in wrap(s['title'].replace(' [pdf]', ''), z, 700, m): write(c, l, x, y, z, fill('#33241e'), 700, fit=m); y += z * 1.2
        y += .12
        if ZH[i] != s['title']:
            for l in wrap(ZH[i], .62, 500, m, ''): write(c, l, x, y, .62, fill('#33241e', .85), 500); y += .84
    return (i, comments, top), d
def words(big, zh, top): return (big, 0), lambda c, w, h, ink: (write(c, big, .95, top + 1.4, 1.5, fill(ink), 900, fit=w - 1.8), write(c, zh, .95, top + 2.9, 1.1, fill(ink), 600))
def notes(i, s):
    """[(second, note)] for a shot"""
    n = note; W_ = s.w; C = s.c
    return dict(hook=lambda: [(0, n('730738', 4.5))], title=lambda: [(0, n('730738', 4.5))], cal=lambda: [(0, n('730738', 4.5))],
        locks=lambda: [(0, n('730738', 3.4)), (C(1, 0) - .3, n('775641', 3.4)), (C(2, 0) - .2, n('734452', 3.4)), (C(3, 0) - .2, n('775641', 3.4)), (C(4, 0) - .2, n('852427', 3.4))],
        claude=lambda: [(0, words('This film', '本片', 2.0)), (C(2, 0) - .7, n('960304')), (C(3, 0) - .2, n('965083'))], no=lambda: [(0, n('965083')), (.3, n('995718')), (C(2, 0) - .2, n('999499')), (C(2, 1) - .2, n('000903')), (C(3, 0) - .2, n('002442')), (C(4, 0) - .2, n('995718')), (C(5, 0) - .2, n('074546'))],
        horse=lambda: [(0, n('074546')), (.4, n('080837')), (C(1, 1) - .2, n('097445')), (C(3, 1) - .5, n('966598'))],
        open=lambda: [(0, n('718402', .55)), (W_(1, 'DeepSeek') - .15, n('889013', .55)), (W_(1, 'Mistral') - .15, n('940325', .55)), (C(2, 0) - .2, n('062875', .55)), (C(4, 0) - .2, n('842509', .55)), (C(5, 1) - .2, n('913048', .55)), (C(6, 1) - .2, n('036170', .55))],
        labs=lambda: [(0, n('857431', .55)), (W_(0, 'Skydive') - .2, n('895017', .55)), (C(1, 0) - .2, n('953587', .55)), (C(2, 0) - .2, n('104011', .55))], party=lambda: [(0, n('104011', .55)), (.3, n('982847', .55))],
        maths=lambda: [(0, n('972208')), (C(2, 0) - .2, n('802204')), (C(4, 0) - .2, n('972208'))], broken=lambda: [(0, n('795410', 2.1)), (C(2, 0) - .2, n('825254', 2.1)), (C(3, 0) - .2, n('906571', 2.1)), (C(3, 2) - .2, n('109070', 2.1)), (C(4, 0) - .2, n('914441', 2.1))],
        eye=lambda: [(0, n('936183')), (C(2, 1) - .2, n('926931')), (C(3, 0) - .2, n('036098')), (C(4, 0) - .2, n('119124'))], library=lambda: [(0, n('924202', 2.6)), (C(3, 1) - .2, n('955002', 2.6))], fee=lambda: [(0, n('955002', 2.6)), (.3, n('837118', 2.6))],
        cuba=lambda: [(0, n('083354', 1.2, True))], people=lambda: [(0, n('072023', 3.2)), (C(2, 0) - .2, n('083345', 3.2)), (C(3, 0) - .2, n('061881', 3.2))], bye=lambda: [], made=lambda: [(0, n('012156', .8, dx=.9)), (C(2, 0) - .2, n('120999', .8, dx=.9)), (C(3, 0) - .2, n('052051', .8, dx=.9)), (C(4, 0) - .2, n('761662', .8, dx=.9))], help=lambda: [(0, n('805617', 4.4))], end=lambda: [(0, n('805617', 4.4))])[i]()

# ---------------------------------------------------------------- the camera: (seconds, view) for each shot; a shot begins where the last one ended
def far(a, b, k=.5):
    """A view between two others, farther away."""
    x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; d = math.hypot(a[0] - b[0], a[1] - b[1]); return x, y, max(a[2], b[2]) + d * k, .02, .02
def cams(s):
    c, w, e = s.c, s.w, s.e; D = s.dur
    return dict(
        hook=lambda: [(0, V('locks', 9.0, 14.0, 52, .10, .05)), (2.3, V('locks', 7.0, 11.4, 36, .16, .05)), (c(0, 1) - .3, V('locks', 6.0, 10.6, 28, .30, .04)), (c(1, 0) - .1, V('locks', 6.6, 10.6, 22, .62, .06)), (c(1, 0) + 1.9, V('locks', .4, 10.0, 25, .12, .03)), (c(2, 0) - .3, V('locks', .6, 10.0, 24, .10, .03)), (c(2, 0) + 4.2, WIDE), (D, WIDE)],
        title=lambda: [(1.6, TITLE_), (D, (0, .2, 103., .015, .0))],
        cal=lambda: [(1.0, WIDE), (c(1, 0) - .4, (0, 0, 70., .03, .03)), (c(1, 0) + 3.0, (-12, 5, 40., -.30, -.25)), (c(2, 0) - .2, (12, 2, 42., .22, -.22)), (c(2, 1), (4, 0, 68., .03, .02)), (D, (2, 0, 64., .02, .02))],
        locks=lambda: [(1.7, V('locks', -.2, 10.45, 26.5, .06, .03)), (c(1, 0) - .3, V('locks', .2, 10.45, 25.5, .05, .03)), (w(2, 'broken') - .5, V('locks', .4, 10.45, 24.5, .05, .02)), (c(3, 0) + 1., V('locks', -.1, 10.45, 26, .05, .03)), (D, V('locks', .1, 10.8, 25, .07, .02))],
        claude=lambda: [(1.7, V('claude', -0.35, 5.25, 25.6, .08, .03)), (c(1, 0) + .3, V('claude', 0.65, 5.25, 23.1, .08, .02)), (c(1, 2) + .8, V('claude', 3.4, 5.7, 16, .05, .01)), (c(2, 0) - .1, V('claude', -0.35, 5.05, 25.1, .08, .03)), (D, V('claude', 0.15, 5.15, 23.6, .06, .03))],
        no=lambda: [(1.0, V('claude', -0.35, 5.15, 25.1, .07, .03)), (c(4, 0), V('claude', 0.05, 5.15, 24.1, .06, .03)), (D, V('claude', -0.35, 5.25, 25.1, .07, .03))],
        horse=lambda: [(1.0, V('claude', -0.25, 5.25, 24.6, .07, .03)), (w(0, 'hidden') - .6, V('claude', -0.05, 5.25, 24.1, .06, .03)), (c(0, 2) - .1, V('claude', 4.6, 6.1, 11.5, -.02, .02)), (c(1, 0) - .4, V('claude', 4.5, 6.1, 11., .06, .02)), (c(1, 0) + .8, V('claude', -0.25, 5.25, 24.6, .07, .03)), (D, V('claude', -0.05, 5.25, 24.1, .06, .03))],
        open=lambda: [(1.7, V('open', -0.25, 3.95, 25.6, .07, .03)), (c(3, 0), V('open', 0.05, 3.95, 24.6, .06, .03)), (D, V('open', -0.15, 3.95, 25.6, .07, .03))],
        labs=lambda: [(1.7, V('labs', -0.35, 3.95, 25.6, .07, .03)), (c(1, 0), V('labs', -0.05, 3.95, 24.6, .06, .03)), (D, V('labs', -0.55, 3.95, 25.6, .08, .03))],
        party=lambda: [(.8, V('labs', -0.25, 3.95, 25.1, .07, .03)), (w(1, 'poetry') - .4, V('labs', -0.05, 3.95, 24.6, .06, .03)), (c(2, 0) + .4, V('labs', 4.6, 4.6, 14.5, .03, -.06)), (c(3, 0) - .2, V('labs', 4.9, 4.6, 13.8, -.02, -.06)), (c(3, 0) + 1.4, V('labs', 2.6, 4.7, 18, .06, .02)), (c(4, 0), V('labs', 3.0, 4.8, 17, .05, .02)), (D, V('labs', -0.15, 3.95, 25.1, .06, .03))],
        maths=lambda: [(1.7, V('science', -0.35, 5.35, 25.6, .07, .03)), (c(2, 0) - .4, V('science', 0.15, 5.45, 24.1, .06, .03)), (D, V('science', -0.25, 5.35, 25.1, .07, .03))],
        broken=lambda: [(1.7, V('breakins', -0.35, 6.85, 26.6, .07, .03)), (c(3, 0), V('breakins', -0.05, 6.75, 25.6, .06, .03)), (D, V('breakins', -0.25, 6.75, 26.1, .07, .03))],
        eye=lambda: [(1.7, V('watch', 2.2, 7.0, 19, .06, .03)), (c(1, 0) - .4, V('watch', 2.8, 7.1, 17.5, .05, .03)), (c(1, 0) + .7, V('watch', -0.35, 6.05, 26.1, .07, .03)), (D, V('watch', -0.05, 6.15, 25.1, .06, .03))],
        library=lambda: [(1.7, V('web', -0.25, 7.20, 28.1, .07, .03)), (c(2, 0), V('web', 0.25, 7.30, 26.6, .06, .03)), (D, V('web', -0.25, 7.30, 27.6, .07, .03))], fee=lambda: [(1., V('web', -0.25, 7.10, 27.6, .07, .03)), (D, V('web', 0.15, 7.10, 26.6, .06, .03))],
        cuba=lambda: [(2.6, V('world', -.6, 4.0, 30, .05, .02)), (D, V('world', .4, 4.1, 26, .04, .02))],
        people=lambda: [(1.7, V('people', -0.25, 8.15, 27.1, .07, .03)), (c(2, 0) - .4, V('people', 0.05, 8.15, 26.1, .06, .03)), (c(3, 0) + 1.5, V('people', -0.25, 8.15, 27.6, .07, .03)), (D, V('people', .4, 8.3, 25.5, .06, .05))],
        bye=lambda: [(3.4, V('farewell', 14.5, 4.6, 34, .0, .0)), (c(1, 0) - .3, V('farewell', 14.2, 4.6, 32, -.02, .0)), (c(1, 0) + 1.4, V('farewell', 4.4, 4.5, 15.5, .10, .0)), (c(2, 0) - .3, V('farewell', 7.4, 4.5, 15.5, .10, .0)), (c(2, 0) + 1.0, V('farewell', 12.6, 4.5, 15.5, .08, .0)), (c(3, 0) - .3, V('farewell', 16.0, 4.5, 15.5, .04, .0)), (c(3, 0) + 1.0, V('farewell', 20.6, 4.5, 15.5, .0, .0)), (c(3, 1) - .3, V('farewell', 22.0, 4.5, 15.5, -.04, .0)), (c(3, 1) + .9, V('farewell', 25.6, 4.6, 15., -.08, .0)), (D, V('farewell', 25.6, 4.7, 14., -.08, .0))],
        made=lambda: [(1.7, V('made', .5, 4.4, 25, .07, .03)), (c(1, 0) - .3, V('made', .7, 4.4, 24, .06, .03)), (c(1, 0) + 1.0, V('made', 1.2, 6.2, 13.5, .06, .02)), (c(2, 0) - .4, V('made', 1.4, 6.2, 13., .06, .02)), (c(2, 0) + .6, V('made', 8.0, 6.3, 10.5, .02, .03)), (c(3, 0) - .3, V('made', 8.0, 6.3, 10.2, -.03, .03)), (c(3, 0) + .7, V('made', 7.9, 2.0, 10.5, .02, .03)), (c(4, 0) - .2, V('made', 7.9, 2.0, 10.2, -.03, .03)), (c(4, 0) + .9, V('made', 2.9, 2.1, 9.8, .0, .03)), (D, V('made', 2.9, 2.2, 8.8, .03, .02))],
        help=lambda: [(1.4, V('last', 5.0, 8.5, 34, .05, .03)), (w(0, 'On') + .4, V('last', 4.4, 8.6, 30, .05, .03)), (c(1, 0) + 1.2, V('last', .4, 9.4, 27, .06, .02)), (c(4, 0) - .2, V('last', .9, 9.6, 25.5, .05, .02)), (c(4, 0) + 1.2, V('last', 2.4, 11.4, 19, .04, .02)), (c(4, 1) - .2, V('last', 2.4, 11.4, 18.5, .04, .02)), (c(4, 1) + 3.4, (0, .8, 90., .0, .0)), (D, (0, .7, 92., .0, .0))],
        end=lambda: [(D, (0, .2, 105., .0, .0))])[s.id]()
_last = {}
def view(s, u):
    K = cams(s)
    if s.id != 'hook':
        S = timeline()['S']; p = S[S.index(s) - 1]; a = view(p, p.dur); b = K[0][1]; d = math.hypot(a[0] - b[0], a[1] - b[1])
        if s.id in LAST.values() or DOOR[p.id] != DOOR[s.id]: pass
        t1 = K[0][0]; K = [(0, a)] + K
        if u < t1:
            k = ease(-.25 * 0, t1, u); v = [lerp(x, y, k) for x, y in zip(a, b)]; v[2] = math.exp(lerp(math.log(a[2]), math.log(b[2]), k)) + d * .55 * math.sin(math.pi * k); return tuple(v)
    for (a, x), (b, y) in zip(K, K[1:]):
        if a <= u < b: k = ease(a, b, u); v = [lerp(p, q, k) for p, q in zip(x, y)]; v[2] = math.exp(lerp(math.log(x[2]), math.log(y[2]), k)); return tuple(v)
    return K[0][1] if u < K[0][0] else K[-1][1]

# ---------------------------------------------------------------- the doors
OPEN = 2.74
def edge(d): """The angle at which a door is seen edge on from the middle of the room, and a little more, so that it hides nothing."""; return math.atan2(100., -R_[d][0]) + .05
FIRST = {}; [FIRST.setdefault(d, i) for i, d in DOOR.items()]
ORDER_ = list(FIRST)
def opens(d):
    s = timeline()['by'][FIRST[d]]; return s.start + (s.c(1, 0) + .10 if d == 'locks' else s.w(0, 'Somebody') if d == 'breakins' else s.w(0, 'On') - .1 if d == 'last' else .75 if d == 'open' else 1.15)
def leaves(d): S = timeline()['S']; i = S.index(timeline()['by'][LAST[d]]); return S[i + 1].start + .25 if i + 1 < len(S) else 1e9
def swing(t, a, x, y, d=.85): k = clamp((t - a) / d); k = 1 - (1 - k) ** 3; return lerp(x, y, k) + .16 * math.exp(-max(t - a - d * .5, 0) * 4) * math.sin(max(t - a - d * .5, 0) * 9) * (t > a + d * .5)
def evening(t): h = timeline()['by']['help']; return ease(h.start + h.c(4, 1) + .6, h.start + h.c(4, 1) + 4.2, t)
def finale(): h = timeline()['by']['help']; return h.start + h.w(4, 'opens')
PEEK = ('people', 'open', 'made', 'web')
def angle(d, t):
    B = timeline()['by']; a = 0.; o = opens(d)
    if d == 'breakins': a = .42 + .03 * math.sin(t * .9)
    if d == 'locks': h = B['hook']; a = .62 * ease(h.start + h.c(0, 1) - .1, h.start + h.c(1, 0) - .3, t) + sum(.20 * math.exp(-(t - .85 - .24 * i) * 16) * abs(math.sin((t - .85 - .24 * i) * 30)) for i in range(3) if t > .85 + .24 * i)
    if d in PEEK: c = B['cal']; p = c.start + c.c(2, 1) + .25 + .32 * PEEK.index(d); a = 1.2 * bump(t, p, p + 1.0, .34)
    if d == 'last': h = B['help']; kn = h.start + h.c(0, 0) - .75; a = sum(.05 * max(0., 1 - abs(t - kn - .22 * i) / .05) for i in range(3))
    if t > o: a = swing(t, o, a, OPEN, .5 if d == 'locks' else .85)
    l = leaves(d) if d not in ('last',) else 1e9
    if d == 'locks' and t < B['locks'].start: q = B['hook'].start + B['hook'].c(2, 0); a = lerp(a, edge(d), ease(q, q + 3, t))
    if d == 'locks' and B['locks'].start <= t < l: a = lerp(edge(d), OPEN, ease(B['locks'].start + .2, B['locks'].start + 1.5, t))
    if t > l: a = lerp(OPEN, edge(d), ease(l, l + 1.6, t))
    e = evening(t)
    if e > 0:
        f = finale() + .02 + .035 * math.hypot(*(a_ - b_ for a_, b_ in zip(((R_[d][0] + R_[d][2]) / 2, (R_[d][1] + R_[d][3]) / 2), (R_['last'][0], R_['last'][1])))); a = lerp(a, .10 if d != 'last' else a, e)
        if t > f and d != 'last': a = swing(t, f, .10, edge(d), 1.1)
    return max(a, 0.)
_rest = {}
def resting(d, t):
    """What lies behind a door that nobody is looking at."""
    s = timeline()['by'][LAST[d]]
    if t < opens(d): return 'before', [item(('praline', 'praline2')[i % 2], 2 + 2 * (i % 3) * size(d)[0] / 6.5, size(d)[1] - 2 - 2.6 * (i // 3), 1.15, col=(DARK, MILK, WHITE, RUBY)[(i * 3 + NUM[d]) % 4]) for i in range(6)] if d not in ('world', 'farewell') else []
    if d not in _rest: _rest[d] = SCENES[LAST[d]](s, s.dur)
    return 'after', _rest[d]
@lru_cache(4)
def _left(p): return SCENES[p.id](p, p.dur)
def stage(t):
    """Everything shoot() needs for the moment t."""
    s = at(t); u = t - s.start; B = timeline()['by']; S = timeline()['S']; d = DOOR[s.id]; items = SCENES[s.id](s, u); n = notes(s.id, s); live = d
    if s.id == FIRST[d] and t < opens(d) - .05 and s.id != 'hook': p = S[S.index(s) - 1]; live = DOOR[p.id]; items = resting(live, t)[1]; n = notes(p.id, p); n = n[-1:]; u_ = 99
    else: u_ = u
    if s.id in ('no', 'horse', 'party', 'fee') and u < .5:                                # what the last scene left in the same tray shrinks away
        p = S[S.index(s) - 1]; q = 1 - ease(0., .45, u); items = [dict(x, s=x['s'] * q, hm=x['hm'] * q, z=x['z'] * q) for x in _left(p)] + items
    cur = [(a, x) for a, x in n if a <= u_]; ins, ia = None, 0.
    if cur: a, x = cur[-1]; nx = next((b for b, _ in n if b > u_), 1e9); ins = sheet(live, x[1], x[0]); ia = (ss(a, a + .28, u_) if len(cur) > 1 or s.id == 'hook' and False else 1.) * (1 - ss(nx - .22, nx, u_)) * (1 - ss(.10, .55, u) if u_ == 99 else 1.)
    v = view(s, u); dist = v[2] / (2 * math.tan(HFOV / 2)); eye_ = (v[0] + v[3] * dist, v[1] + v[4] * dist, dist); ev = evening(t); close = ss(60, 20, v[2])
    k = dict(eye=eye_, to=(v[0], v[1], 0.), live=live, items=items, open_={d_[0]: angle(d_[0], t) for d_ in DOORS}, rest={x[0]: resting(x[0], t) for x in DOORS if x[0] != live}, inside=ins, insideA=ia, aper=lerp(8, lerp(24, 10, ss(16, 20, v[2] / unit(d))), close), warm=.25, key=1., amb=1., time=t, down=lerp(.74, .52, close))
    k['focus'] = dist + 1.0 * unit(live) * close; k['wallA'] = ease(B['title'].start + .5, B['title'].start + 1.9, t)
    if s.id == 'cuba' or (s.id == 'people' and u < 1.6): q = ease(1., 4., u) if s.id == 'cuba' else 1 - ease(0., 1.6, u); k['key'] = lerp(1, .42, q); k['amb'] = lerp(1, .62, q); k['warm'] = lerp(.25, -.3, q); k['expo'] = lerp(1, 1.12, q)
    if s.id == 'bye' or (s.id == 'made' and u < 1.6): q = ease(.5, 3.2, u) if s.id == 'bye' else 1 - ease(0., 1.6, u); k['key'] = lerp(1, .62, q); k['amb'] = lerp(1, .55, q); k['warm'] = lerp(.25, .75, q)
    lit = 0.; h = B['help']; gl_ = {}
    if t > opens('last'): gl_['last'] = .55 * ease(opens('last'), opens('last') + .8, t)
    if ev > 0:
        k['key'] = lerp(k['key'], .13, ev); k['amb'] = lerp(k['amb'], .40, ev); k['warm'] = lerp(.25, -.4, ev); f = finale(); k['expo'] = lerp(1, 1.25, ev)
        for d_ in DOORS[:12]: c = math.hypot((R_[d_[0]][0] + R_[d_[0]][2]) / 2 - R_['last'][0], (R_[d_[0]][1] + R_[d_[0]][3]) / 2 - R_['last'][1]); gl_[d_[0]] = {'world': .10, 'farewell': .45}.get(d_[0], .85) * (.12 * ev + .88 * ease(f + .035 * c, f + .035 * c + 1.2, t))
    q_ = [q for l in s.lines for q in l['caps']]; k['soft'] = max([bump(t, q['start'] - .15, q['end'] + .2, .2) if True else 0 for q in q_] + [ss(q_[0]['start'] - .3, q_[0]['start'], t) * (1 - ss(q_[-1]['end'], q_[-1]['end'] + .4, t)) if q_ else 0.]) * .9; k['down'] = lerp(1., k['down'], .35 + .65 * k['soft'])
    k['glow'] = gl_; D = timeline()['duration']; k['fade'] = ss(0, .5, t) * (1 - ss(D - 1.1, D - .1, t)); return k
def picture(t, text=True): im = shoot(**stage(t)); return caption(im, t) if text else im
