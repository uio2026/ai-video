# No Vacancy · 客满

A receptionist works nights at a motel with infinitely many rooms, and tonight every one of them is taken. Then the bell goes. One more guest is no trouble. Nor is an infinitely long bus, nor infinitely many of them. If people can stand in a queue, she can find them a room. Then, just before dawn, the lamp people come, and there is somebody standing at the desk who isn't on her list, and her list was complete.

| Section | |
|---|---|
| One more | Everybody moves up one |
| A bus | Everybody doubles |
| All the buses | A square, and a walk from corner to corner |
| The lamp people | An endless string of lamps each, one guest for every string there could be |
| The list | Cantor's diagonal, with a switch |
| Cantor and Hilbert | What it cost, and a paradise |
| In between | A question the rules don't answer |
| Morning | We're full. Come in |

## Goal

Let a viewer see that some infinities match and one doesn't, and be able to tell the diagonal argument to somebody else.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's British voice `bf_emma`, slowed down until she sounds like the end of a night shift
- **Subtitles:** English-Chinese

## How it looks and sounds

Everything is a neon sign. Every line in the picture is a bent tube that burns or doesn't, and tubes that are out stay on the wall as grey glass. A shader makes the gas glow, lights the brick behind it, and lets it all lie upside down in the puddles of the car park, where the subtitles stand. People walk by lifting their feet, but they never leave the wall.

The band is a late-night trio with vibraphone, bass and brushes. While the row of rooms is on the move, the vibraphone plays a scale that climbs for ever without getting any higher. Every seat on the buses has a note, and so has every lamp: high for on, low for off. The new string of lamps can be heard as well as seen. While Cantor's illness and death are told, the band is silent and only the vibraphone plays, slowly, with no jokes.

## Watch

After a build, `out/No-Vacancy.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 3:42). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=bus,diagonal` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py at NAME diagonal:14 end:7` draws single moments
- `python film.py render diagonal` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `neon.py` | tubes, glow, brick, puddles and the captions |
| `scenes.py` | the receptionist, the guests, the rooms, and one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the trio, the hum, the switches and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- The narrator never says "countable". She says that people can stand in a queue, which is the same thing.
- The list on the wall is a real one: the lamps are drawn by chance, and the new string is computed from the diagonal, so it can be checked by eye.
- Each shot is encoded once, at delivery quality, so there is no separate master.
