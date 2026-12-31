# Nobody Has Seen It · 谁也没见过

People have eaten eels for thousands of years, and nobody has ever seen two European eels mate in the wild. Aristotle looked, a student called Sigmund Freud looked, a Danish ship looked for years, and so did satellites. The film follows one eel past all of them to the right place in the right month, and there the lamp goes out.

## Goal

Let a viewer follow the life of the European eel from the Sargasso Sea and back, and see how a question can be worked on for more than two thousand years, honestly, without being finished.

- **Narration:** English, female voice (coin flip), invented for this film with Qwen3-TTS from a written description: a wildlife presenter who speaks quietly, as if the animal were very near
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Recommended

## How it looks and sounds

**The idea.** The whole film is one line, and the line is the eel. It writes the title, Aristotle's notes and Freud's name, it is the rope behind the ship, and it always swims away before it can be pinned down.

**Material and light.** A naturalist's tray: a lamp, milk glass with ink on it, a hand's breadth of water, and the animal. The light comes from below. Water bends it, and so does a transparent eel. In the last scene the lamp goes out, because nobody has a picture of what happens there.

**Palette.** One colour of lamplight for each chapter: a wet field, mud, steel, the sea, a ditch. Ink is always the dark of that colour. Nearly everything else is the eel.

**Composition.** Looking straight down, as at a tray or a map. The line may leave the picture on any side.

**What it doesn't do.** No glowing animals in a black sea, no talking eel, no engraved chart, and no invented picture of what nobody has seen.

**Sound.** A low clarinet for the eel, glass rubbed with a wet finger, a slow drum for the ship, and water. The eel's figure is always stopped before its last note. It gets there once, at the very end.

**The running joke.** The narrator promises "the moment you've been waiting for" more than once.

[CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Watch

After a build, `out/Nobody-Has-Seen-It.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 5:34). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and about 16 GB of memory for the voice. Tested on Windows 11; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the coastlines and the sound font. `./clean.ps1` and `./clean.sh` remove rendered output, and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. While working on a scene, `python film.py sheet NAME shot,shot` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render shot` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `water.glsl` | the lamp, the milk glass, the water, and the eel in all its lives |
| `look.py` | the line and how it swims, handwriting in one stroke, ink, type and captions |
| `scenes.py` | one function for each shot |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file, and on the facts |
