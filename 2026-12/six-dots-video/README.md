# Six Dots · 六个点

A sheet of paper with nothing on it, until the light comes from the side. The film tells how a boy who had lost his sight made an alphabet that fits under one fingertip, and teaches the viewer to read a little of it on the way. Its last line is not spoken and has no caption.

## Goal

Let a viewer know how braille came about and why it works, and read a first few words of it by the end of the film.

- **Narration:** English, male voice (coin flip), invented for this film with Qwen3-TTS from a written description: a retired music teacher, patient, exact, and quietly amused by people who need to see everything
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Recommended

## How it looks and sounds

**The idea.** The light is the finger. Nothing is ever drawn: every picture and every letter is pressed into the same sheet, and one sees it only when the light comes from the side.

**Material and light.** Heavy paper and one lamp. What changes from chapter to chapter is the hour: lamplight in the workshop, cool daylight at the school, evening for the work that was done after lessons. When the sighted look at the dots, the light stands overhead and the page is empty.

**The one other colour** is ink, the one thing on a page that a finger can't read.

**The dots are true.** They have the size, the height and the spacing of real braille wherever a line of text is shown, and `verify.py` reads every line back into letters. The enlarged ones keep its proportions.

**What is held back.** The sentence of the first shot is on the sheet from the first frame. The film teaches every letter in it, comes back to it at the end, and leaves it to the viewer. `dots.py` knows what it says.

**What it doesn't do.** No black screen that stands for blindness, no pity, no miracle music, no dots that glow.

**Sound.** A stylus through paper, a cane on a village street, a finger that reads. Each of the six places has its own note on a felted piano, so every letter is a small chord, and the first tune in the film is the last line. The cello and the organ are there because Louis Braille played both.

[CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Watch

After a build, `out/Six-Dots.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 6:29). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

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
| `dots.py` | braille and Barbier's dots: letters, sizes, writing and reading back |
| `paper.glsl` | the sheet, its hairs, and the lamp |
| `look.py` | pressing things into paper, the hours of light, the renderer, type and captions |
| `scenes.py` | one function for each shot |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file, and on the facts |
