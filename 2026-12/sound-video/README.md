# Testing, One, Two · 试音，一、二

In 1860 a man in Paris sang into a barrel. The machine wrote his voice down in soot, and nobody could hear it, not even he. He had never thought of playing it back. This film finds out what sound is, how people learned to keep it, and who finally played him.

The film is a record with two sides. On side one, sound is a shape: air, soot, breath, wire, tape, and two ears. On side two it is a number: sampling, the compact disc, computers that sing, the MP3, the cinema, and the tools that programmers and musicians use today.

## Goal

Let a viewer hear, not only read, how sound works and what each machine did to it, and understand why digital sound isn't a staircase.

- **Narration:** English, male voice (coin flip), invented for this film with Qwen3-TTS from a written description. The narrator says so in the film.
- **Subtitles:** English-Chinese
- **Input:** Code + pictures + recordings + sampled instruments (archive photographs, two paintings and an engraving; voices from 1860, 1902, 1903 and 1906)
- **Origin:** Requested (Uio asked for a film on the nature of sound, its digital form and the history of audio technology; the idea of the record, the dog and the frame is Claude's)

## How it looks and sounds

Every track is a record sleeve in the manner of its time, printed in flat ink on board, and one sleeve falls forward to show the next, as in a crate of records. Photographs are coarse halftones in the inks of the sleeve.

A dog listens. How far its ears stand up shows how good the sound is: one ear for mono, two for stereo. Nobody has ever built a machine for its hearing, and it knows that.

Whatever is demonstrated is really done:

- One sentence, "Mary had a little lamb", goes through a simulated tinfoil phonograph, twenty copies of a tape, a splice, and a pitch corrector set to zero.
- The film is in mono until Alan Blumlein goes to the cinema, a little before half-way. The music sounds as the machines of each age would have let it.
- The note that lies is sampled too seldom, without a filter. The MP3 is an MP3, and what was thrown away is the difference between the two.
- The singing computer is the narrator's own throat, measured as a row of tubes.
- The bad recording is repaired by the four FFmpeg filters that are on the screen.
- Lines and spectrograms are drawn from the sound that is heard.

The music is one tune, "Au clair de la lune", the song of the first recording, arranged for a horn band, a dance orchestra, a cool trio, a bossa nova, a sequencer and so on.

## Watch

After a build, `out/Testing-One-Two.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 22:18). Headphones are worth it. Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 and libmp3lame on PATH, and about 16 GB of memory for the voice. No graphics card is needed. Tested on Windows 11; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces, the sound font, the pictures and the recordings; Wikimedia Commons makes it wait now and then. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads, the recorded speech and the demonstrations.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `clips`, `sound`, `picture`, `covers`, `export` and `verify`. `clips` and `picture` make only what is missing. While working on a scene:

- `python film.py sheet NAME tape,two` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render tape` renders only that track again and joins the film
- `python verify.py motion` runs one of the checks

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, every demonstration, the description of the voice, and the film's settings |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `clips.py` | everything that is demonstrated |
| `band.py`, `music.py` | filters, old machines, a head with two ears; the tune in the manner of each age |
| `score.py` | music, noises, the repair, and the mix |
| `look.py`, `kit.py` | ink, type, halftone, the line, the dog; the sleeves and small drawings |
| `side1.py`, `side2.py`, `scenes.py` | one function for each track; which one is on |
| `film.py`, `covers.py` | rendering; the covers |
| `checks.py`, `verify.py` | the checks on the finished file; among them that it really is in mono as long as the narrator says |
