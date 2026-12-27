"""What only this film can check: the joke, the numbers, and when somebody laughs."""
import re
import numpy as np, soundfile as sf
from cues import timeline
from scenes import YELL
from script import SHOTS
HOLD = 3      # drawn twelve times a second
T = timeline()['by']; D = timeline()['duration']
def c_(k, l, c=0, d=0.): return T[k].start + T[k].c(l, c) + d
CUTS = [t for t in (c_('count', 1, 0, -.3), c_('count', 1, 1, -.3), c_('count', 2, 0, -.3), c_('rat', 1, 0, -.3), *(c_('theories', i, 0, -.3) for i in (1, 3, 5, 7, 9)), *(c_('theories', i, 0, -.1) for i in (2, 4, 6, 8)), c_('tape', 1, 0), c_('tape', 2, 0, -.3), T['again'].start + YELL(T['again']))] + [T[k].start + q for k in T if k not in ('joke', 'again') for q in (.10, .30, .45)]      # a new napkin is pushed in, twelve pictures a second
SAID = {k: [l[0] for l in L] for k, _, L, _ in SHOTS}
def joke():
    """The same joke three times and once backwards, and the last time it isn't he who says the end of it."""
    n = [k for k, L in SAID.items() for l in L if 'A man goes to the doctor' in l]; assert n == ['joke', 'tape', 'again'], n; assert 'Next, please' in SAID['joke'][0] and 'Next, please' in SAID['tape'][0] and not any('Next' in l for l in SAID['again']); assert 'A doctor goes to a man' in SAID['lose'][0]; s = T['again']; assert s.e(0) < YELL(s) < s.c(1) - 2.5; return f'joke: told three times, once backwards; the last "Next!" comes from the room, {YELL(s) - s.e(0):.2f} s after he stops, and has {s.c(1) - YELL(s):.1f} s to itself'
def numbers():
    """What is said is what is drawn, and what the sources say."""
    src = open('scenes.py', encoding='utf8').read(); a = ' '.join(l for L in SAID.values() for l in L); assert all(x in a for x in ('1,200 laughs', 'one in five', 'thirty times', '2019', 'forty really bad jokes', 'four good theories')); assert "for i in range(40)" in src and "'40 ×'" in src and "'30 ×'" in src and "'+46 %'" in src; return 'numbers: 1,200 laughs, one in five, 46 %, thirty times, forty jokes: said and drawn alike'
def laughs():
    """The tape laughs in "tape" and the room in "again"; in the first shot there is only a cough."""
    a, sr = sf.read('build/mix.wav'); a = a.mean(1); e = lambda t, d: 20 * np.log10(np.sqrt((a[int(t * sr):int((t + d) * sr)] ** 2).mean()) + 1e-9); first = e(T['joke'].start + T['joke'].e(0) + 1.4, .8); tape_ = e(T['tape'].start + T['tape'].e(0) + .3, .8); y = T['again'].start + YELL(T['again']); room = e(y + .6, 1.2); hush = e(y - .3, .25); assert tape_ > first + 8 and room > first + 10 and room > hush + 8, (first, tape_, room, hush); return f'laughs: silence after the first telling {first:.0f} dB, tape {tape_:.0f} dB, hush {hush:.0f} dB, room {room:.0f} dB'
EXTRA = dict(joke=joke, numbers=numbers, laughs=laughs)
