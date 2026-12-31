# The Back of the Embroidery · 绣品的背面

A stone was left over when the sky was mended. It was bored, and asked to see the world.

*Dream of the Red Chamber* (红楼梦), the great Chinese novel of the 18th century, told in five minutes as a piece of embroidery with two sides. On the front are a garden, poems, crabs and three young people who can't all be happy. On the back are the ledgers, the debts and the servants. A farmer, Granny Liu, looks at one crab dinner and reckons that her family could live on it for a year. She is laughed at, and she is the one who comes back when it matters. At chapter eighty the needle stops.

## Goal

Let a viewer know the people and the shape of 红楼梦, and want to open it.

- **Narration:** Mandarin, a female narrator, with Granny Liu, a Taoist priest and Tanchun in their own words. All four voices were invented for this film with Qwen3-TTS from a written description; a book that is full of women's voices is told by one
- **Subtitles:** Chinese-English

## How it looks and sounds

Everything is sewn. `figures.py` and `pieces.py` draw plain shapes, and the shader `silk.glsl` lays threads across them, one stitch at a time, so that the silk shines according to the direction in which it lies. Pictures are stitched while we watch, in the order in which a person would sew them. The cloth hangs in a frame and is turned over thirteen times. On its back the same picture is faint and the wrong way round, with knots, loose ends, and whatever nobody was meant to see: words from the account books, the thread that joins two people, a well.

What the unknown author added after chapter eighty is sewn with other, paler thread. At the end the threads are drawn out one by one.

The needle keeps the time. It goes through the cloth every 0.42 seconds and the whole score lies on that grid. There is one tune, for zheng, pipa and flute. On the back a qin plays it from the last note to the first. It breaks off with the needle, and afterwards somebody else goes on, on another instrument and in another key.

## Watch

After a build, `out/The-Back-of-the-Embroidery.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 5:02). Caption files lie in `out/subtitles/`, in Chinese, English and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies, and [translation.md](translation.md) has the script side by side, with the chapter of every quotation.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and about 16 GB of memory for the voices. Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The voices come from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the sound font. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. `picture` draws only what is missing. While working on a shot:

- `python film.py sheet NAME mirror,back` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render mirror` renders only that shot again and joins the film

| File | Purpose |
|---|---|
| `script.py` | the narration in Chinese and English, broken into captions, the descriptions of the voices, and the film's settings |
| `quotes.py`, `translation.md` | the novel's own words with their chapters; the script side by side |
| `voice.py`, `cues.py` | speech; the timeline, easing and captions |
| `silk.py`, `silk.glsl` | the needle, the loom, and how silk shines |
| `figures.py`, `pieces.py` | the people and the garden; the pieces of cloth, front and back |
| `scenes.py` | what is sewn when, and when the cloth turns |
| `score.py`, `band.py` | the strings, the needle and the mix; the tools for them |
| `gpu.py`, `film.py`, `covers.py` | the machinery round OpenGL, rendering, the covers |
| `checks.py`, `verify.py` | the checks on the finished file; among them the quotations, Granny Liu's sums and the silence at chapter eighty |

## Choices

- What stands in quotation marks is the novel, letter for letter. The rest is retold.
- The film keeps the first eighty chapters and the last forty apart, and says that nobody knows who wrote the second part.
- The deaths of the servants are told plainly and without a joke.
- When Granny Liu comes back, the cloth is turned over once more, and there is nothing on the back.
