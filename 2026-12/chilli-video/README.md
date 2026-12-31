# Nobody Is on Fire · 没有人着火

Somebody bites into a chilli and is sure that their mouth is burning. The film looks at it through a heat camera. The chilli is as cool as the plate. It has never been hot.

## Goal

Let a viewer understand why chillies burn without being hot: how the body tells heat, how a plant came to set off that alarm, why birds don't feel it, and what helps when it's too late.

- **Narration:** English, male voice (coin flip), invented for this film with Qwen3-TTS from a written description: the calm operator of a scientific camera, who reports exactly what it shows
- **Subtitles:** English-Chinese
- **Input:** Code + pictures + sampled instruments (3D models by others: the head and the hand from the Blender Studio, the rat from Poly Haven, all CC0)
- **Origin:** Recommended

## How it looks and sounds

**The idea.** The whole film is a heat picture. Every colour is a temperature, and the scale stands at the edge. Whatever hurts in this film is blue.

**Material and light.** There is no light at all: things are seen by their own warmth. The camera computes a temperature for every point of the picture and turns it into a colour only at the very end. Shiny things show the warmth of others, so the cup has a violet double in the table. Hands leave prints that fade, and the title is written with a warm finger. That warmth goes into ten layers of wood by a real calculation (`heat.py`).

**The palette** is one scale from deep blue over violet and orange to white. Out of doors the same scale turns the picture dark, because the air is cold.

**Type.** Inter for what the instrument writes, and a brush for the title.

**Composition.** A table seen from the side, very near. The dark blue thing comes back in nearly every scene, with its reading: 21 degrees.

**What it doesn't do.** No flames, no steam from ears, no red.

**Sound.** The kitchen as such a camera might hear it, near and without high notes, and a small band with a muted trumpet and a cuíca. Only one thing is allowed to be high: whenever the gate opens, a smoke detector joins in. It beeps on G, and the band plays in G.

[CREDITS.md](CREDITS.md) lists the sources, and says which temperatures are calculated, which are set by hand, and where the film turns into a drawing.

## Watch

After a build, `out/Nobody-Is-on-Fire.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 4:54). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, Blender 5 on PATH or named in the variable `BLENDER` (only to take the head and the hand out of their file), a graphics card with OpenGL 4.3, and about 16 GB of memory for the voice. Tested on Windows 11; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the models. `./clean.ps1` and `./clean.sh` remove rendered output, and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. While working on a scene, `python film.py sheet NAME gate,bird` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render gate` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `human.blend.py` | takes the head and the hand out of the Blender file |
| `things.py` | everything that the camera looks at, as triangles with a temperature at each point |
| `heat.py` | warmth that goes from a hand into the table and out again |
| `look.py` | the heat camera, its scale and its readings, hands, and captions |
| `scenes.py` | one function for each shot |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file, which measure the temperatures again from the colours |
