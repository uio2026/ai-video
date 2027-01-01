# The Renaissance in a Dozen Eggs · 一打鸡蛋里的文艺复兴

Around 1418, in Florence, somebody used an egg to win a building contract. The word Renaissance means being born again, so it ought to be possible to tell it with eggs. This film does, with twelve of them: one that stood up, one in a poem by Horace, one in the paint, one on a chain, one that is missing, one that is said to have been Columbus's and wasn't, one that Erasmus laid and Luther hatched, one that was the path of Mars. Then the box is full, and there is one left over.

## Goal

Let a viewer understand what the Renaissance was, why it began where and when it did, and what of it is still with us.

- **Narration:** English, male voice (coin flip), invented with Qwen3-TTS
- **Subtitles:** English-Chinese
- **Input:** Code + pictures + sampled instruments
- **Origin:** Requested

## Design brief

- **The idea, as something one can see.** An egg, again and again. Each one is real, in the sense that somebody in those two hundred years painted it, wrote about it, opened it or argued with it, and each one opens a part of the subject.
- **What carries it.** A wooden tray with twelve hollows, which fills up. The thirteenth egg, for which there is no room, belongs to the people who are missing from the story: it is the one that an old woman is cooking in Seville.
- **Material and light.** Eggshell on white marble, in front of a plastered wall, in hard sun. The sun goes from morning to evening while the film goes from 1418 to 1618, so that the shadows turn from one side to the other. Beside it only real paintings, prints, books and buildings.
- **Colour.** One wall for each egg, in the clear colours of fresh fresco: brick red, leaf green, ultramarine, yellow, rose. No faded browns until the evening of the last one.
- **Type.** EB Garamond, which goes back to letters of that time. The film says so when it comes to printing.
- **Composition.** The eggs are seen from table height and stand to the right, with the number and the name to the left. The paintings fill the screen, and a new picture comes about every five seconds.
- **Sound.** Dances on the real grounds of the period, romanesca, passamezzo and folia, led by a lute. All instruments play together only at the last painting.
- **What it won't do.** No gallery walls and no frames, no list of geniuses, no generated paintings, and no joke about the eighth egg.

## What it promises to cover

| | Egg | Subject |
|---|---|---|
| 1 | The one that stood up | Florence: money, guilds, the plague, the ruins of Rome, the dome |
| 2 | *Ab ovo* | The old books, who had kept them, who went to look for them, the humanists |
| 3 | The yolk | How painters worked, and how painted people got weight |
| 4 | On a chain | Perspective, and who paid for it |
| 5 | Missing | Oil paint, and the Renaissance in the north |
| 6 | The white | From manuscripts to printing |
| 7 | Two shells | Leonardo |
| 8 | The same egg | Columbus, the Taíno, slavery |
| 9 | A dome | Rome, Raphael, Michelangelo |
| 10 | Hatched | Indulgences, Erasmus, Luther |
| 11 | Opened | Copernicus, Vesalius, Coiter: looking for oneself |
| 12 | An orbit | Kepler |
| 13 | Left over | Who isn't in the story, where its name comes from, and Velázquez |

## Watch

After a build, `out/The-Renaissance-in-a-Dozen-Eggs.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 14:54). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 and [Blender](https://www.blender.org/) 5 on PATH (or its program file in the variable `BLENDER`), a graphics card with OpenGL 4.3, and about 16 GB of memory for the voice. Tested on Windows 11 with an AMD card. Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The voice comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../../2026-12/you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first. An invented voice comes out a little different on another computer; keep `build/voice/ref-nar.wav` to keep this one.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the pictures from Wikimedia Commons, one after the other because the archive asks for patience, the typefaces, the sound font and two small neural networks. Allow an hour for the downloads, an hour for the voice, half an hour for the eggs and half an hour for the film. The voice and Blender should not run at the same time, because together they need more than 16 GB. `./clean.ps1` and `./clean.sh` remove rendered output, and keep the downloads, the prepared pictures, the eggs and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `prepare`, `studio`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a scene, `python film.py sheet NAME oil,white` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render oil` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `pictures.json`, `assets.py` | the pictures with their licences; the downloads |
| `prepare.py` | enlarges small pictures and estimates the distances in them |
| `studio.py`, `studio.blend.py` | the thirteen eggs, the shelf, the tray and the sun |
| `look.py` | the camera in front of the pictures, type, notes and captions |
| `scenes.py`, `notes.py` | which picture is seen when, tied to the spoken words; the lines of perspective and the path of Mars; the small notes |
| `voice.py` | the voice, the time of every word, and the timeline |
| `score.py`, `band.py` | music, sounds and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `credits.py`, `translation.py` | write `CREDITS.md` and `translation.md` |
| `verify.py` | the checks on the finished file |
