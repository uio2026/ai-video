# Point Five Oh Six · 点五零六

In the winter of 1961 a man typed .506 instead of .506127 and went for a coffee. When he came back, it was different weather. The film follows the missing 127 through a clock that turns out to be the wrong idea, two pendulums that part company, a butterfly that used to be a seagull, and some rabbits, to the question what a weather forecast can know. On the way the coffee leaves its rings.

| Section | |
|---|---|
| The clock | Nearly right, if you know it nearly exactly. That is the mistake |
| The printout | Lorenz, Margaret Hamilton, Ellen Fetter, three decimals and six |
| Doubling | It keeps quiet for a long time |
| Two pendulums | Not random; only never close enough |
| The butterfly | Three equations that never repeat and never leave |
| Rabbits | Order turns into chaos, and there is order in it |
| The forecast | Dozens of answers, and an umbrella |

## Goal

Let viewers tell random from unpredictable, and understand why forecasts fade after some days while the climate can still be described.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's `af_bella`, chosen for its light, amused tone
- **Subtitles:** English-Chinese

## How it looks and sounds

A pen plotter draws the film on striped computer paper. The machine, the cup and the desk are solids described by formulas. What the pen draws is computed: the two lines that part, both pendulums, the butterfly, the rabbits and the thirty-six forecasts all follow their equations, and `python maths.py` checks them.

The music does what the film is about. Two pianos read their notes from the same three equations, and the second one starts .000127 lower. They begin in unison and nobody tells them to stop. During the coffee break they part exactly where the lines do. The plotter's motors sing as fast as the pen has to run.

## Watch

After a build, `out/Point-Five-Oh-Six.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 4:16). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card. Linux should work with the same packages but was not tested; macOS stops at OpenGL 4.1 and can't draw the picture. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=rabbits,forecast` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render rabbits` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `maths.py` | every curve |
| `toybox.py`, `toys.glsl` | the workshop: solids, the plotter, the paper, light, lens and captions |
| `scenes.py` | one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the two pianos, the sounds and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- Hamilton and Fetter are in the story because they were in the building.
- The film doesn't let the butterfly take the blame.
- Each shot is encoded once, at delivery quality, so there is no separate master.
