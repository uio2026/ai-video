"""Fetch the third-party material into build/: fonts, the rosewood texture and the Salamander Grand Piano samples.

The piano archive (394 MiB) is downloaded once; only three of its sixteen velocity layers are kept.
Each kept sample is then measured and a tuning correction is written to build/piano/tuning.json,
so every piano note in the film lands on A440 equal temperament.
"""
import json
import os
import re
import shutil
import sys
import tarfile
import urllib.request

import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "build")
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FILES = {
    "fonts/Fraunces.ttf": GF + "fraunces/Fraunces%5BSOFT,WONK,opsz,wght%5D.ttf",
    "fonts/Fraunces-Italic.ttf": GF + "fraunces/Fraunces-Italic%5BSOFT,WONK,opsz,wght%5D.ttf",
    "fonts/Inter.ttf": GF + "inter/Inter%5Bopsz,wght%5D.ttf",
    "fonts/NotoSansSC.ttf": GF + "notosanssc/NotoSansSC%5Bwght%5D.ttf",
    "fonts/NotoSerifSC.ttf": GF + "notoserifsc/NotoSerifSC%5Bwght%5D.ttf",
    "fonts/Bravura.otf": "https://github.com/steinbergmedia/bravura/raw/master/redist/otf/Bravura.otf",
    # the film's ground: Rosewood Veneer 1 from Poly Haven (CC0), 2K diffuse map
    "dl/tex/rosewood_veneer1.jpg":
        "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rosewood_veneer1/rosewood_veneer1_diff_2k.jpg",
}
PIANO_URL = "https://freepats.zenvoid.org/Piano/SalamanderGrandPiano/SalamanderGrandPianoV3+20161209_44khz16bit.tar.xz"
UA = "music-theory-video-build/1.0"


def fetch(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    print("  fetching", url)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r, open(dest + ".part", "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    os.replace(dest + ".part", dest)


def piano():
    sys.path.insert(0, HERE)
    from instruments import LAYERS, ROOTS, sample_name, midi_to_hz
    out = os.path.join(B, "piano")
    os.makedirs(out, exist_ok=True)
    want = {sample_name(m, l) for m in ROOTS for l in LAYERS}
    have = {f for f in os.listdir(out) if f.endswith(".wav")}
    if not want <= have:
        arc = os.path.join(B, "dl", "salamander.tar.xz")
        fetch(PIANO_URL, arc)
        print("  extracting piano samples")
        with tarfile.open(arc, "r:xz") as tf:
            for mem in tf:
                name = os.path.basename(mem.name)
                if mem.isfile() and (name in want or name in ("README", "SalamanderGrandPianoV3Retuned.sfz")):
                    src = tf.extractfile(mem)
                    with open(os.path.join(out, name), "wb") as f:
                        shutil.copyfileobj(src, f)
    tfile = os.path.join(out, "tuning.json")
    if os.path.exists(tfile):
        return
    # Retuned.sfz (Markus Fiedler) gives per-sample tune offsets with a stretched tuning. The film needs strict
    # equal temperament, so every sample up to C7 is measured here; the top octave keeps the Retuned.sfz values.
    sfz = open(os.path.join(out, "SalamanderGrandPianoV3Retuned.sfz"), encoding="latin-1").read()
    retune = {}
    for line in sfz.splitlines():
        m = re.search(r"sample=\S*?([A-G]#?\d+v\d+\.wav)", line)
        if m:
            t = re.search(r"\btune=(-?\d+)", line)
            retune[m.group(1)] = float(t.group(1)) if t else 0.0
    tuning, log = {}, []
    for m in ROOTS:
        for l in LAYERS:
            name = sample_name(m, l)
            sr, x = wavfile.read(os.path.join(out, name))
            x = x.astype(np.float64)
            x = x.mean(1) if x.ndim > 1 else x
            f0 = midi_to_hz(m)
            corr = retune.get(name, 0.0)
            meas = None
            if m <= 100:
                on = int(np.argmax(np.abs(x) > 0.02 * np.abs(x).max()))
                seg = x[on + int(0.3 * sr): on + int(1.3 * sr)]
                seg = seg * np.hanning(len(seg))
                N = 1 << 20
                spec = np.abs(np.fft.rfft(seg, N))
                freqs = np.fft.rfftfreq(N, 1 / sr)
                # the fundamental from E4 up; below, the median of partials 1-3 (2-4 in the bass), since the fundamental can be weak
                devs = []
                for k in ((1,) if m >= 64 else (1, 2, 3) if m >= 45 else (2, 3, 4)):
                    lo, hi = np.searchsorted(freqs, [k * f0 * 2 ** (-0.7 / 12), k * f0 * 2 ** (0.7 / 12)])
                    j = lo + int(np.argmax(spec[lo:hi]))
                    a, b_, c = np.log(spec[j - 1: j + 2] + 1e-12)
                    p = 0.5 * (a - c) / (a - 2 * b_ + c)
                    fpk = freqs[j] + p * (freqs[1] - freqs[0])
                    devs.append(1200 * np.log2(fpk / (k * f0)))
                meas = float(np.median(devs))
                corr = -meas
            tuning[name] = round(float(corr), 2)
            log.append(f"{name:12s} retuned.sfz {retune.get(name, 0):+6.1f}  measured {'' if meas is None else f'{meas:+6.1f}'}  correction {corr:+6.1f}")
    json.dump(tuning, open(tfile, "w"), indent=1)
    open(os.path.join(B, "piano_tuning.log"), "w").write("\n".join(log) + "\n")
    print("  wrote", tfile)


def main():
    for rel, url in FILES.items():
        fetch(url, os.path.join(B, rel))
    piano()
    print("assets ok")


if __name__ == "__main__":
    main()
