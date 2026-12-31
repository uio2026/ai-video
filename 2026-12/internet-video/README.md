# Punchline First · 包袱先到

Mia is in the kitchen and sends her brother a joke. He is in the next room. The joke is cut into four envelopes, and the last line arrives first. That isn't a mistake; it is how the internet works. The film travels with the envelopes under the street, along the bottom of the sea, through a hall of other people's computers and home by another road, in one shot that goes right round the world and comes in through the wall next door.

| Section | |
|---|---|
| Four envelopes | An address, a return address and a number |
| Names into numbers | Nobody has ever said thank you |
| "Not here. Try her." | The whole job of a router |
| The sea | A cable as thick as a garden hose, and unimpressed fish |
| The cloud | The least cloud-like thing you've ever seen |
| Number three | The network promises nothing |
| Lo | The first word, and the first crash |
| The jam | How good manners saved the internet |
| Next door | He didn't laugh |

## Goal

Let a viewer say what happens to a message between two phones, and why the network goes on working when parts of it don't.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's `am_puck`, chosen for its good-humoured tone
- **Subtitles:** English-Chinese. In Chinese 包袱 means both a bundle and a punchline, so the title is the same joke in both languages.

## How it looks and sounds

The world is a painted strip, cut open to show what is under the ground. It is 24,000 units long and its ends meet, so the camera only ever moves to the right, and the wall on which the film ends is the one beside which it began. The shapes are drawn by Skia. The brushmarks, the pigment and the wobble of the edges are added on the graphics card and stay with the world when the camera moves.

The music is played by a travelling band: tuba, ukulele, accordion and glockenspiel. Its tune has eight bars, and at the start they arrive in the wrong order. They sort themselves out along the way. In the traffic jam the band stands in it too.

## Watch

After a build, `out/Punchline-First.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 3:53). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=sea,jam` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render sea` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `gouache.py` | shapes, lettering, brush and paper, and the captions |
| `world.py` | the characters, and the parts of the strip that stay where they are |
| `scenes.py` | one function for each shot: where the camera is and what happens there |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the band, the sounds and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- The film says that most messages needn't cross an ocean, and when they do, why.
- The addresses in it are reserved for examples and belong to nobody.
- He never does say whether it arrived.
- Each shot is encoded once, at delivery quality, so there is no separate master.
