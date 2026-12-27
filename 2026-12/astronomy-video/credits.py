"""Write CREDITS.md from the licence data recorded when the pictures were fetched."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from assets import PICTURES

known = json.loads(Path("build/credits.json").read_text(encoding="utf8"))
HEAD = """# Looking Up · 仰望星空

A film by Uio and Claude. Original script, translation, drawing, animation, score and synthesized sound. Microsoft Emma (en-US-EmmaMultilingualNeural) reads the English text through edge-tts.

## Facts and figures

Checked in December 2026.

- Distances of Betelgeuse (about 550 light-years) and Rigel (about 860): Joyce et al. 2020, [ApJ 902, 63](https://doi.org/10.3847/1538-4357/abb8db), and [Rigel](https://en.wikipedia.org/wiki/Rigel) (Hipparcos parallax). The HYG database below carries older Hipparcos distances; the labels follow the newer values.
- The synodic month, 29.53 days; the Sun's diameter, 109 Earths, and core temperature, about 15 million kelvin: [NASA Sun fact sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/sunfact.html), [Moon fact sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html)
- Saturn's main rings, about 270,000 km across and typically about 10 m thick: [NASA Saturn](https://science.nasa.gov/saturn/facts/), [Rings of Saturn](https://en.wikipedia.org/wiki/Rings_of_Saturn)
- The beach-ball model: a 30 cm Sun puts the Earth (2.7 mm) 32 m away, Neptune (1 cm) 970 m away and Alpha Centauri about 8,600 km away; worked from the NASA fact sheets
- Copernicus (1543), Kepler's first two laws (1609), Galileo's *Sidereus Nuncius* (1610) and his observations of Jupiter's moons from 7 January 1610, Newton's cannon (*A Treatise of the System of the World*, 1728)
- Cecilia Payne's thesis *Stellar Atmospheres* (1925); Henrietta Leavitt's period–luminosity relation (1912); Hubble's Cepheid in Andromeda (October 1923); Lemaître (1927) and Hubble (1929) on the expanding universe
- The Webb mirror, 6.5 m: [NASA Webb](https://science.nasa.gov/mission/webb/); the Cosmic Cliffs, up to about 7 light-years high, and the First Deep Field, "a grain of sand held at arm's length": the ESA/Webb captions linked below
- The guest star of 1054, seen by day for 23 days: *Song Huiyao*, quoted from [SN 1054](https://en.wikipedia.org/wiki/SN_1054)
- M87*, 6.5 billion solar masses (2019), and Sagittarius A*, 4 million (2022): the ESO releases linked below
- The Milky Way, about 100,000 light-years across, the Sun about 26,000 light-years from the centre and about 230 million years per orbit: [NASA](https://science.nasa.gov/resource/the-milky-way-galaxy/)
- The age of the universe, 13.8 billion years, and its make-up, about 5% ordinary matter, 27% dark matter, 68% dark energy: [Planck 2018 results VI](https://doi.org/10.1051/0004-6361/201833910)
- Vera Rubin's rotation curves (1970s) and the accelerating expansion (1998): [Vera Rubin](https://en.wikipedia.org/wiki/Vera_Rubin), [Nobel Prize in Physics 2011](https://www.nobelprize.org/prizes/physics/2011/summary/)
- More than 6,000 confirmed exoplanets, most found by transits: [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)

## What is drawn

- Every rendered sky uses the real positions, brightnesses and colours of 41,000 stars, with the ESO Milky Way panorama mapped onto the same sky, aligned to the catalogue within about a third of a degree. The star trails turn the real sky about Polaris; the path of Mars in 2022–23 is worked from its orbit.
- The planets are lit globes painted with the Solar System Scope maps. The celestial sphere, the orbits, Ptolemy's epicycle, the prism, the spectra, the scale walk, the spiral galaxy, the expanding universe and the transit are diagrams drawn for the film, with their sizes and speeds chosen for the eye. The spectral lines are the Sun's strongest Fraunhofer lines at their true wavelengths.
- The Hertzsprung–Russell diagram plots every star in the HYG database within 120 parsecs.
- The supernova, the neutron star and the black hole are illustrations, not observations.

## Pictures

The film crops and tones them and moves slowly over them. Each keeps its own licence.

"""
TAIL = """
## Data

- Stars: the [HYG database](https://github.com/astronexus/HYG-Database) v4.1 by David Nash (astronexus), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- Constellation figures: [d3-celestial](https://github.com/ofrohn/d3-celestial) by Olaf Frohn, BSD 3-Clause licence

## Sound, type and tools

- All music and sounds are synthesized in Python (NumPy and SciPy).
- Type: [Cormorant Garamond](https://github.com/google/fonts/tree/main/ofl/cormorantgaramond), [IBM Plex Sans](https://github.com/google/fonts/tree/main/ofl/ibmplexsans), [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc) and [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc), under the SIL Open Font License.
- Rendered with ModernGL, Pillow and FFmpeg.

## Terms that may limit publishing

- The Planck map (CC BY-SA 3.0 IGO) and the HYG star data (CC BY-SA 4.0) are share-alike. Where the film counts as an adaptation of them, those parts carry share-alike terms alongside the film's own non-commercial licence.
- Everything else is public domain or CC BY 4.0 and needs only the credits above.

Original film, script and music follow [CC BY-NC 4.0](../../LICENSE-CONTENT.md). Code follows the [MIT licence](../../LICENSE). Third-party materials keep their own terms.
"""


def row(p, key):
    c = known[key]
    if "commons" in p:
        name = p["commons"].rsplit(".", 1)[0].replace("[", "(").replace("]", ")")
    elif "sss" in p:
        name = "Solar System Scope textures: " + p["sss"]
    else:
        name = next((p[k] for k in ("eso", "webb", "hubble", "noirlab") if k in p), "ESA")
    terms = f"[{c['license']}]({c['license_url']})" if c["license_url"] else c["license"]
    who = p.get("by") or c["author"]
    if not who or "unknown" in who.lower() or "anonymous" in who.lower():
        who = "author unknown"
    return f"- {p['note']}: [{name}]({c['page'].replace('(', '%28').replace(')', '%29')}), {who[:120]}, {terms}\n"


rows = [row(p, k) for k, p in PICTURES.items() if "sss" not in p]
tex = [k for k, p in PICTURES.items() if "sss" in p]
rows.append(f"- Planet, Moon and Sun maps ({', '.join(PICTURES[k]['sss'] for k in tex)}): [Solar System Scope](https://www.solarsystemscope.com/textures/), INOVE, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)\n")
Path("CREDITS.md").write_text(HEAD + "".join(rows) + TAIL, encoding="utf8", newline="\n")
