# Why Is That Funny? · 有什么好笑的

A shy scientist walks on to a small stage and tells a joke about a doctor. Nobody laughs. So he explains it.

A comedy evening on paper napkins, about the science of laughter: 1,200 laughs that were written down in cafés, most of them after lines like "It was nice meeting you, too"; a rat that comes back to be tickled; the four theories of humour, each with its cucumber; and a laboratory in London that made forty bad jokes better with a tape. The same joke is told three times. It never improves.

## Goal

Let a viewer laugh, or at least want to, while finding out that laughter has much more to do with other people than with jokes.

- **Narration:** English. A male scientist and a philosopher, both voices invented for this film with Qwen3-TTS from a written description; the shy light tenor was the best of three tries for this part
- **Subtitles:** English-Chinese

## How it looks and sounds

Everything is drawn with a ballpoint on paper napkins, on the table of a dark club. `ink.py` moves the pen: a line trembles, is thicker where the pen slows down, and is drawn again six times a second, so nothing on the napkin holds quite still. `napkin.glsl` makes the napkin: embossed edge, folds, ink that creeps into the fibres, and the ring of a wet glass, which serves as the spotlight. Each number of the evening gets a new napkin. Red ink is only for explaining.

A small jazz trio plays softly under the science, and stops whenever somebody is about to be funny. The silence after the first joke is a real one, with a hum and one cough.

The audience is twenty voices of Kokoro, each laughing alone and put together in `score.py`: once as an old tape, narrow and always the same, and once as a room. When the scientist finally says nothing at all, the room says the end of the joke for him.

## Watch

After a build, `out/Why-Is-That-Funny.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 3:43). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and about 16 GB of memory for the voices. Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The two men speak with [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `crowd`, `sound`, `picture`, `covers`, `export` and `verify`. `picture` draws only what is missing. While working on a shot:

- `python film.py sheet NAME theories,tape` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render theories` renders only that shot again and joins the film

| File | Purpose |
|---|---|
| `script.py` | the programme of the evening in English and Chinese, broken into captions, the descriptions of the voices, and the film's settings |
| `voice.py`, `crowd.py` | the two men; the twenty who laugh |
| `cues.py` | the timeline, easing and captions |
| `ink.py`, `napkin.glsl` | the ballpoint and the napkin |
| `doodles.py` | the scientist, the man, the doctor, the rat, the cucumber, the philosophers and the kettle |
| `scenes.py` | one function for each number of the evening |
| `score.py`, `band.py` | the band, the tape, the room and the mix; the tools for them |
| `gpu.py`, `film.py`, `covers.py` | the machinery round OpenGL, rendering, the covers |
| `checks.py`, `verify.py` | the checks on the finished file; among them the joke, the numbers, and who laughs when |

## Choices

- The film says "at most one in five", because Robert Provine gave 10 to 20 percent.
- What rats do is not called laughter here. The people who found it asked the question carefully, and others have doubts.
- The joke had to be bad enough that nobody laughs at first, and short enough to be known by heart the third time.
- The last "Next!" was going to be the scientist's. It is much better when it isn't.
