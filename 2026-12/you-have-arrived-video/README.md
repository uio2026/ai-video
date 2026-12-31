# You Have Arrived · 您已到达

A sci-fi short. Otis steps into a teleporter to go to the Moon for his daughter's birthday. "You have arrived!" says the booth, he leaps out with his arms wide open, and it is the same hall with the same potted plant. On the clerk's monitor he can see himself arrive. "Then who am I?" The clerk looks it up. "You're the receipt."

What happens next has to do with a form that nobody signs once they have read it, a woman who has worn flip-flops for thirty-one years, a lobster, a drawer full of lamps, a cake that was taller, and a girl who reads everything.

| Part | |
|---|---|
| The hall | A man practises "Happy birthday" on a plant |
| The receipt | The same hall |
| How it works | A cheerful film by the company |
| The form | Page forty-one |
| The staff | Where they get them |
| The weekend | More arrivals |
| Sunday | The cake, and what she wished for |
| A year later | The desk, the sea, the ferry, the Moon |

## Goal

Tell a complete science fiction story in a few minutes, in which a cold, clever idea turns funny, then frightening, then kind. The viewer should laugh, understand what the lamps do before anybody says it, and leave thinking about who pays for convenience and about taking turns.

- **Narration:** none. Dialogue in English, by nine voices invented from written descriptions with Qwen3-TTS and cast for the story: a warm man, a dry old woman, a perky announcer, a child, a very deep lobster and four passengers
- **Subtitles:** English-Chinese. Both languages carry the jokes: "receipt" is 存根, the stub that stays, and "it takes *me*" is 可去的是我

## How it looks and sounds

It is a comic book that moves. Everything is solid and lit, then drawn: flat colour, hard shadows, hatching where it is dark, and ink lines that are thick near you and thin far away. The faces are drawn on round heads. People move twelve times a second and the camera twenty-four, as in hand-made animation. The company's own film is flat, in three inks that don't quite meet.

There is one tune. In the hall it comes out of a tin loudspeaker. The staff pick it up, player by player, until there is a band. Its first four notes are the chime of the booths, E, G, A and B, which wants to go up to C and never does, until somebody arrives.

## Watch

After a build, `out/You-Have-Arrived.mp4` is the film (1920 × 1080, 24 fps, stereo, open captions, 7:04). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists what the film was made with, and [translation.md](translation.md) has the script in both languages.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3 and about 2 GB of its memory, 9 GB of free memory while the voices are recorded, and 13 GB of disk. Tested on Windows 11 with an AMD card. Drawing the film takes about five minutes there. Linux should work with the same packages but was not tested; macOS stops at OpenGL 4.1 and can't draw the picture. Nothing is paid for, and no account is needed.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the voice models (about 9 GB), the sound font and the typefaces, and records the voices on the processor, which takes about an hour with six cores. The piano samples are shared with [Euphoria](../euphoria-video/) in `../euphoria-video/assets/piano`; if they are missing, run `python ../euphoria-video/assets.py` first. The voices are not exactly the same on every computer, so a new recording changes the timing a little, and picture, music and captions follow it.

`./clean.ps1` and `./clean.sh` remove what was built and keep downloads and recorded voices. Add `all` to remove those too.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `export`, `covers` and `verify`. While working on a shot:

- `python film.py sheet eat,cake 5` puts five moments of each shot on `build/check/eat.jpg`
- `python film.py at hug:2.8` draws one frame, 2.8 seconds into a shot
- `python film.py render hug,sea` renders only those shots again; `python film.py join` puts the film together without encoding the picture a second time
- `python voice.py takes iknow` records more takes of a line, and `takes.json` can name the one to use
- `python score.py sounds` mixes again and renders only the named stems

| File | Purpose |
|---|---|
| `script.py` | the dialogue in English and Chinese, and how each line is said |
| `voice.py` | invents the voices, records takes and picks one; lip movement |
| `timeline.py` | the shots and their pauses, stretched by the recorded lines |
| `shapes.py` | modelling: distance fields, lathes, bodies on curves |
| `cast.py`, `acting.py` | the people; walking, blinking, looking, talking |
| `sets.py` | the hall, the staff room, the Moon, the ferry, the beach and their things |
| `shots.py` | one function for each shot |
| `howto.py`, `cards.py` | the company film; the title and the receipt at the end |
| `engine.py`, `shaders/` | the renderer: shapes, shadows, light in steps, ink, reflections, glow |
| `score.py` | the tune, the sounds, the rooms and the mix |
| `film.py`, `covers.py` | captions, rendering, joining; the covers |
| `verify.py` | the checks on the finished file |
