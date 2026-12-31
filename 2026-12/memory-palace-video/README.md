# Don't Write This Down · 别记下来

The film reads out a shopping list of ten things, once, and asks for it back. Most viewers will have lost some of it. Then it takes them for a walk through a small white house, four times. At the end they say the whole list, and then they say it backwards. The narrator can't find his keys.

## Goal

Let a viewer build one memory palace and use it before the film is over, and know what this old trick is good for, what it isn't, and why asking yourself beats reading again.

- **Narration:** English, male voice (coin flip), invented for this film with Qwen3-TTS from a written description: a retired teacher, kind and a little absent-minded
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Recommended

## How it looks and sounds

**The idea.** A place remembers for you. The same ten corners return four times: empty, full, empty again, and backwards. By the third time the viewer sees things in them that are not in the picture.

**Material and light.** A limewashed house on a Greek island. The walls have no colour of their own. They take it from the sky and from whatever stands in the room, because the light is really bounced about: `bake.py` works out for every point of the house what reaches it from the sun, the sky, the candles and the coloured things. The four walks are morning, noon, late afternoon and dusk.

**Palette.** Lime white and grey stone, with one strong colour for each of the ten things and none for anything else.

**Composition.** Always at the eye level of somebody walking. The things are far too big.

**What it doesn't do.** No brain with glowing lines, no palace with columns, no ticks or scores.

**Sound.** Each place has four notes on a plucked string, and the ten together are a tune. On the third walk the notes come first and the thing after them. On the fourth the tune is played backwards, note for note.

**The pauses are the film.** On the third walk nothing appears until at least 2.4 seconds after the place has been named, and `verify.py` checks that. The captions never give an answer away.

[CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Watch

After a build, `out/Dont-Write-This-Down.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 7:05). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3 (compute shaders), and about 16 GB of memory for the voice. Tested on Windows 11; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the sound font and works out the light, which takes about six minutes. `./clean.ps1` and `./clean.sh` remove rendered output and the baked light, and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. While working on a scene, `python film.py sheet NAME shot,shot` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render shot` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `house.glsl` | the house, the ten things and the four times of day |
| `bake.py`, `bake.glsl` | how light bounces about in the house |
| `picture.glsl`, `look.py` | surfaces, shadows and reflections; the way through the house, type and captions |
| `scenes.py` | one function for each shot |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file, and on the facts |
