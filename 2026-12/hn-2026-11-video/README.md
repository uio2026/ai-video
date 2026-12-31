# November, with a Chance of Comments · 十一月，局部有争论

The first film of **The Hacker News Weather · 黑客新闻天气预报**: what people in tech talked about in November 2026, sorted by subject instead of by date and told as a weather forecast that was wrong about everything. The 744 stories with 200 points or more are mountains on one map. The taller the mountain, the more votes; the worse the weather, the more comments per vote.

| Section | |
|---|---|
| The forecast | Three calm predictions for November, and the complaints about them |
| Nvidia and the chips | A resignation, eleven days, and a return |
| Anthropic | A stock market debut, an e-mail address that got around, and an accusation that is not settled |
| The other labs | A model that edits another model, a reply that calls the post misleading, and eight new names |
| Mathematics and science | Two proofs on one day, one certain and one still open; a storm over encryption that became light rain |
| Security and outages | One star with two meanings, and a Friday the 13th without departures |
| Your devices | Audiobooks, accounts, a bank and a car clock |
| Things people made | A browser, lectures, buttons, paper airplanes and a slightly larger aircraft |
| Farewells | Tim Peters, Salon, BugMeNot |
| December | The next forecast, for the next film to check |

## Goal

Tell people who do not read Hacker News, and those who do, what its readers cared and argued about in November 2026, grouped by subject, with every claim checked at its source and every open question left open.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's `af_heart`; it is the forecaster's voice in every edition
- **Subtitles:** English-Chinese

This film was made with Claude, and Claude is made by Anthropic, one of its subjects. The film says so before that section begins.

## How it looks and sounds

The map is a stepped relief in the colours of a temperature map, standing in a sea like a model in a studio. It is computed from the month's real numbers and drawn in real time by a graphics card, with clouds, rain, lightning and one evening. The whole film is a single flight over it.

A small bossa nova band plays the weather. Storms push it off tempo and out of tune, and afterwards it finds its place again. For the farewells it is silent, apart from one held chord. Music and noises are written and made in code.

The stories were counted on 22 December 2026. The film is not made by Hacker News or Y Combinator.

## Watch

After a build, `out/November-with-a-Chance-of-Comments.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 11:00). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the source and status of every fact.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card; macOS stops at OpenGL 4.1 and cannot draw the map; Linux should work but was not tested. Nothing is paid for.

```powershell
python -m pip install -r ../../tools/hn-weather/requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the Kokoro voice model; later runs reuse them. `./clean.ps1` and `./clean.sh` remove rendered output and keep the data, the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. The engine is in [`tools/hn-weather`](../../tools/hn-weather/), which also explains how to make the next month. If the engine has changed since, the commit that last changed this folder has the one this film was built with.

| File | Purpose |
|---|---|
| `stories.json`, `regions.json`, `summary.json` | the month's stories, frozen; the region of each; the totals |
| `facts.json` | every claim with its source and status |
| `script.py` | the narration in English and Chinese, broken into captions |
| `scenes.py`, `sound.py`, `covers.py` | what each shot shows and how it sounds; the covers |
| `edition.py` | the names of this film |
