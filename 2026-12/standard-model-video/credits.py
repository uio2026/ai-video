"""Write CREDITS.md from the licence data recorded when the pictures were fetched."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from assets import PICTURES

known = json.loads(Path("build/credits.json").read_text(encoding="utf8"))
HEAD = """# The Standard Model · 标准模型

A film by Uio and Claude. Original script, translation, drawing, animation, score and synthesized sound. Microsoft Ava (en-US-AvaMultilingualNeural) reads the English text through edge-tts.

## Collision data

All from the [CERN Open Data Portal](https://opendata.cern.ch/), released by the CMS collaboration. CMS does not endorse this film.

- The collision that opens and closes the film, run 202299, event 421267699, and the 278 four-lepton candidates: [record 5200](https://opendata.cern.ch/record/5200), [10.7483/OPENDATA.CMS.YGG7.333M](https://doi.org/10.7483/OPENDATA.CMS.YGG7.333M), CC0. Two electrons and two positrons, recorded on 6 September 2012. The tracks are redrawn from their recorded momentum, direction and charge in the detector's 3.8 tesla field. The selection is a simplified teaching example, not the published analysis.
- The 100,000 muon pairs of 2010: [record 700](https://opendata.cern.ch/record/700), [10.7483/OPENDATA.CMS.CB8H.MFFA](https://doi.org/10.7483/OPENDATA.CMS.CB8H.MFFA). The record states no licence of its own. CMS open data is released under [CC0](https://opendata.cern.ch/docs/cern-open-data-policy-for-lhc-experiments). A quarter of the pairs are drawn as beads. The curve above them uses all of them.

## Physics and history

Checked in December 2026.

- Masses, charges, spins, the number of light neutrinos (2.996 ± 0.007), the W mass predicted by theory and the limit on the neutrino mass: F. Takahashi et al. (Particle Data Group), *Review of Particle Physics*, Int. J. Mod. Phys. A 41, 2630011 (2026): [quarks](https://pdg.lbl.gov/2026/tables/rpp2026-sum-quarks.pdf), [leptons](https://pdg.lbl.gov/2026/tables/rpp2026-sum-leptons.pdf), [gauge and Higgs bosons](https://pdg.lbl.gov/2026/tables/rpp2026-sum-gauge-higgs-bosons.pdf), [W mass](https://pdg.lbl.gov/2026/reviews/rpp2026-rev-w-mass.pdf). Quark masses depend on the scheme used to define them.
- The theory, what it leaves out and the Higgs discovery: CERN on the [Standard Model](https://home.cern/science/physics/standard-model) and the [Higgs boson](https://home.cern/science/physics/higgs-boson)
- The electron's magnetism: measured by Fan et al., [Phys. Rev. Lett. 130, 071801](https://doi.org/10.1103/PhysRevLett.130.071801) (2023), and predicted from the fine-structure constant of Morel et al., [Nature 588, 61](https://doi.org/10.1038/s41586-020-2964-7) (2020). A different measurement of that constant, made with caesium, gives a prediction that differs in the twelfth decimal place.
- The proton's mass and [radius](https://en.wikipedia.org/wiki/Proton), [the muon and Rabi's question](https://en.wikipedia.org/wiki/Muon), [the neutrino and the solar flux](https://en.wikipedia.org/wiki/Neutrino), [Pauli's letter](https://en.wikipedia.org/wiki/Wolfgang_Pauli), [Cowan and Reines](https://en.wikipedia.org/wiki/Cowan%E2%80%93Reines_neutrino_experiment), [the Wu experiment](https://en.wikipedia.org/wiki/Wu_experiment), [the J/ψ](https://en.wikipedia.org/wiki/J/psi_meson), [the top quark](https://en.wikipedia.org/wiki/Top_quark), [the tau neutrino](https://en.wikipedia.org/wiki/Tau_neutrino), [the gluon](https://en.wikipedia.org/wiki/Gluon), [Gargamelle](https://en.wikipedia.org/wiki/Gargamelle), [the nineteen parameters](https://en.wikipedia.org/wiki/Standard_Model): Wikipedia
- The W measurements of 2022 and after: [CERN Courier](https://cerncourier.com/a/w-mass-snaps-back/), [Physics World](https://physicsworld.com/a/new-w-boson-mass-measurement-agrees-with-standard-model-predictions/), [MIT News](https://news.mit.edu/2026/physicists-report-mass-fundamental-w-boson-particle-0408)

## What is drawn freely

- Particles have no look. The rings are a sign chosen for this film, finer for heavier particles, with one pattern for each family.
- The atom, the scattering in the proton, the cosmic-ray shower, the gluon tube and the curls on the title are drawings. The electrons of the Wu experiment lean to one side more than they really do. The neutrino curves and the beta spectrum are sketches.
- The hill and valley are the shape of the Higgs field's energy, not a place.

## Pictures

From Wikimedia Commons. The film crops, tints and inverts them, moves a camera over them, adds registration crosses and, on three of them, traces the tracks. Number plates of parked cars are blurred. Each keeps its own licence.

"""
TAIL = """
## Sound, type and tools

- All instruments and sounds are synthesized. Each particle's note follows its mass: a third of the octaves between two masses, moved to the nearest note of D Lydian, with the electron on the lowest D. The falling muon pairs and four-lepton collisions are played at pitches set by their measured masses.
- Type: [Spectral](https://github.com/google/fonts/tree/main/ofl/spectral), [IBM Plex Sans](https://github.com/google/fonts/tree/main/ofl/ibmplexsans), [IBM Plex Mono](https://github.com/google/fonts/tree/main/ofl/ibmplexmono), [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc) and [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc), under the SIL Open Font License. Formulas are set in Computer Modern by [Matplotlib](https://matplotlib.org/).
- Pronunciation check: [faster-whisper](https://github.com/SYSTRAN/faster-whisper), MIT.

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
