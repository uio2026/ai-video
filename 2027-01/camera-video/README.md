# Hold Still: How the Camera Works and Where It Came From · 别动！相机的原理与历史

One of the busiest streets in Paris, on a spring morning around 1838, and nobody is there. They all moved, and the plate was too slow for them. Only one man stood still, because he was having his boots polished. This film builds a camera from nothing, one part at a time, and meets the people who needed each part. It also leaves its own shutter open until the end. Then all of its frames are added up into one picture, everything that moved is fog, and somebody is standing there.

## Goal

Let a viewer understand how a camera makes a picture, and how people got from a dark room with a hole in the wall to the one in their pocket.

- **Narration:** English, female voice (coin flip), invented with Qwen3-TTS
- **Subtitles:** English-Chinese
- **Input:** Code + pictures + footage + sampled instruments
- **Origin:** Requested

## Design brief

- **The idea, as something one can see.** A long exposure keeps what holds still. The film is a long exposure of itself: a faint copy of the man on the boulevard is in every frame, too weak to notice, and the real sum of all frames brings him out. That is also what the film explains twice on the way, once as the empty street and once as the latent image.
- **What carries it.** The words "hold still". They are said to the sitters of 1839, to the people before the three colour plates, to a black hole, and by a phone at night. The model never has to be told: a pair of red rubber boots, which every camera in the film has to photograph.
- **How the two sides are woven together.** No part without a person who had a problem, and no person without the part. The box, the hole, the lens, the plate, the shutter, the film, the colour, the chip.
- **Material and light.** A photographer's studio with coloured paper, one soft light from the left, and real objects taken apart. Beside it only real pictures: daguerreotypes, calotypes, snapshots, glass plates, photographs of machines and of chips.
- **Colour over time.** The dark room has colour from the beginning. When the picture gets a memory, the colour goes, and the film stays grey for eighty years, in which the boots are black, because early plates couldn't see red. With the potatoes of the Lumière brothers the colour comes back, and the paper in the studio is yellow from then on.
- **Type.** Barlow, which looks like the letters that are engraved on lenses, with Noto Sans SC.
- **Composition.** The studio is quiet and has one subject, and the photographs fill the screen. A new picture comes about every six seconds, and where one stays longer, something happens in it.
- **Transitions.** Nine blades close and open, and only where a new part of the camera begins.
- **Sound.** A street that one hears and can't see. The notes of the tune get shorter as the exposures do. Every chord contains the note D, and one quiet D holds still from the moment when the shutter is opened until the end.
- **What it won't do.** No generated photographs, no list of camera models, no nostalgia in sepia, and no claim that this or that was "the first" where it isn't known.

## Chapters

| | What is added | Who needed it |
|---|---|---|
| A street in Paris | The question | Louis Daguerre, c. 1838 |
| The model | Light, and why a wall shows nothing | |
| The dark box | The hole | the followers of Mozi, Ibn al-Haytham, Gemma Frisius |
| Bright or sharp | The lens, the focus, the aperture | Daniele Barbaro, 1568 |
| The memory | Asphalt, then silver; the latent image; the negative | Nicéphore Niépce, Louis Daguerre, Henry Talbot |
| Portraits | An iron stand for the head | Robert Cornelius, Willy |
| The race | A brighter lens, wet glass, dry gelatine | Joseph Petzval, Frederick Scott Archer, Richard Maddox |
| The shutter | Blades and curtains | Eadweard Muybridge's horse |
| The button | Film on a roll, the mirror, a picture in a minute | George Eastman, Oskar Barnack, Edwin Land |
| What is missing | Three filters, and potatoes | James Clerk Maxwell, Sergei Prokudin-Gorskii, the Lumière brothers |
| Numbers | A chip that counts light | Russell Kirsch, Willard Boyle and George Smith, Steven Sasson, Bryce Bayer |
| The phone | Many pictures instead of one | Eric Fossum's team |
| The plate | The shutter closes | you |

## Watch

After a build, `out/Hold-Still-How-the-Camera-Works.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 15:40). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 and [Blender](https://www.blender.org/) 5 on PATH (or its program file in the variable `BLENDER`), a graphics card with OpenGL 4.3, and about 16 GB of memory for the voice. Tested on Windows 11 with an AMD card, for which `studio.blend.py` asks Blender for HIP; change `compute_device_type` there for another card. Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The voice comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../../2026-12/you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first. An invented voice comes out a little different on another computer; keep `build/voice/ref-nar.wav` to keep this one.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the pictures from Wikimedia Commons, one after the other because the archive asks for patience, and the things in the studio from Poly Haven. It also fetches the typefaces, the sound font and two small neural networks. Allow an hour for the downloads, an hour for the voice with `BATCH=2`, half an hour for the studio and half an hour for the film. `./clean.ps1` and `./clean.sh` remove rendered output, and keep the downloads, the prepared pictures, the studio pictures and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `prepare`, `studio`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a scene, `python film.py sheet NAME lens,horse` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render lens` renders only that shot again and joins the film. Because the end of the film is made of all its other frames, the last chapter is then added up and rendered again, too.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `pictures.json`, `films.json`, `assets.py` | the pictures and clips with their licences; the downloads |
| `prepare.py` | enlarges small pictures, estimates the distances in them, cuts Muybridge's sheet and the clips into frames |
| `studio.py`, `studio.blend.py` | the studio: the boots, the box, the lens, the crystals, the buckets, the phone, and every picture that is taken of them |
| `look.py` | the camera in front of the pictures, light rays, the image in the box, and what each process does to light; type, notes and captions; the man |
| `scenes.py`, `notes.py` | which picture is seen when, tied to the spoken words; the small notes |
| `voice.py` | the voice, the time of every word, and the timeline |
| `score.py`, `band.py` | music, sounds and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering, and the sum of all frames; the covers |
| `credits.py`, `translation.py` | write `CREDITS.md` and `translation.md` |
| `verify.py` | the checks on the finished file, among them `plate`, which adds up all frames of the finished film again, and `contrast`, which measures every subtitle against its picture |
