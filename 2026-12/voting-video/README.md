# Five Winners · 五个赢家

A village needs somebody to ring the bell. Fifty-five animals put five candidates in order, from the best to the worst. Then the ballots are counted, honestly, in five ways, and all five win: the Snail, the Rabbit, the Cat, the Goose and the Fox. Nobody has cheated, and nobody has changed a vote. In the margin a knight fights the Snail throughout, as knights do in old books, and nobody is certain why.

| The way of counting | Who wins |
|---|---|
| Most first places | the Snail, whom all the others put last |
| The best two again | the Rabbit, 37 to 18 |
| Send the weakest home | the Cat, who expects this |
| Points for every place | the Goose, 136 to 134 |
| Everybody meets everybody | the Fox, by a single ballot |

After that come a philosopher of 1299 with a story about nuns, a cardinal who preferred points, and Kenneth Arrow's three small wishes of 1951, which no way of counting can always grant.

## Goal

Let a viewer explain why the way of counting is part of the result.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's `af_sarah`, for a storyteller who keeps a straight face
- **Subtitles:** English-Chinese

## How it looks and sounds

A page of vellum that is written while we read it: ink, mineral colours, branches in the margin, and gold leaf. The gold is real enough to need a light. `vellum.py` gives it a height and a few dents, a candle moves above the page in every frame, and the leaf answers.

Every seal in the heaps is one of the fifty-five ballots, and it keeps its own list. When the Fox is sent home, his six ballots open their next line and go where it says. All the numbers on the page come from `ballots.py`, and `verify.py` counts them again and compares them with what the narrator says.

The band plays in the old mode of D. Each candidate has a tune and an instrument, and the winner's tune is sung.

## Watch

After a build, `out/Five-Winners.mp4` is the film (1920 × 1080, 30 fps, drawn twelve times a second under a candle that moves thirty times, stereo, open captions, 3:01). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. `picture` draws only what is missing. While working on a page:

- `python ballots.py` counts the ballots in all five ways
- `python film.py sheet NAME third,fourth` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render third` renders only that shot again and joins the film

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions, and the film's settings |
| `ballots.py` | the fifty-five ballots and the five ways to count them |
| `voice.py`, `cues.py` | speech; the timeline, easing and captions |
| `vellum.py` | the page, the ink, the gold leaf and the candle |
| `beasts.py` | the five candidates, the knight, the seals and the branches |
| `scenes.py` | one function for each page |
| `score.py`, `band.py` | the band, the noises and the mix; the tools for them |
| `gpu.py`, `film.py`, `covers.py` | the machinery round OpenGL, rendering, the covers |
| `checks.py`, `verify.py` | the checks on the finished file |

## Choices

- No parties and no politicians.
- The film doesn't say that voting is useless. It says: choose how you'll count before you know what is in the box.
- The old text on the first page is ours, in a playful imitation of Middle English.
