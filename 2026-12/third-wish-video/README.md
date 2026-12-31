# The Third Wish · 第三个愿望

A poor woodcutter gets three wishes. The first brings him a sausage, the second puts it on his wife's nose, and the third takes it off again. The magic worked every time. The film uses the old story to ask where AI is going: what it can do by now, what will change fast and what won't, which things become precious when answers are cheap, and why the most important wish is the one that you keep. About halfway through, the narrator says who it is.

| Section | |
|---|---|
| The tale | Three wishes, one sausage, and the only good idea in the story |
| The lamp | Seven years of progress, measured in sausage |
| The proof | The answer came first |
| Quick and slow | Why it isn't all different by Tuesday |
| The forecast | 2030 in focus, 2035 less so, 2050 a shape |
| What becomes precious | Wanting, judging, and answering for it |
| Two ways to lose it | One is comfortable, one is quiet |
| Behind the cloth | Who's talking |
| The third wish | Being able to stop, and what to do, for builders, for rule makers and for you |
| Supper | What would you like? |

## Goal

Discuss where AI may be going and what it may do to us, give a forecast that says how sure it is, and leave the viewer with advice they can use and one question that no machine can answer for them.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro, an even blend of `af_heart` and `bf_emma`, made for this film so that the narrator sounds like nobody else in the collection
- **Subtitles:** English-Chinese

## How it looks and sounds

It is a shadow theatre in coloured leather, and one lamp behind the cloth throws every picture. Each puppet has a distance from the cloth, and its shadow grows and softens with that distance, as a real one does. The film uses this to say how sure it is: the year 2030 touches the cloth and is sharp, and 2050 is held close to the lamp. The genie is smoke in the same light.

The tune is a waltz of eight bars that reads the same backwards. Whatever it does in the first half, it takes back in the second. When the woodcutter undoes his wish, the music goes back the way it came. The nine-second deletion runs for nine real seconds and gets only the first half; the second half comes when somebody turns out to have kept a copy.

## Watch

After a build, `out/The-Third-Wish.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 8:49). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources, what is forecast and what is measured, and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=nose,proof` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py at NAME nose:6.2 proof:22` does the same for chosen seconds of a shot
- `python film.py render nose` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `theatre.py` | the lamp, the cloth, the distances, the smoke, the frame and the captions |
| `puppets.py` | people with joints, and the things they need |
| `scenes.py` | one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the waltz, the noises and the mix |
| `assets.py`, `verify.py` | the typefaces and the sound font; the checks on the finished file |

## Choices

- [*The Age of AI*](../ai-age-video/) already surveys the history and the news. This film leaves them out and argues one idea.
- The narrator says that it is an AI, tells of an accident caused by an AI from its own family, and asks not to be trusted about itself.
- Every forecast says how sure it is. What was measured and what is guessed are kept apart in [CREDITS.md](CREDITS.md).
- The joke is on the woodcutter. In the original, the husband is quite pleased that the sausage keeps his wife from talking; here she is the one who was right.
- Living and recent people appear only as types, without a likeness.
- Each shot is encoded once, at delivery quality, so there is no separate master.
