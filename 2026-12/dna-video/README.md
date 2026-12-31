# Two Metres of Wool · 两米毛线

In nearly every cell of your body there is a knitting pattern. It is two metres long, it is folded into something too small to see, and nobody is sure what most of it is for. The film explains DNA as wool: four stitches, two fussy strands, a proofreader behind the needles, and one misprint that turns up as a third sleeve and proves useful later.

| Section | |
|---|---|
| Four stitches | A only goes with T, and C only with G |
| The copy | Somebody unpicks the mistakes |
| Reading it | Three stitches at a time |
| Bookmarks | Why a toenail doesn't see |
| The photograph | Franklin, Gosling, and who was told |
| A third sleeve | It sounds silly, until somebody finds a use for it |
| The banana | What six in ten really means |
| The rest | Eight per cent, or eighty |
| Scissors | A wonderful tool |
| Tuesday | What the pattern doesn't say |

## Goal

Let a viewer say what DNA is, how a cell reads it, and what a gene does not decide.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's `am_michael`, chosen for its calm, friendly tone
- **Subtitles:** English-Chinese

## How it looks and sounds

Everything is knitted: cells, helix, people, cow and lettering. Each picture is first drawn as a chart of 240 by 168 stitches in at most twenty-one colours of yarn. A shader then knits it. It works out the two legs of every stitch, the twist of the yarn, the light on it and the folds in the cloth.

A small string band plays: guitar, mandolin, fiddle and bass, with knitting needles for a drummer. The tune spells G-A-T-T-A-C-A, with T as the note "ti". While a cell is copied, the fiddle copies the mandolin two beats later. The misprint makes one note a semitone too high, and in the next scene that wrong note is what opens a new key.

## Watch

After a build, `out/Two-Metres-of-Wool.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 4:16). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=milk,banana` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render milk` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `knit.py` | the chart, the yarns, the knitting shader and the captions |
| `scenes.py` | the characters, and one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the band, the sounds and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- Illness is mentioned twice, without jokes, and one change of picture is a plain black stitch.
- The film says twice that a pattern is not a person.
- The third sleeve stands for a change that happens to help. No change is made because it will be useful.
- Each shot is encoded once, at delivery quality, so there is no separate master.
