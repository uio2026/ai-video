# A Very Small Cut · 一道小伤口

A paper cut, and the war that follows it inside the finger, told as an old newsreel about a very well-organized government department. The cells of the immune system arrive in the order in which they really do, and every form they fill in stands for a real step: the alarm, the sample, the match, the second signature, the label and the file. No biology is assumed.

| Section | |
|---|---|
| The cut | A letter, a finger, a word you wouldn't say in front of your grandmother; the wall of dead cells; the guests |
| The first hours | Platelets, the mast cell and its alarm, neutrophils, macrophages, and an ending that comes too early |
| The office | The courier, the counter where one T cell in a great many holds the right form, hiring, fever, the second signature, the antibody factory |
| The file | What stays behind, and thirty-two people who still had theirs after ninety years |
| Mistakes | The school for T cells, a lost grain of pollen, and the diseases in which the body opens a file on itself |
| The drill | Vaccines; the same finger, some months later; the letter |

## Goal

Show a general audience what the immune system does after a small cut, step by step, so that a viewer can say who arrives in which order, why the first tailored response takes days and the second does not, and why a vaccine works.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's `af_bella`
- **Subtitles:** English-Chinese

## How it looks and sounds

The film is drawn in code as a screen-printed public information poster: flat shapes in a few inks, without outlines, shaded with sprayed dots. The germ carries a star, and a star is what everybody looks for from then on: on the courier's coat, on one T cell's form, on the tips of the antibodies and in the drawer.

One march, written for this film, runs through it. A small brass band plays it when things go well, a typing pool plays a minor-key version while forms are filled in, the counter has waiting-room music, and the archive has a music box. The band is silent in the section on autoimmune disease, which has a few quiet piano notes, no faces and no jokes. The effects, mostly rubber stamps, are synthesized.

## Watch

After a build, `out/A-Very-Small-Cut.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 7:33). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources of the facts and what the film simplifies.

## Rebuild

Needs Python 3.10 or later and FFmpeg with libx264 on PATH. No graphics card is needed. Tested on Windows 11; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the Kokoro voice model, so it needs an internet connection; later runs reuse them. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet mast neutro` puts six frames of each shot on a contact sheet in `build/check`
- `python film.py still 101.5` draws one frame
- `python film.py render mast` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the drawings use as cues |
| `poster.py` | the drawing engine: inks, sprayed shade, shapes, type and shot time |
| `cells.py` | the cells, the germ, the forms, the stamps and the other props |
| `scenes.py`, `scenes_a.py`, `scenes_b.py`, `scenes_c.py` | one function for each shot |
| `film.py`, `covers.py` | captions, transitions, rendering and the covers |
| `score.py` | the march, the effects and the mix |
| `assets.py` | the downloads |
| `verify.py` | decodes the film and checks streams, motion, sound, captions, covers and picture quality |

## Choices

- The germ is never named and the film makes no claim about how fast it multiplies.
- Each shot is encoded once, at delivery quality, so there is no separate master.
- The newsreel is a joke about offices. No real war, country or uniform is shown.
