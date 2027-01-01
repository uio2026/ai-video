"""Writes CREDITS.md: the sources of the facts, what the film simplifies, and every picture with its author, licence and address."""
import json, re, urllib.parse
from pathlib import Path
import scenes
from look import is_still
HERE = Path(__file__).resolve().parent; P = json.loads((HERE / 'pictures.json').read_text('utf8'))
HEAD = '''# Credits

Directed by Uio. Script, eggs, music and edit by Claude Opus 5.6 in Claude Code. The paintings, prints and photographs were made by others and are listed below.

## Sources of the facts

- **Brunelleschi's egg:** the story is in Vasari's *Lives*, and it is probably invented. That it was told of Brunelleschi before it was told of Columbus: [Egg of Columbus](https://en.wikipedia.org/wiki/Egg_of_Columbus) and [*Cuadernos de Filología Italiana*](https://revistas.ucm.es/index.php/CFIT/en/article/view/60872). **The dome:** [Museo Galileo](https://brunelleschi.imss.fi.it/itineraries/multimedia/TheDomeStructure.html) for the four million bricks, [National Geographic](https://www.nationalgeographic.com/culture/article/140210-duomo-florence-brunelleschi-cathedral-architecture), and [Princeton University](https://www.princeton.edu/news/2020/05/21/double-helix-masonry-researchers-uncover-secret-italian-renaissance-domes) on the herringbone.
- **The word:** [Getty](https://www.getty.edu/news/did-artists-in-the-renaissance-know-they-were-in-the-renaissance) and [The Collector](https://www.thecollector.com/what-does-the-word-renaissance-mean/) on Vasari's *rinascita*, Jules Michelet (1855) and Jacob Burckhardt (1860).
- **Poggio and Lucretius:** [Linda Hall Library](https://www.lindahall.org/about/news/scientist-of-the-day/poggio-bracciolini) and [History of Information](https://www.historyofinformation.com/detail.php?id=3218).
- **Egg yolk:** Cennino Cennini, *The Craftsman's Handbook*, translated by D. V. Thompson, chapter 147 ([Internet Archive](https://archive.org/details/illibrodellarte1933cenn)): the yolk of a town hen for young faces, the redder one of country hens for "aged and swarthy persons".
- **Piero's egg:** [Pinacoteca di Brera](https://pinacotecabrera.org/en/), [Brera Madonna](https://en.wikipedia.org/wiki/Brera_Madonna) with the long argument about it; Millard Meiss, "Not an Ostrich Egg?", *The Art Bulletin* (1975). **Perspective:** [Smarthistory](https://smarthistory.org/linear-perspective) on Brunelleschi's experiment.
- **Oil and Bruges:** [Uffizi](https://uffizi.it/en/artworks/adoration-of-the-shepherds-with-angels-and-saints-recto-annunciation-verso) and [Portinari Altarpiece](https://en.wikipedia.org/wiki/Portinari_Altarpiece) on its arrival in 1483 and Ghirlandaio's answer.
- **Printing:** [History of Information](https://historyofinformation.com/detail.php?id=27) for presses in 282 towns by 1500, [Incunable](https://en.wikipedia.org/wiki/Incunable), and [Aldus Manutius](https://en.wikipedia.org/wiki/Aldus_Manutius).
- **Leonardo:** [Cenacolo Vinciano](https://cenacolovinciano.org/en/museum/backstage/) on egg tempera on a dry wall and the visitor of 1517, Antonio de Beatis; [*Leda*](https://en.wikipedia.org/wiki/Leda_and_the_Swan_(Leonardo)) on the lost painting.
- **The Taíno:** [Florida Museum](https://www.floridamuseum.ufl.edu/histarch/research/haiti/en-bas-saline/taino-culture/) and [Taíno genocide](https://en.wikipedia.org/wiki/Ta%C3%ADno_genocide), which gives the range of estimates and about 32,000 people in 1514.
- **Saint Peter's:** [the Vatican](https://www.vatican.va/content/vatican/en/ra/cupolone-lanterna.html) and [Renaissance domes](https://en.wikipedia.org/wiki/History_of_Italian_Renaissance_domes) on the dome that became steeper.
- **Luther and Erasmus:** [World History Encyclopedia](https://www.worldhistory.org/article/1902/medieval-indulgence--martin-luther/) and [Ninety-five Theses](https://en.wikipedia.org/wiki/Ninety-five_Theses), number 86; Erasmus to Johannes Caesarius, 16 December 1524, quoted in [*The Spectator*](https://archive.spectator.co.uk/article/22nd-april-1916/12/erasmus-and-luther).
- **Coiter's hens:** [his own account](https://summagallicana.it/Coiterpullus/Coiterpullus_ingl.htm), with two hens and twenty-three eggs in May 1564.
- **Kepler's egg:** [Astronomia nova](https://en.wikipedia.org/wiki/Astronomia_nova) and [*Kepler's battle with the Mars orbit*](https://studenttheses.uu.nl/handle/20.500.12932/19118).
- **Women:** Joan Kelly, "Did Women Have a Renaissance?" (1977); [History Today](https://www.historytoday.com/node/55784); [Columbia University](https://news.columbia.edu/node/2546) on Sofonisba Anguissola.
- **The old woman:** [National Galleries of Scotland](https://www.nationalgalleries.org/art-and-artists/5531/old-woman-cooking-eggs).

## What the film simplifies

- **Brunelleschi and the egg** is a story, and the film says so. So is the ostrich egg's meaning: there are several readings.
- **Erasmus** is paraphrased. His Latin says that the bird was "very unlike" a hen.
- **"Jan van Eyck was here, 1434"** translates *Johannes de eyck fuit hic*, which can also mean that he was this man's guest or witness.
- **Plato and Michelangelo in Raphael's fresco:** the figure in front is usually taken for Michelangelo, and "probably" is as far as one can go.
- **Michelangelo's poem** is shortened. In the original: *non sendo in loco bon, né io pittore*.
- **The Ninety-five Theses** were famous in a great many towns within months, and not literally in every one.
- **The path of Mars** is drawn far more stretched than it is. On the true scale nobody could tell the circle, the egg and the ellipse apart, and the measured points are placed for the eye.
- **Kepler's error** of eight minutes of arc is about a quarter of the Moon's width. It belonged to a clever arrangement of circles, and not to the plain circle that the film shows.
- **The red point** in Coiter's egg beats in the film at a calm human pace. A chick's heart is faster.
- **The eggs** are computer pictures. Nobody has painted over, sharpened or animated a historical painting. Small pictures were enlarged with a neural network, which sharpens edges.
- **Much is left out,** among it music, the theatre, Machiavelli, Titian and Venice, Dürer, the Ottoman world, and everything about clothes and food except eggs.

## Pictures

All from Wikimedia Commons. Those under CC BY or CC BY-SA keep that licence: whoever reuses them has to name the author, and for CC BY-SA share changes under the same terms.

| In the film | File | Author | Licence |
|---|---|---|---|
'''
TAIL = '''
## Made by others

- **Voice:** invented from a written description with [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) 1.7B (Apache License 2.0). It is nobody's voice.
- **Instruments:** [MuseScore_General](https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/) sound font (MIT License). The chords are dance patterns of the sixteenth century, the music over them was written for this film, and all sounds are synthesized, the hen included.
- **Networks:** [Depth Anything V2 Small](https://huggingface.co/onnx-community/depth-anything-v2-small) (Apache License 2.0) estimates distances, and [Real-ESRGAN](https://huggingface.co/SceneWorks/real-esrgan-onnx) (BSD 3-Clause) enlarges small pictures.
- **Type:** [EB Garamond](https://fonts.google.com/specimen/EB+Garamond) by Georg Duffner and Octavio Pardo, after Claude Garamont, and [Noto Serif SC](https://fonts.google.com/noto/specimen/Noto+Serif+SC) (both SIL Open Font License 1.1).
- **Software:** Blender, Python, NumPy, SciPy, ModernGL, Skia, OpenCV, OpenEXR, ONNX Runtime, tinysoundfont, faster-whisper (with OpenAI's Whisper, MIT), FFmpeg.
'''
used = []
for b in scenes.all_beats():
    if b['k'] and not is_still(b['k']) and b['k'] not in used: used.append(b['k'])
clean = lambda s: re.sub(r'\s+', ' ', s.replace('|', '/')).strip() or 'unknown'
row = lambda k: f"| {scenes.N[k][0]} | [{P[k]['file'].replace('|', '/').replace('[', '(').replace(']', ')')}](https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(P[k]['file'].replace(' ', '_'))}) | {clean(P[k]['author'])} | {P[k]['license'].replace('PDM-owner', 'Public domain')} |"
(HERE / 'CREDITS.md').write_text(HEAD + '\n'.join(map(row, used)) + '\n' + TAIL, 'utf8', newline='\n'); print(len(used), 'pictures credited; licences:', sorted({P[k]['license'] for k in used}), '; not used:', sorted(set(P) - set(used)))
