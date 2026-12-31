# Are We There Yet? · 到了没有

*Journey to the West* as a road trip with terrible colleagues. A monk walks 108,000 li to fetch the scriptures, together with a monkey who could do it in one somersault, a pig who proposes to go home at every obstacle, a river demon who reports what everybody can see, and a horse nobody has asked. They fight one skeleton three times, borrow one fan three times, and are handed a library of blank paper because they didn't bring a present. Then a goddess goes through the books, and there are only eighty ordeals. There should be eighty-one.

| Section | Chapter of the novel |
|---|---|
| The Monkey | 1–4 |
| The palm | 7, 14 |
| The others | 15–22 |
| Why not fly? | 22 |
| One demon, three times | 27–31 |
| The fan | 59–61 |
| The library | 98 |
| The books, and the river | 99 |
| The honours | 100 |

## Goal

Know who the travellers are and why they go on foot, and why the last ordeal is the smallest and the funniest.

- **Narration:** Mandarin, male storyteller (coin flip), with the open Chinese model of Kokoro (`zm_058`, chosen for its lively range). Pigsy, the Monkey, Tripitaka, Sandy, Guanyin and the turtle have voices of their own.
- **Subtitles:** Chinese-English, with Chinese first because it is what is spoken

## How it looks and sounds

The film is printed, not drawn. Like the New Year prints that people paste on their doors, each picture has one black block for the lines and five blocks for red, yellow, green, blue and pink. A shader prints them on rough paper, a little out of register and with ink that doesn't cover everywhere, fifteen times a second. In the title you can watch the blocks go on one after another. For the real Xuanzang only the black block is printed.

Everybody walks to the left, because that is west. The red stamp counts the ordeals by the list that Guanyin reads in chapter 99.

A flute, a two-stringed fiddle and plucked strings play a walking tune that is always cut off before it arrives. Gongs, woodblock and cymbals comment, as they do on an opera stage. All of it is synthesized.

## Watch

After a build, `out/Are-We-There-Yet.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 6:07). Caption files lie in `out/subtitles/`, in Chinese, English and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [translation.md](translation.md) has the whole script side by side, and [CREDITS.md](CREDITS.md) lists the sources and where the film departs from the novel.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces, the Kokoro voice model and a Whisper model, which finds the time of every word. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=bones,fan` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render bones` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | who says what in Chinese and English, broken into captions |
| `voice.py` | seven voices, and the time of every word, which the pictures use as cues |
| `press.py` | the blocks, the inks, the paper and the captions |
| `cast.py` | the travellers, everybody they meet, clouds, hills, fire and water |
| `scenes.py` | one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the music, the gongs, the sounds and the mix, all synthesized |
| `translate.py` | writes `translation.md` from the script |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- The jokes are the novel's own wherever possible: the finger, the present, the price of the last set of scriptures and the turtle are all in the book.
- When the Monkey feels for the band, nobody makes a joke.
- Each shot is encoded once, at delivery quality, so there is no separate master.
