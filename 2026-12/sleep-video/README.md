# While You Were Out · 您不在的时候

The customer goes home, the lights go out, and the staff arrive. A night's sleep, told as the night shift of a department store.

| Storey | What happens there |
|---|---|
| Attic | two round windows with blinds; the manager's desk, with a question on it |
| Street | the revolving door |
| *not on the board* | dreams: feathers, a horse that is your aunt, a train made of soup |
| Drowsing | beds and an armchair |
| Light sleep | two cleaners who have argued for years about whether the cleaning is really done at night |
| Deep sleep | Records, where the day is played over again |

The lift goes round four or five times. At New Year 1964 a boy kept the shop open for eleven days. Next door, the dolphins can't close at all. In the morning the customer gets a message.

## Goal

Let a viewer know what a night's sleep is made of, what it seems to be good for, and what nobody knows yet.

- **Narration:** English, female voice (coin flip). The night manager whispers with Kokoro's `af_nicole`; the staff are `bm_lewis` (lift), `am_eric` and `am_puck` (cleaners) and `bf_lily` (window dresser)
- **Subtitles:** English-Chinese

## How it looks and sounds

A doll's house, cut open from the attic to the cellar. The whole store with its beds, tapes, drawers and wooden staff is one shader, `store.glsl`. Nearly all the light comes from its own lamps, and the lens has the shallow focus of somebody bending over a miniature. The windows in the attic are eyes. When the customer leaves, the blinds come down, and when the lift stops at the floor that isn't on the board, something moves behind them.

The music breathes: one bar is one breath of five seconds. It gets lower and slower with the lift, down to a single note, and in the dream the bars don't always have the same number of beats. Under everything somebody is asleep.

## Watch

After a build, `out/While-You-Were-Out.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 3:52). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. `picture` draws only what is missing. While working on a scene:

- `python film.py sheet NAME window,boy` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render window` renders only that shot again and joins the film

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions, who says what, and the film's settings |
| `voice.py`, `cues.py` | speech; the timeline, easing and captions |
| `store.glsl` | the store, everything in it, the staff and the light |
| `store.py` | the lens, the lamps and the wardrobe |
| `scenes.py` | one function for each shot; the night as the lift travels it; the pink message pad |
| `soft.glsl` | takes the grain out of what is out of focus |
| `score.py`, `band.py` | the band, the building's noises and the mix; the tools for them |
| `gpu.py`, `film.py`, `covers.py` | the machinery round OpenGL, rendering, the covers |
| `checks.py`, `verify.py` | the checks on the finished file; among them the shape of the night |

## Choices

- No advice on how to sleep and no frightening numbers.
- Where laboratories disagree, the film lets them disagree.
- The boy's eleven days are followed by "please don't try it".
