# The Empty Chairs · 空着的座位

In 1875 a French chemist discovered a metal, measured it, and was told by a man in Russia, who had never seen it, that his number was wrong. The number was wrong. This film explains how the man knew, by seating the chemical elements at dinner.

| Section | |
|---|---|
| The letter | Gallium, and a correction from somebody who had never met it |
| The seating problem | Sixty guests, one scale, and a man who was asked whether he had tried the alphabet |
| The plan | Mendeleev puts arsenic where it belongs and leaves two chairs empty |
| The arrivals | Gallium, scandium and germanium come; two others never do; argon wasn't invited |
| The reason | Moseley numbers the chairs, and electrons explain the shape of the table |
| The end of the table | Technetium, home-made elements, and a chair for Mendeleev himself |

## Goal

Let a viewer see why the periodic table has its shape: that it repeats, that each column is a family because its atoms are alike on the outside, and that a good pattern can describe things nobody has found yet.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's `af_heart`, chosen for its warmth
- **Subtitles:** English-Chinese

## How it looks and sounds

The periodic table is a dinner table in a dark room, with 118 chairs in their real places. There is no light except the candles, and each candle burns in the colour that its element's own spectrum gives. The colours are computed from measured spectral lines, not chosen. An element that nobody has found yet has a chair and an unlit candle.

The music is a slow dance in D minor, written for this film. Its tune has two silent beats, which are filled when gallium and germanium arrive.

## Watch

After a build, `out/Empty-Chairs.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 7:06). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the spectral lines (99 small requests, a few minutes), the typefaces, the sound font and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet gap noble` puts six frames of each shot on a contact sheet in `build/check`
- `python film.py still 101.5` draws one frame
- `python film.py render gap` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `table.py` | the dining room: tables, chairs, flames and their colours, the camera and its lens |
| `scenes.py` | one function for each shot |
| `film.py`, `covers.py` | captions, transitions, rendering and the covers |
| `score.py` | the music, the effects and the mix |
| `assets.py` | the downloads |
| `verify.py` | decodes the film and checks streams, motion, sound, captions, covers and picture quality |

## Choices

- The dream and the card game are told as stories without good evidence, which is what they are.
- Mendeleev's failures are in the film too. By one count half of his predicted elements don't exist.
- Moseley's death is told in one plain sentence, with no joke near it.
- Each shot is encoded once, at delivery quality, so there is no separate master.
