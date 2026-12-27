"""The sums the film shows. python codes.py prints and checks them."""
import math, random, re
from collections import Counter
from script import SHOTS
P, G, A, B = 19, 2, 7, 11                                    # the clock, the number everybody knows, and two secrets
def walk(by, times): r = [1]; [r.append(r[-1] * by % P) for _ in range(times)]; return r
OUT_A, OUT_B = walk(G, A), walk(G, B); END_A, END_B = walk(OUT_B[-1], A), walk(OUT_A[-1], B)
AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'; shift = lambda s, k: ''.join(AZ[(AZ.index(c) + k) % 26] if c in AZ else c for c in s)
PLAIN = re.sub('[^A-Z ]', '', ' '.join(en.replace(' | ', ' ').replace('-', ' ') for _, _, L, _ in SHOTS for en, _, _ in L).upper())
_r = random.Random(1976); _k = list(AZ); _r.shuffle(_k); KEY = dict(zip(AZ, _k)); CIPHER = ''.join(KEY.get(c, c) for c in PLAIN); FREQ = Counter(CIPHER.replace(' ', '')); RANK = [c for c, _ in FREQ.most_common()]; BACK = {v: k for k, v in KEY.items()}
def big():
    """The clock that many real connections use: the 2048-bit prime of RFC 3526, built from pi."""
    n = 1920; one = 1 << (n + 64); at = lambda x: sum((-1) ** k * (one // x ** (2 * k + 1)) // (2 * k + 1) for k in range(int((n + 64) / math.log2(x) / 2) + 2)); pi = 4 * (4 * at(5) - at(239)); return 2 ** 2048 - 2 ** 1984 - 1 + 2 ** 64 * ((pi >> 66) + 124476)
def prime(n):
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in (2, 3, 5, 7, 11, 13, 17):
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True
if __name__ == '__main__':
    print(OUT_A, OUT_B, END_A, END_B); assert END_A[-1] == END_B[-1] == 13 and sorted(set(walk(G, 17))) == list(range(1, 19)); print(shift('MEET AT NINE', 3)); print(RANK, 'busiest sign', RANK[0], 'stands for', BACK[RANK[0]]); assert BACK[RANK[0]] == 'E'; p = big(); print(len(str(p)), 'digits', prime(p), prime((p - 1) // 2)); assert 83 * 97 == 8051 and prime(83) and prime(97)
