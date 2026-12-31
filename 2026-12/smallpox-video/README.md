# The Last Case · 最后一例

A red thread goes from arm to arm, right round the world, and ends with a hospital cook in Somalia, in 1977. This is how people ended smallpox: with a cow, a man whose name we don't know, twenty-two orphans, three girls, a ring, and a child who told somebody.

| Section | |
|---|---|
| The disease | Three in ten |
| Before the vaccine | A terrible bargain, and a good one |
| Boston, 1721 | The man who was called Onesimus |
| Berkeley, 1796 | Sarah Nelmes and James Phipps |
| Across the ocean, 1803 | Twenty-two names, one of them lost |
| Nigeria, 1966 | A ring |
| Bangladesh, 1975 | Bilkisunnessa and Rahima Banu |
| Somalia, 1977 | Ali Maow Maalin |
| Birmingham, 1978 | Janet Parker |
| 1980 | The thread stops |

## Goal

Let a viewer know that people have ended a disease, how they did it, and who paid for it.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's American voice `am_michael`, quiet and unhurried
- **Subtitles:** English-Chinese

This is a serious film. It has no jokes about the disease or about those who had it. The children and the enslaved people are named where history kept their names, and where it didn't, the film says so.

## How it looks and sounds

Black woodcuts. The pictures are made of light: what isn't cut away prints black, and the gouge follows the form and cuts wider where the light is stronger. A shader does the cutting. The only thing in the film that isn't carved is the thread, which is red and smooth. It leaves each picture at the height at which it enters the next.

The music is one melody that is handed on in the same way. It never starts again: each instrument takes it up at the note where the last one let go. In four places there is none. At the end it stops.

## Watch

After a build, `out/The-Last-Case.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 4:46). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=children,ring` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py at NAME children:23 end:26` draws single moments
- `python film.py render ring` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `block.py` | light, gouge, ink, thread, and the captions |
| `scenes.py` | faces, hands, and one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the melody and its instruments, and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- The film describes what people did in the past, and leaves out how it is done.
- The faces are types. Nobody knows what most of these people looked like, and those whose photographs exist were not copied.
- Each shot is encoded once, at delivery quality, so there is no separate master.
