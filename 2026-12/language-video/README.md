# What Did You Say? · 你说什么？

Two people on opposite sides of a ravine hold a conversation, and neither of them says a word. They whistle it. One says: come and eat. The other says: huh?

A film about language, in Chinese: how about seven thousand of them are shared out among us, how families of languages run like rivers, where language lives in the brain, what a baby can hear, what a gene can't do, and how a crowd of deaf children in Nicaragua made a language because nobody had given them one. It also says which word people have most in common.

## Goal

Let a viewer hear an ordinary sentence and be astonished that it works.

- **Narration:** Mandarin, female voice (coin flip), invented for this film with Qwen3-TTS from a written description
- **Subtitles:** Chinese-English

## How it looks and sounds

A table of sand under a low sun. The ridges on it are the narrator's own voice: `sand.py` measures how loud each pitch is, a hundred times a second, and that is how high the sand stands. The four slopes of mā, má, mǎ and mà are the narrator's too, measured from the recording, and so are the hills at the far edge of nearly every scene. The ten dunes of "huh?" are ten recordings, and one can see that they are alike.

Everybody else is a shadow. People, a camel, a canoe and a crocodile stand outside the picture, and the evening light throws them on the sand. Languages run through it as rivers of water. Where the children invent their signs there are no dunes, and nothing is heard but hands in the sand.

There are no instruments. The chords are hummed, the tune is whistled and the drums are tongues and lips, all made in code. The whistled talk is real Spanish, reduced to the one resonance of the voice that the whistlers of La Gomera follow.

The film begins at dawn and ends at dusk, with one night in it.

## Watch

After a build, `out/What-Did-You-Say.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 8:37). Caption files lie in `out/subtitles/`, in Chinese, English and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and about 16 GB of memory for the voice. Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the coastlines, the sound tools and the two Kokoro voice models. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `voices`, `sound`, `picture`, `covers`, `export` and `verify`. `picture` draws only what is missing. While working on a shot:

- `python film.py sheet NAME rivers,tea` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render rivers` renders only that shot again and joins the film

| File | Purpose |
|---|---|
| `script.py` | the narration in Chinese and English, broken into captions, the description of the voice, and the film's settings |
| `voice.py`, `four.py`, `cues.py` | the narrator; the four tones, chosen by their melody; the timeline, easing and captions |
| `voices.py` | the whistles, "huh?" in ten languages, two newborns, and children who count in Hawaiian |
| `sand.py`, `sand.glsl` | the table: heights, letters, water, shadows, and the light on them |
| `shadows.py` | everybody who throws a shadow |
| `scenes.py` | one function for each shot, with the maps |
| `score.py`, `band.py` | hums, whistles, tongues, wind, water, sand and the mix; the tools for them |
| `gpu.py`, `film.py`, `covers.py` | the machinery round OpenGL, rendering, the covers |
| `checks.py`, `verify.py` | the checks on the finished file; among them that the dunes are the voice, the four slopes, and the numbers |

## Choices

- The film says "about" seven thousand and gives the reason. Sources count differently, and nobody can draw the line between a language and a dialect.
- It doesn't say that language decides what we think. People whose language names the points of the compass keep track of them, and that is as far as it goes.
- It calls no language primitive, exotic or beautiful.
- The well-known sentence that a language dies every two weeks is in the film as a sentence people say, followed by what a count found.
- People whose language is losing its speakers are not used as decoration. The last speaker is a shadow without a name.
