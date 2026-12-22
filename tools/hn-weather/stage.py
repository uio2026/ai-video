"""Helpers for an edition's scenes.py: from stage import *, then head, sign, date = studio(folder, ZH).

A scene is a function (shot, seconds into it, map). It queues cards with map.over(fn), headlines with head and the
channel's sign with sign, and may return light and weather for that frame, such as the result of strike.
"""
import json, math
from pathlib import Path
import cards
from cards import *
from steps import month_names
from weather import REGIONS
FAST = .9                                                 # seconds a card needs to arrive


def cam(place, dist=10., pitch=33., yaw=0., dx=0., dz=0., y=.85): x, z = REGIONS[place]['centre']; return (x + dx, y, z + dz, dist, pitch, yaw)
def at(s, line, cap=0): return s.lines[line]['caps'][cap]['start'] - s.start
def end(s, line): return s.lines[line]['end'] - s.start
def k_(u, a, d=FAST): return ramp(u, a, a + d)
def gone(u, a, b, d=FAST): return ramp(u, a, a + d) * (1 - ramp(u, b, b + .45))
def strike(m, u, t, x, z, seed=0, power=.8):
    """Lightning at time t: two quick flashes. Returns what the map needs for its light."""
    d = u - t
    if not 0 <= d < .7: return {}
    k = math.exp(-d * 14) + .8 * math.exp(-max(0, d - .16) * 9) * (d > .16); m.lightning(x, z, min(1, k * 1.3), seed); return dict(flash=(x, z, power * k))
def studio(folder, zh):
    """The headline, the sign and the calendar page of one edition. Its month and headlines come from stories.json."""
    d = json.loads((Path(folder) / 'stories.json').read_text('utf8')); title = {s['id']: s['title'].replace(' [pdf]', '') for s in d['stories']}; n = month_names(d['month'])
    def head(m, i, k, **o): m.label(title[i], zh[i], i, k, **o)
    def sign(m, place, a=1., en=None, zh=None): m.over(lambda c: bug(c, en or REGIONS[place]['en'], zh or REGIONS[place]['zh'], a, n['sign']), stay=True)
    def date(c, x, y, day, k, page=n['page'], page_zh=n['page_zh']): cards.date(c, x, y, day, k, page, page_zh)
    return head, sign, date
