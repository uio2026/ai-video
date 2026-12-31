# Three Minutes, Tops · 最多三分钟

The film promises to be over in three minutes, and a counter in the corner agrees. At three minutes the narrator is on top of the hill, sees the flag on the next one, and says that it can't be far now. The film is about why everything takes longer than we think, and it does.

## Goal

Let a viewer give better answers to "How long will it take?": understand why the honest first guess is too short, and use one question that makes it better the same day.

- **Narration:** English, female voice (coin flip), invented for this film with Qwen3-TTS from a written description: an incurable optimist on a country walk, a little out of breath, and very good at not noticing bad news
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Recommended

## How it looks and sounds

**The idea.** Every top is a false top. There is always another hill behind it, and from in front one can't tell. The camera looks ahead along the path until the one time when it turns round.

**The counter is real.** It starts at the end of each promise and is right to the frame. The first two run out in the middle of the story. The third one is made with the question that the film recommends, and it reaches zero together with the last chord. `verify.py` checks all three.

**Material and light.** Hills quilted from patches of felt, with seams, a chalk path and one red flag. It is noon when the walk begins, and the sun goes down a little with every minute. Nobody mentions it.

**Numbers are needlework.** On the students' hill one stitch is one day: 33.9 planned, 55.5 real, between the same start and the same flag. In the schoolbook story one hill is one year.

**The sheep.** It is the only thing that went wrong on the first hill. It then comes along, and is at the tea first.

**What it doesn't do.** No melting clocks, no sticky notes, no office, and no promise that the question cures lateness.

**Sound.** A walking tune for concertina and plucked bass that is always about to come to its last chord. The steps are taken from the walker's own feet.

[CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Watch

After a build, `out/Three-Minutes-Tops.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 6:55). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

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
| `script.py` | the narration in English and Chinese, the promises on the counter, the description of the voice, and the film's settings |
| `land.py` | the hills: heights, patches, seams, the path and the trees |
| `felt.glsl` | wool under the sun, the walker, the sheep, and the things that got in the way |
| `look.py` | the walker's steps, the time of day, needlework, the counter, the renderer, type and captions |
| `scenes.py` | one function for each shot |
| `voice.py` | the narrator, the time of every word, and the timeline, which keeps the counter's promises |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file, and on the facts |
