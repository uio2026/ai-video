"""Write CREDITS.md from the licence data recorded when the pictures were fetched."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from assets import PICTURES

known = json.loads(Path("build/credits.json").read_text(encoding="utf8"))
HEAD = """# Tomorrow, Imagined · 想象明天

A film by Uio and Claude. Original script, translation, drawing, animation, typography, score and synthesized sound. Microsoft Andrew (en-US-AndrewMultilingualNeural) reads the English text through edge-tts.

## Facts and dates

Checked in December 2026.

- Lucian of Samosata, *A True Story*, 2nd century AD; the narrator says the one true thing he will tell is that he is lying: [A True Story](https://en.wikipedia.org/wiki/A_True_Story)
- Kepler's *Somnium*, written in 1608 and printed in 1634, after his death: [Somnium](https://en.wikipedia.org/wiki/Somnium_(novel))
- Francis Godwin, *The Man in the Moone*, 1638, its hero carried by wild swans (gansas); Cyrano de Bergerac, *The States and Empires of the Moon*, 1657: [The Man in the Moone](https://en.wikipedia.org/wiki/The_Man_in_the_Moone), [Comical History of the States and Empires of the Moon](https://en.wikipedia.org/wiki/Comical_History_of_the_States_and_Empires_of_the_Moon)
- Margaret Cavendish, *The Blazing World*, 1666; Louis-Sébastien Mercier, *L'An 2440*, 1771: [The Blazing World](https://en.wikipedia.org/wiki/The_Blazing_World), [L'An 2440](https://en.wikipedia.org/wiki/L%27An_2440)
- The summer of 1816 after the eruption of Tambora, the ghost-story challenge at the Villa Diodati, *Frankenstein* (1 January 1818) and *The Last Man* (1826): [Frankenstein](https://en.wikipedia.org/wiki/Frankenstein), [The Last Man](https://en.wikipedia.org/wiki/The_Last_Man), [Year Without a Summer](https://en.wikipedia.org/wiki/Year_Without_a_Summer); Brian Aldiss argued in *Billion Year Spree* (1973) that *Frankenstein* is the first true science fiction novel
- Verne and Hetzel from *Five Weeks in a Balloon* (1863); *From the Earth to the Moon* (1865) and *Around the Moon* (1870): three men fired from Florida, recovered in the Pacific; USS *Nautilus* launched in 1954; Apollo 8, December 1968: [Voyages extraordinaires](https://en.wikipedia.org/wiki/Voyages_extraordinaires), [From the Earth to the Moon](https://en.wikipedia.org/wiki/From_the_Earth_to_the_Moon), [USS Nautilus (SSN-571)](https://en.wikipedia.org/wiki/USS_Nautilus_(SSN-571))
- Albert Robida's téléphonoscope, *Le Vingtième Siècle*, 1883: [Albert Robida](https://en.wikipedia.org/wiki/Albert_Robida)
- H. G. Wells, *The Time Machine* (1895, the year 802,701), *The War of the Worlds* (1898, which recalls the destruction of the Tasmanians), *The World Set Free* (1914, "atomic bombs"); Verne's remark that he used physics while Wells invented, in a 1903 interview: [H. G. Wells](https://en.wikipedia.org/wiki/H._G._Wells)
- Georges Méliès, *A Trip to the Moon*, 1902: [A Trip to the Moon](https://en.wikipedia.org/wiki/A_Trip_to_the_Moon)
- Rokeya Sakhawat Hossain, *Sultana's Dream*, *The Indian Ladies' Magazine*, Madras, 1905: [Sultana's Dream](https://en.wikipedia.org/wiki/Sultana%27s_Dream)
- E. M. Forster, *The Machine Stops*, 1909: [The Machine Stops](https://en.wikipedia.org/wiki/The_Machine_Stops)
- Karel Čapek, *R.U.R.*, written 1920, the word *robot* suggested by his brother Josef: [R.U.R.](https://en.wikipedia.org/wiki/R.U.R.)
- Yevgeny Zamyatin, *We*, written 1920–21, first published in English in 1924, banned in the Soviet Union: [We (novel)](https://en.wikipedia.org/wiki/We_(novel))
- Tsiolkovsky's rocket equation, 1903; Goddard read *The War of the Worlds* at 16 and launched the first liquid-fuelled rocket on 16 March 1926: [Robert H. Goddard](https://en.wikipedia.org/wiki/Robert_H._Goddard), [Konstantin Tsiolkovsky](https://en.wikipedia.org/wiki/Konstantin_Tsiolkovsky)
- Lu Xun's translation of *From the Earth to the Moon* (《月界旅行》, 1903) and its preface: "导中国人群以进行，必自科学小说始"
- *Amazing Stories*, April 1926; "science fiction" in *Science Wonder Stories*, 1929; the first World Science Fiction Convention, New York, July 1939: [Amazing Stories](https://en.wikipedia.org/wiki/Amazing_Stories), [Hugo Gernsback](https://en.wikipedia.org/wiki/Hugo_Gernsback), [Worldcon](https://en.wikipedia.org/wiki/Worldcon)
- John W. Campbell at *Astounding* from late 1937; Asimov's Three Laws ("Runaround", 1942) and "robotics" ("Liar!", May 1941, the Oxford English Dictionary's first citation): [Three Laws of Robotics](https://en.wikipedia.org/wiki/Three_Laws_of_Robotics), [Liar!](https://en.wikipedia.org/wiki/Liar!_(short_story))
- Arthur C. Clarke, "Extra-Terrestrial Relays", *Wireless World*, October 1945; the geostationary orbit at 35,786 km: [Geostationary orbit](https://en.wikipedia.org/wiki/Geostationary_orbit)
- *Brave New World* (1932), *Nineteen Eighty-Four* (1949), *Godzilla* (1954), Sputnik 1 (4 October 1957)
- J. G. Ballard, "Which Way to Inner Space?", *New Worlds*, 1962; *Dune* (1965); *The Left Hand of Darkness* (1969); *Solaris* (1961); *Roadside Picnic* (1972)
- *Star Trek* (1966); the first shuttle orbiter, planned as *Constitution*, was named *Enterprise* after a write-in campaign by fans and rolled out on 17 September 1976 with Gene Roddenberry and members of the cast: [NASA](https://www.nasa.gov/history/space-shuttle-enterprise-makes-its-public-debut/)
- *2001: A Space Odyssey* (1968); Earthrise, Apollo 8, 24 December 1968; Apollo 11, 20 July 1969
- *Star Wars* (1977); *Blade Runner* (1982), from *Do Androids Dream of Electric Sheep?* (1968); Gibson's "cyberspace" in "Burning Chrome" (1982) and *Neuromancer* (1984); *Akira* (1988); *Ghost in the Shell* (1995)
- Octavia E. Butler, *Parable of the Sower*, 1993; Mark Dery, "Black to the Future", 1993; Neal Stephenson, *Snow Crash*, 1992: [Afrofuturism](https://en.wikipedia.org/wiki/Afrofuturism), [Metaverse](https://en.wikipedia.org/wiki/Metaverse)
- Liu Cixin, *The Three-Body Problem*, serialized in *Science Fiction World* from 2006; Hugo Award for Best Novel 2015 in Ken Liu's translation, the first translated novel to win it; the 81st Worldcon in Chengdu, October 2023: [The Three-Body Problem](https://en.wikipedia.org/wiki/The_Three-Body_Problem_(novel))
- N. K. Jemisin, the first writer to win the Hugo for Best Novel three years running (2016–2018), for *The Broken Earth*; Kim Stanley Robinson, *The Ministry for the Future*, 2020

## What is drawn

- The Moon and the Earth are lit globes made from the Solar System Scope maps. For each age the Moon is drawn in its manner: engraved in lines that follow the globe and cross in the shadows, behind storm clouds, as a Victorian print, as Méliès's Moon, in two-ink pulp halftone, as a photograph, as a vector wireframe, and as it looks today.
- Drawn for the film: the night sea, Lucian's whirlwind, Kepler's view of the Earth from the Moon, Cavendish's two worlds, the counters of years, the dimmed Sun of 1816, rain and lightning, Verne's shot to the Moon, the Eloi and the Morlocks, Ladyland, Forster's cells, Zamyatin's glass city, Lu Xun's words in brush lettering, the pulp rocket, Clarke's ring of relay satellites (drawn at about half scale), the Sputnik trace, inner space, the ocean of Solaris, the visitors' litter, the static, cyberspace, and the three suns of Trisolaris. The three-body orbits are integrated from a perturbed figure-of-eight start, so they are truly chaotic; their scale is chosen for the frame.
- Asimov's Three Laws are paraphrased, not quoted. Lucian's line is paraphrased. The only quotation from a recent work is nine words from the opening sentence of *Neuromancer*, quoted for discussion.
- The era looks (old paper, a silent-film projector, pulp printing, Kodachrome, a cathode-ray screen) are laid over the frame after it is drawn; the captions are drawn after them.

## Pictures and footage

The film crops and tones them and moves slowly over them. Each keeps its own licence.

"""
TAIL = """
## Sound, type and tools

- The score and sounds are synthesized in Python (NumPy, SciPy and Numba): lyre and harpsichord by plucked-string synthesis, a recorder, a music box, a theremin, vibraphone and bass, analogue-style sawtooth voices through a ladder filter, drum machines, and the sounds of wind, fireworks, thunder, the sea, a projector, a typewriter, Sputnik's beeps, Apollo's 2525 Hz radio tone, a television's static and a modem's handshake, all made for the film.
- The piano is [Salamander Grand Piano V3](https://sfzinstruments.github.io/pianos/salamander/) by Alexander Holm, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), the samples shared with [Euphoria](../euphoria-video/).
- Type, under the SIL Open Font License: [Spectral](https://github.com/google/fonts/tree/main/ofl/spectral), [IBM Plex Sans](https://github.com/google/fonts/tree/main/ofl/ibmplexsans), [IM Fell English](https://github.com/google/fonts/tree/main/ofl/imfellenglish), [Bodoni Moda](https://github.com/google/fonts/tree/main/ofl/bodonimoda), [Playfair Display](https://github.com/google/fonts/tree/main/ofl/playfairdisplay), [Limelight](https://github.com/google/fonts/tree/main/ofl/limelight), [Alfa Slab One](https://github.com/google/fonts/tree/main/ofl/alfaslabone), [Michroma](https://github.com/google/fonts/tree/main/ofl/michroma), [VT323](https://github.com/google/fonts/tree/main/ofl/vt323), [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc), [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc) and [Ma Shan Zheng](https://github.com/google/fonts/tree/main/ofl/mashanzheng).
- Rendered with ModernGL, Pillow and FFmpeg.

## Terms that may limit publishing

- Share-alike pictures (CC BY-SA 2.0, 2.5, 3.0 and 4.0): those marked so above, among them the portraits of Le Guin, Lem, Delany, Gibson, Liu Cixin, Jemisin, Okorafor, Ted Chiang, Hao Jingfang and Kim Stanley Robinson, the Hugo Awards, Chiba, Kabukichō, the Commodore 64 and the first web server. Where the film counts as an adaptation of them, those shots carry share-alike terms alongside the film's own non-commercial licence.
- Attribution-only pictures (CC BY), the Solar System Scope maps (CC BY 4.0) and the piano samples (CC BY 3.0) need the credit given here.
- The pulp magazine covers from 1926 to 1930 are in the public domain in the United States by age; the later covers (1934–1952) are marked on Commons as public domain because their copyrights were not renewed. Check them before publishing outside the United States.
- The film names and briefly describes copyrighted works (from *Dune* to *The Ministry for the Future*) and quotes nine words of *Neuromancer*; it shows no images from them. *Star Trek*, *Star Wars*, *Godzilla*, *Blade Runner*, *Akira* and *Ghost in the Shell* are trademarks of their owners and appear only as titles.
- NASA photographs are in the public domain; NASA asks that its insignia and the appearance of its staff not be used to imply endorsement.

Original film, script and music follow [CC BY-NC 4.0](../../LICENSE-CONTENT.md). Code follows the [MIT licence](../../LICENSE). Third-party materials keep their own terms.
"""


def row(p, key):
    c = known[key]
    name = (p.get("commons") or p.get("video") or key).rsplit(".", 1)[0].replace("[", "(").replace("]", ")")
    terms = f"[{c['license']}]({c['license_url']})" if c.get("license_url") else c["license"]
    who = p.get("by") or c["author"]
    if not who or "unknown" in who.lower() or "anonymous" in who.lower():
        who = "author unknown"
    return f"- {p['note']}: [{name}]({c['page'].replace('(', '%28').replace(')', '%29')}), {who[:120]}, {terms}\n"


rows = [row(p, k) for k, p in PICTURES.items() if "commons" in p or "video" in p]
tex = [k for k, p in PICTURES.items() if "sss" in p]
rows.append(f"- Moon and Earth maps ({', '.join(PICTURES[k]['sss'] for k in tex)}): [Solar System Scope](https://www.solarsystemscope.com/textures/), INOVE, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)\n")
rows.append("- A frame of *A Trip to the Moon* (the capsule in the Moon's eye) is taken from the same Commons file as the clip.\n")
Path("CREDITS.md").write_text(HEAD + "".join(rows) + TAIL, encoding="utf8", newline="\n")
