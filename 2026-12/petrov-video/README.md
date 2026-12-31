# The Man Who Did Nothing · 什么都没做的人

A bunker outside Moscow, just after midnight, 26 September 1983. Lieutenant Colonel Stanislav Petrov is filling in for somebody else when the screen says LAUNCH, and the computer says that it has never been so sure. Then a second missile, a third, a fourth, a fifth. He has no button. He has a telephone. The film stays in that chair while he thinks, decides without knowing, and waits.

| Section | |
|---|---|
| The chair | It isn't his shift |
| That autumn | 269 people |
| The word | Highest |
| The telephone | Somebody who will ring somebody else |
| More | More to draw than the beam can manage |
| He thinks | Who sends five? |
| He decides | One line |
| He waits | A quarter of an hour |
| The Sun | Some high clouds |
| The logbook | A third hand |
| The others | Accounts differ |
| Ten years later | What did you do? |

## Goal

Let a viewer sit in that chair and understand what it takes to disbelieve a machine.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's `af_kore`, slowed down, because she stays calm
- **Subtitles:** English-Chinese

## How it looks and sounds

One green beam draws everything on a dark tube. Nothing is filled in, and nothing stays: what the beam touches glows and fades within a third of a second, so it has to come round again. A scene is a list of lines, and the beam runs along them at a fixed speed (`tube.py`). When there is more to draw than it can manage in a thirtieth of a second, the oldest lines are already going dark while the newest are drawn. That is why the picture flickers when the fifth missile is reported. When he has decided there is one line, and it stands still.

The Earth, its coastlines, the paths of the missiles and the high, stretched orbits of the satellites are computed and seen in perspective.

The buzz in the sound is the beam as well. Its pitch is the rate at which the drawing comes round, which `beam.py` works out frame by frame, so in the worst minute it sinks into a flutter that one can count. The siren comes through a wall, so that it doesn't hurt. There is hardly any music before the Sun comes up.

This is the serious film of its batch. The only thing in it that comes near a joke is Petrov's own.

## Watch

After a build, `out/The-Man-Who-Did-Nothing.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 4:06). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what is contested.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font, the coastlines and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 beam sound`. The steps are `assets`, `voice`, `beam`, `sound`, `picture`, `covers`, `export` and `verify`. `picture` draws only what is missing. While working on a shot:

- `python film.py sheet NAME more,think` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render more` renders only that shot again and joins the film

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions, and the film's settings |
| `voice.py`, `cues.py` | speech; the timeline, easing and captions |
| `tube.py` | the tube: beam, phosphor and glass |
| `lines.py` | what the beam can draw: letters, curves, solids, the Earth |
| `scenes.py` | one function for each shot |
| `beam.py` | how the beam keeps up, frame by frame |
| `score.py`, `band.py` | hum, siren, telephone and a little music; the tools for them |
| `gpu.py`, `film.py`, `covers.py` | the machinery round OpenGL, rendering, the covers |
| `checks.py`, `verify.py` | the checks on the finished file |

## Choices

- The film follows Petrov's own account and says so.
- It doesn't say that one man prevented a war. Launching was not his decision, and there were others above him.
- The words on the screens are Russian, as they were; the narration says what they mean.
- Lines and small lamps blink a few times a second in the worst minute. The picture as a whole never flashes: `verify.py` counts.
