# Once Upon a Correction · 从前（修订版）

*Es war einmal (verbessert)*

Snow White's mother is on the stage and orders lungs and liver. A red pen comes down from above and crosses her out. She returns at once as the stepmother, in a new hat.

The Brothers Grimm printed their fairy tales in 1812, and Wilhelm went on correcting them until 1857. In this play it happens during the performance:

| On the stage | The edition |
|---|---|
| Snow White's mother dies and comes back as a stepmother | 1819 |
| Rapunzel no longer mentions that her clothes are getting tight | 1819 |
| The frog, who has never been kissed in any edition, is thrown at the wall without the word "bratsch!" | 1857 |
| Hansel and Gretel's mother has to fetch the hat as well | 1840 |
| A tale about children who play at slaughtering is gone | 1819 |

We also meet the people who told the tales, many of them young, educated women from the neighbourhood, one of whom married the editor. And we see what the pen left standing. At the end it corrects the narrator.

## Goal

Let a viewer know that the famous tales were edited for forty-five years, and enjoy catching the editor.

- **Narration:** German, with a small cast. The narrator's voice is female (coin flip). None of the voices belongs to anybody: Qwen3-TTS invented a dry narrator, an old actress, a girl and a frog from written descriptions
- **Subtitles:** German-Chinese; an English `.srt` file lies in `out/subtitles/`, and [translation.md](translation.md) has the whole script in German, English and Chinese

## How it looks and sounds

A toy theatre of printed cardboard, as children had them in the nineteenth century. The figures hang on wires, the scenery comes in flat sheets, nine footlights flicker, and a row of children sits in front with the subtitles on their backs.

Everything is drawn in plain colours first (`cutouts.py`). `card.glsl` then turns each sheet into an engraving with a wash of colour that doesn't quite fit the lines, and lights it from below. `stage.py` hangs the sheets one behind the other, so that they shift against each other when the camera moves and throw shadows upwards.

A band of six sits in the pit and has one waltz. When the pen starts to write, everybody stops. When the line has been changed they play the same bars again. While the last tale of "what the pen left standing" is named, nobody plays.

## Watch

After a build, `out/Once-Upon-a-Correction.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 3:38). Caption files lie in `out/subtitles/`, in German, Chinese, both, and English. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the sound font.

The voices need two models, `Qwen3-TTS-12Hz-1.7B-VoiceDesign` and `Qwen3-TTS-12Hz-1.7B-Base`, about 9 GB together. Put both folders into `build/models`, or name the folder that has them in the environment variable `QWEN_MODELS`:

```powershell
huggingface-cli download Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign --local-dir build/models/Qwen3-TTS-12Hz-1.7B-VoiceDesign
huggingface-cli download Qwen/Qwen3-TTS-12Hz-1.7B-Base --local-dir build/models/Qwen3-TTS-12Hz-1.7B-Base
```

They run on the processor and need about 10 GB of free memory and half an hour. If they live in another Python environment, name its interpreter in `QWEN_PYTHON`. Invented voices come out a little different on another computer; keep `build/voice/ref-*.wav` to keep the cast. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. `picture` draws only what is missing. While working on a scene:

- `python film.py sheet NAME rapunzel,frog` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render frog` renders only that scene again and joins the film

| File | Purpose |
|---|---|
| `script.py` | the play in German, Chinese and English, broken into captions, the descriptions of the voices, and the film's settings |
| `quotes.py` | every quotation, with its edition and page |
| `voice.py`, `cues.py` | the invented voices; the timeline, easing and captions |
| `cutouts.py` | the cast, the hats, the pen, the front of the theatre and the backdrops |
| `scenes.py` | one function for each scene, and the moments when the pen writes |
| `stage.py`, `card.glsl`, `cast.glsl` | the theatre, the engraving and the shadows |
| `score.py`, `band.py` | the band, the noises, the children and the mix; the tools for them |
| `gpu.py`, `film.py`, `covers.py` | the machinery round OpenGL, rendering, the covers |
| `checks.py`, `verify.py` | the checks on the finished file; among them the quotations and the silences |

## Choices

- Nobody in the film says that the first edition is the "true" one. The Grimms' tellers had already chosen, and so had the brothers.
- The antisemitic tale is named in one plain sentence, without a joke, without music and without a picture of it. The pen hangs above the book and doesn't write.
- One actress plays every dismissed mother.
