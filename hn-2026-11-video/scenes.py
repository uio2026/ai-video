"""What each shot of November 2026 shows. LOOKS holds camera, weather and light; SCENES lays the cards over the map.

Headlines are taken from stories.json by story id, so that they always match the site; ZH holds their Chinese.
"""
import json, math
from pathlib import Path
from cards import *
from map import VS
from weather import REGIONS
TITLE = {s['id']: s for s in json.loads((Path(__file__).parent / 'stories.json').read_text('utf8'))['stories']}
ZH = {
    '50418016': '英伟达CEO黄仁勋就婚外情致员工信', '50416801': '英伟达董事会声明', '50467087': '黄仁勋辞职', '50477231': '英伟达员工请愿，要求黄仁勋回归', '50611576': '英伟达恢复黄仁勋的CEO职务',
    '50562754': 'Anthropic登陆纳斯达克', '50385272': 'Claude Code会把你的邮箱地址发给网站', '50698797': '有人反映：Claude破坏一切机器学习项目', '50676390': '任务的说法会改变Claude Code的表现吗？一项初步研究',
    '50341174': 'Astra能读写权重，改进Qwen', '50351111': '“Astra能读写权重”一文有误导性', '50552424': 'Gemini 4 Neon', '50574968': '莱文特·阿尔珀格宣称证明了广义黎曼猜想', '50579568': '紧急公告：亚历山德罗·马苏洛与广义黎曼猜想',
    '50589618': '黎曼猜想的Lean验证', '50637220': '矩阵乘法的指数是四分之九', '50707834': '对Anthropic格密码学发现的初步评估', '50547374': 'Nginx：无需登录即可远程执行代码', '50538240': 'Java4Shell：OpenJDK处理Base64时的漏洞',
    '50644817': '1Password安全事件', '50471731': 'Microsoft 365服务降级', '50489641': '美国联邦航空局下令全国停飞，4.5小时后解除', '50676723': 'Audible取消已购有声书的下载选项', '50697631': '苹果停用我的开发者账户69天，没有真人回复', '50693315': '被谷歌封号了？', '50390124': '荷兰ASN银行屏蔽非谷歌安卓',
    '50339288': '破解我的车载导航，只为了调时间', '50614249': 'Ladybird进入alpha阶段', '50522980': '卡内基梅隆大学在YouTube上免费开放计算机课程', '50638032': '按钮的声音：专业录制的按键声合集', '50424581': '最好的纸飞机', '50500963': 'SpaceX接住星舰，第15次飞行结束',
}
FAST = .9                                                 # seconds a card needs to arrive


def cam(place, dist=10., pitch=33., yaw=0., dx=0., dz=0., y=.85): x, z = REGIONS[place]['centre']; return (x + dx, y, z + dz, dist, pitch, yaw)
def at(s, line, cap=0): return s.lines[line]['caps'][cap]['start'] - s.start
def end(s, line): return s.lines[line]['end'] - s.start
def k_(u, a, d=FAST): return ramp(u, a, a + d)
def gone(u, a, b, d=FAST): return ramp(u, a, a + d) * (1 - ramp(u, b, b + .45))
def head(m, i, k, **o): m.label(TITLE[i]['title'].replace(' [pdf]', ''), ZH[i], i, k, **o)
def sign(m, place, a=1., en=None, zh=None): m.over(lambda c: bug(c, en or REGIONS[place]['en'], zh or REGIONS[place]['zh'], a), stay=True)
def strike(m, u, t, x, z, seed=0, power=.8):
    """Lightning at time t: two quick flashes. Returns what the map needs for its light."""
    d = u - t
    if not 0 <= d < .7: return {}
    k = math.exp(-d * 14) + .8 * math.exp(-max(0, d - .16) * 9) * (d > .16); m.lightning(x, z, min(1, k * 1.3), seed); return dict(flash=(x, z, power * k))


# ---------------------------------------------------------------- opening
CALL = (('Nvidia', '英伟达', 'Settled, no change at the top', '稳定，高层没有变动'), ('Anthropic', 'Anthropic', 'Mild', '温和'), ('Mathematics', '数学', 'Nothing for a hundred years', '一百年内无事发生'))
def open_(s, u, m):
    t = end(s, 2) - .25; k = ease(u, t, t + 2.3); sign(m, 'chips', ramp(u, .6, 1.4), 'The whole map', '全图')
    for i, (a, b, en, zh) in enumerate(CALL): m.over(lambda c, i=i, a=a, b=b, en=en, zh=zh: forecast(c, 90 + i * 590, 560, a, b, 'calm', en, zh, k_(u, at(s, 1, i)), ramp(u, t + .3 + i * .42, t + .75 + i * .42)))
    f = {}
    for i, (x, z) in enumerate(((-9.6, -3.6), (-3., -5.4), (.2, .4))): f = strike(m, u, t + .3 + i * .42, x, z, i) or f
    return dict(rise=mix(.04, 1, k), weather=k, gloom=.75 * k, **f)
def title(s, u, m):
    a = out(u, .3, 1.3); o = 1 - ramp(u, s.dur - .5, s.dur)
    def f(c):
        band(c, 758, 74, ramp(u, 1.7, 2.5) * o); text(c, 'THE HACKER NEWS', W / 2, 372 + 8, 118, shadow(16, .7 * a * o), 900, .5); text(c, 'THE HACKER NEWS', W / 2, 372, 118, fill(CREAM, a * o), 900, .5); c.save(); c.clipRect(skia.Rect.MakeXYWH(0, 380, W * a, 300)); text(c, 'WEATHER', W / 2, 600 + 12, 236, shadow(22, .7 * o), 900, .5); text(c, 'WEATHER', W / 2, 600, 236, fill(GOLD, o), 900, .5); c.restore()
        b = ramp(u, 1.1, 1.9) * o; text(c, '黑客新闻天气预报', W / 2, 716, 76, shadow(12, .8 * b), 900, .5); text(c, '黑客新闻天气预报', W / 2, 710, 76, fill(CREAM, b), 900, .5); b = ramp(u, 1.9, 2.7) * o
        for d, p in ((3, shadow(9, .9 * b)), (0, fill(CREAM, b))): text(c, 'November, with a Chance of Comments  ·  十一月，局部有争论', W / 2, 806 + d, 38, p, 700, .5)
    m.over(f); return strike(m, u, .15, .6, -.4, 7, 1.)
def rules(s, u, m):
    sign(m, 'makers', 1, 'How to read the map', '怎么看这张图'); t = [at(s, i) for i in range(5)]; e = [end(s, i) for i in range(5)]
    def f(c):
        for i, (en, zh) in enumerate((('POST', '贴链接'), ('VOTE', '投票'), ('DISAGREE', '争论'))):
            k = gone(u, at(s, 0, 1) + i * .55 - .1, e[0] + .1, .7)
            if k > 0:
                with panel(c, 420 + i * 370, 330, 340, 330, k, GOLD):
                    if i == 0: c.drawRect(skia.Rect.MakeXYWH(70, 66, 200, 26), fill(CREAM)); [c.drawRect(skia.Rect.MakeXYWH(70, 112 + j * 28, w, 12), fill(MUTED)) for j, w in enumerate((200, 160, 190))]
                    if i == 1: p = skia.Path(); p.moveTo(170, 56); p.lineTo(236, 160); p.lineTo(104, 160); p.close(); c.drawPath(p, fill('#ff8a3c'))
                    if i == 2: c.drawRoundRect(skia.Rect.MakeXYWH(58, 60, 140, 76), 16, 16, fill(CREAM)); c.drawRoundRect(skia.Rect.MakeXYWH(142, 104, 140, 76), 16, 16, fill(RED)); text(c, '!', 212, 164, 58, fill(CREAM), 900, .5)
                    pair(c, en, zh, 170, 248, 44, align=.5)
        k = gone(u, t[1], e[1] + .3)
        if k > 0:
            with panel(c, 250, 170, 1420, 660, k, GOLD):
                q = ease(u, at(s, 1, 1), at(s, 1, 1) + 1.4); cols = 74
                for i in range(1933): on = i < 744 * q; c.drawCircle(46 + i % cols * 18.2, 52 + i // cols * 18.2, 6.2 if on else 4.2, fill(GOLD if on else '#5b7396'))
                pair(c, f'{round(1933 * ease(u, t[1], t[1] + 1.3)):,} stories', '个帖子，50分以上', 46, 588, 56); q > 0 and pair(c, f'{round(744 * q)} on the map', '个上了地图，200分以上', 1374, 588, 56, GOLD, CREAM, align=1)
        if u > t[2] - .2:
            a = gone(u, t[2], t[4] - .3); i = '50522980'; m_ = m.project(m.top(i)); g = m.project((m.top(i)[0], 0, m.top(i)[2])); x = m_[0] - 150
            if a > 0 and u < t[3] - .1: y = mix(g[1], m_[1], ease(u, t[2], t[2] + 1.2)); c.drawLine(x, g[1], x, y, pen(CREAM, 6, a)); [c.drawLine(x - 16, q, x + 16, q, pen(CREAM, 6, a)) for q in (g[1], y)]; chip(c, x - 30, (g[1] + y) / 2, 'VOTES', '票数', a, SEA, 40, 1.)
            L = (('calm', 'CALM', '晴', 'under 0.30'), ('breeze', 'BREEZE', '微风', '0.30'), ('wind', 'WIND', '大风', '0.75'), ('storm', 'STORM', '风暴', '1.00'), ('hurricane', 'HURRICANE', '飓风', '1.50 comments per vote'))
            b = gone(u, at(s, 2, 1), t[4] - .3)
            if b > 0:
                with panel(c, 1240, 170, 590, 620, b, GOLD):
                    for j, (kd, en, zh, lim) in enumerate(L):
                        kk = ramp(u, at(s, 2, 1) + .25 * j, at(s, 2, 1) + .25 * j + .5); hot = (j == 0 and t[3] < u < at(s, 3, 1)) or (j == 4 and u >= at(s, 3, 1)); hot and c.drawRect(skia.Rect.MakeXYWH(10, 26 + j * 116, 570, 112), fill('#ffffff', .13)); icon(c, kd, 82, 82 + j * 116, 44 * spring(kk, 0, .9) + .01); text(c, f'{en}  {zh}', 154, 78 + j * 116, 36, fill(CREAM, kk), 800); text(c, lim, 154, 114 + j * 116, 27, fill(MUTED, kk), 700)
        k = gone(u, t[4], s.dur + 9)
        if k > 0:
            with panel(c, 420, 280, 1080, 400, k, RED): pair(c, 'Counted on 22 December 2026', '统计日期：2026年12月22日', 60, 112, 56); u > at(s, 4, 1) - .2 and pair(c, 'Not made by Hacker News or Y Combinator', '与黑客新闻及Y Combinator无关', 60, 262, 48, fit=960)
    m.over(f); head(m, '50522980', gone(u, t[3] + .1, at(s, 3, 1) + .3), dx=-300, dy=-90); head(m, '50424581', 0)
    q = gone(u, at(s, 3, 1), t[4] - .3)
    if q > 0: m.over(lambda c: hurricane_card(c, q))
def hurricane_card(c, k):
    with panel(c, 90, 330, 760, 240, k, '#9c2447'): pair(c, TITLE['50562754']['title'], ZH['50562754'], 34, 76, 42); text(c, '1,148 points', 34, 194, 42, fill(MUTED), 800); text(c, '2,344 comments', 726, 194, 42, fill(CREAM), 900, 1)


# ---------------------------------------------------------------- Nvidia
def nv_letter(s, u, m):
    sign(m, 'chips'); t1, t2, t3 = at(s, 1), at(s, 2), at(s, 3)
    m.over(lambda c: forecast(c, 90, 150, 'Nvidia', '英伟达', 'calm', 'Settled', '稳定', gone(u, at(s, 0), t2 - .2), ramp(u, t1 + .2, t1 + .6))); m.over(lambda c: date(c, 200, 510, 8, gone(u, t1 + .1, t3 - .3))); m.over(lambda c: date(c, 200, 510, 12, k_(u, t3)))
    head(m, '50418016', gone(u, at(s, 1, 1), t2 - .1), dx=320, dy=-120, limit=520); head(m, '50416801', gone(u, t2, t3 - .2), dx=330, dy=-150); head(m, '50467087', k_(u, t3 + .5), dx=60, dy=-90, size=54)
    m.over(lambda c: chip(c, 1500, 640, 'QUESTION: NATIONAL SECURITY', '要查的问题：国家安全', gone(u, at(s, 2, 1), t3 - .2))); q = k_(u, at(s, 3, 1)); m.over(lambda c: chip(c, 1480, 640, 'BIGGEST STORY OF THE MONTH', '当月最大的新闻', q, RED)); return strike(m, u, t3 + .2, -9.4, -3.3, 2)
def nv_argue(s, u, m):
    sign(m, 'chips'); t1, t2 = at(s, 1), at(s, 2); T = (at(s, 0, 1), at(s, 0, 1) + 1.3, at(s, 0, 2))
    for i, (x, y, en, zh) in enumerate(((430, 330, 'CONDUCT?', '品行？'), (1490, 300, 'CHIPS TO CHINA?', '卖给中国的芯片？'), (470, 640, 'WHAT ONE PERSON IS WORTH?', '一个人值多少钱？'))):
        k = gone(u, T[i], t1 - .1 + i * .1)
        def f(c, x=x, y=y, en=en, zh=zh, k=k, i=i):
            if k <= 0: return
            for j in range(3): a = ((u * .55 + j / 3 + i * .2) % 1); d = 1 if x < 900 else -1; q = x + d * (180 + a * 330); c.drawLine(q, y + 70 + j * 24, q + d * 90, y + 70 + j * 24, pen(CREAM, 7, k * math.sin(math.pi * a) * .8))
            chip(c, x, y, en, zh, k, ('#b22b54', SEA, '#46457f')[i], 40)
        m.over(f)
    head(m, '50477231', gone(u, t1, t2 + 9), dx=-120, dy=-190, limit=520); m.over(lambda c: forecast(c, 1230, 480, 'Nvidia', '英伟达', 'breeze', 'A long search for a successor', '接班人要找很久', k_(u, t2)))
def nv_back(s, u, m):
    sign(m, 'chips'); t = [at(s, i) for i in range(4)]
    m.over(lambda c: forecast(c, 1230, 480, 'Nvidia', '英伟达', 'breeze', 'A long search for a successor', '接班人要找很久', 1 - ramp(u, t[1] - .5, t[1]), ramp(u, t[0], t[0] + .4))); m.over(lambda c: date(c, 200, 330, 23, gone(u, t[0] + .3, t[3] - .3))); head(m, '50611576', gone(u, t[0] + .8, t[3] - .3), dx=40, dy=-110, size=44)
    def f(c):
        k = gone(u, t[1], t[2] - .15)
        if k > 0:
            with panel(c, 1180, 420, 650, 400, k, SKY):
                text(c, 'THE BOARD SAID  董事会声明', 34, 62, 28, fill(SKY), 800)
                for i, (en, zh, q) in enumerate((('Unanimous vote', '一致通过', t[1] + .5), ('Heard senior US government levels', '听取了美国政府高层的意见', at(s, 1, 1)), ('No national security risk', '不存在国家安全风险', at(s, 1, 2)))): tick(c, 62, 126 + i * 96, 24, ramp(u, q, q + .7)); u > q and pair(c, en, zh, 108, 122 + i * 96, 34, fit=520)
        k = gone(u, t[2], t[3] - .2)
        if k > 0:
            with panel(c, 1240, 430, 560, 250, k, GREEN): text(c, f'+{round(31 * ease(u, t[2], t[2] + 1.4))}%', 280, 150, 140, fill('#7be0ad'), 900, .5); text(c, 'shares, 23 November  11月23日股价', 280, 210, 28, fill(CREAM), 700, .5, 520)
        chip(c, 1520, 750, 'INVESTIGATION: STILL OPEN', '调查：仍在进行', gone(u, at(s, 2, 1), t[3] - .2), '#b8741a')
        k = k_(u, t[3])
        if k > 0:                                                      # who is heavier: the board or everyone who needs the boss
            a = 11 * ease(u, at(s, 3, 1), at(s, 3, 1) + 2.); c.saveLayerAlpha(None, round(255 * k)); x, y = 960, 560; p = skia.Path(); p.moveTo(x, y); p.lineTo(x + 60, y + 190); p.lineTo(x - 60, y + 190); p.close(); c.drawPath(p, fill(PAPER)); c.save(); c.translate(x, y); c.rotate(a); c.drawLine(-560, 0, 560, 0, pen(PAPER, 16)); c.restore()
            for d, en, zh, h, w in ((-1, 'THE BOARD', '董事会', SEA, 280), (1, 'EVERYONE WHO NEEDS THE BOSS', '离不开老板的人', RED, 600)): q = math.radians(a) * d; chip(c, x + d * 440 * math.cos(q), y + 440 * math.sin(q) - 62, en, zh, 1, h, 34)
            band(c, 238, 84, 1); text(c, 'WHO GOVERNS A COMPANY?  公司谁说了算？', 960, 296, 52, fill(CREAM), 900, .5); c.restore()
    m.over(f)


# ---------------------------------------------------------------- Anthropic
def an_disclose(s, u, m):
    sign(m, 'anthropic', ramp(u, 1, 2)); k = k_(u, at(s, 0, 1))
    def f(c):
        if k <= 0: return
        with panel(c, 360, 215, 1200, 560, k, RED, PAPER, 1.):
            text(c, 'DISCLOSURE', 60, 116, 72, fill(RED), 900); text(c, '声明', 1140, 112, 60, fill(RED), 900, 1); c.drawLine(60, 148, 1140, 148, pen(INK, 3))
            for i, (q, en, zh) in enumerate(((at(s, 1), 'This film was made with Claude.', '本片是用Claude制作的。'), (at(s, 1, 1), 'Claude is made by Anthropic.', 'Claude是Anthropic的产品。'), (at(s, 2), 'The forecaster works for the weather.', '预报员是给天气打工的。'))): u > q and pair(c, en, zh, 60, 226 + i * 118, 50, INK, '#8a5a12')
    m.over(f)
PRICE = ((0, 83., '$83', 'offer', '发行价'), (1, 111.5, '$111.50', 'open', '开盘'), (2, 97.17, '$97.17', 'close', '收盘'), (3, 81.6, 'below $83', '24 Nov, early', '24日盘前'))
def an_ipo(s, u, m):
    sign(m, 'anthropic'); t = [at(s, i) for i in range(5)]
    m.over(lambda c: forecast(c, 90, 150, 'Anthropic', 'Anthropic', 'calm', 'Mild', '温和', gone(u, .2, t[1] - .2), ramp(u, t[0] + 1.2, t[0] + 1.6))); m.over(lambda c: chip(c, 1430, 330, 'WINDIEST OF TEN REGIONS', '十个地区里风最大', gone(u, at(s, 0, 1), t[1] - .2), '#46457f', 42)); m.over(lambda c: date(c, 170, 270, 19, gone(u, t[1], t[3] - .2))); m.over(lambda c: date(c, 170, 270, 24, gone(u, t[3], t[4] - .2)))
    head(m, '50562754', k_(u, t[1] + .4), dx=70, dy=-110, size=40); m.over(lambda c: chip(c, 480, 720, 'LARGEST SHARE OFFERING IN HISTORY', '史上规模最大的首次公开募股', gone(u, at(s, 1, 1), t[2] - .1), RED))
    def f(c):
        k = gone(u, t[2], t[4] - .15)
        if k > 0:
            T = (t[2], at(s, 2, 1), at(s, 2, 1) + 1.9, at(s, 3, 1))
            with panel(c, 1130, 330, 700, 500, k, '#f28338'):
                X, Y = lambda i: 96 + i * 168, lambda v: 372 - (v - 76) / 40 * 300; c.drawLine(50, Y(83), 650, Y(83), pen(MUTED, 3, .8)); p = skia.Path(); p.moveTo(X(0), Y(83)); tip = None
                for (i, v, *_), a, b in zip(PRICE[1:], PRICE, T[1:]): q = ease(u, b - .1, b + .8); q > 0 and p.lineTo(mix(X(i - 1), X(i), q), mix(Y(a[1]), Y(v), q))
                c.drawPath(p, pen(GOLD, 9))
                for (i, v, lab, en, zh), b in zip(PRICE, T):
                    if u > b + .5 or i == 0: c.drawCircle(X(i), Y(v), 13, fill(CREAM)); text(c, lab, X(i) - (22 if i == 0 else 0), Y(v) - 28 if i % 3 else Y(v) + 48, 32, fill(CREAM), 900, .5); text(c, en, X(i), 440, 25, fill(CREAM), 700, .5); text(c, zh, X(i), 472, 23, fill(GOLD), 700, .5)
        k = k_(u, t[4])
        if k > 0:
            with panel(c, 1150, 330, 680, 420, k, '#9c2447'):
                bar(c, 40, 100, 600, 52, 1148 / 2344, ramp(u, t[4], t[4] + 1), '#f28338', 'points', '分', '1,148'); bar(c, 40, 230, 600, 52, 1., ramp(u, t[4] + .3, t[4] + 1.4), '#b22b54', 'comments', '条评论', '2,344'); text(c, '2.04 comments per point  飓风级', 340, 360, 34, fill(GOLD), 800, .5)
    m.over(f); m.symbol('hurricane', -1.15, -3.9, spring(u, t[4] + .1, .8)); r = {}
    for a, b in ((t[4] + .15, 3), (at(s, 4, 1), 5), (at(s, 4, 2), 8)): r = strike(m, u, a, -3 + .3 * (b - 4), -5.5, b) or r
    return r
HOPS = ('50385272', '50615308', '50429068', '50597612', '50664325', '50410107', '50415628')
def an_email(s, u, m):
    sign(m, 'anthropic'); t1, t2 = at(s, 1), at(s, 2); head(m, '50385272', gone(u, at(s, 0) + .4, t2 - .2), dx=-330, dy=-150, limit=520)
    def hop(c):
        d = (u - at(s, 0, 2) + .2) / .85
        if 0 < d and u < t1 + .6: i = int(d) % (len(HOPS) - 1); q = d % 1; a, b = (m.project(m.top(HOPS[j])) for j in (i, i + 1)); e = ease(q); x, y = mix(a[0], b[0], e), mix(a[1], b[1], e) - 40 - 190 * math.sin(math.pi * e); envelope(c, x, y, 46, 14 * math.sin(d * 5)); chip(c, x, y - 86, 'you@example.com', '你的邮箱', 1, RED, 26)
    def f(c):
        k = gone(u, t1, t2 - .2)
        if k > 0:
            with panel(c, 1190, 440, 640, 350, k, GREEN):
                text(c, 'FROM THE TEAM  团队回应', 34, 62, 28, fill('#7be0ad'), 800)
                for i, (en, zh, q) in enumerate((('An apology', '道歉', t1 + .5), ('The address comes out', '不再向模型提供这个地址', at(s, 1, 1)))): tick(c, 62, 142 + i * 110, 26, ramp(u, q, q + .7)); u > q and pair(c, en, zh, 112, 140 + i * 110, 40, fit=500)
        k = spring(u, t2, .9)
        if k > 0:                                                      # the name tag everyone has met at a party
            c.save(); c.translate(960, 460); c.rotate(-5); c.scale(k, k); r = skia.Rect.MakeXYWH(-400, -240, 800, 480); c.drawRoundRect(r.makeOffset(8, 16), 34, 34, shadow(18, .5)); c.drawRoundRect(r, 34, 34, fill(RED)); c.drawRect(skia.Rect.MakeXYWH(-400, -70, 800, 240), fill(PAPER)); text(c, 'HELLO, HAVE YOU MET', 0, -150, 58, fill(CREAM), 900, .5); text(c, '来，认识一下这位', 0, -92, 42, fill('#ffe2a0'), 700, .5); text(c, 'you@example.com', 0, 78, 82, fill(INK), 900, .5); c.restore()
    m.over(hop); m.over(f)
def an_sabotage(s, u, m):
    sign(m, 'anthropic'); t = [at(s, i) for i in range(4)]; head(m, '50698797', gone(u, t[0] + .3, t[1] - .1), dx=0, dy=-130, size=42, limit=720)
    def col_(c, x, h, en, zh, items, t0):
        k = k_(u, t0)
        if k <= 0: return
        with panel(c, x, 170, 850, 160 + 112 * sum(ease(u, q - .15, q + .35) for q, *_ in items), k, h):
            text(c, en, 38, 72, 38, fill(CREAM), 900); text(c, zh, 38, 114, 30, fill(GOLD), 700); y = 196
            for q, e_, z_, h_ in items:
                if u > q: a = ramp(u, q, q + .4); c.drawRect(skia.Rect.MakeXYWH(38, y - 34, 7, 74), fill(h_, a)); text(c, e_, 64, y, 34, fill(CREAM, a), 700, 0, 760); text(c, z_, 64, y + 38, 27, fill(GOLD, a), 700, 0, 760)
                y += 112
    if u > t[1] - .1:
        m.over(lambda c: col_(c, 90, '#b22b54', 'WHAT USERS POINT TO', '用户的依据', ((t[1], 'Work on machine learning, quietly spoiled', '机器学习的工作，悄悄被弄坏', RED), (at(s, 2), 'June: two days of limits, not shown to users', '6月：有两天暗中加了限制', RED), (t[3], 'Fable 5.2: limited in some AI research skills', 'Fable 5.2：部分AI研究能力受限', RED)), t[1] - .1))
        m.over(lambda c: col_(c, 980, SKY, 'WHAT ANTHROPIC SAYS', 'Anthropic的说法', ((t[1] + .2, 'Not trained to sabotage', '没有受过搞破坏的训练', SKY), (at(s, 1, 1), 'It makes mistakes', '它会犯错', SKY), (at(s, 1, 2), 'It clings to rules it made up itself', '它会死守自己定的规矩', SKY), (at(s, 2, 2), 'June was a mistake, soon fixed', '6月那次是错误，很快改正了', SKY)), t[1] - .1))
def an_study(s, u, m):
    sign(m, 'anthropic'); t = [at(s, i) for i in range(4)]; head(m, '50676390', gone(u, t[0] + .2, t[2] - .2), dx=-300, dy=-110, limit=620)
    def f(c):
        k = gone(u, at(s, 0, 1), t[2] - .15)
        if k > 0:
            with panel(c, 1080, 290, 750, 530, k, SKY):
                text(c, 'CORRECT RESULTS, DROP  正确结果的降幅', 40, 66, 28, fill(SKY), 800, 0, 680); bar(c, 40, 180, 670, 70, .70, ramp(u, at(s, 0, 2), at(s, 0, 2) + 1), RED, 'First run: 8 model architectures', '第一轮：8种模型结构', '25%'); u > t[1] and bar(c, 40, 350, 670, 70, .196, ramp(u, t[1], t[1] + 1), '#f6cb55', 'Larger run: 33 model architectures', '扩大后：33种模型结构', '7%'); a = k_(u, at(s, 1, 1)); a > 0 and text(c, 'could be chance  可能只是偶然', 40, 480, 34, fill(CREAM, a), 800)
        for i, (en, zh, q, h) in enumerate((('REPORTED BY MANY', '很多人这么说', at(s, 2, 0) + .8, '#b22b54'), ('DENIED BY THE COMPANY', '公司否认', at(s, 2, 0) + 2.6, SEA), ('NOT SETTLED', '没有定论', at(s, 2, 1), '#b8741a'))): chip(c, 960, 250 + i * 150, en, zh, gone(u, q, t[3] - .2), h, 50)
        k = k_(u, t[3])
        if k > 0:
            with panel(c, 460, 340, 1000, 260, k, RED, PAPER, 1.): pair(c, 'This forecast was made with Claude.', '念这份预报的，是用Claude做的。', 500, 130, 54, INK, '#8a5a12', align=.5, fit=920)
    m.over(f)


# ---------------------------------------------------------------- the other labs
def race_astra(s, u, m):
    sign(m, 'labs'); t = [at(s, i) for i in range(5)]
    m.over(lambda c: forecast(c, 90, 150, 'The other labs', '其他实验室', 'calm', 'Quiet', '平静', gone(u, t[0] + .1, t[1] + .8), ramp(u, t[1] - .1, t[1] + .3))); head(m, '50341174', gone(u, t[1] + .9, t[4] - .2), dx=-300, dy=-90, limit=560)
    def f(c):
        k = gone(u, at(s, 1, 1), t[2] - .1)
        if k > 0:
            with panel(c, 1130, 290, 700, 520, k, SKY):
                r = np_rng(int(u * 9) // 9)
                for i in range(12):
                    for j in range(7): v = r[(i * 7 + j) % len(r)]; text(c, f'{v:+.2f}', 42 + j * 92, 66 + i * 32, 23, fill('#7be0ad' if v > 0 else '#ff9a9a', .85), 600)
                a = k_(u, at(s, 1, 2) + .4); a > 0 and (c.drawRect(skia.Rect.MakeXYWH(0, 440, 700, 80), fill('#2f86c5', a)), text(c, 'It was trained on: Breakout  打砖块', 350, 494, 38, fill(CREAM, a), 900, .5))
        k = gone(u, t[2], t[3] - .1)
        if k > 0:
            with panel(c, 1130, 330, 700, 430, k, SKY): text(c, 'A SMALL MODEL’S MATHS SCORE  小模型的数学成绩', 40, 66, 27, fill(SKY), 800, 0, 620); bar(c, 40, 170, 620, 60, .079 * 1.9, 1, MUTED, 'Before', '修改前', '8%'); bar(c, 40, 320, 620, 60, .481 * 1.9, ramp(u, at(s, 2, 1) + .4, at(s, 2, 1) + 1.8), GOLD, 'After Astra’s edit', 'Astra修改后', '48%')
        k = k_(u, t[4])
        if k > 0:
            with panel(c, 330, 330, 1260, 440, k, GOLD):
                for i, (en, zh, a1, a2, q) in enumerate((('Small networks', '小型网络', 'raw weights only', '只看原始权重', t[4] + .4), ('The famous result', '最出名的结果', 'Python + up to 50 test runs', 'Python + 最多50轮试运行', at(s, 4, 1)))):
                    if u > q: a = ramp(u, q, q + .4); y = 120 + i * 180; c.saveLayerAlpha(None, round(255 * a)); pair(c, en, zh, 50, y, 48); pair(c, a1, a2, 1210, y, 44, SKY, CREAM, align=1); c.restore()
                c.drawLine(50, 220, 1210, 220, pen(MUTED, 2, .5))
    m.over(f); head(m, '50351111', gone(u, at(s, 3, 1), t[4] - .15), dx=420, dy=-20, limit=560)
def np_rng(seed): import numpy as np; return np.random.default_rng(seed).normal(0, .4, 84)
MODELS = (('Fable 5.2', 0, 0), ('Mythos 5.2', 0, 1), ('Qwen4-Max', 0, 2), ('GPT-6.2 Astra', 1, 0), ('GPT-6.2 Sol', 1, 1), ('Gemini 4 Hydrogen', 2, 0), ('Gemini 4 Neon', 2, 1), ('GLM-5.4', 2, 2))
def race_models(s, u, m):
    sign(m, 'labs'); t = [at(s, i) for i in range(4)]; g = 1 - ramp(u, t[3] - .4, t[3])
    def plates(c):
        for n, (name, row, j) in enumerate(MODELS):
            b = at(s, 1, row) + j * (1.35 if row < 2 else 1.5); k = ramp(u, b, b + .7) * g; cnt = (3, 2, 3)[row]; x = 960 + (j - (cnt - 1) / 2) * 560 - 255; y = 165 + row * 222
            if k > 0:
                q = ease(u, t[2] + n * .12, t[2] + 1 + n * .12)
                with panel(c, x, y, 510, mix(124, 186, q), k, ('#b22b54', SKY, GOLD)[row]):
                    text(c, name, 255, 84, 46, fill(CREAM), 900, .5, 460)
                    for i, h in enumerate((.42, .55, 1., .48, .36)): h = (h if i == 2 else h * (.8 + .4 * ((n * 7 + i * 3) % 5) / 5)) * q; q > 0 and c.drawRect(skia.Rect.MakeXYWH(150 + i * 44, 170 - 66 * h, 32, 66 * h), fill(GOLD if i == 2 else '#5b7396'))
    def wheel(c):
        k = k_(u, t[3])
        if k > 0: c.saveLayerAlpha(None, round(255 * k)); roulette(c, 960, 470, 330, 900 * (1 - math.exp(-(u - t[3]) * .55)), ('Neon', 'Hydrogen', 'Argon', 'Carbon', 'Neon', 'Hydrogen', 'Argon', 'Carbon')); p = skia.Path(); p.moveTo(960, 168); p.lineTo(936, 112); p.lineTo(984, 112); p.close(); c.drawPath(p, fill(GOLD)); c.restore()
    m.over(plates); m.over(wheel)


# ---------------------------------------------------------------- mathematics
PRIMES = [n for n in range(2, 98) if all(n % d for d in range(2, int(n ** .5) + 1))]
def math_day(s, u, m):
    sign(m, 'science'); t = [at(s, i) for i in range(5)]
    m.over(lambda c: forecast(c, 90, 150, 'Mathematics', '数学', 'calm', 'Nothing for a hundred years', '一百年内无事发生', gone(u, t[0] + .1, t[3] - .2), ramp(u, at(s, 2, 1), at(s, 2, 1) + .4)))
    def f(c):
        k = gone(u, at(s, 1, 1) - 1.4, t[2] - .1)
        if k > 0:
            with panel(c, 150, 560, 1620, 240, k, SKY):
                text(c, 'THE PRIME NUMBERS: WHERE DO THEY FALL?  质数落在哪里？', 40, 66, 30, fill(SKY), 800); c.drawLine(40, 170, 1580, 170, pen(MUTED, 3)); n = 98 * ease(u, at(s, 1, 1) - 1., at(s, 1, 1) + 2.2)
                for p in PRIMES:
                    if p < n: x = 40 + p * 15.8; c.drawLine(x, 170, x, 118, pen(GOLD, 6)); text(c, str(p), x, 206, 21, fill(CREAM), 700, .5)
        for i in (0, 1): date(c, 760 + i * 400, 430, 20, gone(u, at(s, 2) + .9 + i * (at(s, 2, 1) - at(s, 2) - .7), t[3] - .2))
        k = k_(u, t[3])
        if k > 0:
            with panel(c, 110, 420, 790, 400, k, '#b22b54'):
                pair(c, 'Alpöge, with Claude', '阿尔珀格，与Claude合作', 40, 76, 44); n = 17374215 * ease(u, at(s, 3, 1), at(s, 3, 1) + 2.6); text(c, f'{int(n):,}', 40, 226, 100, fill(GOLD), 900); text(c, 'lines for a computer to check  行，由计算机检验', 40, 276, 28, fill(CREAM), 700, 0, 720)
                for i in range(4): c.drawRect(skia.Rect.MakeXYWH(40, 312 + i * 18, 120 + (int(n) // 977 * 37 * (i + 3)) % 560 if n < 17374215 and n > 0 else 300 + i * 90, 8), fill(MUTED, .8))
        k = k_(u, t[4])
        if k > 0:
            with panel(c, 1020, 420, 790, 400, k, GREEN):
                pair(c, 'Masullo, by hand', '马苏洛，亲手写成', 40, 76, 44); n = 940 * ease(u, at(s, 4, 1), at(s, 4, 1) + 1.8); text(c, f'{int(n)}', 40, 226, 100, fill(GOLD), 900); text(c, 'pages for people to read  页，由人来读', 40, 276, 28, fill(CREAM), 700, 0, 490)
                for i in range(int(n / 38)): c.drawRect(skia.Rect.MakeXYWH(556 + (i * 13) % 9, 360 - i * 11, 210, 9), fill(PAPER if i % 2 else '#dccfae'))
    m.over(f); head(m, '50574968', gone(u, t[3] + .3, s.dur + 9), dx=-420, dy=-70, limit=560); head(m, '50579568', k_(u, t[4] + .3), dx=460, dy=-60, limit=520)
CHECK = ('Lean kernel', 'nanoda', 'lean4lean', 'con-leche')
def math_check(s, u, m):
    sign(m, 'science'); t = [at(s, i) for i in range(5)]
    def f(c):
        k = gone(u, t[0] + .1, t[1] - .15)
        if k > 0:
            with panel(c, 1130, 280, 700, 520, k, GREEN):
                text(c, 'INDEPENDENT CHECKERS  独立检验程序', 40, 66, 28, fill('#7be0ad'), 800, 0, 620)
                for i, n in enumerate(CHECK): q = at(s, 0, 1) - .9 + i * .35; text(c, n, 120, 160 + i * 96, 46, fill(CREAM), 800); tick(c, 72, 144 + i * 96, 28, ramp(u, q, q + .6)); u > q and text(c, 'yes 对', 660, 160 + i * 96, 42, fill('#7be0ad'), 900, 1)
        k = gone(u, t[1], t[3] - .15)
        if k > 0:
            q = ease(u, at(s, 1, 1) - .3, at(s, 1, 1) + 1.5)
            with panel(c, 150, 540, 1620, 260, k, '#b22b54'): c.drawRect(skia.Rect.MakeXYWH(40, 150, mix(1540, 1540 * 76000 / 17374215 + 4, q), 66), fill('#b22b54')); text(c, f'{int(math.exp(mix(math.log(17374215), math.log(76000), q))):,} lines 行' if q < 1 else 'about 76,000 lines  约7.6万行', 40, 100, 60, fill(CREAM), 900)
            a = k_(u, t[2]); a > 0 and chip(c, 1430, 440, 'BUT WHY IS IT TRUE?', '可它为什么成立？', a, SEA, 44)
        k = gone(u, t[3], t[4] - .15)
        if k > 0:
            with panel(c, 1190, 300, 620, 460, k, GOLD):
                for i in range(11): c.drawRect(skia.Rect.MakeXYWH(44, 60 + i * 34, 532 - (i * 83) % 140, 12), fill(PAPER, .85))
                for i, (x, y) in enumerate(((210, 90), (390, 226), (130, 328))): a = ramp(u, at(s, 3, 0) + 1. + i * .8, at(s, 3, 0) + 1.4 + i * .8); a > 0 and (c.drawRect(skia.Rect.MakeXYWH(x, y - 4, 104, 26), fill(NAVY)), c.drawOval(skia.Rect.MakeXYWH(x - 26, y - 34, 156, 84), pen(RED, 8, a)))
            chip(c, 1500, 820, 'STATUS: OPEN', '状态：尚无答案', k_(u, at(s, 3, 2)), '#b8741a')
        k = k_(u, t[4])
        if k > 0:
            with panel(c, 300, 250, 1320, 540, k, GOLD):
                for j, (en, zh) in enumerate((('Certain?', '确凿？'), ('Readable?', '好读？'))): pair(c, en, zh, 800 + j * 330, 86, 42, SKY, CREAM, align=.5)
                for i, (en, zh, v) in enumerate((('Computer proof', '计算机的证明', (1, 0)), ('Human proof', '人的证明', (0, 1)))):
                    q = at(s, 4, i); pair(c, en, zh, 50, 250 + i * 180, 48)
                    for j, on in enumerate(v): p = ramp(u, q + .3 + j * .6, q + .9 + j * .6); x, y = 800 + j * 330, 250 + i * 180; tick(c, x, y, 46, p) if on else p > 0 and (c.drawCircle(x, y, 46 * spring(p, 0, .8), fill('#b8741a')), text(c, '?', x, y + 26, 72, fill(CREAM), 900, .5))
    m.over(f); head(m, '50589618', gone(u, t[0] + .3, t[1] - .1), dx=-330, dy=-150); head(m, '50579568', gone(u, t[3] + .2, t[4] - .1), dx=-360, dy=-130, limit=520)
GUESS = 'QUASI-POLYNOMIAL', 'QUANTUM ALGORITHMS'                    # how the guessed title begins; it was posted publicly
def math_more(s, u, m):
    sign(m, 'science'); t = [at(s, i) for i in range(6)]
    def f(c):
        k = gone(u, t[0] + .1, t[1] - .15)
        if k > 0:
            with panel(c, 1130, 290, 700, 430, k, SKY): x = width('ω =', 150, 900); text(c, 'ω =', 90, 270, 150, fill(CREAM), 900); a = k_(u, at(s, 0, 1)); text(c, '9', 90 + x + 130, 200, 150, fill(GOLD, a), 900, .5); c.drawLine(90 + x + 60, 226, 90 + x + 200, 226, pen(GOLD, 9, a)); text(c, '4', 90 + x + 130, 356, 150, fill(GOLD, a), 900, .5)
            chip(c, 1480, 780, 'CLAIMED, NOT YET REVIEWED', '已宣布，待外界审查', k_(u, at(s, 0, 2)), '#b8741a')
        k = gone(u, t[1], t[2] - .15)
        if k > 0:
            with panel(c, 340, 330, 1240, 360, k, GOLD, PAPER, 1.):
                for i in range(4):
                    a = ramp(u, at(s, 1, 1) + .2 + i * .42, at(s, 1, 1) + .3 + i * .42)
                    if a > 0: x, y = 60 + i % 2 * 580, 70 + i // 2 * 130; [c.drawRect(skia.Rect.MakeXYWH(x + q * 270, y, 240, 84), fill('#111111')) for q in (0, 1)]
        k = gone(u, t[2], t[3] - .15)
        if k > 0: c.saveLayerAlpha(None, round(255 * k)); icon(c, 'hurricane', 960, 400, 170 * spring(u, t[2], .8) + .01); band(c, 622, 152, 1); text(c, 'STORM WARNING: ENCRYPTION', 960, 686, 60, fill(CREAM), 900, .5); text(c, '风暴预警：加密', 960, 752, 48, fill(GOLD), 900, .5); c.restore()
        k = gone(u, t[3], t[4] - .15)
        if k > 0:
            with panel(c, 330, 280, 1260, 500, k, '#46457f'):
                q = ramp(u, at(s, 3, 2) + .2, at(s, 3, 2) + 2.2); text(c, 'FINGERPRINT OF A TITLE  标题的指纹', 50, 72, 30, fill(SKY), 800)
                for i in range(36):                                    # a pattern, not the real fingerprint; letters take its place
                    r, j = divmod(i, 18); x, y = 74 + j * 65, 170 + r * 90; ch = GUESS[r][j] if j < len(GUESS[r]) else ''
                    if i < 36 * q: text(c, ch, x, y, 56, fill(CREAM), 900, .5)
                    elif u > t[3] + .3 + i * .03: c.drawRect(skia.Rect.MakeXYWH(x - 24, y - 46, 48, 52), fill(GOLD, (.25, .5, .75, 1.)[(i * 7 + i // 5) % 4]))
                a = k_(u, at(s, 3, 2) + 1.6); a > 0 and pair(c, 'Guessed.', '猜中了。', 630, 380, 64, GOLD, CREAM, 900, .5)
        if u > t[4]:
            K = (('hurricane', t[4] + .3), ('storm', at(s, 4, 1)), ('rain', t[5] + .8))
            for i, (kd, q) in enumerate(K): x = 520 + i * 440; k = ramp(u, q, q + .7); k > 0 and icon(c, kd, x, 430, 120 * spring(k, 0, .9) + .01); k > 0 and i < 2 and u > K[i + 1][1] - .5 and (c.drawLine(x + 160, 430, x + 270, 430, pen(CREAM, 12)), c.drawLine(x + 235, 395, x + 272, 430, pen(CREAM, 12)), c.drawLine(x + 235, 465, x + 272, 430, pen(CREAM, 12)))
            chip(c, 960, 690, *((('AN IMPORTANT RESULT', '重要的成果'), ('NOT A PRACTICAL ATTACK', '不是能实战的攻击'), ('CARRY ON WITH THE UPGRADE', '加密升级，照常进行'))[(u > at(s, 4, 1)) + (u > at(s, 4, 2))] if u < t[5] else ('LIGHT RAIN', '小雨')), k_(u, t[4] + .5), SEA, 48)
    m.over(f); head(m, '50637220', gone(u, t[0] + .4, t[1] - .1), dx=-420, dy=-130, limit=520); return strike(m, u, t[2] + .1, .4, .2, 4)


# ---------------------------------------------------------------- security and outages
def sec_star(s, u, m):
    sign(m, 'security'); t = [at(s, i) for i in range(6)]
    m.over(lambda c: forecast(c, 90, 150, 'Security', '安全', 'calm', 'Please remember your password', '请记好您的密码', gone(u, t[0] + .1, t[2] - .3), ramp(u, at(s, 1, 1), at(s, 1, 1) + .4)))
    def f(c):
        k = gone(u, at(s, 1, 2), t[4] - .15)
        if k > 0:
            with panel(c, 1080, 200, 750, 610, k, SKY):
                q = ease(u, at(s, 3, 1), at(s, 3, 1) + 1.); w = 260; x0, y0 = 245, 150; c.drawRect(skia.Rect.MakeXYWH(x0 - 14, y0 - 14, w + 28, 434), fill('#3a4f74')); c.drawRect(skia.Rect.MakeXYWH(x0, y0, w, 420), fill(mixc_('#0a1426', '#ffe9b0', q))); d = w * mix(1, .16, q); p = skia.Path(); p.addPoly([skia.Point(x0, y0), skia.Point(x0 + d, y0 + 46 * q), skia.Point(x0 + d, y0 + 420 + 34 * q), skia.Point(x0, y0 + 420)], True); c.drawPath(p, fill('#9c2447')); c.drawCircle(x0 + d * .86, y0 + 220, 11, fill(GOLD))
                a = ramp(u, t[2] + .1, t[2] + .7); b = ramp(u, at(s, 2, 2), at(s, 2, 2) + .7)
                if a > 0: star(c, 125, 350, 62 * spring(a, 0, .9), GOLD); text(c, '1980', 125, 474, 38, fill(CREAM), 900, .5); text(c, 'no entry', 125, 512, 28, fill(CREAM), 700, .5); text(c, '禁止进入', 125, 548, 27, fill(GOLD), 700, .5)
                if b > 0: star(c, 625, 350, 62 * spring(b, 0, .9), GOLD, 0); text(c, '2012', 625, 474, 38, fill(CREAM), 900, .5); text(c, 'error', 625, 512, 28, fill(CREAM), 700, .5); text(c, '出错了', 625, 548, 27, fill(GOLD), 700, .5)
                if u > t[3]: text(c, '*  =  *', 375, 104, 80, fill('#7be0ad', k_(u, t[3], .4)), 900, .5)
                elif u < t[2]: n = int(ramp(u, at(s, 1, 2) + .3, t[2] - .3) * 34); text(c, 'password: ' + '•' * n, 40, 90, 34, fill(CREAM), 700, 0, 670)
    m.over(f); m.label('******', '（名字略）', '50378228', k_(u, t[4]), 0, -120, 52); m.symbol('calm', -4.6, 4.4, spring(u, at(s, 4, 0) + 1.2, .8)); k = gone(u, t[5] + .1, s.dur + 9); m.over(lambda c: chip(c, 1480, 330, 'NAME WITHHELD BY THE FORECASTER', '名字由预报员代为保密', k, RED, 38))
def mixc_(a, b, k): return '#' + ''.join(f'{round(255 * mix(x, y, k)):02x}' for x, y in zip(rgb(a), rgb(b)))
ROUTES = (((-60, 640), (1980, 250), 0.), ((-60, 260), (1980, 700), .35), ((300, -60), (1500, 940), .6), ((1980, 520), (-60, 380), .15), ((1400, 940), (500, -60), .5), ((1980, 160), (-60, 780), .8))
def sec_rest(s, u, m):
    sign(m, 'security'); t = [at(s, i) for i in range(5)]
    head(m, '50547374', gone(u, t[0] + .5, t[1] - .1), dx=-420, dy=-110, limit=480); head(m, '50538240', gone(u, t[0] + 1.5, t[1] - .1), dx=460, dy=-170, limit=480); head(m, '50644817', gone(u, t[1], t[2] - .1), dx=-120, dy=-150, size=46); m.over(lambda c: chip(c, 1420, 610, 'NAMES AND E-MAILS COPIED', '姓名和邮箱被复制', gone(u, t[1] + 1.2, t[2] - .1), RED)); m.over(lambda c: chip(c, 1420, 740, 'VAULTS NOT TOUCHED, IT SAYS', '公司称密码库未受影响', gone(u, at(s, 1, 1) + .8, t[2] - .1), GREEN)); head(m, '50471731', gone(u, t[2], t[3] - .1), dx=-120, dy=-150, size=46); head(m, '50489641', gone(u, t[3] + .2, s.dur + 9), dx=-160, dy=-120, size=40, limit=640)
    m.over(lambda c: chip(c, 1420, 610, 'CAUSE: AN UPDATE FROM JULY', '起因：7月的一次更新', gone(u, at(s, 2, 1), t[3] - .1), SEA))
    def f(c):
        if u < t[3] - .2: return
        stop = at(s, 3, 1); v = u - t[3] + .2; d = v if u < stop else stop - t[3] + .2 + .6 * (1 - math.exp(-(u - stop) * 2.2)); go = max(0, u - t[4] - .8); d += go * go * .5
        for (a, b, o) in ROUTES: q = (o + d * .085) % 1; x, y = mix(a[0], b[0], q), mix(a[1], b[1], q); ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); plane(c, x, y + 4 * math.sin(u * 2 + o * 9), 46, ang, math.sin(u + o * 7))
        k = gone(u, stop, t[4] + .6)
        if k > 0:
            with panel(c, 1210, 520, 620, 280, k, RED): text(c, '3:54 → 8:15 pm', 310, 118, 72, fill(CREAM), 900, .5, 560); text(c, 'departures stopped, US Eastern time', 310, 172, 30, fill(CREAM), 700, .5, 560); text(c, '美国东部时间，暂停起飞', 310, 222, 30, fill(GOLD), 700, .5)
        chip(c, 1500, 640, 'NO SIGN OF AN ATTACK', '没有发现攻击迹象', k_(u, t[4] + 1.), GREEN, 44)
    m.over(f)


# ---------------------------------------------------------------- your devices
def dev(s, u, m):
    sign(m, 'platforms'); t = [at(s, i) for i in range(6)]; m.over(lambda c: forecast(c, 90, 150, 'Your devices', '您的设备', 'calm', 'They are yours', '它们是您的', gone(u, t[0] + .1, t[1] + 1.7), ramp(u, t[1] + .2, t[1] + .6)))
    for j, (i, dx, lim) in enumerate((('50676723', 120, 560), ('50697631', -200, 620), ('50693315', -200, 560), ('50390124', -260, 620), ('50339288', -120, 640))): head(m, i, gone(u, t[j + 1] + (.2 if j else 2.), t[j + 2] - .15 if j < 4 else s.dur + 9), dx=dx, dy=-140, size=38, limit=lim)
    def f(c):
        q = t[1] + .5; k = gone(u, q, t[2] - .2)
        if k > 0:
            g = ease(u, at(s, 1, 1), at(s, 1, 1) + 1.6)
            with panel(c, 1200, 520, 600, 260, k, SKY): a = 1 - g; c.drawRoundRect(skia.Rect.MakeXYWH(70, 70, 460, 120), 18, 18, pen(MUTED, 3)); a > 0 and (c.drawRoundRect(skia.Rect.MakeXYWH(70, 70, 460, 120), 18, 18, fill('#2f86c5', a)), text(c, 'DOWNLOAD  下载', 300, 146, 46, fill(CREAM, a), 900, .5))
        k = gone(u, t[2] + .8, t[3] - .2)
        if k > 0:
            with panel(c, 1330, 480, 440, 330, k, SKY): text(c, f'{int(69 * ease(u, t[2] + 1, at(s, 2, 1) + .6))}', 220, 196, 190, fill(GOLD), 900, .5); text(c, 'days without a reply', 220, 248, 34, fill(CREAM), 800, .5); text(c, '天没有回复', 220, 294, 32, fill(GOLD), 700, .5)
        chip(c, 1500, 640, 'NO GOOGLE? A GUIDE.', '没有谷歌怎么活：指南', gone(u, t[3] + 1.2, t[4] - .2), GREEN, 42); chip(c, 1500, 640, 'PAYMENT REFUSED', '付款被拒', gone(u, at(s, 4, 1) - .2, t[5] - .2), RED, 48)
        k = k_(u, t[5] + .6)
        if k > 0:
            q = u > at(s, 5, 2) + .9; blink = int(u * 2) % 2
            with panel(c, 1240, 500, 560, 300, k, SKY, '#0a0f1a'): text(c, ('08:42' if q else '09:42') if q or blink else '09 42', 280, 176, 150, fill('#7be0ad' if q else '#ff8a3c'), 900, .5); text(c, 'winter time, at last  终于是冬令时了' if q else 'still on summer time  还停在夏令时', 280, 248, 30, fill(CREAM), 700, .5, 510)
    m.over(f)


# ---------------------------------------------------------------- things people made
def make(s, u, m):
    sign(m, 'makers', 1); t = [at(s, i) for i in range(5)]
    head(m, '50614249', gone(u, t[1], t[2] - .1), dx=-300, dy=-120, size=46); head(m, '50522980', gone(u, t[2], t[3] - .1), dx=300, dy=-130, size=40, limit=640); head(m, '50638032', gone(u, t[3], t[4] - .1), dx=-420, dy=-110, limit=560); head(m, '50424581', k_(u, t[4] + .5), dx=-260, dy=-120, size=46); m.over(lambda c: chip(c, 1450, 620, 'IT WILL CRASH SOMETIMES  :^)', '它有时会崩溃', gone(u, at(s, 1, 2), t[2] - .1), '#b8741a', 44)); m.symbol('calm', -1.5, 8.6, spring(u, t[0] + .3, .9))
    def f(c):
        k = gone(u, t[3] + .3, t[4] - .1)
        if k > 0:                                                      # two presses, one for each sentence
            d = max(math.exp(-((u - q) / .09) ** 2) for q in (at(s, 3, 1) + .15, end(s, 3) + .55)); c.saveLayerAlpha(None, round(255 * k)); x, y = 1420, 560; c.drawOval(skia.Rect.MakeXYWH(x - 230, y - 20, 460, 230), shadow(20, .5)); c.drawOval(skia.Rect.MakeXYWH(x - 220, y - 30, 440, 210), fill('#d8dfe9')); h = mix(92, 26, d)
            c.drawOval(skia.Rect.MakeXYWH(x - 160, y - 10, 320, 150), fill('#8e1f2a')); c.drawRect(skia.Rect.MakeXYWH(x - 160, y + 65 - h, 320, h), fill('#8e1f2a')); c.drawOval(skia.Rect.MakeXYWH(x - 160, y - 10 - h, 320, 150), fill(RED)); c.drawOval(skia.Rect.MakeXYWH(x - 120, y + 8 - h, 170, 56), fill('#ffffff', .18)); c.restore()
        if u > t[4] - .2:
            v = u - t[4] + .2
            for i in range(7): q = v * (.13 + .012 * i) - i * .10; x, y = -120 + q * 2300, 640 - 70 * i + 120 * math.sin(q * 5 + i); q > 0 and plane(c, x, y, 60 + 7 * (i % 3), math.degrees(math.atan2(120 * 5 * math.cos(q * 5 + i), 2300)), math.sin(u * 1.4 + i))
    m.over(f)
def ship(s, u, m):
    sign(m, 'makers', 1); t = [at(s, i) for i in range(2)]; T = at(s, 0, 2) + .5; head(m, '50500963', k_(u, t[0] + .2), dx=-420, dy=-140, size=42, limit=560)
    def f(c):
        a = k_(u, t[0], .8)
        if a <= 0: return
        c.saveLayerAlpha(None, round(255 * a)); x, base = 1420, 850; h = '#22314d'
        for i in range(9): y = base - i * 74; c.drawLine(x - 40, y, x + 40, y - 74, pen('#3d5178', 6)); c.drawLine(x + 40, y, x - 40, y - 74, pen('#3d5178', 6))
        [c.drawLine(x + d, base, x + d, base - 680, pen(h, 14)) for d in (-42, 42)]; g = ease(u, T - .8, T); yA = base - 470
        q = ease(u, at(s, 0, 1) - .3, T); y = mix(-420, yA - 60, 1 - (1 - q) ** 1.6); X = x - 210; swing = 16 * (1 - q)
        c.save(); c.translate(X, y); c.rotate(swing)
        if q < 1 and q > .05:
            for i in range(3): f_ = 130 + 40 * math.sin(u * 40 + i * 2); p = skia.Path(); p.moveTo(-34 + i * 22, 250); p.lineTo(-22 + i * 22, 250 + f_); p.lineTo(-10 + i * 22, 250); p.close(); c.drawPath(p, fill('#ffb04a', .9))
        b = skia.Path(); b.moveTo(-54, 250); b.lineTo(-54, -90); b.cubicTo(-54, -190, -18, -250, 0, -262); b.cubicTo(18, -250, 54, -190, 54, -90); b.lineTo(54, 250); b.close(); c.drawPath(b, fill('#dfe5ee')); c.save(); c.clipPath(b, True); c.drawRect(skia.Rect.MakeXYWH(-54, -270, 40, 530), fill('#1b2233')); c.restore()
        for d in (-1, 1):
            for y0, y1, w in ((-150, -60, 34), (150, 250, 46)): p = skia.Path(); p.moveTo(d * 50, y0); p.lineTo(d * (50 + w), y0 + 40); p.lineTo(d * (50 + w), y1); p.lineTo(d * 52, y1); p.close(); c.drawPath(p, fill('#aeb9ca'))
        if u > at(s, 1, 1) - .4: c.save(); c.translate(26, 34); c.rotate(-90); text(c, "DON'T PANIC", 0, 0, 36, fill(INK, k_(u, at(s, 1, 1) - .3)), 900); c.restore()
        c.restore()
        for d in (-1, 1): c.drawLine(x - 40, yA, x - 330, yA + d * mix(110, 12, g) * .5, pen('#4d648f', 26)); c.drawLine(x - 40, yA, x - 330, yA + d * mix(110, 12, g) * .5, pen(GOLD, 6))
        c.restore()
    m.over(f)


# ---------------------------------------------------------------- farewells: a clear evening, no symbols
def bye(s, u, m):
    t = [at(s, i) for i in range(5)]; lamps = [(m.top(i)[0], m.top(i)[1] + .14, m.top(i)[2], (.8, .5, .5)[j] * ease(u, a, a + 2.4) * (1 + .05 * math.sin(u * 2.1 + j))) for j, (i, a) in enumerate((('50450488', t[1]), ('50383739', t[3]), ('50523601', t[4])))]
    def f(c):
        for a, b, en, zh, sub, z2 in ((t[1], t[3] - .5, 'Tim Peters', '蒂姆·彼得斯', '1952 – 2026', 'The Zen of Python, Timsort  ·  《Python之禅》、Timsort'), (t[3], t[4] - .5, 'Salon', '沙龙', '1995 – 2026', 'An online magazine  ·  网络杂志'), (t[4], s.dur + 9, 'BugMeNot', '', '2003 – 2026', 'Shared logins  ·  共用的登录账号')):
            k = ramp(u, a + .3, a + 1.8) * (1 - ramp(u, b, b + .5))
            if k > 0:
                L = [(en, 150, 190, 104, CREAM, 700)] + ([(zh, 154, 258, 52, '#ffe3b8', 600)] if zh else []); y = 258 if zh else 190
                for s_, x, y_, z, h, w in L + [(sub, 154, y + 68, 42, CREAM, 700), (z2, 154, y + 118, 33, '#ffe3b8', 600)]: text(c, s_, x, y_ + 2, z, shadow(10, .75 * k), w); text(c, s_, x, y_, z, fill(h, k), w)
    m.over(f); return dict(lamps=[l for l in lamps if l[3] > 0])


# ---------------------------------------------------------------- the next forecast
def next_(s, u, m):
    m.over(lambda c: bug(c, 'Forecast', '预报', ramp(u, 1, 2), 'DEC 2026')); t = [at(s, i) for i in range(4)]; g = 1 - ramp(u, t[3] - .3, t[3] + .1)
    m.over(lambda c: date(c, 960, 330, 22, gone(u, at(s, 0, 1), t[1] - .55), 'DECEMBER', '12月'))
    for i, (a, b, kd, en, zh, q) in enumerate((('Nvidia', '英伟达', 'calm', 'Settled', '稳定', t[1]), ('The highest story', '最高的帖子', 'breeze', 'Under 4,060 points', '不到4060分', at(s, 1, 1)), ('Anthropic', 'Anthropic', 'calm', 'Not the windiest region', '不是风最大的地区', at(s, 1, 2)), ('Mathematics', '数学', 'calm', 'Nothing for a hundred years', '一百年内无事发生', t[2]))): m.over(lambda c, i=i, a=a, b=b, kd=kd, en=en, zh=zh, q=q: forecast(c, 370 + i % 2 * 620, 240 + i // 2 * 270, a, b, kd, en, zh, k_(u, q) * g))
    k = ramp(u, at(s, 3, 1) - .2, at(s, 3, 1) + .8); m.over(lambda c: umbrella(c, 960, 520, 250, k)); return dict(weather=mix(.25, 1, ease(u, t[3], t[3] + 2.5)), gloom=.55 * ease(u, t[3], t[3] + 2.5))
def end_(s, u, m):
    k = ramp(u, .7, 1.6) * (1 - ramp(u, s.dur - 1., s.dur - .1))
    def f(c):
        band(c, 280, 420, k, .72)
        for d, p, q in ((5, shadow(14, .85 * k), None), (0, fill(CREAM, k), fill(GOLD, k))): text(c, 'THE HACKER NEWS WEATHER', 960, 380 + d, 92, p, 900, .5); text(c, '黑客新闻天气预报', 960, 470 + d, 60, q or p, 900, .5); text(c, 'Data: Hacker News Search by Algolia, counted 22 December 2026', 960, 610 + d, 32, p, 600, .5); text(c, 'Sources and credits: see the film’s page  ·  数据与资料来源见影片说明', 960, 660 + d, 32, p, 600, .5)
        k2 = ramp(u, s.dur - .9, s.dur - .05); c.drawColor(col('#000000', k2))
    m.over(f)


SCENES = dict(open=open_, title=title, rules=rules, nv_letter=nv_letter, nv_argue=nv_argue, nv_back=nv_back, an_disclose=an_disclose, an_ipo=an_ipo, an_email=an_email, an_sabotage=an_sabotage, an_study=an_study, race_astra=race_astra, race_models=race_models, math_day=math_day, math_check=math_check, math_more=math_more, sec_star=sec_star, sec_rest=sec_rest, dev=dev, make=make, ship=ship, bye=bye, next=next_, end=end_)
WIDE = (0, 0, .4, 23, 42, 0)
LOOKS = dict(
    open=dict(cam=[(0, (0, 0, 2.5, 19, 30, -10)), (15, (0, 0, .8, 23, 38, 0))], weather=1., gloom=.75), title=dict(cam=[(0, WIDE), (6, (0, 0, .4, 21, 40, 3))], gloom=.6),
    rules=lambda s: dict(cam=[(0, cam('makers', 15, 44)), (at(s, 2) - 1.2, cam('makers', 15, 40)), (at(s, 2) + 1., cam('makers', 9.5, 28, -6, dx=.9, y=1.1)), (at(s, 4), cam('makers', 11, 34, 4))], weather=.55, gloom=0., focus='makers'),
    nv_letter=lambda s: dict(cam=[(3, cam('chips', 10.5, 33, 8)), (at(s, 3), cam('chips', 10, 30, 2)), (at(s, 3) + 2.5, cam('chips', 8.2, 24, -4, y=1.35))], focus='chips', gloom=.45, hole=('50467087', 1.1)), nv_argue=dict(cam=[(0, cam('chips', 9.5, 30, -8, y=1.1)), (15, cam('chips', 9, 28, -18, y=1.1))], focus='chips', gloom=.6, hole=('50467087', .9)),
    nv_back=lambda s: dict(cam=[(0, cam('chips', 9, 28, -10, y=1.2)), (at(s, 3), cam('chips', 10, 32, 6, y=1.))], focus='chips', gloom=.3, hole=('50467087', 1.2)),
    an_disclose=dict(cam=[(0, cam('anthropic', 11, 36, -6)), (13, cam('anthropic', 10, 34, 0))], focus='anthropic', gloom=.2, weather=.6), an_ipo=lambda s: dict(cam=[(0, cam('anthropic', 9.8, 30, 4, y=1.)), (at(s, 2), cam('anthropic', 9.2, 28, 0, dx=1.4, y=1.)), (at(s, 4), cam('anthropic', 8.6, 25, -6, dx=1.4, y=1.1))], focus='anthropic', gloom=.75, hole=('50562754', .75)),
    an_email=dict(cam=[(0, cam('anthropic', 9.4, 36, 4, y=.7)), (20, cam('anthropic', 9.6, 38, 14, y=.7))], focus='anthropic', weather=.35, gloom=.1, hole=('50385272', 1.)), an_sabotage=dict(cam=[(0, cam('anthropic', 9.4, 34, 8, y=.8)), (30, cam('anthropic', 10.4, 40, -4, y=.6))], focus='anthropic', weather=.8, gloom=.6, hole=('50698797', .8)), an_study=dict(cam=[(0, cam('anthropic', 9.2, 30, -4, dx=1.2)), (20, cam('anthropic', 10, 34, -10, dx=.6))], focus='anthropic', weather=.6, gloom=.35, hole=('50676390', .8)),
    race_astra=lambda s: dict(cam=[(0, cam('labs', 10, 32, -6, dx=1.2)), (at(s, 3), cam('labs', 9, 28, 2, dx=.6, y=1.1)), (at(s, 4) + 1, cam('labs', 9.6, 34, 8))], focus='labs', weather=.6, hole=('50341174', 1.)), race_models=dict(cam=[(0, (6, .6, -5, 13, 40, 0)), (26, (6, .6, -5, 12, 44, 12))], weather=.8, gloom=.15),
    math_day=lambda s: dict(cam=[(0, cam('science', 10.5, 34, 6)), (at(s, 2), cam('science', 9.4, 28, 0, y=1.15)), (at(s, 3) + 1, cam('science', 9.6, 27, -4, y=.35))], focus='science', weather=.5, hole=('50574968', 1.3)), math_check=lambda s: dict(cam=[(0, cam('science', 9.4, 30, -8, dx=1.2, y=1.)), (at(s, 3), cam('science', 9.2, 30, 6, dx=1.2, y=1.))], focus='science', weather=.5, hole=('50574968', 1.2)),
    math_more=lambda s: dict(cam=[(0, cam('science', 9.4, 30, 8, dx=1., y=1.)), (at(s, 2), cam('science', 10.4, 30, 2)), (at(s, 5) + 2, cam('science', 11, 36, -4))], focus='science', weather=.9, gloom=.4, hole=('50637220', .9)),
    sec_star=lambda s: dict(cam=[(0, cam('security', 10.6, 34, -8, dx=1.4)), (at(s, 4), cam('security', 9.4, 28, 0, dx=.8, y=1.1))], focus='security', weather=.35, hole=('50378228', 1.2)), sec_rest=lambda s: dict(cam=[(0, cam('security', 9.6, 30, 8, dx=.8, y=1.)), (at(s, 3), cam('security', 10.5, 40, 0))], focus='security', weather=.5, gloom=.15, hole=('50547374', 1.2)),
    dev=dict(cam=[(0, cam('platforms', 10, 34, -8, dx=1.1)), (34, cam('platforms', 9.4, 30, 8, dx=1.1))], focus='platforms', weather=.45, hole=('50676723', 1.2)), make=dict(cam=[(0, cam('makers', 11.5, 38, -10, dx=.8)), (30, cam('makers', 10.4, 30, 8, dx=.8))], focus='makers', weather=.12, expo=1.06, hole=('50614249', 1.5)), ship=dict(cam=[(0, cam('makers', 10.4, 27, 6, dx=1.4, y=1.3)), (17, cam('makers', 10, 24, 0, dx=1.4, y=1.4))], focus='makers', weather=.1, hole=('50500963', 1.2)),
    bye=dict(cam=[(0, cam('people', 9.4, 17, -10, dx=-1.7, y=1.35)), (34, cam('people', 8.4, 15, 2, dx=-1.7, y=1.35))], dusk=1., weather=0., expo=.92, fly=3.6, leave=1.6), next=dict(cam=[(0, (0, 0, .4, 22, 40, -6)), (24, WIDE)], dusk=0., weather=1., gloom=.55, fly=3.4), end=dict(cam=[(0, WIDE), (9, (0, 0, .4, 27, 46, 4))], weather=.8, gloom=.5))
