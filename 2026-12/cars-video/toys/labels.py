"""Printed plates and signs. python toys/labels.py draws them all into build/print. Every label is (style, [lines]).

A line starting with a size, as in '90|text', is set in that size.
"""
import json, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1])]
from print import *

INK = {'red': ('#b8322a', '#f6ecd2'), 'cream': ('#f6ecd2', '#2b2622'), 'blue': ('#234f73', '#f6ecd2'), 'green': ('#2f5f4a', '#f6ecd2'), 'yellow': ('#e9bd3b', '#2b2622'), 'black': ('#1d1b1a', '#f0dfae'), 'white': ('#f7f7f3', '#24323b'), 'night': ('#101a22', '#7fd4f5')}
LABELS = {
 'waiting': ('cream', (900, 420), ['150|IS IT TIME?', '120|到时候了吗？']), 'notyet': ('red', (900, 420), ['170|NOT YET', '130|还没有']),
 'steam': ('blue', (900, 330), ['130|STEAM', '150|1,681']), 'electric': ('green', (900, 330), ['130|ELECTRIC', '150|1,575']), 'petrol': ('red', (900, 330), ['130|PETROL', '150|936']),
 'forsale': ('red', (900, 420), ['150|FOR SALE', '110|出售']), 'pharmacy': ('green', (1500, 330), ['170|STADT-APOTHEKE']), 'patent': ('cream', (900, 1200), ['90|PATENT', '56|No. 549,160', '46|ROAD ENGINE', ' ', '46|G. B. SELDEN', '46|filed 1879 · granted 1895', ' ', '60|“THE CAR”']),
 'saved': ('cream', (700, 420), ['90|SAVINGS', '90|DRINK', '90|BEDS']), 'last': ('yellow', (1000, 330), ['130|LAST YEAR', '100|去年']), 'new': ('red', (1000, 330), ['150|NEW!', '100|新款']),
 'p_chev': ('cream', (900, 260), ['110|CHEVROLET']), 'p_pont': ('cream', (900, 260), ['110|PONTIAC']), 'p_olds': ('cream', (900, 260), ['100|OLDSMOBILE']), 'p_buick': ('cream', (900, 260), ['110|BUICK']), 'p_cad': ('cream', (900, 260), ['110|CADILLAC']),
 'instal': ('cream', (900, 1000), ['100|MONTHLY', '100|PAYMENT', ' ', '260|12']), 'v1929': ('cream', (1000, 330), ['130|1929', '120|5.3 million']), 'v1932': ('red', (1000, 330), ['130|1932', '120|1.3 million']), 'n253': ('cream', (900, 330), ['110|1908', '150|253']), 'n44': ('red', (900, 330), ['110|1929', '150|44']),
 'dime': ('white', (700, 700), ['330|10¢']), 'freegift': ('red', (900, 420), ['130|TAKE ME', '100|免费送']), 'counter_t': ('black', (1300, 260), ['150|15,007,033']), 'counter_b': ('green', (1300, 260), ['150|15,007,034']), 'thinksmall': ('white', (900, 300), ['110|Think small.']),
 'whale': ('blue', (1500, 330), ['120|THE INTELLIGENT WHALE', '90|聪明的鲸鱼']), 'turtle': ('green', (1500, 330), ['120|UTOPIAN TURTLETOP', '90|乌托邦龟壳']), 'mongoose': ('red', (1500, 330), ['120|MONGOOSE CIVIQUE', '90|猫鼬市民']), 'edselname': ('cream', (1500, 330), ['150|EDSEL', '90|埃德塞尔']),
 'kanban': ('white', (560, 420), ['120|KANBAN', '170|看板']), 'andon_ok': ('green', (420, 420), ['190|OK']), 'andon_stop': ('red', (420, 420), ['150|STOP']), 's36': ('black', (900, 330), ['170|36 s']), 'imp70': ('cream', (1000, 330), ['120|1970', '120|381,338']), 'imp80': ('red', (1000, 330), ['120|1980', '110|1,990,000']),
 'italy': ('green', (900, 330), ['130|DRAWN IN ITALY', '90|意大利设计']), 'england': ('blue', (900, 330), ['120|BUILT BY AN', '110|ENGLISHMAN']), 'japan_e': ('red', (900, 330), ['120|ENGINE:', '110|JAPAN']), 'equals': ('cream', (1300, 330), ['140|A MERGER OF EQUALS', '90|对等合并']), 'truck': ('yellow', (900, 330), ['140|TRUCK', '100|卡车']), 'lakh': ('yellow', (1000, 330), ['130|₹100,000']),
 'help': ('cream', (900, 420), ['170|HELP', '120|求援']), 'test': ('white', (1000, 420), ['130|TEST', '110|检测中']), 'road': ('green', (1000, 420), ['130|ROAD', '110|路上']), 'chip': ('night', (420, 420), ['90|1 cm']), 'case': ('white', (1100, 330), ['130|JUST IN CASE', '100|以防万一']),
 'c_world': ('green', (900, 420), ['100|WORLD 2026', '190|29']), 'c_china': ('red', (900, 420), ['100|CHINA 2026', '190|60']), 'c_1900': ('cream', (900, 420), ['100|U.S.A. 1900', '190|38']), 'overtake': ('yellow', (1000, 330), ['120|CATCH UP', '100|追赶']), 'goround': ('blue', (1000, 330), ['120|GO ROUND', '100|绕过去']),
 'plant9': ('cream', (700, 330), ['190|No. 9']), 'plant4': ('red', (700, 330), ['190|No. 4']), 'smoglabel': ('cream', (420, 260), ['110|AIR']), 'plus': ('white', (420, 260), ['120|3.6 V']),
 'comment': ('cream', (1000, 420), ['130|NO COMMENT', '110|无可奉告']), 'thanks': ('cream', (1700, 560), ['110|This video was created by', '150|Uio and Claude', '110|Thanks for watching!']), 'later': ('cream', (1000, 420), ['130|WAIT AND SEE', '110|再等等看'])}


def han(s): return any('\u4e00' <= c <= '\u9fff' for c in s)
def plate(key, style, size, lines, face='Oswald', wght=600):
    bg, ink = INK[style]; w, h = size; s = skia.Surface(w, h); cv = s.getCanvas(); cv.clear(col(bg)); cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P(0, 0), P(0, h)], [col(shade(bg, 1.08)), col(shade(bg, .92))])))
    b = min(w, h) * .055; cv.drawRoundRect(R.MakeXYWH(b, b, w - 2 * b, h - 2 * b), b, b, line(ink, b * .28)); [cv.drawCircle(x, y, b * .34, fill(shade(ink, .8))) for x in (b * 2.1, w - b * 2.1) for y in (b * 2.1, h - b * 2.1)]
    L = [(float(l.split('|')[0]), l.split('|')[1]) if '|' in l else (40., l) for l in lines]; gap = 1.24; k = min(1, (h - 4 * b) / sum(z * gap for z, _ in L)); L = [(z * k, t) for z, t in L]; total = sum(z * gap for z, _ in L); y = (h - total) / 2
    for z, t in L:
        f = font('NotoSansSC', z, 700) if han(t) else font('LibreFranklin' if '₹' in t or '¢' in t else face, z, wght); m = f.measureText(t); lim = w - 4 * b
        if m > lim: f = skia.Font(f.getTypeface(), z * lim / m)
        text(cv, t, w / 2, y + z * 1.0, f, fill(ink)); y += z * gap
    save(s, 'L_' + key)


SIGN = {'01': 'red', '02': 'green', '03': 'black', '04': 'blue', '05': 'cream', '06': 'blue', '07': 'black', '08': 'yellow', '09': 'red', '10': 'cream', '11': 'white', '12': 'green', '13': 'black', '14': 'white'}
def sign(num, title, zh, years):
    """The enamel sign that opens a chapter."""
    bg, ink = INK[SIGN[num]]; w, h = 2000, 900; s = skia.Surface(w, h); cv = s.getCanvas(); cv.clear(col(bg)); cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P(0, 0), P(0, h)], [col(shade(bg, 1.1)), col(shade(bg, .9))])))
    cv.drawRoundRect(R.MakeXYWH(34, 34, w - 68, h - 68), 46, 46, line(ink, 12)); cv.drawRoundRect(R.MakeXYWH(58, 58, w - 116, h - 116), 32, 32, line(ink, 4)); [cv.drawCircle(x, y, 17, fill(shade(ink, .8))) for x in (100, w - 100) for y in (100, h - 100)]
    text(cv, f'CHAPTER {int(num)}', w / 2, 190, font('Oswald', 84, 500), fill(ink), gap=16); f = font('AlfaSlabOne', 230); m = f.measureText(title); f = skia.Font(f.getTypeface(), min(230, 230 * 1720 / m)); text(cv, title, w / 2, 450, f, fill(ink))
    text(cv, zh, w / 2, 625, font('NotoSansSC', 128, 800), fill(ink), gap=22); text(cv, years, w / 2, 770, font('Oswald', 88, 500), fill(ink), gap=8); save(s, 'sign_' + num)
def title():
    w, h = 2600, 1000; bg, ink = '#b8322a', '#f6ecd2'; s = skia.Surface(w, h); cv = s.getCanvas(); cv.clear(col(bg)); cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P(0, 0), P(0, h)], [col(shade(bg, 1.12)), col(shade(bg, .86))])))
    cv.drawRoundRect(R.MakeXYWH(36, 36, w - 72, h - 72), 54, 54, line(ink, 14)); cv.drawRoundRect(R.MakeXYWH(66, 66, w - 132, h - 132), 38, 38, line('#e9bd3b', 5)); f = font('AlfaSlabOne', 330)
    for t, y in (("DON'T STOP", 370), ('THE LINE', 690)): t = t.replace("'", '’'); g = skia.Font(f.getTypeface(), 330 if y < 400 else 330); cv.drawString(t, w / 2 - g.measureText(t) / 2 + 9, y + 9, g, fill(shade(bg, .55))); text(cv, t, w / 2, y, g, fill(ink))
    text(cv, '别停线', w / 2, 890, font('NotoSansSC', 170, 900), fill('#e9bd3b'), gap=60); save(s, 'title')


if __name__ == '__main__':
    from script import load
    for k, (st, size, lines) in LABELS.items(): plate(k, st, size, lines)
    for c, t, z, y, _ in load():
        if c != '00': sign(c, t, z, y)
    title(); print(len(LABELS), 'labels')
