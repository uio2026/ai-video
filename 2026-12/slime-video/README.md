# It Has No Idea · 它什么都不知道

A yellow slime without a brain is put on a map of Tokyo made of oat flakes. A day later it has drawn something very much like the railway. The film grows its own slime from the first picture to the last, and keeps saying what that does and doesn't mean.

## Goal

Let a viewer understand how something without a brain can find short and sturdy connections with a few simple rules, and tell a real result from the headline that people make of it.

- **Narration:** English, male voice (coin flip), invented for this film with Qwen3-TTS from a written description: a man who introduces great performers on stage, can't help admiring everybody, and is caught out each time
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Recommended

## How it looks and sounds

**The idea.** One plate, one slime, no reset. It starts as a drop in the first shot, creeps across its own title, fills a maze, lets go of it, chooses between two ways, and reaches Tokyo. The film only ever moves on to the place where the slime has got to. The last shot shows the whole plate with everything it has left behind.

**Nothing in the slime is animated by hand.** It is a simulation of tubes in which liquid flows, after the models that the researchers published: a tube with much flow gets wider, a tube with little flow shrinks. The film decides when food is put down, how fast time runs, and one cut with a scalpel at the end. `slime.py` holds the rules.

**It is measured, too.** `verify.py` checks what the narrator says on the slime that has really grown. In the maze one tube is left, and it is 1.002 times as long as the shortest way through the mesh. On the map the film compares the numbers from the laboratory, and its own network comes out near them: 2.22 times the shortest net that joins all the towns (the real slime had 1.75, give or take 0.30), directness 0.85 (0.85), and 14 percent of single breaks would cut a town off (14 percent).

**Material and light.** Dark agar, and light where the slime won't go. On the map the light falls through a relief of the real land, so the mountains and the sea are lit and the plains lie in the shade. The yellow is the only strong colour. A low lamp makes it look wet.

**Type.** Figtree, on paper labels and on the agar.

**Composition.** A landscape seen from an aeroplane at dusk, and sometimes from so near that one sees the stream inside a tube turn round.

**What it doesn't do.** No horror film, no face on the slime, no glowing neural network.

**Sound.** The pulse of the slime is the beat of a small piece for vibraphone and low clarinet. How many notes are played depends on how many tubes are alive in the picture. Each knot of the mesh that is reached makes one very small wet sound. The narrator's praise has a harp, which has to go whenever the praise is taken back.

[CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Watch

After a build, `out/It-Has-No-Idea.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 4:44). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3 and 4 GB of memory, and about 16 GB of memory for the voice. Tested on Windows 11; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font, the heights of the land and the railway lines. The slime is grown to the timing of the voice in about half a minute. `./clean.ps1` and `./clean.sh` remove rendered output, and keep the downloads, the grown slime and the recorded speech.

Run one step with its name, for example `./build.ps1 grow picture`. While working on a scene, `python film.py sheet NAME shot,shot` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render shot` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `land.py` | the plate: the shade, the maze, the fork, and the land round Tokyo with its towns and railways |
| `slime.py` | the simulation, from the first picture to the last |
| `slime.glsl` | agar, light, oats, paper and the wet yellow body |
| `look.py` | the slime at any moment, what lies on the plate, the renderer, type and captions |
| `scenes.py` | one function for each shot: where the camera is |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file, and the measuring of the slime |
