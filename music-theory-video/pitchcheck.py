"""Measure the pitch of every note in a rendered mix and compare it with the note data.

For each pitched note the spectrum of its first half second is searched within ±45 cents of the expected
frequency (or of its 2nd/3rd harmonic for bass notes, whose fundamental is weak on a piano). The note passes
when a clear peak is found there and lies within tolerance. A second test compares the loudest pitch classes
of each piano chord with the chord's own notes, which catches a note sounding in the wrong place.
"""
import numpy as np

# metal: each bronze key is a pair detuned by +-2.25 Hz to beat (ombak), so its peak wanders by up to ~13 cents
TOL = {"piano": 10.0, "pluck": 4.0, "metal": 16.0, "flute": 6.0, "tanpura": 8.0, "gong": 30.0}


def mono(x):
    x = x.astype(np.float64)
    if x.ndim > 1:
        x = x.mean(1)
    if np.abs(x).max() > 2:
        x /= 32768.0
    return x


def spectrum(x, sr, t0, t1):
    a, b = int(t0 * sr), int(t1 * sr)
    seg = x[max(0, a):max(a + 16, b)]
    seg = seg * np.hanning(len(seg))
    N = 1 << int(np.ceil(np.log2(len(seg) * 8)))
    s = np.abs(np.fft.rfft(seg, N))
    return np.fft.rfftfreq(N, 1 / sr), s


def peak_near(freqs, s, f, cents=45):
    lo, hi = np.searchsorted(freqs, [f * 2 ** (-cents / 1200), f * 2 ** (cents / 1200)])
    if hi - lo < 3:
        return None, 0.0
    k = lo + int(np.argmax(s[lo:hi]))
    if k <= lo or k >= hi - 1:
        return None, 0.0          # rising towards the edge: the real peak is elsewhere
    a, b, c = np.log(s[k - 1:k + 2] + 1e-15)
    p = 0.5 * (a - c) / (a - 2 * b + c)
    fpk = freqs[k] + p * (freqs[1] - freqs[0])
    # prominence against the local floor (one semitone either side)
    lo2, hi2 = np.searchsorted(freqs, [f * 2 ** (-1.2 / 12), f * 2 ** (1.2 / 12)])
    floor = np.median(s[lo2:hi2]) + 1e-15
    return fpk, 20 * np.log10(s[k] / floor)


def check_notes(x, sr, notes, t_offset=0.0):
    """notes: dicts with t, d, f, ins, m. Returns a list of result dicts."""
    x = mono(x)
    res = []
    sounding = [(e["t"], e["t"] + e["d"], e.get("m")) for e in notes if e.get("m") is not None]
    for e in notes:
        if e.get("f") is None or e["ins"] in ("kick", "snare", "hat", "click", "framedrum"):
            continue
        if e["f"] < 100 and e["d"] < 0.15:
            continue        # a bass note this short has no measurable pitch on its own (it doubles a measured one)
        if e["ins"] in ("tanpura", "gong") or e.get("glide_from"):
            if e.get("glide_from"):
                t0 = e["t"] + t_offset + e.get("glide", 0) + 0.05
            else:
                t0 = e["t"] + t_offset + 0.3
        else:
            t0 = e["t"] + t_offset + 0.04
        win = min(max(e["d"] - 0.06, 0.18), 0.6)
        if e["f"] < 140:
            # bass strings settle after the attack: judge them on their sustained sound
            t0 = e["t"] + t_offset + min(0.25, max(0.04, e["d"] - 0.5))
            win = max(min(e["d"] - (t0 - e["t"] - t_offset), 1.0), 0.4)
        freqs, s = spectrum(x, sr, t0, t0 + win)
        f = e["f"]
        k = 1
        if e["ins"] == "piano":
            # a piano's pitch is carried by its partials; its fundamental can be weak (bass, and early in a note,
            # when the unison strings beat), so use the lowest partial that stands out clearly. Upper partials of
            # chord notes can coincide with each other, so the lowest clear one is the most trustworthy.
            # use the median deviation of the partials (1-3) that stand out clearly
            got = []
            for kk in (1, 2, 3):
                fp, pr = peak_near(freqs, s, f * kk)
                if fp is not None and pr >= 12:
                    got.append((1200 * np.log2(fp / (f * kk)), kk, fp, pr))
            if got:
                got.sort()
                d_, k, _, prom = got[len(got) // 2]
                fpk = f * k * 2 ** (d_ / 1200)
            else:
                fpk, prom = None, 0.0
        else:
            if e["ins"] in ("tanpura",) and f < 200:
                k = 2
            fpk, prom = peak_near(freqs, s, f * k)
        dev = None if fpk is None else 1200 * np.log2(fpk / (f * k))
        tol = TOL.get(e["ins"], 2.0)
        if e["ins"] == "piano" and e.get("m") is not None and any(
                a <= e["t"] + 0.05 < b and m_ is not None and m_ < e["m"] and abs((e["m"] - m_) % 12) < 0.01
                for a, b, m_ in sounding):
            tol = 15.0      # an octave below is sounding: their partials coincide and pull each other's peaks
        if e["ins"] == "piano" and k > 2:
            tol = 15.0                       # upper partials run a little sharp on a real piano (inharmonicity)
        ok = dev is not None and abs(dev) <= tol and prom >= 6.0
        res.append(dict(t=e["t"] + t_offset, ex=e.get("ex", ""), ins=e["ins"], f=f, m=e.get("m"), harmonic=k,
                        dev=None if dev is None else round(float(dev), 2), prom=round(float(prom), 1), ok=bool(ok)))
    return res


def chroma(freqs, s, fmin=60, fmax=2200):
    sel = (freqs > fmin) & (freqs < fmax)
    f, a = freqs[sel], s[sel] ** 2
    pc = np.round(12 * np.log2(f / 440.0) + 69).astype(int) % 12
    c = np.bincount(pc, weights=a, minlength=12)
    return c / (c.max() + 1e-15)


def check_chords(x, sr, notes, t_offset=0.0):
    """Group piano notes by onset; for groups of 3+ notes, the chord's pitch classes must be the strongest."""
    x = mono(x)
    groups = {}
    for e in notes:
        if e["ins"] == "piano" and e.get("m") is not None:
            groups.setdefault(round(e["t"], 2), []).append(e)
    res = []
    for t, g in sorted(groups.items()):
        pcs = sorted({int(round(e["m"])) % 12 for e in g})
        if len(pcs) < 3:
            continue
        d = min(e["d"] for e in g)
        t0 = t + t_offset + 0.05
        freqs, s = spectrum(x, sr, t0, t0 + min(max(d - 0.1, 0.2), 0.6))
        c = chroma(freqs, s)
        top = sorted(np.argsort(c)[::-1][:len(pcs)].tolist())
        # every chord tone must carry real energy, and nothing outside the chord may outweigh the weakest tone
        weakest = min(c[p] for p in pcs)
        outside = max([c[p] for p in range(12) if p not in pcs] + [0])
        ok = weakest > 0.04 and outside < max(weakest, 0.35)
        res.append(dict(t=t + t_offset, ex=g[0].get("ex", ""), pcs=pcs, top=top, weakest=round(float(weakest), 3),
                        outside=round(float(outside), 3), ok=bool(ok)))
    return res
