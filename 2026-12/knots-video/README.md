# Left Over Right · 左压右

Most people were taught to tie their shoes by somebody they loved, and many of them were taught a knot that comes undone. The two knots differ in one crossing. This film shows which one you have, what goes on inside a knot when it is pulled, and two more knots that are worth the trouble.

## Goal

Let a viewer check and repair their own shoelace bow today, tie a bowline and a trucker's hitch, and understand why a knot holds at all.

- **Narration:** English, female voice (coin flip), invented for this film with Qwen3-TTS from a written description
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Recommended

## How it looks and sounds

**The idea.** One rope plays every part: a shoelace, a mooring line and a load strap. It is pulled, and the rope itself shows whether the knot holds.

**The rope is simulated.** Every knot is laid out loosely along a path and then pulled tight by a rope that can't stretch, resists bending, rubs on itself and can't pass through itself. Nobody told the ends of the granny knot to stand out sideways, or the reef knot to lie flat: they do.

**Material and light.** Braided rope on a pale ground, in soft light from a window. Each point of the picture asks the whole rope whether it is in the way of the light.

**Palette.** A pale blue-grey ground, a coral rope for the left hand and a dark blue one for the right. Words about the left are coral, and words about the right are blue.

**What it doesn't do.** There are no hands. A shoe, a smaller shoe and two ears are enough.

**Sound.** Marimba, plucked strings and an upright bass. The clarinet plays the marimba's tune upside down, as a reef knot does; in the granny's part it comes in late. The rope creaks when it is pulled.

[CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

**A warning that is also in the film:** these knots are for shoes, parcels, tarpaulins and boats. Don't trust a life to them, and don't join two ropes with a reef knot.

## Watch

After a build, `out/Left-Over-Right.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 4:24). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and about 16 GB of memory for the voice. Tested on Windows 11; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the sound font. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads, the recorded speech and the simulations.

Run one step with its name, for example `./build.ps1 sound export`. While working on a scene, `python film.py sheet NAME shot,shot` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render shot` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `rope.py` | the rope: its simulation, the paths of the knots, the shoe as a surface |
| `shade.glsl`, `look.py` | light and shadow; the braid, the shoe, the renderer, type and captions |
| `scenes.py` | one function for each shot |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file, and on the facts |
