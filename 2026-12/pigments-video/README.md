# Not Available in Blue · 蓝色缺货

The oldest paint shop in the world is in a cave, and its first customer looks at the bison and asks: "Do you have it in blue?" They have soot, chalk and three kinds of mud. The film follows that question through fifteen thousand years: a blue that was baked in Egypt and lost with its recipe, one that crossed the sea from Afghanistan and cost as much as gold, a red made of insects, an accident in Berlin, a green full of arsenic, a brown made of mummies, and the medicine that turned purple.

| Age | What there is in the shop |
|---|---|
| The cave | soot, chalk, and three kinds of mud |
| Egypt, China, Rome | the first colour that somebody made |
| Afghanistan, Florence | the small one |
| Mexico | seventy thousand insects a pound |
| Berlin, Edo | nothing but blue |
| London | green, brown and mauve |
| Bengal | 1859 |
| Oregon | nobody was looking for it |
| Today | every blue there is, nearly |

## Goal

Let a viewer see that every colour had to be found, and that some of them cost people a great deal who were never paid.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's British voice `bm_fable`, the teller of tales, as the shopkeeper. The customer has a voice of her own, `bf_isabella`
- **Subtitles:** English-Chinese

## How it looks and sounds

Nothing in the film is painted in colours. Every shape is painted in amounts of pigment, `ochre:2 chalk`, and `brush.glsl` works out what the mixture gives back to the eye, from measured reflectance curves and the theory of Kubelka and Munk, in 36 kinds of light. Each scene has a palette, and the palette knows what year it is: a pigment that nobody had yet stops the build. That is why the film begins almost without colour and has to earn its blue. `verify.py` looks through the finished film for anything blue before Egypt and must find nothing.

The last scene breaks the rule once. The wall behind the shopkeeper is a screen, and its colours are light and not paint.

The music obeys the same law. The cave has five notes. G sharp, the blue note, arrives with the first blue, is lost with the recipe, returns once and high for ultramarine, and is everywhere when Prussian blue is cheap. With mauve all twelve notes are there. A note that has not been found yet stops the build as well.

## Watch

After a build, `out/Not-Available-in-Blue.mp4` is the film (1920 × 1080, 30 fps, drawn twelve times a second, stereo, open captions, 4:11). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font, the measured pigments and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. `picture` draws only what is missing. While working on a shot:

- `python paints.py` draws the paint box with its tints on `build/check/paints.png`
- `python film.py sheet NAME cave,egypt` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render cave` renders only that shot again and joins the film

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions, and the film's settings |
| `voice.py`, `cues.py` | speech; the timeline, easing and captions |
| `paints.py` | the pigments: curves, first years, and how they mix |
| `easel.py` | painting in amounts of pigment, with a palette for each year |
| `brush.glsl`, `wall.glsl` | the brush and the mixing; the wall, panel, bark, canvas or paper underneath |
| `cast.py`, `scenes.py` | the shopkeeper, the customer and their things; one function for each shot |
| `score.py`, `band.py` | the music with its growing scale, the noises and the mix; the tools for them |
| `gpu.py`, `film.py`, `covers.py` | the machinery round OpenGL, rendering, the covers |
| `checks.py`, `verify.py` | the checks on the finished file |

## Choices

- The film is not a European story only. Egypt, China, Afghanistan, Mexico, Japan and Bengal all have a part.
- Forced labour and poisoning are told without jokes. Matilda Scheurer is not shown: there is her chair, and the leaves.
- The covers are painted from the palette of today, because they need a blue that the cave didn't have.
