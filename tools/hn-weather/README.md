# The Hacker News Weather · 黑客新闻天气预报

The engine of a monthly film about [Hacker News](https://news.ycombinator.com/). It turns a month of stories into a weather map: every story with 200 points or more is a mountain, its height is its votes, and the weather over it is the number of comments per vote. Each month is a film folder of its own, `hn-YYYY-MM-video`, in the folder of the month in which it is made: December 2026 is made in January, so it is `2027-01/hn-2026-12-video`. The first is [November 2026](../../2026-12/hn-2026-11-video/). December 2026 also has a film of a different kind, [Who Has the Key?](../../2026-12/hn-2026-12-video/), which does not use this engine.

A running joke holds the series together: the forecaster is always wrong. Each film ends with a forecast for the next month, and the next film opens by checking it.

## Making a month

1. **Wait** until the votes have settled, three days after the month has ended. `fetch.py` refuses earlier and names the first possible day.
2. **Begin:** `python tools/hn-weather/new_edition.py 2026-12` makes the folder with a starter for each file. Fill in the names in `edition.py`. In the new folder, `./build.ps1 assets` (or `./build.sh assets`) downloads the typefaces and the sound font once. A step that needs something not made yet stops with one line that names the next thing to do.
3. **Fetch:** `python tools/hn-weather/fetch.py 2026-12 2027-01/hn-2026-12-video` saves every story with 50 points or more as `stories.json`. The file is frozen: the film is made from it, whatever happens to the votes later.
4. **Regions:** give every story with 200 points or more one of the ten regions in `regions.json`. `python tools/hn-weather/weather.py 2027-01/hn-2026-12-video` writes the totals to `summary.json`.
5. **Facts:** read the stories behind the month's big subjects, not only their headlines. Record every claim in `facts.json` with its source, the day it was read and its status (`confirmed`, `alleged` or `open`).
6. **Script:** open by checking the last film's forecast and compare the month with the last `summary.json`; close with a new forecast. `python tools/hn-weather/check_script.py 2027-01/hn-2026-12-video` checks that both languages break into the same captions, that no caption is too long, that every shot appears once, and that every number has a fact with a source. It cannot judge the wording: read the script once more against the rules below and against every fact.
7. **Voice:** `./build.ps1 voice`, then `python tools/hn-weather/listen.py 2027-01/hn-2026-12-video` to hear whether the words can be understood.
8. **Scenes and sound:** `scenes.py`, `sound.py` and `covers.py`; the starters describe what each one must contain, and [November](../../2026-12/hn-2026-11-video/scenes.py) is a full example. `stage.py` has the helpers: headlines, dates, lightning and the cues that tie a card to a spoken line. `python tools/hn-weather/film.py 2027-01/hn-2026-12-video sheet` puts nine frames of each shot on a contact sheet.
9. **Build:** `./build.ps1` in the month's folder. Then watch the film from start to end, and write its `README.md` and `CREDITS.md`.

## Rules

- No usernames, no quoted comments, no logos, screenshots or article pictures. A comment may be described.
- A claim that is not settled is called reported, denied or open, in the narration and on the cards.
- When the month has news about Anthropic, the film says that it was made with Claude, which Anthropic makes.
- Farewells have no jokes and no weather symbols.
- Nothing about whether to buy or sell a share.
- The film says when the votes were counted and that Hacker News and Y Combinator have no part in it.

## Weather

| | Comments per vote |
|---|---|
| Calm | below 0.30 |
| Breeze | 0.30 to 0.75 |
| Wind | 0.75 to 1.00 |
| Storm | 1.00 to 1.50 |
| Hurricane | 1.50 or more |

## Files

| File | Purpose |
|---|---|
| `new_edition.py`, `fetch.py` | the start of a month and its data |
| `weather.py` | regions, weather rules, the place and height of every mountain, the month's totals |
| `check_script.py`, `listen.py` | checks of the script and of the spoken words |
| `voice.py` | speech, and the time of every word |
| `map.py` | the map: stepped relief, sea, clouds, rain, lightning, dusk and labels, in ModernGL |
| `look.py`, `cards.py`, `stage.py` | colours and type, the studio graphics, and the helpers for an edition's scenes |
| `film.py`, `covers.py` | the camera's flight, captions, rendering and covers |
| `score.py` | the band, the weather noises and the mix |
| `build.py`, `verify.py`, `assets.py` | the steps, the checks and the downloads |
| `steps.py` | what each step needs, and which step makes it |

`python -m unittest discover -s tools/hn-weather/tests` runs the tests. The map needs a graphics card with OpenGL 4.3, any maker. The packages are in `requirements.txt`.
