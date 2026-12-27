"""The election: fifty-five ballots after Joseph Malkevitch, and five honest ways to count them. python ballots.py counts them all."""
NAMES = dict(A='Snail', B='Rabbit', C='Cat', D='Goose', E='Fox'); ZH = dict(A='蜗牛', B='兔子', C='猫', D='鹅', E='狐狸')
BALLOTS = [('ADECB', 18), ('BEDCA', 12), ('CBEDA', 10), ('DCEBA', 9), ('EBDCA', 4), ('ECDBA', 2)]; N = sum(n for _, n in BALLOTS)
def tops(left='ABCDE'):
    """How many ballots have each candidate highest among those who are left."""
    o = dict.fromkeys(left, 0)
    for b, n in BALLOTS: o[next(c for c in b if c in left)] += n
    return o
def duel(a, b): return sum(n for r, n in BALLOTS if r.index(a) < r.index(b))
def most(): t = tops(); return max(t, key=t.get), t
def runoff(): t = tops(); a, b = sorted(t, key=t.get)[-2:]; return max((a, b), key=lambda c: duel(c, b if c == a else a)), tops(a + b)
def rounds():
    """Send the weakest home until somebody has more than half."""
    left, o = 'ABCDE', []
    while True:
        t = tops(left); o.append(t)
        if max(t.values()) * 2 > N: return max(t, key=t.get), o
        left = left.replace(min(t, key=t.get), '')
def points(): p = {c: sum(n * (4 - b.index(c)) for b, n in BALLOTS) for c in 'ABCDE'}; return max(p, key=p.get), p
def everybody(): return next(c for c in 'ABCDE' if all(duel(c, d) * 2 > N for d in 'ABCDE' if d != c)), {d: (duel('E', d), duel(d, 'E')) for d in 'ABCD'}
if __name__ == '__main__': [print(f.__name__, NAMES[f()[0]], f()[1]) for f in (most, runoff, rounds, points, everybody)]; assert ''.join(f()[0] for f in (most, runoff, rounds, points, everybody)) == 'ABCDE'
