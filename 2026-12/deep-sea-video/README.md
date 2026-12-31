# Eleven Kilometres Down · 一万一千米

There is a rubber duck on the sea. Underneath him there are eleven kilometres of water, and he doesn't know. The camera goes and looks: one dive without a cut, with a depth gauge, past the last red and the last blue, through the largest migration on Earth, by a lamp on a stick that works every time, once, across the mud that most of our planet is made of, over an edge, to the last fish, and to the bottom, where two men stayed for twenty minutes and somebody left a plastic bag. Then up again, rather fast.

| Section | Depth |
|---|---|
| The duck | 0 m |
| The skin | to 200 m |
| Mirrors, glass and small lamps | to 1,000 m |
| Light of their own | to 2,800 m |
| Snow | 3,000 m |
| Mud, and a town on a whale | 4,000 m |
| The last fish | 8,336 m |
| The bottom | 10,898 m |
| Up | in eight seconds |

## Goal

Let a viewer feel how deep the sea is, and meet who lives at each depth.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's American voice `am_onyx`, the deepest one, slowed down
- **Subtitles:** English-Chinese

## How it looks and sounds

It is one shot. Every animal is modelled in code from curves and moved by formulas, and there is no other light than what would be there: the sun, whose colours are taken away one after another by the water (watch the red fish and the yellow balloon), then the animals' own lamps, and near the ground the lamp of whoever is looking. The balloon shrinks as air really does under that pressure. The bathyscaphe of 1960 appears as it is remembered, in points of light.

The music sinks. The whole tuning falls by a semitone for every kilometre, eleven in all, and climbs back in eight seconds. The duck has a tune, and the last fish gets it too, eight semitones lower. Whatever shines also rings. When the plastic bag comes there is no music.

## Watch

After a build, `out/Eleven-Kilometres-Down.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 3:29). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. Watch it in a dark room. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on the dive:

- `python film.py sheet NAME=dusk,dark` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py at NAME dark:23 bottom:19` draws single moments
- `python film.py render trench` renders only that stretch again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `abyss.py` | the renderer: solid bodies, glass, points of light, water, bloom and the captions |
| `beasts.py` | the duck, the animals, the bag and the bathyscaphe |
| `dive.py` | where the camera is, how deep that is, and who comes by |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the sinking music, the water and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- The gauge tells the truth about depth, but the camera doesn't fall at a constant speed. Some thousands of metres pass quickly.
- The gauge stops at 10,898 m because that is where the bag was filmed.
- Each stretch is encoded once, at delivery quality, so there is no separate master.
