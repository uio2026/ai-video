"""Read access to the film's clock (build/timeline.json) and to every sounding note (build/notes.json)."""
import json
import os
from collections import defaultdict

from music import EX

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "build")


class Ctx:
    def __init__(self):
        tl = json.load(open(os.path.join(B, "timeline.json"), encoding="utf-8"))
        self.total = tl["total"]
        self.scenes = tl["scenes"]
        self.cues = tl["cues"]
        self.lines = tl["lines"]
        self.steps = {}
        for sc in self.scenes:
            for st in sc["steps"]:
                st["scene"] = sc["id"]
                if st.get("k"):
                    assert st["k"] not in self.steps, st["k"]
                    self.steps[st["k"]] = st
        self.exstart = {}
        for m in tl["music"]:
            self.exstart.setdefault(m["name"], m["t"])
        self.by_ex = defaultdict(list)
        for n in json.load(open(os.path.join(B, "notes.json"))):
            self.by_ex[n["ex"]].append(n)
        # every pitched note, for the light the notes throw onto the wood
        self.pitched = sorted((n for v in self.by_ex.values() for n in v if n.get("m") is not None), key=lambda n: n["t"])
        self._pt = [n["t"] for n in self.pitched]
        self._maxd = max((n["d"] for n in self.pitched), default=1.0)

    def sounding(self, t, release=0.7):
        """(midi, strength) of the notes sounding at t: bright at the attack, settling, then fading after release."""
        import bisect
        hi = bisect.bisect_right(self._pt, t)
        lo = bisect.bisect_left(self._pt, t - self._maxd - release)
        best = {}
        for n in self.pitched[lo:hi]:
            t0, t1 = n["t"], n["t"] + n["d"]
            if t > t1 + release:
                continue
            k = min(1.0, (t - t0) / 0.03) * (1.0 - 0.35 * min(1.0, (t - t0) / 0.6))
            if t > t1:
                k *= 1 - (t - t1) / release
            k *= 0.55 + 0.45 * n.get("v", 0.8)
            m = int(round(n["m"]))
            if k > best.get(m, 0):
                best[m] = k
        return sorted(best.items())

    def k(self, key):
        return self.steps[key]

    def t0(self, key):
        return self.steps[key]["t0"]

    def t1(self, key):
        return self.steps[key]["t1"]

    def notes(self, *names):
        out = []
        for n in names:
            out += self.by_ex.get(n, [])
        return out

    def marks(self, name, kind=None):
        t0 = self.exstart[name]
        return [(t0 + t, k, v) for t, k, v in EX[name].marks if kind is None or k == kind]

    def mark_at(self, name, t, kind):
        """The value of the latest mark of this kind at time t (or None)."""
        cur = None
        for tt, k, v in self.marks(name, kind):
            if tt <= t + 1e-6:
                cur = v
        return cur

    def scene_at(self, t):
        for sc in self.scenes:
            if sc["t0"] <= t < sc["t1"]:
                return sc
        return self.scenes[-1]

    def cue_at(self, t):
        """The caption cue on screen at t, with its opacity. Cues never overlap: each fades out before the next."""
        if not hasattr(self, "_cue_t"):
            for i, c in enumerate(self.cues):
                end = c["t1"] + 0.35
                if i + 1 < len(self.cues):
                    end = min(end, self.cues[i + 1]["t0"] - 0.15)
                c["end"] = end
            self._cue_t = [c["t0"] - 0.15 for c in self.cues]
        import bisect
        i = bisect.bisect_right(self._cue_t, t) - 1
        if i < 0:
            return None, 0.0
        c = self.cues[i]
        if t >= c["end"]:
            return None, 0.0
        a = min(1.0, (t - c["t0"] + 0.15) / 0.15, (c["end"] - t) / 0.15)
        return c, max(0.0, a)
