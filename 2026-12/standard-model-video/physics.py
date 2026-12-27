"""The particles, the notes set by their masses, and the real collisions the film is drawn from."""

import ast
import csv
import math
import os
import re
import zipfile
from functools import lru_cache
from pathlib import Path

import numpy as np

os.chdir(Path(__file__).resolve().parent)

# Masses in MeV from the Review of Particle Physics 2026. None: not known, or none.
# symbol, English, Chinese, family, mass, as written, charge, spin, first evidence, column, row
PARTICLES = {
    "u": ("u", "up", "上夸克", "quark", 2.16, "2.16 MeV", "+2/3", "1/2", "1968", 0, 0),
    "d": ("d", "down", "下夸克", "quark", 4.70, "4.70 MeV", "−1/3", "1/2", "1968", 0, 1),
    "c": ("c", "charm", "粲夸克", "quark", 1272.9, "1.273 GeV", "+2/3", "1/2", "1974", 1, 0),
    "s": ("s", "strange", "奇夸克", "quark", 92.9, "93 MeV", "−1/3", "1/2", "1947", 1, 1),
    "t": ("t", "top", "顶夸克", "quark", 172600.0, "172.6 GeV", "+2/3", "1/2", "1995", 2, 0),
    "b": ("b", "bottom", "底夸克", "quark", 4186.0, "4.19 GeV", "−1/3", "1/2", "1977", 2, 1),
    "e": ("e", "electron", "电子", "lepton", 0.51099895, "0.511 MeV", "−1", "1/2", "1897", 0, 2),
    "mu": (r"\mu", "muon", "缪子", "lepton", 105.6583755, "105.7 MeV", "−1", "1/2", "1936", 1, 2),
    "tau": (r"\tau", "tau", "陶子", "lepton", 1776.93, "1.777 GeV", "−1", "1/2", "1975", 2, 2),
    "ne": (r"\nu_e", "electron neutrino", "电子中微子", "neutrino", None, "< 0.45 eV", "0", "1/2", "1956", 0, 3),
    "nm": (r"\nu_\mu", "muon neutrino", "缪子中微子", "neutrino", None, "not known", "0", "1/2", "1962", 1, 3),
    "nt": (r"\nu_\tau", "tau neutrino", "陶子中微子", "neutrino", None, "not known", "0", "1/2", "2000", 2, 3),
    "g": ("g", "gluon", "胶子", "carrier", None, "0", "0", "1", "1979", 3, 0),
    "y": (r"\gamma", "photon", "光子", "carrier", None, "0", "0", "1", "1905", 3, 1),
    "Z": ("Z", "Z boson", "Z玻色子", "carrier", 91187.9, "91.19 GeV", "0", "1", "1983", 3, 2),
    "W": ("W", "W boson", "W玻色子", "carrier", 80362.5, "80.36 GeV", "±1", "1", "1983", 3, 3),
    "H": ("H", "Higgs boson", "希格斯玻色子", "higgs", 125130.0, "125.1 GeV", "0", "0", "2012", 4, 1.5),
}
# When each is lit on screen and sounds its note.
LIT = {
    "e": ("m_electron", 0.0), "u": ("m_two", 0.25), "d": ("m_two", 0.95), "ne": ("m_neutrino", 0.0), "y": ("s_light|2", 0.0),
    "g": ("g_eight|1", 0.0), "W": ("w_beta", 2.2), "Z": ("w_heavy|1", 0.6), "mu": ("c_muon|1", 0.0), "s": ("c_more|1", 0.1),
    "c": ("c_more|1", 1.5), "tau": ("c_more|2", 1.5), "b": ("c_more|3", 0.1), "t": ("c_top", 0.2), "nm": ("c_tau", 1.0),
    "nt": ("c_tau", 0.2), "H": ("h_left|2", 0.9),
}
SCALE = (0, 2, 4, 6, 7, 9, 11)  # D Lydian
LOWEST = 26  # the electron sounds D1


def key_of(name):
    """MIDI key of a particle: a third of the octaves between the masses, moved to the nearest note of the scale."""
    mass = PARTICLES[name][4]
    if mass is None:
        return None
    steps = 12 * math.log2(mass / PARTICLES["e"][4]) / 3
    return LOWEST + min((12 * o + s for o in range(8) for s in SCALE), key=lambda k: abs(k - steps))


SINGING = sorted((n for n in PARTICLES if key_of(n)), key=lambda n: PARTICLES[n][4])
NOTE_STEP = 0.44  # seconds between the notes when all are played in order


@lru_cache(None)
def dimuons():
    """Invariant mass in GeV of 100,000 muon pairs from CMS, 2010."""
    return np.loadtxt("build/cms/dimuon.csv", delimiter=",", skiprows=1, usecols=20)


@lru_cache(None)
def four_leptons():
    rows = []
    for path in sorted(Path("build/cms").glob("*_201?.csv")):
        with open(path, encoding="utf8") as f:
            rows += [float(r["M"]) for r in csv.DictReader(f)]
    return np.array(rows)


EVENT = "Events/Run_202299/Event_421267699"


@lru_cache(None)
def event():
    """Tracks in metres (beam along x, up y), the four electrons and the energy in the calorimeters."""
    text = zipfile.ZipFile("build/cms/events.ig").read(EVENT).decode()
    data = ast.literal_eval(re.sub(r"\bnan\b", "0.0", text))["Collections"]
    turn = lambda p: np.stack([p[..., 2], p[..., 1], -p[..., 0]], -1)

    def helix(pos, pt, phi, eta, charge, reach=1.24, half=2.85):
        bend = -charge * 0.3 * 3.8 / pt  # radians a metre in the 3.8 T field
        s = np.linspace(0, 4.2, 240)
        a = phi + bend * s
        x = pos[0] + (np.sin(a) - math.sin(phi)) / bend
        y = pos[1] - (np.cos(a) - math.cos(phi)) / bend
        z = pos[2] + s * math.sinh(eta)
        inside = (np.hypot(x, y) < reach) & (abs(z) < half)
        n = max(2, int(np.argmin(inside)) if not inside.all() else len(s))
        pick = np.linspace(0, n - 1, 64).round().astype(int)
        return turn(np.stack([x, y, z], -1)[pick])

    tracks = [helix(t[0], t[2], t[3], t[4], t[5]) for t in data["Tracks_V3"]]
    chosen = sorted(data["GsfElectrons_V2"], key=lambda e: -e[0])
    electrons = [(helix(e[4], e[0], e[2], e[1], e[3]), e[3], e[0]) for e in chosen]
    towers = []
    for name, least in (("EBRecHits_V2", 0.3), ("EERecHits_V2", 0.8), ("HBRecHits_V2", 0.8)):
        for h in data.get(name, []):
            if h[0] > least:
                front, back = np.mean(np.array(h[5:9]), 0), np.mean(np.array(h[9:13]), 0)
                d = (back - front) / np.linalg.norm(back - front)
                towers.append((turn(np.array([front, front + d * min(1.3, 0.16 * math.sqrt(h[0]))])), h[0], name[0] == "E"))
    vertices = turn(np.array([v[2] for v in data["Vertices_V1"]]))
    return tracks, electrons, towers, vertices


if __name__ == "__main__":
    print({n: key_of(n) for n in SINGING})
    tracks, electrons, towers, vertices = event()
    print(len(tracks), "tracks,", [(c, round(p, 1), np.round(h[-1], 2)) for h, c, p in electrons], len(towers), len(vertices))
    print(len(dimuons()), len(four_leptons()))
