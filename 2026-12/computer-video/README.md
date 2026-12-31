# A Very Fast Idiot · 飞快的傻瓜

You click a button. Before your finger comes up again, the machine has followed more than a billion instructions, and not one of them was clever. This film follows that click down to a single switch and back up, floor by floor: switches, gates, a sum, a memory, a clock, a list with a finger on it, and the words that people write on top. The guide is a yellow cube that does exactly what it is told. In the first scene it is told to wait.

| Section | |
|---|---|
| The click | A shopping list with one milk and, if there are eggs, six |
| Down | The board, the chip, twenty-eight billion inhabitants, one switch |
| Up again | "Not both", a sum that nobody understands, a rumour with two sources, a clock, and a finger that goes down a list |
| Exactly what you said | The rocket of 1996 that was steered by an error message |
| Floors | Why nobody who writes a program goes mad, and one waiter with fifty tables |
| The click again | Slowly |
| Is it clever? | What Ada Lovelace wrote, and a question that is left open |

## Goal

Let a viewer who has never seen the inside of a computer follow one click through every layer, and see that there is no clever part anywhere: only switches, stacked and very fast.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's `af_bella`, chosen for its light, amused tone
- **Subtitles:** English-Chinese

## How it looks and sounds

The computer is a pale model city that stands on a table and is seen through a real lens. Everything in it, from the houses to the fingers, is a box with round edges. The deeper the film goes, the later in the day it is: a single transistor stands in the dark, and the climb back is a sunrise. A one is a lit orange lamp and a zero is a dull one. What glows throws its colour on the things around it.

The lamps don't pretend. The gates, the adder (27 + 15 = 42) and the small processor that adds up the numbers from one to ten are simulated, and the lamps show their state.

The music is built the way the computer is. A switch knows two notes; gates give it a rhythm, the adder a bass, memory an echo, the clock its drums, the processor an arpeggio, and people the melody on top. The time slices of the operating system are heard too: one tune, and every beat is played by a different instrument.

## Watch

After a build, `out/Very-Fast-Idiot.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 6:55). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet switch gate` puts six frames of each shot on a contact sheet in `build/check`
- `python film.py still 101.5` draws one frame
- `python film.py render gate` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `city.py` | the renderer: round boxes, sun, sky, shadows, glow, lens and lettering |
| `scenes.py` | one function for each shot, with the simulated gates, adder and processor |
| `film.py`, `covers.py` | captions, transitions, rendering and the covers |
| `score.py` | the music, the effects and the mix, all synthesized |
| `assets.py` | the typefaces |
| `verify.py` | decodes the film and checks streams, motion, sound, captions, covers and picture quality |

## Choices

- "Idiot" is only ever said of the machine. The people in the film are the ones who made it useful.
- The rocket is told soberly, and the film says that nobody was on board.
- Whether a machine can be clever is asked and left open.
- Each shot is encoded once, at delivery quality, so there is no separate master.
