"""Writes CREDITS.md: the sources of the facts, what the film simplifies, and every picture and film with its author, licence and address."""
import json, re, urllib.parse
from pathlib import Path
import scenes
from look import is_still
HERE = Path(__file__).resolve().parent; P = json.loads((HERE / 'pictures.json').read_text('utf8')); F = json.loads((HERE / 'films.json').read_text('utf8'))
HEAD = '''# Credits

Directed by Uio. Script, studio, music and edit by Claude Opus 5.6 in Claude Code. The photographs, paintings, prints and clips were made by others and are listed below.

## Sources of the facts

- **The street:** [Boulevard du Temple](https://en.wikipedia.org/wiki/Boulevard_du_Temple_(photograph)), with the date (1838 or 1837), the exposure of several minutes, the doubt about the second figure and the plaque *Un détail imprévu* of 15 October 2026; [PetaPixel](https://petapixel.com/2026/10/22/researchers-pinpoint-the-exact-location-of-first-ever-photo-of-a-human/) on how the spot was found; [Smarthistory](https://smarthistory.org/daguerre-paris-boulevard).
- **The dark room:** [Camera obscura](https://en.wikipedia.org/wiki/Camera_obscura) for the followers of Mozi, Ibn al-Haytham and Gemma Frisius; [EBSCO](https://www.ebsco.com/research-starters/arts-and-entertainment/camera-obscura). Barbaro's spectacle lens: [Florida State University](https://micro.magnet.fsu.edu/optics/timeline/people/barbaro.html) and [the Encyclopædia Britannica of 1911](https://circuitousroot.com/oldstuff/library-of-antiquarian-technology/optics/eb11-joley-waterhouse-camera-obscura/p-106.html).
- **Niépce:** [Harry Ransom Center](https://www.hrc.utexas.edu/niepce-heliograph/), which now speaks of several days; the older estimate is [eight hours](https://historyofinformation.com/detail.php?id=3665).
- **Daguerre, the gift and the patent:** [Daguerreotype](https://en.wikipedia.org/wiki/Daguerreotype) and the [Intellectual Property Office](https://ipo.blog.gov.uk/2025/08/07/a-snapshot-of-innovation). **The latent image:** [Latent image](https://en.wikipedia.org/wiki/Latent_image) and [*Physics Today*](https://physicstoday.aip.org/features/physics-of-the-photographic-latent-image). **Talbot's window:** [Science Museum Group](https://collection.sciencemuseumgroup.org.uk/objects/co17291/windows-from-inside-south-gallery-lacock-abbey) and the [Talbot Catalogue Raisonné](https://talbot.bodleian.ox.ac.uk/search/catalog/artifact-4085).
- **Portraits:** [Library of Congress](https://blogs.loc.gov/loc/2022/07/robert-cornelius-and-the-first-selfie/) and [Guinness World Records](https://www.guinnessworldrecords.com/world-records/114019-first-selfie) on Robert Cornelius; [National Library of Wales](https://www.library.wales/discover/digital-gallery/photographs/mary-dillwyns-llysdinam-album) on Willy's album; [*Time*](https://time.com/4568032/smile-serious-old-photos) on serious faces.
- **Faster:** [Petzval lens](https://en.wikipedia.org/wiki/Petzval_lens); [National Science and Media Museum](https://blog.scienceandmediamuseum.org.uk/a-brief-guide-to-photographs-on-glass) and [Royal Collection Trust](https://www.rct.uk/group/381/content/explore/themes/photographic-technologies/wet-collodion-negative-glass-plate) on photographs on glass; [*The Horse in Motion*](https://en.wikipedia.org/wiki/The_Horse_in_Motion) and [IEEE Spectrum](https://spectrum.ieee.org/june-1878-muybridge-photographs-a-galloping-horse).
- **The button:** [Smithsonian](https://si.edu/object/nmah_760118) on the Kodak; [Leica](https://leica-camera.com/en-int/photography/100-years/the-history-of-the-leica-I) on Oskar Barnack; [Harvard Business School](https://www.library.hbs.edu/hc/polaroid/instant-photography/the-idea-of-instant-photography) on Edwin Land.
- **Colour:** S. Klein and P. Elter on Maxwell's ribbon, [*Heritage* (2023)](https://www.mdpi.com/2571-9408/6/2/54); [National Science and Media Museum](https://blog.scienceandmediamuseum.org.uk/autochromes-the-dawn-of-colour-photography/) on the autochrome.
- **Numbers:** [NIST](https://www.nist.gov/node/741666) on Walden's picture; [Nokia Bell Labs](https://www.nokia.com/bell-labs/about/history/innovation-stories/charge-coupled-device/) on the chip that was meant to be a memory; [IEEE Spectrum](https://spectrum.ieee.org/first-digital-camera-history) and [PetaPixel](https://petapixel.com/how-steve-sasson-invented-the-digital-camera/) on Steven Sasson and his bosses; [Bayer filter](https://en.wikipedia.org/wiki/Bayer_filter); [JPL](https://www.jpl.nasa.gov/news/queen-elizabeth-prize-honors-digital-imaging-pioneers/) on Eric Fossum.
- **The phone at night:** [Google Research](https://research.google/blog/night-sight-seeing-in-the-dark-on-pixel-phones/) on how many pictures are laid on top of each other, and [the help page](https://support.google.com/pixelcamera/answer/9708795?hl=en), which says "Hold still for a few seconds".
- **The black holes:** Event Horizon Telescope Collaboration, [paper IV on Sagittarius A*](https://arxiv.org/abs/2311.08697) for the changes within minutes, and [an overview](https://arxiv.org/abs/1410.2899) for M87*, which changes far more slowly.

## What the film simplifies

- **"The first person in any photograph"** is said with "probably": older portraits are claimed for 1837, and none is certain. The street was photographed in 1838 or a year earlier.
- **The sum at the end** is real. Every frame from the first to the closing of the shutter has been added up, and `python verify.py plate` does it again from the finished file. The man was put into every frame on purpose, cut out of Daguerre's plate. He darkens plain places by about one percent and busy ones by up to six. "Developing" means that the even fog is taken away and the differences are made larger.
- **The dark box** is a computer picture. The image on its back wall follows the geometry of a real one: how large it is, that it is upside down, and how wide the hole smears every point. Its brightness is only roughly right, because a real one would be far darker.
- **The boots in grey** are drawn as plates that see only blue and violet would show them, and so red turns nearly black.
- **Four atoms, a billion times:** the sources give three to six atoms, and a gain of up to several billion.
- **Petzval's helpers** are given as eight gunners and two or three corporals. **The lens in Cornelius's camera,** how long he sat and whether he ran are not known for certain.
- **Maxwell's ribbon:** that ultraviolet saved it is the usual explanation since 1961, and the original plates don't exist any more.
- **The boots as Sasson's camera would have seen them,** in the mosaic of filters and on the phone at night, are calculated from the studio picture.
- **Much is left out,** among it Hippolyte Bayard, Anna Atkins, John Herschel, stereoscopes, the cinema's own history, X-rays, autofocus and everything about what photographs have done to us.
- Small pictures were enlarged with a neural network, which sharpens edges. No face was altered or animated.

## Pictures and clips

All from Wikimedia Commons. Those under CC BY or CC BY-SA keep that licence: whoever reuses them has to name the author, and for CC BY-SA share changes under the same terms. "No restrictions" means that the museum knows of no rights in them.

| In the film | File | Author | Licence |
|---|---|---|---|
'''
TAIL = '''
## Made by others

- **Things in the studio:** [Rubber Boots](https://polyhaven.com/a/rubber_boots), [Camera 01](https://polyhaven.com/a/Camera_01), [Pocket Watch](https://polyhaven.com/a/pocket_watch), [Wooden Stool 02](https://polyhaven.com/a/wooden_stool_02), the wood [Rosewood Veneer 1](https://polyhaven.com/a/rosewood_veneer1) and the light [Studio Small 09](https://polyhaven.com/a/studio_small_09), all from Poly Haven (CC0). The boots were green and had a maker's name.
- **Voice:** invented from a written description with [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) 1.7B (Apache License 2.0). It is nobody's voice.
- **Instruments:** [MuseScore_General](https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/) sound font (MIT License). The music was written for this film, and all sounds are synthesized. The crowd in Paris is the narrator, sixteen times.
- **Networks:** [Depth Anything V2 Small](https://huggingface.co/onnx-community/depth-anything-v2-small) (Apache License 2.0) estimates distances, and [Real-ESRGAN](https://huggingface.co/SceneWorks/real-esrgan-onnx) (BSD 3-Clause) enlarges small pictures.
- **Type:** [Barlow](https://fonts.google.com/specimen/Barlow) by Jeremy Tribby and [Noto Sans SC](https://fonts.google.com/noto/specimen/Noto+Sans+SC) (both SIL Open Font License 1.1).
- **Software:** Blender, Python, NumPy, SciPy, ModernGL, Skia, OpenCV, OpenEXR, ONNX Runtime, tinysoundfont, faster-whisper (with OpenAI's Whisper, MIT), FFmpeg.
'''
B = scenes.all_beats(); used, films = [], []
for b in B:
    if b['k'] and not is_still(b['k']) and b['k'] not in used: used.append(b['k'])
    if 'film' in b and b['film'][0] in F and b['film'][0] not in films: films.append(b['film'][0])
clean = lambda s: re.sub(r'\s+', ' ', s.replace('|', '/')).strip() or 'unknown'
row = lambda k, D: f"| {scenes.N[k][0]} | [{D[k]['file'].replace('|', '/').replace('[', '(').replace(']', ')')}](https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(D[k]['file'].replace(' ', '_'))}) | {clean(D[k]['author'])} | {D[k]['license']} |"
rows = [row(k, P) for k in used] + [row(k, F) for k in films]; (HERE / 'CREDITS.md').write_text(HEAD + '\n'.join(rows) + '\n' + TAIL, 'utf8', newline='\n'); print(len(used), 'pictures and', len(films), 'films credited; licences:', sorted({P[k]['license'] for k in used} | {F[k]['license'] for k in films}))
