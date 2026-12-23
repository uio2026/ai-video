"""Every note the film plays, as (start, length, pitch) in quarter notes: python notes.py checks them.

The two fugues are read from public-domain files of the Mutopia Project. The canons are typed from the public-domain score of the Musical Offering."""
import re
from pathlib import Path
HERE = Path(__file__).resolve().parent; SC = HERE / 'build/score'; STEP = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)
def midi(fn):
    """The voices of a MIDI file."""
    b = Path(fn).read_bytes(); num = lambda a, n: int.from_bytes(b[a:a + n], 'big'); div = num(12, 2); p, out = 14, []
    def vl(q):
        d = 0
        while True:
            c = b[q]; q += 1; d = d << 7 | c & 127
            if c < 128: return d, q
    for _ in range(num(10, 2)):
        q = p + 8; e = q + num(p + 4, 4); p = e; t = rs = 0; on, notes = {}, []
        while q < e:
            d, q = vl(q); t += d; s = b[q]
            if s & 128: q += 1
            else: s = rs
            if s >= 240: q += s == 255; l, q = vl(q); q += l; continue
            rs = s; k = s & 240
            if k in (192, 208): q += 1; continue
            a, v = b[q], b[q + 1]; q += 2
            if k == 144 and v: on.setdefault(a, []).append(t)
            elif k in (128, 144) and on.get(a): st = on[a].pop(0); notes.append((st / div, (t - st) / div, a))
        if notes: out.append(sorted(notes))
    return out
def lily(src, name, start=60, upto=400):
    """One voice of a LilyPond file written with \\relative; enough of the language for the pages that are used."""
    body = src[re.search(rf'^{name}\s*=', src, re.M).end():]; m = re.search(r"\\relative\s+([a-g](?:es|is|s)?[',]*)\s*\{", body); prev = pitch(m[1]); body = body[m.end():]; body = re.sub(r'%.*', '', body); t, dur, out, tie = 0., 1., [], False
    for tok in re.findall(r"\\rest|\\times|\\[a-zA-Z]+|[a-g](?:eses|isis|es|is|s)?!?[',]*\d*\.*|r\d*\.*|(?<![a-z])s\d*(?![a-z])|~|\}", body):
        if t >= upto or tok in ('}', '\\times'): break
        if tok == '~': tie = True; continue
        if tok == '\\rest': out.pop(); continue
        if tok[0] == '\\': continue
        d = re.search(r'(\d+)(\.*)', tok)
        if d: dur = 4 / int(d[1]) * (2 - .5 ** len(d[2]))
        if tok[0] not in 'rs':
            p = near(tok, prev); prev = p
            if tie and out and out[-1][2] == p[0]: out[-1] = (out[-1][0], out[-1][1] + dur, p[0])
            else: out.append((t, dur, p[0]))
        tie = False; t += dur
    return out
def pitch(tok): m = re.match(r"([a-g])(eses|isis|es|is|s)?!?([',]*)", tok); a = {None: 0, 'es': -1, 's': -1, 'is': 1, 'eses': -2, 'isis': 2}[m[2]]; o = m[3].count("'") - m[3].count(','); return 48 + STEP[m[1]] + a + 12 * o, 'cdefgab'.index(m[1]) + 7 * o
def near(tok, prev):
    """Relative octaves: the closest letter, then as many octaves as there are marks."""
    m = re.match(r"([a-g])(eses|isis|es|is|s)?!?([',]*)", tok); l = 'cdefgab'.index(m[1]); o = round((prev[1] - l) / 7 + 1e-9) if abs((prev[1] - l) % 7 - 3.5) > .6 else None; best = min((l + 7 * k for k in range(-4, 6)), key=lambda x: abs(x - prev[1])) + 7 * (m[3].count("'") - m[3].count(',')); a = {None: 0, 'es': -1, 's': -1, 'is': 1, 'eses': -2, 'isis': 2}[m[2]]; return 48 + STEP[m[1]] + a + 12 * (best // 7), best
def seq(s, t=0.):
    """'C4:2 r:1 ...' with lengths in quarter notes; a tie is written as one long note."""
    out = []; N = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
    for tok in s.split():
        n, d = tok.split(':'); d = float(d)
        if n != 'r': out.append((t, d, 12 * (int(n[-1]) + 1) + N[n[0]] + n.count('#') - n[1:].count('b')))
        t += d
    return out
THEME = seq('C4:2 Eb4:2 G4:2 Ab4:2 B3:2 r:1 G4:3 F#4:2 F4:2 E4:2 Eb4:3 D4:1 Db4:1 C4:1 B3:1 A3:.5 G3:.5 C4:1 F4:1 Eb4:2 D4:2 C4:4')
THEME[5:8] = [(11., 1., 67), (12., 2., 66), (14., 2., 65)]; THEME = [n for n in THEME[:8]] + [(16., 2., 64), (18., 3., 63), (21., 1., 62), (22., 1., 61), (23., 1., 60), (24., 1., 59), (25., .5, 57), (25.5, .5, 55), (26., 1., 60), (27., 1., 65), (28., 2., 63), (30., 2., 62), (32., 4., 60)]
CRAB = seq('C4:2 Eb4:2 G4:2 Ab4:2 B3:2 r:1 G4:2 F#4:2 F4:2 E4:2 Eb4:2 D4:1 Db4:1 C4:1 B3:1 G3:1 C4:1 F4:1 Eb4:2 D4:2 C4:2 Eb4:2 G4:.5 F4:.5 G4:.5 C5:.5 G4:.5 Eb4:.5 D4:.5 Eb4:.5 F4:.5 G4:.5 A4:.5 B4:.5 C5:.5 Eb4:.5 F4:.5 G4:.5 Ab4:.5 D4:.5 Eb4:.5 F4:.5 G4:.5 F4:.5 Eb4:.5 D4:.5 Eb4:.5 F4:.5 G4:.5 Ab4:.5 Bb4:.5 Ab4:.5 G4:.5 F4:.5 G4:.5 Ab4:.5 Bb4:.5 C5:.5 Db5:.5 Bb4:.5 Ab4:.5 G4:.5 A4:.5 B4:.5 C5:.5 D5:.5 Eb5:.5 C5:.5 B4:.5 A4:.5 B4:.5 C5:.5 D5:.5 Eb5:.5 F5:.5 D5:.5 G4:.5 D5:.5 C5:.5 D5:.5 Eb5:.5 F5:.5 Eb5:.5 D5:.5 C5:.5 B4:.5 C5:1 G4:1 Eb4:1 C4:1')
back = lambda v, L: sorted((round(L - t - d, 4), d, p) for t, d, p in v); up = lambda v, k, t=0.: [(a + t, d, p + k) for a, d, p in v]
RISE_TOP = seq('C4:1.5 D4:.5 Eb4:.5 E4:.5 F4:.5 F#4:.5 G4:2 Ab4:1.25 F4:.25 Db4:.25 C4:.25 B3:1 r:2 G4:2 F#4:2 F4:2 E4:2 Eb4:2 D4:1.5 C#4:.5 Bb3:.5 A3:.5 D4:1 r:2 G4:2 F4:1 E4:2')
q4 = lambda s: ' '.join(f'{n}:{int(d) / 4}' for n, d in (x.split(':') for x in s.split()))
RISE_LEAD = seq(q4('F3:1 C3:1 Eb3:1 G3:1 C4:8 Bb3:2 A3:2 Bb3:5 E3:1 D3:1 E3:1 F3:1 C3:1 F3:1 G3:1 Ab3:6 Ab3:2 G3:2 F3:2 Eb3:5 F3:1 Eb3:1 D3:1 C3:2 C#3:2 D3:4 r:2 Eb3:2 D3:2 C3:2 B2:2 C3:1 B2:1 C3:1 D3:1 C3:1 Bb2:1 A2:1 G2:1 A2:1 Bb2:1 C3:1 A2:1 Bb2:1 C3:1 D3:2 C4:4 Bb3:1 A3:1 Bb3:2 G3:2 E3:2 A3:1 G3:1 F#3:2 G3:1 A3:1 Bb3:2 C#3:2 D3:4 r:4 r:2 D3:3 F3:1 E3:1 D3:1 C#3:1 D3:1 E3:1 F3:1 G3:1 Bb3:1 A3:1 G3:1'))
def rise(turns):
    """The canon that climbs: each turn of eight bars begins where the last one stopped, a whole tone higher."""
    top = [n for k in range(turns) for n in up(RISE_TOP, 2 * k, 32 * k)]; lead = [n for k in range(turns) for n in (up(RISE_LEAD, 2 * k, 32 * k)[0 if k else 1:])]; follow = [(t + 4, d, p + 7) for t, d, p in lead if t + 4 < 32 * turns]; return [top, follow, lead]
def fugue3(): s = (SC / 'ricercare.ly').read_text('utf8'); return [lily(s, v, upto=148) for v in ('soprano', 'alto', 'bass')]
def fugue6(): return midi(SC / 'ricercare6.mid')
if __name__ == '__main__':
    name = lambda p: 'C C# D Eb E F F# G Ab A Bb B'.split()[p % 12] + str(p // 12 - 1); show = lambda v, n=16: ' '.join(f'{name(p)}@{t:g}' for t, d, p in v[:n])
    assert abs(CRAB[-1][0] + CRAB[-1][1] - 72) < 1e-6, CRAB[-1]; assert back(back(CRAB, 72), 72) == CRAB; assert RISE_TOP[-1][0] + RISE_TOP[-1][1] == 32 == RISE_LEAD[-1][0] + RISE_LEAD[-1][1], (RISE_TOP[-1], RISE_LEAD[-1])
    ends = lambda v: v[-1][2]; print('crab: 18 bars, forwards and backwards the same length')
    def sour(vs, step=.5):      # how often two voices strike a harsh interval on a beat that lasts
        bad = n = 0
        for k in range(int(max(v[-1][0] for v in vs) / step)):
            on = [next((p for t, d, p in v if t <= k * step < t + d), None) for v in vs]; on = [p for p in on if p is not None]
            for i in range(len(on)):
                for j in range(i): n += 1; bad += (on[i] - on[j]) % 12 in (1, 11)
        return bad / max(n, 1)
    print('share of semitone clashes: crab', round(sour([CRAB, back(CRAB, 72)]), 3), '| the same page against itself, not turned round', round(sour([CRAB, up(CRAB, 0, 8)]), 3), '| rising canon', round(sour(rise(2)), 3))
    for v in fugue3(): print(len(v), show(v))
    F = fugue3(); u = {(n[0], n[2]) for v in midi(SC / 'ricercare.mid') for n in v if n[0] < 147}; mine = {(a, p) for v in F for a, _, p in v if a < 147}; print('notes in the MIDI file but not in the voices', sorted(u - mine)[:8], 'and the other way round', sorted(mine - u)[:8]); print('fugue 3: clashes', round(sour([[n for n in v if n[0] < 120] for v in F]), 3))
    for i, v in enumerate(fugue6()): print(i + 1, len(v), show(v, 9))
