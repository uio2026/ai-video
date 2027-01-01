# Flowers, from the Outside In · 花：从外向里看

How many flowers are in a picture of one daisy? Not one. This film takes a flower apart, ring by ring, and finds the whole subject inside: when flowers open, who they are for, how they meet, what comes of it, where they came from, and what people have made of them.

## Goal

Give a viewer a complete and orderly picture of flowers: how they are built, how they work, where they came from, which great families there are, and what people eat, breed and say with them. Afterwards the viewer can take any flower and read it.

- **Narration:** English, female voice (coin flip), invented with Qwen3-TTS from the description of a Scottish botanist
- **Subtitles:** English-Chinese
- **Input:** Code + pictures + footage + sampled instruments
- **Origin:** Requested

## What Uio said about the first film, and what this one does

[The Flower Calendar](../../2026-12/floriculture-video/) was made with Codex and stays as it is.

| Uio's point | In the first film | In this film |
| --- | --- | --- |
| Some generated pictures stay too long during the narration | 25 pictures in 310 seconds, one of them for 22 seconds | A new picture every 4.1 seconds on average. No photograph stays longer than eight seconds |
| Some generated pictures aren't good enough | Generated pictures fill more than half of the film | No generated pictures. Real photographs, time-lapse and slow-motion footage, electron micrographs, fossils and old plates |
| The content is sparse, and not systematic or comprehensive | Six separate episodes | A fixed order, from the outside in, and a list of 30 points that the film has to cover |

`python verify.py facts` measures the first row on the finished timeline, and checks that each of the 30 points is both said and shown.

## Design brief

- **The idea, as something one can see.** Most flowers are four rings, one inside the other. Seen from above they make a plan like a target, and the film goes through it.
- **What carries it.** The plan of four rings. It asks one question for each ring, the next picture opens through the ring that is being talked about, and in the corner of a photograph it shows what to count.
- **Running joke.** The flower is never talking to us. Whatever we admire turns out to be meant for a fly.
- **Material and light.** Daylight, real flowers, very large and often cut off by the edge. The plans lie on a pale greenhouse white.
- **Colour.** The film adds four colours of its own, one for each ring: green, pink, yellow and violet. Everything else comes from the photographs.
- **Type.** Figtree, which is round and plain.
- **Sound.** Four instruments, one for each ring: a plucked cello, a flute, a marimba and a harp. They come in one after the other, and where a ring is missing, its instrument is silent. Most of the music has five beats in a bar, because most flowers have five petals. The lilies have three, the cabbages four. Around it are the visitors: bees, flies, a hummingbird, a bat that we can hear.
- **What it won't do.** No generated flowers, no slow zoom on a picture that has nothing more to say, no gallery walls, no dark green with gold, and none of the first film's examples. No dance of the bees, which has [its own film](../../2026-12/bees-video/).

## Chapters

| | Question | Among others |
|---|---|---|
| The daisy | How many flowers? | |
| Sepals | When? | night length, cold, florigen, the queen of the night, bamboo |
| Petals | For whom? | ultraviolet, hummingbirds, hawk moths, a leaf for bats, the dead-horse arum, the bee orchid, Darwin's moth, grass |
| Stamens | How do you meet if you can't walk? | pollen under the electron microscope, sage, tomatoes, primroses |
| Carpels | What comes of it? | the pollen tube, maize, flour, the star in an apple, figs |
| Origin | Where do they come from? | the abominable mystery, the first flower, Amborella |
| Families | Three, four or five? | lilies, cabbages, roses, peas, mints, daisies |
| People | What have we done with them? | broccoli, saffron, vanilla and Edmond Albius, double roses, carnations |
| Quiz | Who is it for? | five flowers to read without help |

## Watch

After a build, `out/Flowers-from-the-Outside-In.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 11:19). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and about 16 GB of memory for the voice. Tested on Windows 11. Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The voice comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../../2026-12/you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first. An invented voice comes out a little different on another computer; keep `build/voice/ref-nar.wav` to keep this one.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the pictures and clips from Wikimedia Commons, one after the other because the archive asks for patience, one figure from a scientific journal, the typefaces, the sound font and two small neural networks. Allow an hour for the downloads, an hour for the voice and half an hour for the rest. `./clean.ps1` and `./clean.sh` remove rendered output, and keep the downloads, the prepared pictures and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `prepare`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a scene, `python film.py sheet NAME petals,quiz` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render petals` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `pictures.json`, `films.json`, `assets.py` | the pictures and clips with their licences; the downloads |
| `prepare.py` | enlarges small pictures, estimates the distances in them, and takes the clips apart into frames |
| `look.py` | the camera in front of the pictures, the plans of the flowers, the opening through a ring, type, notes and captions |
| `scenes.py`, `notes.py` | which picture is seen when, tied to the spoken words; the small notes |
| `voice.py` | the voice, the time of every word, and the timeline |
| `score.py`, `band.py` | music, sounds and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `credits.py`, `translation.py` | write `CREDITS.md` and `translation.md` |
| `verify.py` | the checks on the finished file, among them the list of what the film promised |
