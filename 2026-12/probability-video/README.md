# Behind Door Three · 三号门后

"Good evening! And welcome to the only show on television where everybody is wrong." A felt puppet with a great deal of hair plays three rounds against your intuition, on a set in a walnut cabinet, in 1974. There are three doors, twenty-three people at a party, a thousand people and a test, and a roulette wheel that doesn't know you are there. Nobody wins anything, except the goat.

| Round | |
|---|---|
| Three doors | Switch |
| Ten thousand letters | She was right |
| A thousand games | 319 to 681 |
| A party of twenty-three | Don't count people, count pairs |
| A positive test | Don't count percent, count people |
| The wheel | It has no memory |

## Goal

Let a viewer know three ways in which our feeling for chance goes wrong, and what to do instead: ask what the host knows, count pairs, and count people.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's American voice `af_nova`, the host of the show
- **Subtitles:** English-Chinese

## How it looks and sounds

The studio is drawn at 1440 × 1080 and then treated as television was treated: the colour gets a quarter of the sharpness of the picture and arrives a little late, the lines tremble, the tape drops out now and then, and the glass is curved. The puppets are cut from felt with visible fibres, and they talk by dropping their jaws.

Every game is really played. `games.py` plays a thousand rounds of the three doors and gives a thousand parties, each from the same seed, 1970, and the narrator reads out what came of it: 319 for staying and 681 for switching, and a shared birthday at 522 parties (the exact chance is 50.7 percent). The mosaics on the screen are those games, one square for each.

The band has drums, bongos, bass, a clavinet through a wah pedal, three horns and an analogue lead. An audience claps when the sign tells it to. In the round about the test there is no band, no audience and no goat.

## Watch

After a build, `out/Behind-Door-Three.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 2:54). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python games.py` plays all the games and prints the results
- `python film.py sheet NAME=doors,party` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py at NAME doors:9 end:14` draws single moments
- `python film.py render end` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `games.py` | the doors, the birthdays and the patients |
| `tube.py` | felt and lettering, the tape, the picture tube, the cabinet and the captions |
| `scenes.py` | the host, the contestant, the goat, the experts, and one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the band, the audience, the buzzers and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- If you change the seed, change the script.
- The thousand patients are not drawn by lot. One is ill and ten are told so by mistake, which is what the numbers in the narration give on average (999 × 1% is 9.99).
- Each shot is encoded once, at delivery quality, so there is no separate master.
