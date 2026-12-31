# One Light-Day · 一光日

The narrator says hello to Voyager 1, and a counter starts. The hello leaves at the speed of light and will arrive tomorrow. So there are a few minutes to talk about the oldest machine still working out there: a volcano nobody expected, a picture in which everyone takes up a tenth of a pixel, the day in November 2026 when it got a whole light-day from home and nothing came back but one empty note, and the old papers that helped it to speak again. When the film ends, the hello has not even come as far as the Sun.

| Section | |
|---|---|
| Hello | The Moon goes by after 1.3 seconds |
| The ship | Seventy kilobytes, and your lunch |
| Two planets | Nobody told it to stop |
| The picture | A tenth of a pixel |
| The edge | Inside, low; outside, high |
| The line | A marathon of steps to the Moon |
| The note | There is no news |
| The repair | 1981 |
| It speaks | 8 December 2026 |
| The bulb in the fridge | One thing after another is switched off |
| The hello | Not even as far as the Sun |

## Goal

Let a viewer feel how far a light-day is, and how much care goes into keeping an old machine talking.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's `af_aoede`, which no earlier film had used; Aoede was the Muse of song
- **Subtitles:** English-Chinese

## How it looks and sounds

Everything is struck into a golden record, lit by a low lamp. The camera flies along one groove as if through a canyon, or looks down on figures in relief, like those on a coin: planets, a telephone, a fridge with its bulb on. The solids are real three-dimensional models that a shader presses flat, the way a medal does it.

The groove carries the film's own sound. `groove.py` takes the finished mix and lowers it by eight octaves, so that the eye can follow it: a voice makes a rough wall, a steady note a steady wave, silence a straight line. When the spacecraft sends nothing but its carrier, the wall is a single clean wave, and `verify.py` measures that. When the note begins to talk again, it spells HELLO in ASCII.

The carrier, a D, runs through the whole score and every chord is built round it. When it is all there is, the music stops. While the engineers switch things off, the band loses one player at a time.

The counter is right: it shows how far light has come since the hello was said.

## Watch

After a build, `out/One-Light-Day.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 3:57). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card; macOS has no OpenGL 4.3, and Linux should work with the same packages but was not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound groove`. The steps are `assets`, `voice`, `sound`, `groove`, `picture`, `covers`, `export` and `verify`. `picture` draws only what is missing. While working on a shot:

- `python film.py sheet NAME tone,repair` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render tone` renders only that shot again and joins the film
- `python distance.py` asks JPL when Voyager 1 crossed the line and whether it will come back

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions, and the film's settings |
| `voice.py`, `cues.py` | speech; the timeline, easing and captions |
| `score.py`, `band.py` | the music, the noises and the mix; the tools for them |
| `groove.py` | the film's sound, eight octaves lower |
| `relief.glsl`, `slope.glsl` | what is struck into the gold, and its slopes |
| `gold.glsl` | the record: grooves, metal, lamp, shadows, and the hello |
| `scenes.py` | one function for each shot |
| `gpu.py`, `film.py`, `covers.py` | the machinery round OpenGL, rendering, the covers |
| `checks.py`, `verify.py` | the checks on the finished file |

## Choices

- The music, greetings and pictures of the real Golden Record are largely under copyright, so none of them is used. The diagrams on its cover are drawn again and simplified.
- The film says that its transmitter is imaginary. Nobody but the Deep Space Network can really say hello to Voyager.
- The news is that of 24 December 2026.
