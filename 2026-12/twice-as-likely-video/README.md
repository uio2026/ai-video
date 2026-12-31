# Twice as Likely · 风险翻倍

A headline says that something doubles your risk. The film spells the headline in seven thousand grains of rice, knocks on the table, and asks you to find the doubling. It is there: one grain has become two.

## Goal

Let a viewer read the next frightening or cheerful number in the news calmly: ask "out of how many?", turn a percentage into people one can count, and know why a positive test is often not what it seems.

- **Narration:** English, female voice (coin flip), invented for this film with Qwen3-TTS from a written description: a woman who read the evening news for twenty years and has given it up, quick, exact and dry
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Recommended

## How it looks and sounds

**The idea.** A headline and the people it is about are made of the same rice. Each headline is spelled out in grains. A knock on the table shakes it apart, and what is left can be counted. The red grains are the people to whom it happens.

**The numbers are really there.** Whenever the film says a number of people, that many grains lie on the table, and that many of them are red. `verify.py` counts them. The one exception is the lottery, which would need 900 kilos of rice, and the narrator says so.

**Material and light.** Long-grain rice on dark blue enamel, a sieve with a wooden hoop, and a window at the side. The palette comes from these: blue, the white of rice, wood, and one red. The table shines a little, so every grain has a faint double.

**Type.** Anton for whatever is spelled in rice, because it looks like a front page. Archivo for the numbers, which are fired into the enamel, and for the captions.

**Composition.** From so near that a grain is as large as a loaf to so far that seven thousand are a field, in one movement each time.

**What it doesn't do.** No chart, no rows of little people, no skull. It doesn't laugh at patients or doctors, and the part about what the headline cost has no joke in it.

**Sound.** Each hop of each grain is known, so each landing ticks where it happens. A dry marimba plays one note for every grain that turns red. The newspaper has a fanfare of its own.

[CREDITS.md](CREDITS.md) lists the sources and what the film simplifies. It is a film about numbers and not advice about a medicine or a test.

## Watch

After a build, `out/Twice-as-Likely.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 5:51). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and about 16 GB of memory for the voice. Tested on Windows 11; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the sound font. `./clean.ps1` and `./clean.sh` remove rendered output, and keep the downloads, the arrangements of the rice and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. While working on a scene, `python film.py sheet NAME shot,shot` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render shot` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `rice.py` | where every grain lies in each word and field, and how it hops from one to the next |
| `scene.glsl` | rice, enamel, wood and wire under one window |
| `look.py` | the grain and the sieve as shapes, the renderer, type and captions |
| `scenes.py` | one function for each shot |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file, and the counting of the rice |
