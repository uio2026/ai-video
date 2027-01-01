"""Writes CREDITS.md: the sources of the facts, what the film simplifies, and every picture and clip with its author, licence and address."""
import json, re, urllib.parse
from pathlib import Path
import scenes
HERE = Path(__file__).resolve().parent; P = {**json.loads((HERE / 'pictures.json').read_text('utf8')), **json.loads((HERE / 'films.json').read_text('utf8'))}
HEAD = '''# Credits

Directed by Uio. Script, plans, music and edit by Claude Opus 5.6 in Claude Code. The photographs, plates and clips were made by others and are listed below.

## Sources of the facts

- **The daisy:** [BSBI](https://fermanagh.bsbi.org/bellis-perennis-l) on around 125 flowers in a head (14 to 152 yellow and 18 to 59 white ones have been counted), and on how it closes at night.
- **When:** [Florigen](https://en.wikipedia.org/wiki/Florigen) and [The Node](https://thenode.biologists.com/new-developments-in-a-decades-old-quest-on-flowering/uncategorized/) on Mikhail Chailakhyan (1936) and the protein FT (2005 to 2007); [a review of florigen](https://pmc.ncbi.nlm.nih.gov/articles/PMC4489636); [counting the cold](https://pmc.ncbi.nlm.nih.gov/articles/PMC7816851). **Bamboo:** [*National Geographic*](https://www.nationalgeographic.com/science/article/bamboo-mathematicians).
- **For whom:** [Tong and others (2023)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10517183/) and [Ollerton and others (2011)](https://nectar.northampton.ac.uk/id/eprint/3763/) for nine in ten; [US Forest Service](https://www.fs.usda.gov/wildflowers/pollinators/What_is_Pollination/syndromes.shtml) on bees, birds and moths; Ralph Simon and others, ["Floral acoustics"](https://www.bristol.ac.uk/news/2011/7807.html), *Science* (2011), on the leaf that sends back the bat's call; [Helicodiceros](https://en.wikipedia.org/wiki/Helicodiceros) and [*Nature* (2002)](https://link.springer.com/article/10.1038/420625a) on the dead-horse arum; [Oxford University Press](https://blog.oup.com/2015/06/sexual-deception-orchids/) on orchids that don't pay.
- **Darwin's orchid:** [*Evolution: Education and Outreach*](https://link.springer.com/article/10.1007/s12052-009-0192-6) and [a review of 2012](https://agris.fao.org/search/en/records/65de309c0f3e94b9e5cba037).
- **The four rings:** [a look back at Coen and Meyerowitz (1991)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10600569/). **Stamens that turn into petals:** ["Tinkering with the C-Function" (2010)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2823793/).
- **Where they came from:** [Friis, Pedersen and Crane](https://pmc.ncbi.nlm.nih.gov/articles/PMC2838257) on the early fossils and Darwin's letter of 22 July 1879; [Guinness World Records](https://www.guinnessworldrecords.com/world-records/720846-earliest-flowers) on *Montsechia*; [University of Bristol (2021)](https://www.bristol.ac.uk/news/2021/january/jurassic-gap.html) on an older origin; Sauquet and others, [*Nature Communications* (2017)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5543309), on the first flower; Zuntini and others, [*Nature* (2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11111409), and the [Natural History Museum](https://www.nhm.ac.uk/press-office/press-releases/vast-dna-tree-of-life-for-plants-revealed-by-global-team-of-scie.html) for 330,000 kinds.
- **Families:** [GBIF](https://gbif.org/species/113579929) for more than 32,000 kinds in the daisy family.
- **Saffron:** [University of Vermont](https://www.uvm.edu/~saffron/pages/factsheets/SaffronbythenumbersJan2020.pdf), and [Saffron](https://en.wikipedia.org/wiki/Saffron) for the range. **Grain:** [iNaturalist](https://www.inaturalist.org/guide_taxa/351348) for half of the world's calories from rice, maize and wheat.
- **Edmond Albius:** [Linnean Society](https://linnean.org/news/2019/10/16/edmond-albius), [Europeana](https://www.europeana.eu/stories/edmond-albius), [*Nautilus*](https://nautil.us/the-boy-who-was-king-of-vanilla-522772).

## What the film simplifies

- **Four rings** are the plan of most flowers, and not of all. Some parts stand in a spiral, and many flowers have only stamens or only carpels.
- **The plans** in the film show how many parts there are, and not their true shapes. Peas have joined stamens, and mints have four stamens of two lengths.
- **Ultraviolet photographs** are translations into colours or greys that we can see. They don't show what a bee sees.
- **Who visits whom** is rarely so exclusive. Most flowers have several kinds of guests.
- **The bat's call** is made so low that we can hear it. The hum of wings is synthesized, at about the right pitch for each animal.
- **Darwin's moth** was described in 1903 from a specimen. That it visits this orchid was seen only in the 1990s. Some wrote that the prediction was absurd, and others agreed with Darwin.
- **The oldest flowers** are argued about, and so is what Darwin meant by his mystery. Estimates from genes reach far back into the Jurassic or beyond.
- **The first flower** is a reconstruction from 792 living kinds. Its authors are fairly sure of the circles of three, and less sure of the carpels, which may have stood in a spiral. The labels of their figure are left out.
- **Albius** was probably not the first person to pollinate vanilla by hand, but his method is the one that spread. Accounts differ on how he became free. The film says only what they agree on.
- **The daisy that opens** at the end is shown with time-lapse footage of its relative, the salsify, and the note on the screen says so. The closing is the same clip, played backwards.
- **Stamens into petals:** several genes are at work, and in many double flowers other parts multiply, too.
- **The time-lapse clips** run faster than they were published, and small clips and pictures were enlarged.

## Pictures and clips

Nearly all from Wikimedia Commons. Those under CC BY or CC BY-SA keep that licence: whoever reuses them has to name the author, and for CC BY-SA share changes under the same terms.

| In the film | File | Author | Licence |
|---|---|---|---|
'''
TAIL = '''
## Made by others

- **Voice:** invented from a written description with [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) 1.7B (Apache License 2.0). It is nobody's voice.
- **Instruments:** [MuseScore_General](https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/) sound font (MIT License). The music was written for this film, and all sounds are synthesized.
- **Networks:** [Depth Anything V2 Small](https://huggingface.co/onnx-community/depth-anything-v2-small) (Apache License 2.0) estimates distances, and [Real-ESRGAN](https://huggingface.co/SceneWorks/real-esrgan-onnx) (BSD 3-Clause) enlarges small pictures.
- **Type:** [Figtree](https://fonts.google.com/specimen/Figtree) by Erik Kennedy and [Noto Sans SC](https://fonts.google.com/noto/specimen/Noto+Sans+SC) (both SIL Open Font License 1.1).
- **Software:** Python, NumPy, SciPy, ModernGL, Skia, OpenCV, ONNX Runtime, tinysoundfont, faster-whisper (with OpenAI's Whisper, MIT), FFmpeg.
'''
used = []
for b in scenes.all_beats():
    k = b['k'] or ('film' in b and b['film'][0])
    if k and k not in used: used.append(k)
clean = lambda s: re.sub(r'\s+', ' ', s.replace('|', '/')).strip() or 'unknown'
OTHER = dict(foxglove='Foxglove', datura2='Thorn apple', hazel='Hazel', centropogon='Centropogon', sunhead='Sunflower', plumeria='Frangipani, behind the title')
def row(k):
    p = P[k]; f = p['file'].replace('|', '/').replace('[', '(').replace(']', ')'); return f"| {scenes.N[k][0] if k in scenes.N else OTHER[k]} | [{f}]({p.get('page') or 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(p['file'].replace(' ', '_'))}) | {clean(p['author'])} | {p['license']} |"
(HERE / 'CREDITS.md').write_text(HEAD + '\n'.join(map(row, used)) + '\n' + TAIL, 'utf8', newline='\n'); print(len(used), 'pictures and clips credited; licences:', sorted({P[k]['license'] for k in used}), '; not used:', sorted(set(P) - set(used)))
