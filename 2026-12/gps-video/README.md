# Thirty-Eight Microseconds · 三十八微秒

Your pizza is four minutes away. Your phone knows that because it has asked Einstein, twice. Inside a brass watch the film shows how: clocks in the sky that do nothing but shout the time, three spheres and a fourth for the clock in your phone, which is rubbish, a moving clock that runs slow, a high clock that runs fast, and the thirty-eight millionths of a second a day that would put your pizza in the sea by the end of the week.

| Section | |
|---|---|
| Clocks that shout | Late means far |
| Spheres | Two places to be, and nobody delivers to one of them |
| 1905 | Minus seven |
| 1915 | Plus forty-five |
| The sum | Eleven kilometres a day |
| Built wrong | 10.22999999543 |
| The switch | Einstein, or no Einstein |
| Your head | Is older than your feet |
| The door | A pizza by its own clock |

## Goal

Let a viewer explain how satellites find a phone, and why both of Einstein's theories are needed for a pizza.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's American voice `am_eric`, slowed down until he sounds like someone who knows this is absurd
- **Subtitles:** English-Chinese

## How it looks and sounds

Everything happens inside a watch. Wheels with real teeth turn at the speeds their sizes ask for, the Earth is an enamel ball with some 1,700 brass studs for land, numbers turn over on flaps, and people are turned from wood. Einstein lives in a cuckoo clock. The three spheres of light and the circle where two of them meet are computed, and so is the second place in space that three clocks leave open. Every picture is the average of sixteen, with the lamp and the lens moved a little each time, so shadows and depth of field are soft.

The music is for two music boxes that play the same tune. One of them runs a little slow or a little fast, just as the narrator says, so they drift apart and make patterns that nobody wrote. When the clocks are right, the boxes are together. Listen when the switch is thrown.

## Watch

After a build, `out/Thirty-Eight-Microseconds.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 2:55). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3 (so not macOS). Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the coastlines, the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=slow,fast` puts a small frame for each caption on `build/check/NAME.jpg`
- `python film.py at NAME switch:16 end:14` draws single moments
- `python film.py render switch` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `machine.py` | the renderer, the wheels and springs, and the captions (first made for *The King's Unfair Tune*) |
| `scenes.py` | the Earth, the clocks, the flaps, the people, and one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the two music boxes, the ticking and the mix, all synthesized |
| `assets.py`, `verify.py` | the coastlines and typefaces; the checks on the finished file |

## Choices

- The clocks on the screen disagree far more than real ones would. A difference that one can see is worth more here than one that is right.
- Each shot is encoded once, at delivery quality, so there is no separate master.
