"""Write CREDITS.md from the licence data recorded when the pictures were fetched."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from assets import PICTURES

known = json.loads(Path("build/credits.json").read_text(encoding="utf8"))
HEAD = """# Maxwell's Equations · 麦克斯韦方程组

A film by Uio and Claude. Original script, translation, drawing, animation, score and synthesized sound. Microsoft Ava (en-US-AvaMultilingualNeural) reads the English text through edge-tts.

## Physics and history

Checked in December 2026.

- The equations in SI form, the constants ε₀ ≈ 8.854 × 10⁻¹² F/m and μ₀ ≈ 1.257 × 10⁻⁶ N/A², and the exact speed of light, 299,792,458 m/s: [CODATA 2022 recommended values](https://physics.nist.gov/cuu/Constants/) (NIST)
- Maxwell's papers: "On Physical Lines of Force" (1861–62), where the displacement current and the speed of about 310,740 km/s first appear, and "A Dynamical Theory of the Electromagnetic Field", Phil. Trans. R. Soc. 155, 459 (1865), with its twenty equations: [Wikipedia](https://en.wikipedia.org/wiki/A_Dynamical_Theory_of_the_Electromagnetic_Field), [History of Maxwell's equations](https://en.wikipedia.org/wiki/History_of_Maxwell%27s_equations)
- Fizeau's 1849 measurement, about 315,000 km/s: [Fizeau experiment](https://en.wikipedia.org/wiki/Fizeau%27s_measurement_of_the_speed_of_light_in_air)
- Coulomb's torsion balance (1785), Ørsted (1820), Ampère (1820), Faraday's induction ring (29 August 1831), Lenz (1834), Hertz (1886–1889), Marconi (1895), Heaviside's vector form (1880s): Wikipedia on [Coulomb's law](https://en.wikipedia.org/wiki/Coulomb%27s_law), [Hans Christian Ørsted](https://en.wikipedia.org/wiki/Hans_Christian_%C3%98rsted), [Ampère's circuital law](https://en.wikipedia.org/wiki/Amp%C3%A8re%27s_circuital_law), [Faraday's law of induction](https://en.wikipedia.org/wiki/Faraday%27s_law_of_induction), [Lenz's law](https://en.wikipedia.org/wiki/Lenz%27s_law), [Heinrich Hertz](https://en.wikipedia.org/wiki/Heinrich_Hertz), [Guglielmo Marconi](https://en.wikipedia.org/wiki/Guglielmo_Marconi), [Oliver Heaviside](https://en.wikipedia.org/wiki/Oliver_Heaviside)
- Magnetic monopole searches: [Magnetic monopole](https://en.wikipedia.org/wiki/Magnetic_monopole)
- Einstein's portraits of Faraday and Maxwell, and the asymmetry in electrodynamics that opens his 1905 paper: [On the Electrodynamics of Moving Bodies](https://en.wikipedia.org/wiki/Annus_mirabilis_papers)
- Feynman's ten-thousand-year remark, paraphrased: *The Feynman Lectures on Physics*, vol. II, [section 1-6](https://www.feynmanlectures.caltech.edu/II_01.html)

## What is drawn freely

- The fields are calculated, not sketched: point charges, wires, current sheets standing in for magnets and coils, charged plates, and the radiating dipole whose field lines follow Hertz's own solution. The pictures are flat slices of three-dimensional fields, and the strengths are scaled for the eye.
- The balloon, candle, amber, apparatus, devices, radio mast and sun are drawings. The magnet in the induction scenes moves faster and the meters swing further than in a real experiment.

## Pictures

From Wikimedia Commons. The film crops and tones them and moves slowly over them. Each keeps its own licence.

"""
TAIL = """
## Sound, type and tools

- All instruments and sounds are synthesized in Python (NumPy and SciPy).
- Type: [Spectral](https://github.com/google/fonts/tree/main/ofl/spectral), [IBM Plex Sans](https://github.com/google/fonts/tree/main/ofl/ibmplexsans), [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc) and [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc), under the SIL Open Font License. Formulas are set in Computer Modern by [Matplotlib](https://matplotlib.org/).

Original film, script and music follow [CC BY-NC 4.0](../../LICENSE-CONTENT.md). Code follows the [MIT licence](../../LICENSE). Third-party materials keep their own terms.
"""


def row(p):
    c = known[p["file"]]
    name = p["file"].rsplit(".", 1)[0].replace("[", "(").replace("]", ")")
    terms = f"[{c['license']}]({c['license_url']})" if c["license_url"] else c["license"]
    who = p.get("by") or c["author"]
    if not who or "unknown" in who.lower():
        who = "photographer unknown"
    return f"- {p['note']}: [{name}]({c['page'].replace('(', '%28').replace(')', '%29')}), {who[:90]}, {terms}\n"


Path("CREDITS.md").write_text(HEAD + "".join(map(row, PICTURES.values())) + TAIL, encoding="utf8", newline="\n")
