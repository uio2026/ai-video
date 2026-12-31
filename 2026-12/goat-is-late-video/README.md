# The Goat Is Late · 羊来晚了

A wordless short of a little over two and a half minutes for the Year of the Goat, which begins on 6 February 2027. It is New Year's Eve. Eleven paper animals hang on a frosted window, and in the twelfth place there is a patch in the shape of a goat where no frost has grown. The Horse has the lantern of the year and must hand it over at midnight. The Goat is three windows further along, eating the decorations.

| Time | |
|---|---|
| 0:00 | Roll call, and a gap |
| 0:14 | The title, and who eats it |
| 0:26 | Midnight begins to strike |
| 0:34 | An ox, a very long dragon and a pig with a beard apply for the job |
| 0:50 | The search |
| 1:04 | Dinner |
| 1:20 | Caught |
| 1:30 | Home at full gallop |
| 1:40 | The hand-over |
| 1:54 | The twelfth stroke |
| 2:18 | The morning after |

## Goal

The viewer laughs at a goat, and then finds it beautiful.

- **Narration:** none
- **Subtitles:** none. The only words are the title, two characters that the Goat eats, and the closing credit; the story doesn't depend on reading them

## How it looks and sounds

Everything is red paper, cut in the manner of Chinese window flowers: saw-teeth, crescents, blossoms, and thin gaps between the pieces. The other animals are richly patterned. The Goat is plain, because it hasn't eaten yet. Whatever it swallows becomes a hole of the same shape in its side, and at midnight the light goes through the holes.

The sheets are drawn anew for every frame as flat paper with a height. A shader then looks at them through a real camera, so they stand off the glass, curl at the edges, fold at the knees and throw shadows. The frost is grown by a simulation of ice crystals around the silhouette of the missing Goat. In the last part the same sheets hang in a beam of light, and what falls on the snowy hill is worked out for every point of the ground, every snowflake and the air between them.

The window is also a clock. The twelve places run clockwise from the Rat at the top, and each stroke of midnight lights the next one, beginning after the Goat. There is no moon in the sky, because on the last night of a lunar year there can't be one.

The Goat eats the band as well. With the butterfly the flute falls silent, with the fish the lute, with the firework the cymbals, with 福 the strings and the bass. The reed pipe is missing from the start, together with the Rooster's tail. In the light they come back one by one. Until the camera flies out through the butterfly, the music is heard through the window pane.

Two jokes are for readers. The Goat eats "Is L" out of *The Goat Is Late*, which leaves *The Goat ate*. In Chinese it eats 晚, "late", which leaves 羊来了, "the goat is here". And 福, "good fortune", hangs upside down, as it often does, because "upside down" sounds like "has arrived". Out on the snow it turns the right way up.

## Watch

After a build, `out/The-Goat-Is-Late.mp4` is the film (1920 × 1080, 30 fps, stereo, 2:36). The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists what the film was made with.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3 and about 1 GB of free memory. Tested on Windows 11 with an AMD card. Linux should work with the same packages but was not tested; macOS stops at OpenGL 4.1 and can't draw the picture. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads three typefaces, a sound font, the gongs and a goat. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the frost.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `frost`, `sound`, `covers`, `picture`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME 64 80 1` puts one frame a second, from 1:04 to 1:20, on `build/check/NAME.jpg`
- `python film.py at NAME 21.5 67.8` does the same for chosen moments
- `python film.py render eater` renders only that shot again and joins the film
- `python verify.py story` checks the timing table without a finished film

| File | Purpose |
|---|---|
| `timing.py` | every moment of the film; the picture and the sound both read it |
| `scenes.py` | one function for each shot |
| `paper.py` | scissors: outlines, saw-teeth, crescents, blossoms, folds and bites |
| `zodiac.py` | the twelve animals, the lantern and the decorations |
| `lattice.py` | the windows, and the frost that grows on them |
| `window.py`, `glass.glsl`, `hill.glsl`, `post.glsl` | the renderer: the window, the hill and the lens |
| `score.py` | the tune, the gongs, the paper noises and the mix |
| `film.py`, `covers.py` | rendering and the covers |
| `assets.py`, `verify.py` | the downloads; the checks on the finished file |

## Choices

- 羊 is goat, sheep or ram. The film shows a goat and leaves it at that.
- Nobody is punished, and nobody explains anything. The Goat never finds out what it did.
- The lantern has a bite out of it in the morning, and the Monkey, whose year comes next, nails down its peach.
- Each shot is encoded once, at delivery quality, so there is no separate master.
