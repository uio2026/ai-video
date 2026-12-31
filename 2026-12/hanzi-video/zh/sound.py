"""The original's score and effects, laid to the Mandarin narration, with a few notes for the cat."""
import os, shutil
import edition as E, score
from score import M, clack, note, whoosh
score.HERE = E.HERE
_compose, _effects = score.compose, score.effects


def compose():
    _compose(); S = {s.id: s for s in M.shots()}; m, v = S['machine'], S['voice']
    def mew(t, ins, v_): note(t, ins, 'B4', v_ - 10, .10); note(t + .09, ins, 'E5', v_, .32); note(t + .40, ins, 'B4', v_ - 14, .22)
    t = m.start + m.cap(2, 3) + .5
    while t < m.start + m.line(3)[0] - .7: mew(t, 'fiddle', 62); t += 1.15                       # the cat says its name
    t = v.start + v.cap(1, 1) + .45
    while t < v.start + v.line(2)[0] - .8: mew(t, 'flute', 60); t += .95                         # and here somebody says it for the cat
def effects(total):
    buf = _effects(total); S = {s.id: s for s in M.shots()}
    def put(t, x, g): i = int(t * score.SR); n = min(len(x), len(buf) - i); buf[i:i + n] += g * x[:n, None] * .707
    y, m = S['typing'], S['machine']; put(y.start + y.cap(1, 0) + 1.70, clack(), .4)             # the third key
    put(m.start + m.cap(3, 1) + .6, whoosh(.5), .35); return buf                                 # the cat has heard it
score.compose, score.effects = compose, effects


if __name__ == '__main__':
    f = E.HERE / 'build/sf/MuseScore_General.sf3'
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True); src = E.HERE.parent / 'build/sf' / f.name
        try: os.link(src, f)
        except OSError: shutil.copy(src, f)
    score.main()
