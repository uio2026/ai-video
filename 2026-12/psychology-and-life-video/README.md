# You, in Sixteen Chapters · 十六章里的你

An introduction to *Psychology and Life*, the textbook that Floyd Ruch began in 1937 and that Philip Zimbardo and Richard J. Gerrig carried on. It opens with twelve words to remember, and a warning that there will be a test. While the viewer learns who wrote the book, how it is built and what is in four of its chapters, the film quietly runs the book's experiments on the viewer. Near the end it owns up. No psychology is assumed.

Watch it once before you read on: this page gives the tricks away.

| Section | |
|---|---|
| The words | Twelve words, and the title |
| The authors | Ruch, the Army's Education Manual 426, Zimbardo of the Bronx, Gerrig and George Washington |
| The house | Sixteen chapters as sixteen windows in a head |
| Chapter 4 | The top hat: knowing doesn't help |
| Chapter 6 | The raccoon who would not give up the coins |
| Chapter 7 | The test, and the broken glass that was never there |
| Chapter 16 | The eye test, and the Stanford prison experiment with the case against it |
| Can you trust the book? | A hundred studies repeated, and four questions from chapter 2 |
| The confession | What happened to the desk, the door study, and who has been talking |

## Goal

Introduce *Psychology and Life* to a general audience through a few of its experiments, tried on the viewer, so that a viewer leaves knowing what the book is, who wrote it, which of its famous studies have held up and which are disputed, and with a reason to open it.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's `am_michael`; a second male voice, `am_fenrir`, takes over at the eye test as part of the film's last experiment
- **Subtitles:** English-Chinese

## What the film does to you

- **The words.** All twelve belong with "sleep", which is never said. Chapter 7 asks for it back. The celesta behind the list is playing Brahms's Lullaby.
- **The desk.** The film starts on a green desk with a red mug, a fern, a plain rubber duck and a pencil. Things change behind the pop-ups and turning pages until the desk is plum, the mug is blue, the fern is a cactus, the duck wears a top hat and the pencil is a carrot. During the credit the mug changes once more.
- **The narrator.** One man starts the film and another takes over when the viewer's turn comes at the eye test.

## How it looks and sounds

The film is a pop-up book. Every person, prop and label is cut paper drawn in code, stood up on a 3D book and lit by one lamp, with soft shadows and a shallow lens. The wallpaper behind the desk is printed with ink blots.

The music is an original score for a small library-jazz band, written as notes and played by a sampled band. It thins out for the prison experiment, which has no jokes.

## Watch

After a build, `out/You-in-Sixteen-Chapters.mp4` is the full-quality master (1920 × 1080, 30 fps, stereo, open captions, 9:00) and `out/You-in-Sixteen-Chapters_compressed.mp4` is the copy for sharing and uploading. Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources, their terms, and how each study stands today.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH and a graphics card with OpenGL 4.3. Keep about 8 GB of memory and 6 GB of disk free. Tested on Windows 11 with a Radeon RX 6750 XT; Linux should work with the same packages but was not tested. macOS stops at OpenGL 4.1, so the picture and covers cannot be rendered there. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font, the effects and the Kokoro voice model, so it needs an internet connection; later runs reuse them. The picture is by far the longest step. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet hat raccoon` puts frames of each shot on a contact sheet in `build/check`
- `python film.py still 101.5` draws one frame
- `python film.py part hat` renders one shot again, and `python film.py join` puts the film back together
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions, with pronunciations for the names |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `stage.py` | the renderer: paper atlas, materials, soft shadows, lens and grain |
| `kit.py` | the desk, the book, the people, the props and the labels |
| `scenes.py` | one function for each shot |
| `film.py`, `covers.py` | captions, rendering and the covers |
| `score.py` | the music, the effects and the mix |
| `assets.py` | the downloads |
| `verify.py`, `check_sound.py` | the checks on the finished files |

## Choices

- The narrator is a male voice, chosen by coin flip.
- The film shows no page, figure or cover of the textbook. Its examples are staged afresh.
- The Stanford prison experiment is told plainly: what the book says, what the archive showed and how Zimbardo defended it. The film does not settle the argument.
- Where a study is waiting for a proper repeat, the narration says so.
