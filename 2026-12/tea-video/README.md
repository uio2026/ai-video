# Tea, or Cha? · 茶

Nearly everybody in the world calls it one of two things: something like *te*, or something like *cha*. It is the same leaf and the same Chinese character. Which word you say depends on how the tea first reached you, by sea from Fujian or by land with the caravans. The film follows both words round the world, past the author of the first book on tea, who ran away with some actors and wrote them jokes, a clergyman who writes down his smuggler, and a gardener in a false pigtail. One part of the story is told without jokes.

| Section | |
|---|---|
| Two words | And how to tell where somebody's tea came from |
| The leaf | A legend about a missing lid |
| Lu Yu | A foundling, some actors, and a low opinion of onions |
| Bricks and horses | What tea was worth |
| By land, by sea | The two words cross a plate |
| London | A cup of tee, a tax and a diary |
| Silver | Opium, and two wars |
| The gardener | Glass boxes, and what India had already |
| The bag | The second accident |

## Goal

Let a viewer explain why the world has two words for tea, and what the leaf did to history.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's `af_sarah`, chosen for its plain, friendly tone
- **Subtitles:** English-Chinese

## How it looks and sounds

Everything is painted in cobalt on one vase, which somebody turns to the next picture. The paintings are drawn anew twelve times a second and laid under the glaze by a shader: thin paint is pale, thick paint is nearly black, and it gathers at the edge of every stroke, as cobalt does. The two words travel on a plate, over real coastlines.

There are two musics. A plucked zither and a flute walk along the road; a harpsichord and a squeezebox go to sea. They play together only when the kettle boils. Porcelain rings softly whenever the vase comes to rest. For the opium wars there is only a drone and a fiddle.

## Watch

After a build, `out/Tea-or-Cha.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 4:20). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card. Linux should work with the same packages but was not tested; macOS stops at OpenGL 4.1 and can't draw the picture. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the coastlines and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=words,london` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render words` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `kiln.py` | the renderer, the pots, the glaze and the captions |
| `paint.py` | the cobalt brush, borders, people, animals, ships and the map |
| `scenes.py` | one function for each painting, and the hands that turn the vase |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the two musics, the sounds and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces and coastlines; the checks on the finished file |

## Choices

- The teapot leaves the table when the film comes to opium, and the music stops being pretty.
- "More or less" is in the script because the rule about the two words has exceptions, and the film shows two of them.
- Each shot is encoded once, at delivery quality, so there is no separate master.
