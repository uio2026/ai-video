# Everyone Is Listening · 隔墙有耳

Two strangers meet on a night train and agree on a secret, out loud, in a full carriage. Everybody hears every word, and nobody else learns the secret. Phones do it all day. The film shows how, with two passengers and a professional eavesdropper: a suitcase called Alice, a thermos flask called Bob, and Eve, a gramophone horn in a raincoat who hears perfectly and writes it all down.

| Section | |
|---|---|
| Eve | A professional, and the ciphers she had for breakfast |
| Letters have habits | Al-Kindi counts, and E turns up in a false moustache |
| The cipher nobody can break | And why nobody uses it to buy socks |
| Paint | Two colours nobody sees, and one that never crosses the table |
| A clock with nineteen hours | The same trick with numbers |
| Who thought of it | Three people in public, and three who weren't allowed to say |
| Open padlocks | Which two numbers make 8,051? |
| Who is there? | It might be Eve, in a hat |
| New locks | A computer that nobody has built yet |

## Goal

Let a viewer understand how two strangers can agree on a secret in public, and that this protects their own messages every day.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's British voice `bm_george`, chosen for its dry calm
- **Subtitles:** English-Chinese

## How it looks and sounds

The film is stop motion that never had a camera. The compartment, the luggage and the props are solids described by formulas, lit by a lamp and the moon, and they move fifteen times a second, like puppets that somebody pushes between two pictures.

The sums are real. The letter chart counts this film's own narration, put into a shuffled alphabet, and E really is the busiest letter in it. The two mixtures of paint are calculated and come out the same. The hands on the clock go where the arithmetic sends them. The long number that hides behind the clock is the 2048-bit prime of RFC 3526, worked out from pi when the film is built. You can check them all with `python codes.py`.

The music is spy jazz for bass, brushes, vibraphone, guitar and muted trumpet, over the wheels of the train. Two tunes keep out of each other's way and always meet on the last note. The nineteen hours of the clock are nineteen equal steps of an octave, so you can hear Alice and Bob land on the same hour.

## Watch

After a build, `out/Everyone-Is-Listening.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 5:39). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card. Linux should work with the same packages but was not tested; macOS stops at OpenGL 4.1 and can't draw the picture. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=paint,clock` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py at NAME paint:12 paint:33` shows chosen seconds of a shot
- `python film.py render paint` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `codes.py` | every sum the film shows |
| `toybox.py`, `toys.glsl` | the workshop: solids, the three passengers, the compartment, light, lens and captions |
| `scenes.py` | one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the music, the sounds and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- Eve is good at her job. The joke is never that she is stupid.
- The film says that paint can be analysed, and moves on to numbers for that reason.
- "As far as we know" is the most important line about the new locks.
- Each shot is encoded once, at delivery quality, so there is no separate master.
