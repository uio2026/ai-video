# The Bees Hold a Meeting · 蜜蜂开会

Ten thousand sisters are hanging from a branch with no roof and food for about three days. They have to choose a house, nobody is in charge, and they usually pick the best one on the market. The film shows how: scouts who measure a hollow with their feet, a dance that is a map (you get to read one), the rule that nobody votes on hearsay, a head-butt that goes beep, and a meeting that ends when enough bees are standing at the same front door. The queen is in the middle all the time. Nobody asks her.

| Section | |
|---|---|
| The branch | How a swarm comes to be homeless |
| House-hunting | Forty litres, small door, facing south |
| The dance | Up is the sun, a second is a kilometre |
| Dirty dancers | Munich, 1949 |
| The rules | Longer for better, shorter each time, and go and see |
| The debate | One meeting, and then a thousand |
| Enough | Heads, not votes |
| The way home | Ten thousand passengers and a few who know the way |
| Meetings | What a professor learned |

## Goal

Let a viewer read a waggle dance, and explain how a swarm agrees without a boss.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's British voice `bm_fable`, chosen because it sounds like somebody telling a story
- **Subtitles:** English-Chinese

## How it looks and sounds

Everything is stained glass, leaded like a honeycomb and cut anew fifteen times a second. A shader puts the sun behind it, makes the glass streaky, and lays the colours on a stone sill, where the subtitles stand.

The debate is not animated by hand. `swarm.py` plays it: 250 scouts, five houses, and the rules that biologists have found in real swarms. The meeting in the film lasts six hours, and the second-best house, which was found first, leads for most of them. Out of a thousand such meetings the best house won 821. Without the head-butts it wins 730. The rates in the model were set so that a meeting takes a few hours, which is quick for real bees; it is a sketch of a swarm, not a measurement.

The dance music is for recorder, lute, hurdy-gurdy and tabor. During the debate every house has a tune of its own, and each tune is as loud as its house has supporters. At the end only one is left. The bees hum at about the pitch of real wings, and the beep and the racing-car noise follow descriptions of the real signals.

## Watch

After a build, `out/The-Bees-Hold-a-Meeting.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 3:38). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `swarm`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python swarm.py` holds a thousand meetings and prints who won
- `python film.py sheet NAME=dance,debate` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render debate` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `swarm.py` | the simulated meetings |
| `glass.py` | panes, lead, sun, stone and the captions |
| `scenes.py` | the bees, the houses, the people, and one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the music, the wings and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- The bees are all "she", because they all are.
- The number in the narration is whatever the simulation gave. Change the rules and the script has to change too.
- Each shot is encoded once, at delivery quality, so there is no separate master.
