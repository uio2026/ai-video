# How to Boil an Egg · 如何煮一个鸡蛋

The simplest recipe in the world asks for two temperatures at once: about 85 °C for the white and 65 °C for the yolk, in the same shell. The pot has one setting, a hundred. So a patient guide explains what heat does to an egg, why it always arrives late, and which moment to choose, while a cook who is really quite hungry keeps interrupting. Each time she speaks we see the same table, and something more has gone from it.

| An egg of 60 g, straight from the fridge, into boiling water | |
|---|---|
| 6 minutes | the white holds, the yolk runs |
| 8 minutes | the rim has set, the middle hasn't made up its mind |
| 12 minutes | firm all the way, and still yellow |
| a bigger egg (70 g) | half a minute more |
| from the kitchen table (20 °C) | almost a minute less |
| at 3000 m, where water boils at 90 °C | a good minute more |

After that it goes into cold water, to stop the clock. People who are very young, old, pregnant or ill should take the twelve. At the end two pots in Naples do what can't be done.

If you have an egg, lower it into boiling water when the guide says "Now". The clock on the table starts at that word, and it is right.

## Goal

Let a viewer boil a better egg tonight and know why it worked.

- **Narration:** English. The guide is Kokoro's `bm_daniel`, a male voice (coin flip) with patience; the cook is `bf_alice`
- **Subtitles:** English-Chinese

## How it looks and sounds

A Dutch still life of about 1650 in which hardly anything moves: steam, a fly, embers, and the light of a window with a cross in it that wanders across the table during the film.

Everything on the table is a model in `table.glsl`, lit by a window and the sun, and then painted. `paint.glsl` gives every point the calmest of eight neighbourhoods, as a brush does, and `varnish.glsl` adds bristles that follow the shapes, canvas, varnish and a few cracks.

The eggs that are cut open are not illustrations. `egg.py` calculates how heat walks into an egg of two materials, second by second, and the paint in the cut takes its colour from the temperature that each spot has reached. The same file knows about bigger eggs, warmer eggs and mountains, and it finds by itself what the engineers in Naples found: two minutes at 100 °C and two at 30 °C, again and again, and the yolk stays near 65 °C.

A harpsichord plays above a bass of eight notes. From the word "Now" on, one beat is one second. In Naples the hands go back and forth between a high and a low keyboard while one note in the middle never changes.

## Watch

After a build, `out/How-to-Boil-an-Egg.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 3:37). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. `picture` paints only what is missing. While working on the table:

- `python egg.py` prints the temperatures in an egg, minute by minute
- `python film.py sheet NAME late,three` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render late` paints only that shot again and joins the film

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions, and the film's settings |
| `egg.py` | the heat in an egg |
| `voice.py`, `cues.py` | speech; the timeline, easing and captions |
| `table.glsl` | the table, everything on it, and the light |
| `mixin.glsl`, `paint.glsl`, `varnish.glsl` | from light to paint |
| `still.py` | the camera, the clock, the fly, and the way from calculation to picture |
| `scenes.py` | one function for each shot, and the list of what has been eaten |
| `score.py`, `band.py` | the harpsichord, the kitchen and the mix; the tools for them |
| `gpu.py`, `film.py`, `covers.py` | the machinery round OpenGL, rendering, the covers |
| `checks.py`, `verify.py` | the checks on the finished file; among them the clock, and that nothing returns to the table |

If the narration changes, `checks.py` makes sure that "you are halfway" is still said three minutes after "Now".

## Choices

- The times are for one stated size and one starting temperature, because "a few minutes" is how eggs go wrong.
- No brand of anything, and no famous painting copied.
- The cook is never seen. She says it was a long film.
