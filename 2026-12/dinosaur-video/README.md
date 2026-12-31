# The Dinosaur in the Fridge · 冰箱里的恐龙

At night, in front of an open fridge, a cockerel introduces his cousin, who lies on a plate with parsley. The cousin is a dinosaur. So is the cockerel, and so is every bird there is. They are an old family, and their portrait has been done many times. Each time the artist stepped back and said the same thing: "This time we've got it right."

| The portrait | What was wrong with it |
|---|---|
| England, 1820s, a lithograph | the thumb is on the nose |
| New Year's Eve 1853, the same animal | a party of gentlemen is having dinner in it |
| Belgium, 1878, plaster and plush | the thumb is a thumb; now the tail is on the floor |
| The mural in the museum | everybody stands in a swamp |
| 1964, a magazine | not much; suddenly we run |
| The cinema | taller than a man, and opens doors |
| Liaoning, 1996, a stone | nothing: it is the stone that has fuzz |
| Today, every feather | something. Nobody knows yet what |

At the end the whole family poses for one picture, each still in the style of its own time, and they can't help looking at each other.

## Goal

Let a viewer know that birds are dinosaurs, how we found out, and that being corrected is how knowledge works.

- **Narration:** English, male voice, the cockerel himself. The voice belongs to nobody: Qwen3-TTS invented it from a written description of a pompous old cockerel
- **Subtitles:** English-Chinese

## How it looks and sounds

One set of drawings, seven ways of making a picture. The shapes are drawn with Skia; `ages.glsl` then turns them into a grainy lithograph, a photograph of a plaster cast, a mural painted in long strokes, a magazine printed with four screens of dots, or a relief in stone. The creature of the cinema is the exception. It is a real three-dimensional model in `cg.glsl`, computed at 480 × 270 pixels with sixteen levels of colour, as it would have liked to be in 1993. The feathers of the cockerel and his relatives are laid one by one along the body, a few thousand of them.

One family march runs through the film, and each age plays it with its own band: harmonium, miners' brass, a lonely tuba, electric bass, a synthesizer that would rather be an orchestra. Every "we've got it right" is answered by a fanfare with one wrong note.

## Watch

After a build, `out/The-Dinosaur-in-the-Fridge.mp4` is the film (1920 × 1080, 30 fps, drawn twelve times a second, stereo, open captions, 3:09). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the sound font.

The voice needs two models, `Qwen3-TTS-12Hz-1.7B-VoiceDesign` and `Qwen3-TTS-12Hz-1.7B-Base`, about 9 GB together. Put both folders into `build/models`, or name the folder that has them in the environment variable `QWEN_MODELS`:

```powershell
huggingface-cli download Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign --local-dir build/models/Qwen3-TTS-12Hz-1.7B-VoiceDesign
huggingface-cli download Qwen/Qwen3-TTS-12Hz-1.7B-Base --local-dir build/models/Qwen3-TTS-12Hz-1.7B-Base
```

They run on the processor and need about 8 GB of free memory and ten minutes. If they live in another Python environment, name its interpreter in `QWEN_PYTHON`. An invented voice comes out a little different on another computer; keep `build/voice/ref-cockerel.wav` to keep the cockerel. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `portraits`, `picture`, `covers`, `export` and `verify`. `picture` draws only what is missing. While working on a scene:

- `python film.py sheet NAME swamp,run` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render swamp` renders only that shot again and joins the film

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions, the description of the voice, and the film's settings |
| `voice.py`, `cues.py` | the invented voice; the timeline, easing and captions |
| `feathers.py` | shapes with light on them, and feathers |
| `critters.py` | the cockerel, and dinosaurs as each age saw them |
| `scenes.py` | one function for each shot |
| `ages.glsl`, `cg.glsl` | the ways of making a picture; the creature of the cinema |
| `portraits.py` | the pictures on the fridge door |
| `score.py`, `band.py` | the bands, the noises, a crow and the mix; the tools for them |
| `gpu.py`, `film.py`, `covers.py` | the machinery round OpenGL, rendering, the covers |
| `checks.py`, `verify.py` | the checks on the finished file |

## Choices

- The film never laughs at the people who were wrong. They had a few teeth, a few bones and a spike.
- The creature that opens the door is our own model and copies no design from a film.
- The cockerel is offended by the cinema, but turkeys are worse.
