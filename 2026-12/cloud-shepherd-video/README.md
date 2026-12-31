# The Cloud Shepherd · 牧云人

A wordless short, two and a quarter minutes long. On a mountain ridge a herder wakes the flock at dawn and counts it, and the flock is made of clouds. The smallest one won't stay in line. It follows a petal down into a dry valley, finds a flower that has given up, and rains until there is nothing left of it but a bell.

| Time | |
|---|---|
| 0:00 | The flock asleep, the waking, and a count that comes out wrong |
| 0:33 | The way along the ridge, and a petal |
| 0:49 | The dry valley |
| 1:07 | The rain |
| 1:19 | One bell is missing |
| 1:42 | Morning |
| 1:55 | The count comes out wrong again |

## Goal

Make the viewer fond of a very small cloud, let them miss it, and give it back.

- **Narration:** none
- **Subtitles:** none; the title and the closing credit are the only words

## How it looks and sounds

Everything is computed, with no models and no photographs. The herder, the bells, the flower and the ground are shapes described by formulas. The clouds are real volumes: each is a handful of soft lumps, frayed by noise, and the light is followed through them towards the sun. They have no faces. They act with their whole shape, by leaning, hopping and flattening.

Each cloud wears a bell with a note of its own. When the herder counts the flock from the largest to the smallest, the bells play a rising scale, and only the smallest bell can finish it. So the ear knows who is missing before the herder does. The rest is a tune for a flute with harp, strings and plucked basses, written for this film.

## Watch

After a build, `out/The-Cloud-Shepherd.mp4` is the film (1920 × 1080, 30 fps, stereo, 2:15). The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists what the film was made with.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card. Linux should work with the same packages but was not tested; macOS stops at OpenGL 4.1 and can't draw the picture. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads two typefaces. `./clean.ps1` and `./clean.sh` remove rendered output and keep the typefaces.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `sound`, `covers`, `picture`, `export` and `verify`. While working on a shot:

- `python film.py sheet 18 33 1` puts one frame a second, from 0:18 to 0:33, on `build/sheet.jpg`
- `python film.py still 74.6` draws one frame
- `python film.py render rain` renders only that shot again and joins the film

| File | Purpose |
|---|---|
| `scenes.py` | the storyboard: one function for each shot |
| `world.py` | the renderer, the light of each hour, and helpers that pose the herder and the clouds |
| `common.glsl`, `solid.glsl`, `cloud.glsl`, `post.glsl` | sky and shadows, solid things, clouds, and the finish |
| `film.py`, `covers.py` | lettering, rendering and the covers |
| `score.py` | the music, the sounds and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- Every count has seven clouds or it is wrong. The last one has eight.
- The rain costs the cloud something, so nobody claps for it and no words explain it.
- Each shot is encoded once, at delivery quality, so there is no separate master.
