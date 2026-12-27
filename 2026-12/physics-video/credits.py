"""Write CREDITS.md from the licence data recorded when the pictures were fetched."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from assets import PICTURES

known = json.loads(Path("build/credits.json").read_text(encoding="utf8"))
HEAD = """# How the World Works · 万物之理

A film by Uio and Claude. Original script, translation, drawing, animation, simulation, score and synthesized sound. Microsoft Andrew (en-US-AndrewMultilingualNeural) reads the English text through edge-tts.

## Facts and figures

Checked in December 2026.

- Galileo's inclined planes (distances in equal times as 1, 4, 9, 16): *Two New Sciences*, 1638, describing experiments from about 1604; [Galileo Galilei](https://en.wikipedia.org/wiki/Galileo_Galilei)
- The hammer and the feather, David Scott, Apollo 15, 2 August 1971: [NASA](https://nssdc.gsfc.nasa.gov/planetary/lunar/apollo_15_feather_drop.html)
- Newton's laws and gravitation: *Philosophiæ Naturalis Principia Mathematica*, 1687; Newton's cannon: *A Treatise of the System of the World*, 1728
- Neptune predicted from the motion of Uranus by Le Verrier (and Adams) and found by Galle on 23 September 1846: [Discovery of Neptune](https://en.wikipedia.org/wiki/Discovery_of_Neptune)
- Noether's theorem, 1918: [Noether's theorem](https://en.wikipedia.org/wiki/Noether%27s_theorem)
- Robert Brown's observations, 1827; Einstein's paper on Brownian motion, 1905; Perrin's experiments, 1908: [Brownian motion](https://en.wikipedia.org/wiki/Brownian_motion)
- Faraday's induction, 1831; Maxwell's equations, 1865: [Electromagnetic induction](https://en.wikipedia.org/wiki/Electromagnetic_induction), [Maxwell's equations](https://en.wikipedia.org/wiki/Maxwell%27s_equations)
- Thomas Young's interference experiments, from 1801: [Young's interference experiment](https://en.wikipedia.org/wiki/Young%27s_interference_experiment)
- The speed of light, exactly 299,792.458 km/s; the Earth's equator, 40,075 km, so about 7.5 laps a second
- GPS clocks gain about 38 microseconds a day (about +45 from weaker gravity, −7 from speed), an error that would grow by about 10 km a day: [Ashby 2003, Living Reviews in Relativity](https://doi.org/10.12942/lrr-2003-1)
- One gram of mass is 9 × 10¹³ joules, about 21 kilotons of TNT; fusion of hydrogen into helium turns about 0.7% of the mass into energy
- General relativity, 1915; GW150914, detected on 14 September 2015 from two black holes about 1.3 billion light-years away: [LIGO](https://www.ligo.caltech.edu/page/press-release-gw150914)
- Planck's quanta, 1900; Einstein's light quanta, 1905; Geiger, Marsden and Rutherford's gold foil, 1909–1911
- The spectral lines are the strongest visible lines of hydrogen, helium and sodium at their true wavelengths: [NIST Atomic Spectra Database](https://www.nist.gov/pml/atomic-spectra-database)
- The Higgs boson, announced by ATLAS and CMS at CERN on 4 July 2012: [CERN](https://home.cern/science/physics/higgs-boson)
- About 85% of the matter in the universe is dark: [Planck 2018 results VI](https://doi.org/10.1051/0004-6361/201833910)

## What is drawn

- The water, the ramp, the pendulum, Newton's cradle, the coil and magnet, the glowing ball and the nucleus are rendered for the film on the GPU: a small raymarched studio and an analytic water surface. Their motions follow the physics: the ball on the ramp rolls with distance growing as the square of time, the pendulum and the cradle swing with their real periods, the drops fall freely, and the ripples add as waves do.
- The field lines are traced from point charges and a two-pole sketch of a magnet. The gas, the Brownian grain, the alpha particles and the electrons are simulations drawn for the eye; the electron pattern follows the two-slit intensity.
- Newton's cannon is integrated under inverse-square gravity. The orbit of Neptune and Uranus, the GPS orbits, the curved spacetime, the light clock and the LIGO waveform are diagrams with sizes and speeds chosen for clarity; the chirp is a sketch of the real signal, not its data.

## Pictures and footage

The film crops and tones them and moves slowly over them. Each keeps its own licence.

"""
TAIL = """
## Sound, type and tools

- All music and sounds are synthesized in Python (NumPy and SciPy); LIGO's chirp is a synthesized sketch.
- Type: [Spectral](https://github.com/google/fonts/tree/main/ofl/spectral), [IBM Plex Sans](https://github.com/google/fonts/tree/main/ofl/ibmplexsans), [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc) and [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc), under the SIL Open Font License. Formulas are set by Matplotlib's mathtext in Computer Modern.
- Rendered with ModernGL, Pillow, Matplotlib and FFmpeg.

## Terms that may limit publishing

- The Hoover Dam generators (CC BY-SA 4.0), the ATLAS detector (CC BY-SA 4.0) and the silicon wafer (CC BY-SA 3.0) are share-alike. Where the film counts as an adaptation of them, those shots carry share-alike terms alongside the film's own non-commercial licence.
- The stadium (CC BY 2.0) and the Solar System Scope maps (CC BY 4.0) need attribution, given above. Everything else is in the public domain.
- NASA footage and photographs are in the public domain; NASA asks that its insignia and the appearance of its staff not be used to imply endorsement.

Original film, script and music follow [CC BY-NC 4.0](../../LICENSE-CONTENT.md). Code follows the [MIT licence](../../LICENSE). Third-party materials keep their own terms.
"""


def row(p, key):
    c = known[key]
    if "commons" in p or "video" in p:
        name = (p.get("commons") or p["video"]).rsplit(".", 1)[0].replace("[", "(").replace("]", ")")
    elif "sss" in p:
        name = "Solar System Scope textures: " + p["sss"]
    else:
        name = p.get("video", "").rsplit(".", 1)[0] or "source"
    terms = f"[{c['license']}]({c['license_url']})" if c["license_url"] else c["license"]
    who = p.get("by") or c["author"]
    if not who or "unknown" in who.lower() or "anonymous" in who.lower():
        who = "author unknown"
    return f"- {p['note']}: [{name}]({c['page'].replace('(', '%28').replace(')', '%29')}), {who[:120]}, {terms}\n"


rows = [row(p, k) for k, p in PICTURES.items() if "sss" not in p]
tex = [k for k, p in PICTURES.items() if "sss" in p]
rows.append(f"- Earth and Moon maps ({', '.join(PICTURES[k]['sss'] for k in tex)}): [Solar System Scope](https://www.solarsystemscope.com/textures/), INOVE, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)\n")
Path("CREDITS.md").write_text(HEAD + "".join(rows) + TAIL, encoding="utf8", newline="\n")
