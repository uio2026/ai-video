# Plan: The Slowest Crash · 最慢的车祸

Film 2 of [the batch of ten](../specs/2026-12-22-ten-films-design.md). Folder `moving-earth-video`. Voice: Kokoro `bf_emma` (female, coin flip), speed .93. The spoken film is 351 s long with 15 shots.

## Steps

- [x] Research (sources below)
- [x] Script: `script.py`
- [x] Voice: `voice.py`, `build/timeline.json`
- [ ] Look: one finished test picture
- [ ] Picture: every shot
- [ ] Sound
- [ ] Export, covers, checks
- [ ] Papers and commit

The folder is not committed before the film is finished, because the repository check asks for every folder to be in the film table with all its papers.

## Look

Modelling clay on a turntable under a soft studio lamp: thumbprints, tool marks, pieces that don't quite meet. A ray-marched GPU scene (ModernGL, OpenGL 4.3) in the manner of `cloud-shepherd-video/world.py`: sub-frames for smooth edges and motion, one encode for each shot, three workers.

- **Globe:** blue clay ball with raised continents. The land comes from the Müller and others 2019 plate model: turn each coastline polygon by its plate's rotation at age t (`Muller_etal_2019_CombinedRotations.rot`, coastlines in `StaticGeometries/Coastlines`), draw it into an equirectangular mask every 2 million years, and blend neighbouring masks as distance fields. India's speed can be read from the same file.
- **Block:** a slab cut with a wire, in coloured layers, for the ridge, the stripes, the sinking plate, the collision and the summit. The shells sit in one pale layer that the viewer can follow from the sea floor to the summit.
- **Form:** the insurer's claim form on paper with a rubber stamp. It returns in *claim*, *still* and *fault*.
- **Captions:** English over Chinese, clear of the picture's middle.

## Shots

| Shot | Picture |
|---|---|
| hook | A clay summit in the clouds; a finger-sized shell sticks out of the rock |
| title | Two slabs bump, very slowly; the title is pressed into the clay |
| claim | The form; boxes are ticked; "still moving: yes" |
| fit | South America and Africa on the globe, slid together |
| wegener | The reptile on both coasts, a mountain range that joins up, all land in one piece; the engine is thrown out with the evidence |
| tharp | A desk with a lamp; the ridge rises line by line; the crack; earthquakes as pins in the crack |
| stripes | The block spreads from the middle; stripes match left and right |
| sink | The floor bends and sinks and pulls the rest behind it, beside a tablecloth sliding off a table |
| india | The globe from 130 million years ago to today; then the block: shells, contact, folds, summit |
| still | The form again; a fingernail and a mountain, both growing |
| quake | No joke, no music: still clay, one crack, then small lit houses |
| edges | Pins draw the plate edges on the globe |
| future | Two possible globes, marked "a guess" |
| fault | The last question of the form; back to the shell on the summit |
| credit | The turntable keeps turning, very slightly |

## Sound

A slow, heavy tango for two partners who can't let go (bandoneon, double bass, piano, violin, all synthesized). Clay, stone and a rubber stamp as percussion. Silence under *quake*.

## Facts

Checked by web search on 2026-12-22 from search summaries. Open the pages before writing `CREDITS.md`.

- Summit limestone with fragments of trilobites, brachiopods, ostracods and crinoids: [Montana State University](https://montana.edu/everest/facts/summit-limestone.html), [IUGS](https://iugs-geoheritage.org/?p=3648)
- India moved about 9 m a century 80 million years ago, met Asia 40–50 million years ago and slowed by about half; the Himalayas rise more than 1 cm a year: [USGS](https://pubs.usgs.gov/gip/dynamic/himalaya.html). Faster peaks, up to 18 cm a year: [Pusok and Stegman, 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7202883)
- Wegener's lecture of 6 January 1912 and the missing engine: [APS News](https://www.aps.org/apsnews/2019/01/alfred-wegener-theory-continental-drift), [AWI](https://www.awi.de/en/about-us/service/press/single-view/the-copernicus-of-geosciences-alfred-wegener-presented-his-revolutionary-theory-of-continental-drift-100-years-ago.html)
- Mesosaurus in southern Africa and eastern South America, about a metre long, a coastal sea animal and not a freshwater one: [Wikipedia](https://en.wikipedia.org/wiki/Mesosaurus)
- Tharp, the rift, "girl talk" and the earthquakes: [WHOI](https://www.whoi.edu/?p=34541), [Smithsonian](https://www.smithsonianmag.com/history/seeing-believing-how-marie-tharp-changed-geology-forever-180960192/), [AIP](https://www.aip.org/library/marie-tharps-discovery-of-the-mid-ocean-ridge-rift-valley-in-1952)
- Morley, Vine and Matthews: [Wikipedia](https://en.wikipedia.org/wiki/Vine%E2%80%93Matthews%E2%80%93Morley_hypothesis), [Geological Society](https://www.geolsoc.org.uk/Plate-Tectonics/Chap1-Pioneers-of-Plate-Tectonics/Vine-and-Matthews.html)
- Sinking plates as the strongest force, with an open debate about the mantle's part: [Open textbook](https://opentextbc.ca/physicalgeology2ed/chapter/10-5-mechanisms-for-plate-motion/), [Wikipedia](https://en.wikipedia.org/wiki/Slab_pull)
- Oldest rocks, about four billion years: [AMNH](https://www.amnh.org/exhibitions/permanent/planet-earth/how-has-the-earth-evolved/the-earth-s-crust/the-oldest-rocks-and-minerals-on-earth/the-oldest-known-rock)
- Plate model, CC BY 4.0: [Zenodo 11601026](https://zenodo.org/records/11601026)

Still to check: the age of the oldest sea floor, the speed at the San Andreas fault, the number of plates, the future scenarios, fingernail growth, and that women could not sail on the survey ships in 1952.
