# No Further Questions · 没有问题了

A quarter past seven on the first of January. A hallway, a pair of running shoes, and the narrator, who is the lawyer in your head and speaks for staying at home. He is very good. The film shows the same minute of sixty-six mornings, and how he slowly runs out of things to say.

## Goal

Let a viewer start one small habit in a way that has a chance: tie it to something that happens every day anyway, make it small, expect about two months rather than three weeks, and not give up after a missed day.

- **Narration:** English, male voice (coin flip), invented for this film with Qwen3-TTS from a written description: a barrister who has won every case for thirty years by sounding reasonable
- **Subtitles:** English-Chinese
- **Input:** Code + pictures + sampled instruments (the shoes are a 3D model with photographed textures by Shopify, CC BY 4.0)
- **Origin:** Recommended

## How it looks and sounds

**The idea.** One picture that never moves: the hallway at the same minute of the day. If the shoes are gone, somebody went. No person is ever shown.

**Material and light.** Checkered tiles, painted wood, a wool coat, an umbrella, brass, and a door with two panes of ribbed glass. Every light was rendered alone in Blender: the sky, the glow over the roofs, the street lamp, the kitchen, the Sun and the headlights of a car in eight places. `look.py` adds them up as light adds up, so each morning gets its own. The strengths follow the height of the Sun over London at 7:15, from 7.5 degrees below the horizon on 1 January to 5.7 above it on 7 March. Nobody mentions it until the lawyer does.

**Colour.** Green paint, chalk and brass are the quiet stage. The shoes are the only strong colour, until the Sun comes in.

**Type.** Fraunces, a serif with the manners of a law firm. The number of the day is painted on the wall and is lit by whatever light there is.

**Composition.** The camera stands at the height of the shoes and doesn't move until the last scene. What changes is small: mud, a wet umbrella, a letter, how neatly the shoes were put down.

**What it doesn't do.** No calendar with crosses, no progress line, no running figure, no music that urges.

**Sound.** A house in the morning: clock, kettle, rain, letterbox, laces, a heavy door. A string quartet behaves like a court. It has fewer notes each week, until one cello is left.

[CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Watch

After a build, `out/No-Further-Questions.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 5:11). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, Blender 5 on PATH or named in the variable `BLENDER`, a graphics card with OpenGL 4.3, 8 GB of disk, and about 16 GB of memory for the voice. Tested on Windows 11 with an AMD card (`hall.blend.py` asks Cycles for HIP; change that word for another make). Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the shoes, and Blender then draws about 500 pictures of the hall, which took 45 minutes. `./clean.ps1` and `./clean.sh` remove rendered output, and keep the downloads, the pictures of the hall and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. While working on a scene, `python film.py sheet NAME d1,d21` puts a frame for each caption on `build/check/NAME.jpg`.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `sun.py` | the height and direction of the Sun |
| `hall.blend.py` | the hallway, built and lit in Blender |
| `hall.py` | the mornings, what stands in the hall on each, and the list of pictures to draw |
| `look.py` | the strength of each light, the mixing, the words on the wall, rain, dust and captions |
| `scenes.py` | what happens when, for the pictures and for the sounds |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file |
