# The Slowest Crash · 最慢的车祸

The top of Mount Everest is limestone with pieces of sea creatures in it, so somebody has to fill in a form. The film treats the collision of India and Asia as a traffic accident. The date is about fifty million years ago, and the vehicle is still moving. To find out how that can be, it follows a weather scientist who was right for the wrong reason, a mapmaker who found a crack in the Atlantic, a sea floor that keeps a diary, and a tablecloth that slides off a table.

| Section | |
|---|---|
| The claim | Shells on the summit, and an insurance form |
| The fit | Two halves of a broken plate, and Alfred Wegener's missing engine |
| The crack | Marie Tharp's map, and "girl talk" |
| The diary | Stripes on the sea floor that match on both sides |
| The engine | Old floor sinks and pulls the rest along |
| The accident | India at speed, a shallow sea, and the summit |
| Still moving | Fingernails, rivers, and a page without jokes |
| Edges | Earthquakes that draw their own map, and house prices in California |
| The last question | Whose fault was it? |

## Goal

Let a viewer explain why there are mountains and earthquakes and why distant coastlines match, and see how people found out.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's British voice `bf_emma`, chosen for the manner of a patient claims officer
- **Subtitles:** English-Chinese

## How it looks and sounds

Everything is modelling clay under one warm lamp, with thumbprints in it, and it moves on twos like stop motion. There are two sets. One is a globe on a turntable. The other is a table where every shot is pressed out of flat clay and seen from above.

The globe doesn't pretend. Its coastlines, and their positions over the last 200 million years, come from a published plate model. The red pins are 8,620 real earthquakes since 1990. The stripes on the sea floor have the widths of the real reversals of the magnetic field over the last six million years.

The music is a slow tango for two partners who can't let go, played by a bandoneon, a violin, a piano and a double bass, all synthesized. Clay, paper and pins make the other sounds. The page about earthquakes has no music.

## Watch

After a build, `out/The-Slowest-Crash.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 5:51). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card. Linux should work with the same packages but was not tested; macOS stops at OpenGL 4.1 and can't draw the picture. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the plate model (85 MB), the earthquake list, the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `plates`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=tharp,sink` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py at NAME india:25 india:33` shows chosen seconds of a shot
- `python film.py render india` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `plates.py` | moves the continents through time and prints India's speed; also makes the two guesses about the future |
| `clayworks.py` | the clay board, the lamp, the globe and the captions |
| `clay.glsl`, `relief.glsl` | the shaders for the globe and the table |
| `scenes.py` | one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the music, the sounds and the mix, all synthesized |
| `assets.py`, `verify.py` | the downloads; the checks on the finished file |

## Choices

- The jokes are about the paperwork. People who live with earthquakes are not part of them.
- Wegener isn't shown as a lone genius: the film says that his engine was wrong.
- Both pictures of the future carry a label that says "a guess".
- Each shot is encoded once, at delivery quality, so there is no separate master.
