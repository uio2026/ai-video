# A Hundred Thousand Sheep · 十万只羊

For fifty years nobody could read the oldest writing in Europe that can be read today. A teacher from Brooklyn cut up greeting cards, wrote on 180,000 scraps of paper, and filed them in cigarette cartons. She found the way in. Somebody else walked through the door. And behind it were sheep.

## Goal

Let a viewer understand how a script can be deciphered when both the writing and the language are unknown, by doing the decisive step with their own eyes, and know Alice Kober's name.

- **Narration:** English, female voice (coin flip), invented for this film with Qwen3-TTS from a written description: an old archivist from New York who has opinions about other people's papers
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Recommended

## How it looks and sounds

**The idea.** Everything happens on slips of paper under one lamp. A slip is laid down, moved, turned over or put into a box. When two slips belong together, they fit edge to edge, and what is printed on their backs joins up.

**The device.** Three signs lie on the desk in the first shot, and nobody can read them. The same three come back later, and the viewer can. Nothing is written on a slip of the table before the film has earned it; `verify.py` watches over that.

**Material and light.** Paper that bends and throws soft shadows, clay with signs pressed into it, cartons, a pencil and a pair of scissors on pale sea-green linoleum. The light is one lamp, except when the palace burns.

**Colour.** The things belong to the 1940s and the colours don't. The fronts of the slips are white and their backs are strong and fresh, so colour is what is found when something is turned over. Coral is the colour of whatever has been understood.

**Type.** Schibsted Grotesk for the captions and the title, Caveat for the pencil, Cutive Mono for the typewriter. The signs come from Noto Sans Linear B.

**Composition.** From above, as somebody sees their own desk. No face, and only the things that a hand has just put down.

**What it doesn't do.** No spinning letters, no temples at sunset, no map. It doesn't joke about her death or about the people who kept the lists.

**Sound.** Paper, scissors, a pencil, clay, and a tram outside. The clarinet and the others play a half-step apart until the first word can be read, and from then on in the same key. A harp hopes for poetry each time. A bassoon knows better.

[CREDITS.md](CREDITS.md) lists the sources, what the film simplifies, and what it made up.

## Watch

After a build, `out/A-Hundred-Thousand-Sheep.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 5:19). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and about 16 GB of memory for the voice. Tested on Windows 11; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the sound font. `./clean.ps1` and `./clean.sh` remove rendered output, and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. While working on a scene, `python film.py sheet NAME grid,guess` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render guess` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, the description of the voice, and the film's settings |
| `art.py` | everything printed, inked or scratched: slips, greeting cards, tablets with their numbers |
| `things.py` | clay, cartons, pencil and scissors |
| `look.py`, `scenes.py` | desk, lamp and captions; one function for each shot |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `verify.py` | the checks on the finished file, which read the signs and the numbers again |
