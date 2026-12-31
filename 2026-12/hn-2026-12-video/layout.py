"""The calendar: twelve doors on a card of 64 by 36 centimetres, each as big as the votes of its stories.

stories.json is the month as it was counted, doors.json says behind which door a story with 200 or more points belongs. python layout.py prints the doors.
"""
import json
from functools import lru_cache
from pathlib import Path
HERE = Path(__file__).resolve().parent
CW, CH, EDGE, GAP = 64., 36., 1.5, .62
# id, number, English, Chinese, colour of the card, colour of the tray behind the door
DOORS = [('locks', 1, 'Locks', '锁', '#2b57d6', '#16329a'), ('claude', 2, 'Claude', 'Claude', '#f489ae', '#c9406f'), ('open', 3, 'Open models', '开放模型', '#8bd8b4', '#2f9a72'), ('labs', 4, 'The other labs', '其他实验室', '#ffc93a', '#e29a06'),
         ('science', 5, 'Science', '科学', '#b8a4f0', '#7458c8'), ('breakins', 6, 'Break-ins', '入侵', '#ff7b32', '#c94a0c'), ('watch', 7, 'Who is watching', '谁在看', '#13877f', '#0a5551'), ('web', 8, 'The web', '互联网', '#8ac6f2', '#3f86c4'),
         ('world', 9, 'The world', '世界', '#666d7c', '#3a3f4b'), ('people', 10, 'People', '人们', '#ffb18c', '#dc7446'), ('farewell', 11, 'Farewells', '告别', '#e8e5ee', '#aaa4ba'), ('made', 12, 'Made', '做出来的', '#df323c', '#9c1420'),
         ('last', 0, '', '', '#f7f4ef', '#b5541c')]                       # a small door without a number, in the white edge; it has no votes and belongs to nobody
NUM = {d[0]: i for i, d in enumerate(DOORS)}
@lru_cache(1)
def votes():
    S = {s['id']: s for s in json.loads((HERE / 'stories.json').read_text('utf8'))['stories']}; D = json.loads((HERE / 'doors.json').read_text('utf8')); o = {d[0]: [0, 0, 0] for d in DOORS[:12]}
    assert set(D) == {i for i, s in S.items() if s['points'] >= 200}
    for i, k in D.items(): o[k][0] += 1; o[k][1] += S[i]['points']; o[k][2] += S[i]['comments']
    return o
# Columns, inside them rows, inside those columns again. Only the order is chosen; every size follows from the votes.
PLAN = (('claude', ('locks', ('science', 'farewell'))), ('open', 'labs', 'world'), ('made', ('web', 'breakins')), ('people', 'watch'))
@lru_cache(1)
def rects():
    """(x0, y0, x1, y1) of each door, y upwards, the middle of the card at 0, 0."""
    V = {k: v[1] for k, v in votes().items()}; size = lambda q: V[q] if isinstance(q, str) else sum(size(x) for x in q); W, H = CW - 2 * EDGE + GAP, CH - 2 * EDGE + GAP; o = {}
    def cut(q, x0, y0, x1, y1, across):
        if isinstance(q, str): o[q] = (x0 + GAP / 2, y0 + GAP / 2, x1 - GAP / 2, y1 - GAP / 2); return
        a = 0.
        for c in q:
            b = a + size(c) / size(q); cut(c, *((x0 + (x1 - x0) * a, y0, x0 + (x1 - x0) * b, y1) if across else (x0, y1 - (y1 - y0) * b, x1, y1 - (y1 - y0) * a)), not across); a = b
    cut(PLAN, -W / 2, -H / 2, W / 2, H / 2, True); o['last'] = (CW / 2 - 1.24, -6.4, CW / 2 - .30, -4.52); return o
if __name__ == '__main__':
    for d in DOORS[:12]: r = rects()[d[0]]; v = votes()[d[0]]; print(f'{d[1]:3} {d[0]:9}{v[0]:4} stories{v[1]:7} votes{v[2]:7} comments   {r[2] - r[0]:5.1f} x {r[3] - r[1]:5.1f}   {(r[2] - r[0] + GAP) * (r[3] - r[1] + GAP) / v[1] * 1000:.3f}')
