# Nobody Asked the Cat · 没人问过那只猫

Drop some wet paint on paper and ask where it is. An electron is a bit like that, until you look. The film goes from light that came in lumps to the most famous cat in physics, who was only ever meant as a complaint. Then two friends in two rooms win a game more often than any plan allows, and the comfortable answer is gone. In the end somebody asks the cat.

| Section | |
|---|---|
| Lumps | Nobody wanted lumps |
| The wave | The real equation, being solved |
| The dot | What the theory won't tell you |
| Squeezing | Uncertainty without mysticism |
| The box | A letter of complaint, 1935 |
| The pocket | The comfortable answer |
| The game | Three times out of four, or eighty-five in a hundred |
| Delft | Nobody phoned |
| What it means | Thirty-six per cent, and a quarter of them sure |
| The witness | What was it like in there? |

## Goal

Let a viewer say what is strange about quantum mechanics and what is merely badly explained, and follow why Bell's test rules out the comfortable answer.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's `am_fenrir`, chosen for its dry, unhurried tone
- **Subtitles:** English-Chinese

## How it looks and sounds

Everything is wet watercolour and pen. The washes pool, darken at their edges and settle into the grain of the paper, all in a shader. A quantum wave is wet paint, and it isn't drawn by hand: `waves.py` solves the Schrödinger equation for every one of them. The ripples, the interference behind the two slits, the faster spreading of a squeezed blot and the nine per cent that leaks through a wall come out of that. So do the percentages written on the page. A measurement is the moment when the paint dries as a dot, and the ten thousand dots are drawn at random from the wave.

The game in the two rooms is really played too, ten thousand times, with random cards. The numbers on the screen are its results.

The score is for bowed glass, strings and plucked strings. Its notes are clouds of slightly different pitches that close into one tone when somebody looks. The cat is a bassoon with four notes, and it reaches the fifth only when it is asked.

## Watch

After a build, `out/Nobody-Asked-the-Cat.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 4:27). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `waves`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=box,ask` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render ask` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `waves.py` | the Schrödinger equation, and the game with its two ways to play |
| `wet.py` | paper, washes, pen, wet paint and the captions |
| `scenes.py` | the cat, the people, and one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the music, the sounds and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- No cat comes to harm. The two cats in the box are awake and asleep.
- The two slits stay short, because [*How the World Works*](../../README.md#the-films) already shows them.
- The film doesn't choose an interpretation, and nothing in it says that a mind makes things happen.
- The cat's answer has no narration.
- Each shot is encoded once, at delivery quality, so there is no separate master.
