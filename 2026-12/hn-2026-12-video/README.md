# Who Has the Key? · 谁有钥匙？

What people in tech cared and argued about on [Hacker News](https://news.ycombinator.com/) in December 2026, told as an Advent calendar. The usual kind goes by date. This one goes by subject: twelve doors, each exactly as big as the votes of its stories, with chocolate behind them. Nearly all of them.

| Door | |
|---|---|
| 1 Locks | The advice to change the world's encryption, now, and who may test the new locks |
| 2 Claude | An AI that says no, a horse with somebody inside, and a narrator with a conflict of interest |
| 3 Open models | AI without a lock, and a bill that would ask for papers |
| 4 The other labs | New models, stolen code, and a wedding at OpenAI |
| 5 Science | Seven prizes, three bites, and nobody who can say how it tastes |
| 6 Break-ins | A dinner service, a cloud, a phone, and a hole that is twenty-six years old |
| 7 Who is watching | A Canadian law, camera glasses, and the right to speak to a human being |
| 8 The web | The end of Anna's Archive, and a fee of a thousand dollars |
| 9 The world | The strikes on Havana. There is no chocolate behind this door |
| 10 People | Two words from Japan, and everyone who is tired |
| 11 Farewells | Six empty moulds |
| 12 Made | The biggest door: a rocket, a browser, a web without servers, and owls in towels |

There is one more door, without a number. It is there from the first picture on.

## Goal

Tell people who do not read Hacker News, and those who do, the important things its readers discussed in December 2026, grouped by company and subject, with every claim checked at its source and every open question left open.

- **Narration:** English, male voice (coin flip), invented for this film with Qwen3-TTS from a written description: a locksmith of about sixty who has opened ten thousand doors and is no longer surprised by what is behind them
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Requested

This film was made with Claude, and Claude is made by Anthropic, the subject of the second door. The film says so before it opens that door, reports the criticism, and gives the company's answers as the company's.

It follows [the November film](../hn-2026-11-video/) in subject only. Uio asked for something new and more creative, so it has its own idea, look, voice and code, and doesn't use the weather map. It also counts earlier than the [rules of that series](../../tools/hn-weather/) allow: on 31 December, nine hours before the month was over. The film says so.

## How it looks and sounds

**The idea.** In December nearly every argument was about a door and who has the key: broken locks, an AI that refuses, models that anyone can take, a library that was locked out. So the film is made of doors. Each one opens in its own way. One doesn't need a key, one was open before we came, and one has another door behind it.

**The device.** Knocking. The film begins with three knocks that nobody answers and ends with three that somebody does. The tune begins with the same three notes.

**Material and light.** Printed card and moulded chocolate under one window with four panes, which lies on every piece. `card.glsl` traces the card, the folding doors and the trays; the chocolates are height maps pressed from outlines in `art.py`. Nothing in it is a photograph.

**Colour.** Every subject has a flat, modern colour of its own, for the card and for the tray. The chocolate is the same everywhere. Gold belongs to the key.

**Type.** Rubik, whose corners are as round as a chocolate's. The real headline, its date and its votes are printed inside each door.

**What it doesn't do.** No logos, no screenshots, no usernames, no quoted comments, no people. No jokes behind the ninth and the eleventh door.

**Sound.** Card that tears, chocolate that snaps, bolts, a coin, and a small band with a celesta, a clarinet and a bassoon. Behind the ninth door there is one low note.

[CREDITS.md](CREDITS.md) lists the source of every fact and what the film simplifies.

## Watch

After a build, `out/Who-Has-the-Key.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 10:31). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card; macOS stops at OpenGL 4.1 and cannot draw the calendar; Linux should work but was not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and the sound font. The voice needs the Qwen3-TTS models `1.7B-VoiceDesign` and `1.7B-Base` (8.5 GB) in `build/models` or in the folder that `QWEN_MODELS` names; on a processor it records for about 45 minutes. `./clean.ps1` and `./clean.sh` remove rendered output and keep the data, the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`.

| File | Purpose |
|---|---|
| `stories.json`, `doors.json`, `facts.json` | the month's stories, frozen (`fetch.py`); the door of each story; every claim with its source and status |
| `script.py`, `voice.py` | the narration in English and Chinese, and its recording |
| `layout.py` | the calendar: the size of every door follows from its votes |
| `card.glsl`, `look.py` | the picture: card, doors, trays, chocolate, window, lens, captions |
| `art.py`, `scenes.py`, `direct.py` | the chocolates, what they do behind each door, and the camera, the doors and the light |
| `band.py`, `score.py` | instruments and filters; the music and the noises |
| `film.py`, `covers.py`, `build.py`, `verify.py` | rendering, the covers, the steps, the checks |
