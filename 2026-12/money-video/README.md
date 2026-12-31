# The Stone at the Bottom of the Sea · 海底的石币

A crew from the island of Yap loses a huge stone in a storm. The stone was money, and it still is: everybody at home agrees that a little water makes no difference. This film asks what money is, and finds the same answer in clay, lions, sticks, iron, paper, gold and a beep.

| Section | |
|---|---|
| The stone | A fortune sinks, and nobody becomes any poorer |
| The other story | Barter, which everybody has heard of and nobody has found |
| Writing it down | A clay tablet about beer, a coin with a lion, and sticks that burned down Parliament |
| Paper | Receipts for iron, goldsmiths with too few bars, and two typed lines that make a thousand |
| When it goes wrong | Hungary, 1946 |
| Black crosses | How Yap became poor without losing anything, and how New York did the same |
| Now | A Western is interrupted, a phone beeps, and the stone is still down there |

## Goal

Let a viewer see that money is a shared record of who owes what to whom, that the things we call money are ways to keep that record, and that it works as long as people agree about it.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's `am_fenrir`, chosen for its dry calm
- **Subtitles:** English-Chinese

## How it looks and sounds

Every shot is an engraved banknote. The pictures are solid scenes, shaded with nothing but lines that lie on the surfaces: the lines swell where it is dark, and a second and a third set cross them in shadow. Each age has its own paper, ink and issuing bank. The red serial number on the note is the number of the frame. The portrait on the sea notes is a fish, the only witness.

There is one tune in the film, eight bars on five notes. Every place plays it on its own instrument, and near the end they all play it together. Coins keep the time, each new note comes out of a press, and the stone has a low chord that returns whenever we are at the bottom of the sea.

## Watch

After a build, `out/Stone-Money.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 7:30). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet storm gold` puts six frames of each shot on a contact sheet in `build/check`
- `python film.py still 101.5` draws one frame
- `python film.py render gold` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `engrave.py` | the engraver: draws a solid scene with lines only |
| `worlds.py`, `relief.py` | the scenes that it engraves, and the reliefs on the coins |
| `note.py` | the banknote round the picture: paper, borders, rosettes, lettering and stamps |
| `scenes.py` | one function for each shot |
| `film.py`, `covers.py` | captions, transitions, rendering and the covers |
| `score.py` | the music, the effects and the mix |
| `assets.py` | the downloads |
| `verify.py` | decodes the film and checks streams, motion, sound, captions, covers and picture quality |

## Choices

- The joke is on us and not on the islanders. The fine with the black crosses was a colonial government forcing people to work, and the film says who had asked whom.
- Hungary is told without jokes.
- Cryptocurrency is described and not judged, and the film gives no advice about money.
- All notes, coins and seals are inventions. No real currency is reproduced.
- People are chess pawns everywhere, so that no country's people are drawn as types.
- Each shot is encoded once, at delivery quality, so there is no separate master.
