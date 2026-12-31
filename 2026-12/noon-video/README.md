# The Sun Would Like a Word · 太阳有话要说

There is a church in Bologna with a hole in the roof, and a strip of brass on the floor. Every noon a patch of sunlight crosses the brass. The patch is the narrator, and it has a complaint: in 1582 people looked at their calendars, and then at the Sun, and decided that one of the two was ten days wrong.

## Goal

Let a viewer see how long a year is, why the calendar needs leap days and why it once lost ten days, by watching one patch of light on one floor.

- **Narration:** English, female voice (coin flip), invented for this film with Qwen3-TTS from a written description: the Sun, dignified and a little offended
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Recommended

## How it looks and sounds

**The idea.** Time is a length on a floor. A day in spring is a step of 36 centimetres, the mistake in Caesar's calendar is three millimetres a year, and ten lost days are three and a half metres of marble.

**Material and light.** Polished marble in the shade of a church, brass, and one patch of sunlight. Its place, size and shape come from the height of the hole and the height of the Sun. Everything that has to be read is inlaid in the floor.

**What carries it.** The patch of light, which is also the narrator. At the end the camera holds on to it, and the church slides away underneath, which is what really happens.

**Palette.** Rose-grey stone in shade, red Verona marble, brass, and a cream white that belongs to the Sun alone.

**What it doesn't do.** There are no clocks, gears or calendar pages, the Sun has no face, and the camera never looks at it.

**Sound.** A small church band over a repeating bass. When ten days are thrown away it leaves out ten notes. While half of Europe disagrees, the second lute is a step behind. The trumpet waits until the Sun has said that it never moved.

[CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Watch

After a build, `out/The-Sun-Would-Like-a-Word.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 6:17). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and about 16 GB of memory for the voice. Tested on Windows 11; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the sound font. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. While working on a scene, `python film.py sheet NAME shot,shot` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render shot` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `church.glsl` | the church: stone, brass, the light through the hole, the beam and the chair |
| `look.py` | the Sun's path over Bologna, the inlay, the renderer and the captions |
| `scenes.py` | one function for each shot |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file, and on the facts |
