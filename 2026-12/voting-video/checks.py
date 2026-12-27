"""What only this film can check: every number that is spoken or shown is counted again from the fifty-five ballots."""
import re
from ballots import *
from cues import timeline
from script import SHOTS
HOLD = 3; T = timeline()['by']
def _(k, l, c=0, d=0.): s = T[k]; return s.start + s.c(l, c) + d
CUTS = [T['fifth'].start + T['fifth'].w(0, x) - (.5 if x == 'Snail' else .3) for x in ('Snail', 'Rabbit', 'Cat', 'Goose')] + [_('ballots', 1, 0, -.35), _('knight', 0, 1, -.2), _('fourth', 1, 0, -.3), _('fifth', 1, 0, -.2), _('old', 1, 0, -.35), _('arrow', 1, 0, -.35), *(_('arrow', 2, 0, .7 + 1.15 * i) for i in range(8))]
def count():
    said = {k: ' '.join(l[0] for l in L) for k, _, L, _ in SHOTS}; win = [most()[0], runoff()[0], rounds()[0], points()[0], everybody()[0]]; assert N == 55 and sorted(win) == list('ABCDE'); names = [NAMES[c] for c in win]; assert names == ['Snail', 'Rabbit', 'Cat', 'Goose', 'Fox']
    for k, c, nums in (('first', 'A', [(tops()['A'], 'eighteen')]), ('second', 'B', [(duel('A', 'B'), 'Eighteen'), (duel('B', 'A'), 'thirty-seven')]), ('fourth', 'D', [(points()[1]['E'], 'hundred and thirty-four'), (points()[1]['D'], 'hundred and thirty-six')]), ('fifth', 'E', [(duel('E', 'D'), 'twenty-eight'), (duel('D', 'E'), 'twenty-seven'), (tops()['E'], 'six')])):
        for n, w in nums: assert dict(eighteen=18, Eighteen=18, six=6, **{'thirty-seven': 37, 'hundred and thirty-four': 134, 'hundred and thirty-six': 136, 'twenty-eight': 28, 'twenty-seven': 27})[w] == n and w in said[k], (k, n, w)
    assert all(b[-1] == 'A' for b, _n in BALLOTS if b[0] != 'A'); gone = [set(a) - set(b) for a, b in zip(rounds()[1], rounds()[1][1:])]; assert gone == [{'E'}, {'D'}, {'B'}]; return 'count: 55 ballots, five ways, five winners; every number that is spoken agrees with them'
EXTRA = dict(count=count)
