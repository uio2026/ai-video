# Until Somebody Comes · 直到有人来

A white room, and nine metres of red silk that only fly while somebody presses. The film asks the viewer to fetch a cushion and join in, and it lasts about as long as an ambulance would like to take.

## Goal

Let a viewer do the one thing that helps when somebody falls down and doesn't breathe normally: recognise it, call, press hard and fast in the middle of the chest, and go on until somebody comes.

- **Narration:** English, female voice (coin flip), invented for this film with Qwen3-TTS from a written description: a teacher of first aid whom nothing makes nervous. One line belongs to a second invented voice, the paramedic at the door.
- **Subtitles:** English-Chinese
- **Input:** Code + pictures + sampled instruments (the model of the hand is by the Blender Studio, CC0)
- **Origin:** Recommended

It is a film and not a course. It follows the European and British guidelines of 2025 for adults, as they stood on 31 December 2026.

## How it looks and sounds

**The idea.** The ribbon is the blood that has to reach the far end of the room. It flies while somebody presses, and never for any other reason.

**The device.** The same ribbon tells everything: how slowly it starts, how fast it falls when one stops, how it sags when the hands get tired, and that it goes on when somebody else takes over. `cloth.py` calculates it as real cloth in a wind that only the presses make.

**Material and light.** White paint, pale boards, and the morning Sun through four windows. The light is calculated: it goes back and forth between the walls until it settles (`light.py`), and the Sun and its shadows are drawn sharply on top. The hands are plaster, like a cast in a museum.

**Colour.** Red belongs to the ribbon. The cushion is blue, and everything else is white and wood. The defibrillator has the green of the real sign.

**Type.** Bricolage Grotesque, painted on the walls where the Sun can shine on it.

**Composition.** The ribbon runs from the cushion into the depth of the room. The further it gets, the better it goes.

**What it doesn't do.** No actor, no dummy, no heart, no blue lights, no frightening sounds. No joke about the person on the floor, only about the cushion.

**Sound.** One beat of 110 a minute from the first second, and every press lies on it. The band listens to the same number that moves the ribbon: who presses well has everybody playing. When the presses stop, the players leave off one after the other. After "You can stop now" it is quiet for the first time.

[CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Watch

After a build, `out/Until-Somebody-Comes.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 5:24). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and about 16 GB of memory for the voice. The hand is taken out of a Blender file, which needs Blender 5 on PATH or in the variable `BLENDER`, unless [Nobody Is on Fire](../chilli-video/) has been built before. Tested on Windows 11; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The voices come from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the hand. `./clean.ps1` and `./clean.sh` remove rendered output, and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. While working on a scene, `python film.py sheet NAME stop,tired` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render stop` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the descriptions of the voices, and the film's settings |
| `beats.py` | when the film presses, how deep and how well |
| `things.py`, `human.blend.py` | cushion, hands, telephone, box; takes the hand out of the Blender file |
| `light.py` | the light in the room |
| `cloth.py` | the ribbon |
| `look.py`, `scenes.py` | the camera and the captions; one function for each shot |
| `voice.py` | the voices, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file, which measure the beat in the sound and the ribbon in the picture |
