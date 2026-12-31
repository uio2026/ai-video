# The Most Boring Box in the World · 世界上最无聊的箱子

It has no engine, no screen and no clever parts. The doors open, and that's all it does. A deadpan film about the shipping container, in which every scene stands inside the same box.

## Goal

Let a viewer see how one plain box and its eight corners rearranged the world, who gained by it and who lost their work.

- **Narration:** English, male voice (coin flip), invented for this film with Qwen3-TTS from a written description: a patient customs officer who is secretly fond of forms
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Recommended

## How it looks and sounds

**The idea.** The doors close on one place and open on another, and the frame never changes its size, because that is the whole invention. The camera doesn't move until the last picture. Then it does.

**Material and light.** Painted corrugated steel in hard sun, with rust, dents and stencilled words. The light is really bounced about inside the box, so a red box glows red.

**Palette.** One colour of paint for each chapter. All of them come back at the end.

**What carries it.** The doors, their four bars and the noise they make. They open a little differently each time, once they can't shut, and once they don't open.

**What it doesn't do.** No map with moving lines, no pale empty stage, no stock pictures of ports. The people who lost their work are shown by what they left on the wall, and nobody jokes about them.

**Sound.** Struck steel, bars and hinges make the rhythm, with a small brass band. The doors are heard exactly as they are seen. When the docks empty, one hammer is left.

[CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Watch

After a build, `out/The-Most-Boring-Box-in-the-World.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 5:36). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3 (compute shaders), and about 16 GB of memory for the voice. Tested on Windows 11; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the sound font and works out the light, which takes about four minutes. `./clean.ps1` and `./clean.sh` remove rendered output and the baked light, and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. While working on a scene, `python film.py sheet NAME shot,shot` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render shot` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `box.glsl` | the box, its doors, what stands in it in each scene, and the ship |
| `bake.py`, `bake.glsl` | how light bounces about in the box |
| `picture.glsl`, `look.py` | paint, rust, shadows, the sea; the chapters' colours, stencils and captions |
| `scenes.py` | one function for each shot |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file, and on the facts |
