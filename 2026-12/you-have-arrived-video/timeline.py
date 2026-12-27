"""When everything happens. A shot is a list of pauses (seconds) and lines; the recorded lines set the lengths."""
import json, pathlib
from script import BY
HERE = pathlib.Path(__file__).resolve().parent
FPS = 24

# A number is a pause. A name is a line. '&name' is spoken together with the line before it.
SHOTS = [
    # 1 the hall
    ('open', [2.6, 'pa', 2.4]), ('bench', [1.3, 'prac1', 1.5, 'prac2', 1.5, 'prac3', .8, 'ready', 1.0]), ('walk', [3.4]),
    ('booth', [.7, 'where', .5, 'moon', .4, 'lovely', 1.0]), ('watch', [3.6]), ('flash', [2.7, 'arr1', .1]), ('burst', [.55, 'birthd', 1.5]),
    ('same', [2.3, 'isnt', .9, 'nosir', 1.1]), ('window', [3.0]), ('counter', [1.3, 'said', .55, 'youhave', .4]), ('crt1', [5.6]),
    ('me', [.5, 'thatsme', .7, 'yessir', 1.2, 'whoami', .8]), ('book', [3.9, 'receipt', 1.5]), ('title', [4.2]),
    # 2 how it works
    ('how', [2.2, 'how1', .5, 'how2', .7, 'how3', .8, 'how4', 1.9, 'how5', 1.7]),
    # 3 the form
    ('gone', [.9, 'gone', .8]), ('tidies', [.7, 'tidies', 1.0]), ('terms', [.3, 'terms', .8]), ('sign', [.9, 'sign', 1.1]),
    ('again', [.6, 'again', .6, 'icould', 1.0, 'home', .7, 'tooth', 1.8]), ('crt2', [2.4, 'tall', .6, 'gravity', 1.3]), ('blow', [4.4]),
    ('wish', [1.0, 'wish', 1.0, 'nosound', 1.3]), ('read', [5.6]), ('nosign', [.8, 'sign2', .8, 'once', 1.3]),
    # 4 the staff
    ('flip', [4.6]), ('lean', [.9, 'seaside', 1.0]), ('card', [1.0, 'thirty', 1.3]), ('back', [2.6, 'polite', 1.1]), ('door', [3.6]), ('staff', [1.4, 'evening', 1.0, 'getstaff', 1.2]),
    ('lob', [1.6, 'fancy', 1.6]), ('lamps', [.8, 'lamps', 2.4]), ('million', [1.8, 'million', .9]), ('drawer', [3.6]), ('warm', [1.4, 'warm', 1.3, 'whyme', .7]), ('pract', [1.1, 'pract', 2.2]),
    # 5 the weekend
    ('jacket', [3.8]), ('ladder', [4.2]), ('vegas', [.35, 'arr2', .35, 'vegas', 1.0]), ('sauna', [.35, 'arr3', .35, 'sauna', 1.0]), ('church', [.35, 'arr4', .35, 'church', 1.0]), ('band', [7.2]),
    # 6 Sunday
    ('sunday', [4.6, 'arr5', .2]), ('cakein', [3.9, 'taller', .5, 'gravity2', 1.0]), ('mirror', [1.7, 'how_a', '&how_b', 1.1, 'trip', .5, 'nothing', .5]), ('glance', [2.4]),
    ('reads', [.5, 'reads', .7, 'allof', .5, 'page41', .7]), ('slice', [.6, 'slice', 2.3]), ('wish2', [.6, 'wish2', .8, 'two', 2.4]), ('which', [.4, 'which', .2, 'yes2', 1.2]),
    ('turn', [.5, 'turn', 1.7, 'ferry', .6, 'three', .6, 'takesme', 1.6]), ('oh', [2.3, 'oh', 1.0]), ('leave', [5.2]),
    # 7 the cake
    ('eat', [1.7, 'good', .9, 'taller2', 1.5, 'myturn', .6, 'atwhat', .7, 'theSea', 2.2]), ('lisbon', [.9, 'arr6', .3, 'lisbon', 1.0]), ('cake', [2.6, 'cake', 4.2]),
    # 8 a year later
    ('desk', [5.4]), ('sand', [4.4]), ('sea', [11.0]), ('ferry', [6.6]), ('dock', [3.4, 'ages', .9]), ('iknow', [1.0, 'iknow', 1.2]), ('hug', [7.4]),
    ('credits', [12.0]), ('sting', [.6, 'arr7', 1.9, 'evening2', 2.0]),
]


def voices():
    f = HERE / 'build/voice/lines.json'; return json.loads(f.read_text()) if f.exists() else {}


def length(i, V):
    return V[i]['dur'] if i in V else .30 + .33 * len(BY[i]['say'].split()) + .25 * BY[i]['en'].count('|')


def build():
    V = voices(); t = 0.; shots, lines, order = {}, {}, []
    for sid, items in SHOTS:
        t0 = t; last = t
        for x in items:
            if isinstance(x, (int, float)): t += x
            elif x.startswith('&'): lines[x[1:]] = (last, last + length(x[1:], V), sid); t = max(t, lines[x[1:]][1])
            else: last = t; t += length(x, V); lines[x] = (last, t, sid)
        t = t0 + max(round((t - t0) * FPS), 1) / FPS; shots[sid] = (t0, t); order.append(sid)
    return dict(shots=shots, lines=lines, order=order, dur=t, V=V)


T = build()


def cues(i):
    """Captions of a line with their times: [(start, end, English, Chinese)]."""
    from script import captions
    a, b, _ = T['lines'][i]; c = captions(i); v = T['V'].get(i, {}).get('cuts')
    if not v or len(v) != len(c) - 1: n = [len(e) for e, _ in c]; v = [sum(n[:k + 1]) / sum(n) * (b - a) for k in range(len(n) - 1)]
    e = [0, *v, b - a]; return [(a + e[k], a + e[k + 1], *c[k]) for k in range(len(c))]


if __name__ == '__main__':
    for s in T['order']: a, b = T['shots'][s]; print(f'{int(a // 60)}:{a % 60:05.2f}  {b - a:5.2f}  {s}')
    print('length', f"{int(T['dur'] // 60)}:{T['dur'] % 60:05.2f}", 'recorded' if T['V'] else 'estimated')
