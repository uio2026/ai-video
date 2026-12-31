# The Applause · 掌声

Vienna, 7 May 1824. The hall is roaring, and the composer has his back to it. He is still turning the pages. The film goes back to find out what the noise was about. It walks through Beethoven's Ninth Symphony movement by movement, reads the conversation books in which only his visitors' half survives, and returns to the evening when an audience had to clap so that he could see it.

| Section | |
|---|---|
| The books | Their half has survived, and his hasn't |
| First movement | Two notes, shivering. Wait for it |
| Second | A joke, with a drum in it |
| Third | Nothing goes wrong in it at all |
| The meeting | The cellos turn down three movements |
| The tune | Five notes, nearly all of it |
| A man stands up | "Friends, not these sounds" |
| 7 May 1824 | They stopped. He didn't |
| Since then | A tune can't choose who sings it |
| The question | Somebody could have asked him |

## Goal

Let a viewer hear the Ninth with new ears, and know what to listen for in all four movements.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's `bf_isabella`, a British voice chosen for its warmth
- **Subtitles:** English-Chinese

## How it looks and sounds

The film looks as if it had been scratched into black film and tinted by hand. Every picture is scratched anew, fifteen times a second. What moves with the music follows the real notes. `score.py` finds almost two thousand of them in the recordings, and the scenes draw them as lines, steps, ribbons and a wheel. Along the left edge runs an optical soundtrack, which is the outline of the film's own sound. When the film hears as he did, that strip goes nearly blank and the picture goes on.

The symphony is played by two orchestras of 1923, in Berlin and in London, with all their crackle. There is one exception. When the tune plays inside his head, there is no crackle, and the strings are our own. The crowd, the pen and the wordless shouting are synthesized.

## Watch

After a build, `out/The-Applause.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 6:40). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the recordings, the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces, the Kokoro voice model and five recordings of 1923 from the Internet Archive (about 190 MB). `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=tune,chorus` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render tune` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

The pictures read the notes from the sound, so run `score.py` before `film.py` when working by hand.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions; its long pauses belong to the music |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `score.py` | which seconds of which recording are heard where, the other sounds, the mix, and the notes for the pictures |
| `scratch.py` | the emulsion, dyes, glow, dust and soundtrack strip, and the captions |
| `scenes.py` | the people and instruments, and one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `assets.py`, `verify.py` | the typefaces and recordings; the checks on the finished file |

## Choices

- The three written conversations are made up, and the film says so in the narration and on the page.
- Witnesses differ on when he was turned round, and the film says that too. Entries which Anton Schindler added to the conversation books later are not used.
- The film names one of the worst uses of the tune without showing it.
- Each shot is encoded once, at delivery quality, so there is no separate master.
