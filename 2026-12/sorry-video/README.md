# Sorry, But · 对不起，但是

The narrator has broken a plate, and it was yours. He tries five ways out: he says nothing, he is sorry if you feel that way, he hands you another one, he suffers in front of you, and he says "but". The plate stays broken each time. Then he does it properly, in six pieces, and leaves the last one for you.

## Goal

Let a viewer give a real apology the next time they need one: know what belongs in it, what ruins it, and why it is so hard to say.

- **Narration:** English, male voice (coin flip), invented for this film with Qwen3-TTS from a written description: charming, quick with an excuse, honest underneath
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Recommended

## How it looks and sounds

**The idea.** One plate, broken once and mended six times. Whether an apology holds can be seen, because the plate is picked up. The viewer is the one who has been wronged, so every excuse is said to them.

**What is held back.** At the beginning a plate rolls off the table and nobody says why. The whole accident is only shown when the narrator gets to the second part of an apology, which is to say what happened.

**Material and light.** Glazed porcelain with a cobalt rim on an oiled wooden table. Evening lamp for the excuses, a low lamp at night for the reasons, a grey morning for the apology, and sun for breakfast.

**The pieces.** `plate.py` cracks the plate from the point of impact and lets the six pieces fall with real weight, bounce and friction. The third piece, "it was my fault", is the largest. The sixth, "will you forgive me?", is the smallest, and the narrator doesn't put it in.

**Composition.** From the height of somebody who sits at the table and looks at what they have done. People appear only as shadows, and the cat only as a tail.

**What it doesn't do.** No gold in the cracks, because that picture has been used for this too often. No cartoon couple, no ticks and crosses.

**Sound.** Struck porcelain, a cello, plucked strings and a clarinet that has nothing to do with it. Each piece that goes in adds one note to a figure of six and makes the plate ring a little longer. The sixth note is the last sound of the film. The knocks are read from the simulated falls.

[CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Watch

After a build, `out/Sorry-But.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 4:36). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and about 16 GB of memory for the voice. Tested on Windows 11; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the sound font. `./clean.ps1` and `./clean.sh` remove rendered output, and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. While working on a scene, `python film.py sheet NAME shot,shot` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render shot` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `plate.py` | how the plate is cracked, and how the pieces fall |
| `table.glsl` | the shape of the table and of everything on it |
| `picture.glsl`, `look.py` | light, surfaces and reflections; poses, depth of field, shadows of hands, type and captions |
| `scenes.py` | one function for each shot |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file, and on the facts |
