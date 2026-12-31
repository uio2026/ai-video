# Lost Property · 失物招领

A wordless short, two and a quarter minutes long. A red umbrella is left behind on the last train and given a shelf and a paper tag. Then a storm breaks the window open. The umbrella goes home across the city, is blown inside out, stops for a cat, and gets there at the exact moment when it stops raining.

| Time | |
|---|---|
| 0:00 | The last train |
| 0:11 | The shelf, and how to get off it |
| 0:25 | Over the roofs |
| 0:34 | An umbrella rolls in circles, and other indignities |
| 0:45 | Somebody is wetter |
| 0:59 | Two passengers, by air and by water |
| 1:23 | Home, and one drop |
| 1:53 | The morning train |

## Goal

Make the viewer root for an umbrella, and laugh when all of it was for nothing, nearly.

- **Narration:** none
- **Subtitles:** none; the title and the closing credit are the only words

## How it looks and sounds

Everything is computed, with no models, photographs or generated images. The rain city is a set of shapes described by formulas, with lamps, wet stone and puddles that really mirror what stands above them. Nobody has much of a face, and the umbrella has none. It acts with its handle, its ribs and its whole shape.

The umbrella is also a small simulation. Each of its eight ribs is a spring with two resting shapes, bent down or blown inside out, and all of them feel the same gusting wind. So it flutters, sags, pops and pops back. When it lies on its side it rolls round its own handle, as open umbrellas do.

The waltz is for accordion, violin, plucked strings and a music box. Rain has a different voice for every place it falls on: glass, stone, water, crates, and cloth from below. When the rain stops, so does the band.

## Watch

After a build, `out/Lost-Property.mp4` is the film (1920 × 1080, 30 fps, stereo, 2:13). The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists what the film was made with.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card. Linux should work with the same packages but was not tested; macOS stops at OpenGL 4.1 and can't draw the picture. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads two typefaces. `./clean.ps1` and `./clean.sh` remove rendered output and keep the typefaces.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `sound`, `covers`, `picture`, `export` and `verify`. While working on a shot:

- `python film.py sheet 45 59 1` puts one frame a second, from 0:45 to 0:59, on `build/sheet.jpg`
- `python film.py still 74.6` draws one frame
- `python film.py render cat` renders only that shot again and joins the film

| File | Purpose |
|---|---|
| `scenes.py` | the storyboard: one function for each shot, and the wind |
| `world.py` | the renderer, the springs, and helpers that pose the umbrella, the cat and the passenger |
| `night.glsl`, `post.glsl` | the five places and everybody in them; falling rain, glow and the finish |
| `film.py`, `covers.py` | lettering, rendering and the covers |
| `score.py` | the waltz, the weather and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- The umbrella never gets eyes. The cat has enough for both.
- The passenger is not unkind, only forgetful, and is forgiven.
- Each shot is encoded once, at delivery quality, so there is no separate master.
