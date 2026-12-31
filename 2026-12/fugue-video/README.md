# The King's Unfair Tune · 国王的难题

In May 1747 the King of Prussia handed a visitor a tune. It sets out politely, falls down a hole, and creeps back out one half-step at a time. The visitor was Johann Sebastian Bach, and what he made of it is called *A Musical Offering*. The film lets you hear how: a fugue in which everybody says the same thing and nobody interrupts, a canon that two players read from opposite ends, a staircase whose home moves up a step each time round, and at last six voices at once. The king never answered, as far as anybody knows. But he remembered the tune.

| Section | |
|---|---|
| The tune | What the king gave him, and what is wrong with it |
| The visit | Travelling clothes, and a good many pianos |
| The rule | How a fugue begins, one voice at a time |
| Follow the red marble | The same music twice, for two different ears |
| Six voices | What Bach wouldn't do on the spot |
| The parcel | Puzzles |
| Forwards and backwards | The crab canon |
| The staircase | The canon that climbs |
| One to six | The great ricercar, and the word hidden in it |
| Twenty-seven years later | What became of the story |

## Goal

Let a viewer follow one voice in a fugue, and hear what a canon does.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's British voice `bm_lewis`, chosen for its unhurried dryness
- **Subtitles:** English-Chinese

## How it looks and sounds

Every voice is a marble. Each bar on its track is one of Bach's notes: its height is the pitch, its length is how long the note lasts, and the marble lands on it exactly when it sounds. So you can see the tune come back in another voice before you hear it. In the crab canon two marbles run along the same track from opposite ends. The climbing canon is a spiral staircase, one turn for each time round.

The king is a chess king, the ambassador a bishop, and Bach a wooden doll in a wig. The picture is made by a small renderer written for this film. Each frame is the average of sixteen quick ones that move the lamp, the lens and a ray of the sky a little, which gives soft shadows and depth of field.

All the music is Bach's, played from the notes by a synthesized early piano, except the quiet minuet under the visit and a few bars of an easier tune, which stand for the one Bach chose himself. `python notes.py` compares the voices with the source and checks that the two halves of the crab canon never strike a semitone against each other. The same page merely shifted by two bars does so nearly one time in five.

## Watch

After a build, `out/The-Kings-Unfair-Tune.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 6:57). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies. Headphones help.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card. Linux should work with the same packages but was not tested; macOS stops at OpenGL 4.1 and can't draw the picture. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the notes of the two fugues and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=crab,stairs` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py at NAME six:20 six:75` shows chosen seconds of a shot
- `python film.py render crab` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions and timed to the music |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `notes.py` | Bach's notes, voice by voice, and the checks on them |
| `machine.py` | the renderer, the tracks, the marbles and the captions |
| `scenes.py` | the king, the doll, the pianos, and one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the piano, the marbles and the mix |
| `assets.py`, `verify.py` | the typefaces and scores; the checks on the finished file |

## Choices

- The narrator stops talking when the music has something to say.
- What was said at Potsdam comes from people who told the story later, so the film says "they say".
- Each shot is encoded once, at delivery quality, so there is no separate master.
