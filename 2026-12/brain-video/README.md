# The Room with No Windows · 没有窗的房间

Your brain has never seen light. It sits in the dark, in a box made of bone, and all it ever gets is ticks. The film gives it a hat and an office with a great many pipes, and makes it a detective who has never been outside and is always certain. Then it catches the viewer's own detective at work: a suspect who vanishes, two greys that are one grey, two dots that never move, and a black-and-white photograph with a blue sky.

| Section | |
|---|---|
| The office | Pipes, ticks and a dog |
| The eye and the edge | No picture in the nerve; a cat, a glass slide and a loudspeaker |
| Exhibit one | The hole in each eye, papered over |
| Exhibit two | Two grey squares |
| Exhibit three | Movement, and a woman who lost it |
| Methods | Guess first, check later; old files, retyped |
| The last test | Thirty-four seconds on one dot |
| Case open | Nobody knows why it feels like anything |

## Goal

Let viewers notice that seeing is the brain's best guess, and catch their own brain guessing.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's `af_heart`, chosen for its warmth
- **Subtitles:** English-Chinese, in white and grey, because gold would spoil the last test

## How it looks and sounds

A black-and-white film noir with one hard lamp, smoke, and a set and puppets described by formulas, moved fifteen times a second. The detective has no eyes. That is the point.

The experiments are flat pictures, exact to the shade, and run at full speed. The build checks that squares A and B are the same grey and that the last photograph contains no colour. They were chosen to differ from those in [*You, in Sixteen Chapters*](../psychology-and-life-video/). Nothing in the film flashes: the fastest change is a slow swell, about twice a second.

A slow piano, a bass and a clarinet play in the office. The percussion is the ticks, and each one comes from the pipe that shows it. The music has no bright chord until the picture that has no colour.

## Watch

After a build, `out/The-Room-with-No-Windows.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 4:42). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

The experiments work best on a large screen in a dim room. They don't work for everybody, and that says nothing bad about anybody's brain.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. The folder [`cloud-shepherd-video`](../cloud-shepherd-video/) has to be next to this one: its engine draws the last photograph. Tested on Windows 11 with an AMD card. Linux should work with the same packages but was not tested; macOS stops at OpenGL 4.1 and can't draw the picture. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `photo`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=office,file` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render hole` renders only that shot again and joins the film
- `python tests.py` checks the experiments and shows them on `build/tests.jpg`
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `tests.py` | the four experiments |
| `toybox.py`, `toys.glsl` | the workshop: solids, the detective, the office, light, smoke and captions |
| `photo.py` | the photograph for the last test, and the film inside the film |
| `scenes.py` | one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the music, the ticks and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- L.M. is named only as in the medical papers, and nobody makes a joke about her.
- The question of consciousness is left open, because it is.
- Each shot is encoded once, at delivery quality, so there is no separate master.
