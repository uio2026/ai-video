# Every Map Is Lying · 每张地图都在撒谎

A compass rose with a moustache explains why no flat map is right. Peel an orange, press the peel flat, and see what the orange thinks of it. Then follow the consequences: a sailor's map that makes Greenland as big as Africa, continents hung out to dry like wet underwear, a route to Los Angeles that only looks bent, a village that was invented to catch thieves and then opened a shop, and the only perfect map, to which the farmers objected. A sea monster who lives on the paper has objections of his own.

| Section | |
|---|---|
| An orange | Keep the shapes or keep the sizes |
| Mercator | A straight line that takes you to Rio |
| Greenland goes for a walk | And weighs in, fourteen to one |
| Equal areas | Laundry, a heart, and a cut through somebody's home |
| The flight | It's the paper that's bent |
| Which way is up | The south, for a moment |
| Agloe | The lie that opened a shop |
| A mile to the mile | Shut out the sun |
| The answer | What was the question? |

## Goal

Let a viewer understand why no flat map can be right, and ask of every map what it was made for.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's British voice `bm_daniel`, chosen because he sounds pleased with himself, as a compass should
- **Subtitles:** English-Chinese

## How it looks and sounds

An old engraved chart, coloured by hand. The coastlines are real, and every projection is computed: Mercator, Gall-Peters, Robinson, Werner's heart, Goode's interrupted homolosine, the globe, and the segments of an orange. They turn into each other point by point. The lines of water that follow each shore are drawn from the distance to the nearest land in every single frame, as an engraver would have done, only faster. The red circles are all the same size on the ball. What happens to them is what the map does.

One hornpipe runs through the film, and each map treats it as it treats the world. On Mercator's map the notes last longer the higher they are. On the map of equal areas every note is the same length. Where the world is cut open, the tune has gaps, and when the south is on top it is played upside down.

Something is missing from every map in the film. The narrator says sorry at the end.

## Watch

After a build, `out/Every-Map-Is-Lying.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 3:32). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the coastlines, the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=equal,up` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py at NAME orange:8 end:18` draws single moments
- `python film.py render equal` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `engraver.py` | coastlines, projections, water lines, hatching, hand colouring, paper and the captions |
| `scenes.py` | the compass rose, the monster, the people, and one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the hornpipe in all its projections, the sea, the pens and the mix, all synthesized |
| `assets.py`, `verify.py` | the coastlines and typefaces; the checks on the finished file |

## Choices

- The maps show continents and coasts, and no borders between countries.
- Greenland is really moved over the ball and then projected, so the size it shrinks to is right. The scale holds fourteen because the areas computed from the coastlines give 13.9.
- Each shot is encoded once, at delivery quality, so there is no separate master.
