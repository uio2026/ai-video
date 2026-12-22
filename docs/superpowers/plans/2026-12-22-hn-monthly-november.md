# The Hacker News Weather, November 2026: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** a film of about 12 minutes about November 2026 on Hacker News, grouped by topic, built on an engine that makes the next month's film from new data and a new script.

**Architecture:** `tools/hn-weather` holds everything that stays the same: fetching, the weather rules, the map, speech, score, export and checks. `hn-2026-11-video` holds what belongs to November: frozen data, regions, facts, script and scenes. The edition's `build.py` calls the engine with its own folder as the argument.

**Tech Stack:** Python 3.10+, ModernGL, skia-python, Kokoro 0.9.4, tinysoundfont, SciPy, FFmpeg. Tests use `unittest` from the standard library.

**Spec:** [the series design](../specs/2026-12-22-hn-monthly-design.md)

## Global Constraints

- Start only after film 47 (`immune-video`) is `Finished` in the root README, and never render while another session is rendering.
- 1920×1080, 30 fps, one compressed video `out/November-with-a-Chance-of-Comments.mp4`, no master. About −16 LUFS, peaks under −1 dB.
- Weather limits: calm < 0.30 ≤ breeze < 0.75 ≤ wind < 1.00 ≤ storm < 1.50 ≤ hurricane.
- Regions: `chips anthropic labs open science security platforms makers people elsewhere`.
- Stories: created in the month in UTC, 50 points or more. The map shows those with 200 or more.
- Narrator: Kokoro `af_heart`, the same in every edition.
- No usernames, quoted comments, logos, screenshots or article pictures.
- Left out of film and script: the hotel chlorine poisoning (story 50509411) and Philip Weidmann (50676672, 50704546).
- Nothing essential below y = 880, where the captions are.
- Commit by path, because another session may share this branch: `git commit -m "…" -- <paths>`.

## Review Focus

1. The month rolls over the year: `2026-12` must end at 1 January 2027, not fail on month 13. → Task 1
2. A month is fetched too early, while votes are still moving: refuse with the first allowed date. → Task 1
3. A day has more stories than one page of results: read every page and fail loudly, never return part of a day. → Task 1
4. A headline has letters that the typeface lacks (`Alpöge`, `‑`, `√`, emoji): fall back to another face, never draw an empty box. → Task 5
5. A region has no story in some month: the map still draws and the region is flat. → Task 5

## Files

| File | Responsibility |
|---|---|
| `tools/hn-weather/fetch.py` | download a month and freeze it |
| `tools/hn-weather/weather.py` | regions, weather rules, layout of the peaks, month summary |
| `tools/hn-weather/voice.py` | speech and `build/timeline.json`, adapted from `psychology-and-life-video/voice.py` |
| `tools/hn-weather/map.py` | the ModernGL map: relief, sea, cloud, rain, lightning, labels |
| `tools/hn-weather/film.py` | captions, `sheet`, `still`, `render` |
| `tools/hn-weather/score.py` | bossa nova, weather effects, mix |
| `tools/hn-weather/build.py`, `verify.py`, `new_edition.py` | steps, checks, start of a new month |
| `tools/hn-weather/tests/` | the tests below |
| `hn-2026-11-video/stories.json`, `summary.json` | frozen data and month totals |
| `hn-2026-11-video/regions.json` | story id → region |
| `hn-2026-11-video/facts.json` | each claim and its source |
| `hn-2026-11-video/script.py`, `scenes.py`, `covers.py` | words, pictures and covers of this edition |
| `hn-2026-11-video/README.md`, `CREDITS.md`, `build.*`, `clean.*` | as in every film |

All tests run with `python -m unittest discover -s tools/hn-weather/tests -v`.

---

### Task 1: Fetch and freeze a month

**Files:** Create `tools/hn-weather/fetch.py`, `tools/hn-weather/tests/test_fetch.py`, `hn-2026-11-video/stories.json`

**Interfaces — Produces:**
- `month_range(month: str) -> tuple[int, int]`: first second of the month and of the next, UTC
- `check_ready(month: str, now: datetime) -> None`: raises `SystemExit`
- `fetch_day(start: int, get: Callable[[str], dict]) -> list[dict]`
- `stories.json`: `{"month", "counted_on", "stories": [{"id", "title", "url", "points", "comments", "created"}]}`, sorted by points, highest first

- [ ] **Step 1: Write the failing tests**

```python
def test_december_ends_in_january(self):
    a, b = month_range('2026-12')
    self.assertEqual((a, b), (1796083200, 1798761600))

def test_too_early(self):
    with self.assertRaisesRegex(SystemExit, '2027-01-04'):
        check_ready('2026-12', datetime(2027, 1, 2, tzinfo=timezone.utc))
    check_ready('2026-12', datetime(2027, 1, 4, tzinfo=timezone.utc))

def test_reads_every_page_and_drops_usernames(self):
    hit = lambda i: dict(objectID=str(i), title='t', url=None, points=60, num_comments=None, created_at='2026-11-01T00:00:00Z', author='x')
    pages = [dict(hits=[hit(0)], nbPages=2, nbHits=2), dict(hits=[hit(1)], nbPages=2, nbHits=2)]
    got = fetch_day(0, lambda url: pages[int(url.split('page=')[1].split('&')[0])])
    self.assertEqual([s['id'] for s in got], ['0', '1'])
    self.assertEqual(got[0]['comments'], 0)
    self.assertNotIn('author', got[0])

def test_part_of_a_day_is_an_error(self):
    with self.assertRaises(RuntimeError):
        fetch_day(0, lambda url: dict(hits=[], nbPages=1, nbHits=3))
```

- [ ] **Step 2:** Run them. Expected: FAIL, `No module named 'fetch'`.
- [ ] **Step 3:** Implement `fetch.py` with `python fetch.py <month> <edition folder>`. One request per day and page to `https://hn.algolia.com/api/v1/search_by_date` with `tags=story`, `points>=50`, `hitsPerPage=100`; three tries each; four days at a time. Refuse to overwrite an existing `stories.json` without `--again`.
- [ ] **Step 4:** Run the tests. Expected: PASS.
- [ ] **Step 5:** Run `python tools/hn-weather/fetch.py 2026-11 hn-2026-11-video`. Expected: close to 1,933 stories, 496,670 points and 276,702 comments, the count of 22 December. Use the new numbers in the film.
- [ ] **Step 6:** Commit.

### Task 2: Regions and weather

**Files:** Create `tools/hn-weather/weather.py`, `tests/test_weather.py`, `hn-2026-11-video/regions.json`, `summary.json`

**Interfaces — Consumes:** `stories.json`. **Produces:**
- `REGIONS: dict[str, dict]`: `en`, `zh`, `centre` (x, z), `radius`, in map units
- `kind(points: int, comments: int) -> str`: `calm`, `breeze`, `wind`, `storm` or `hurricane`
- `Peak`: dataclass with `id, title, region, x, z, height, ratio, kind`
- `load(edition: Path) -> list[Peak]`: stories of 200 points or more; raises `ValueError` naming ids without a region
- `summarise(edition: Path) -> dict[str, dict]`: `stories`, `points`, `comments` by region; writes `summary.json`

- [ ] **Step 1: Write the failing tests**

```python
def test_real_examples(self):
    self.assertEqual(kind(400, 32), 'calm')          # PostgreSQL 19
    self.assertEqual(kind(1148, 2344), 'hurricane')  # Anthropic's Nasdaq debut

def test_limits_belong_to_the_stronger_weather(self):
    self.assertEqual([kind(100, c) for c in (29, 30, 75, 100, 150)], ['calm', 'breeze', 'wind', 'storm', 'hurricane'])

def test_missing_region_is_named(self):   # edition() writes a small stories.json and regions.json to a temporary folder
    with self.assertRaisesRegex(ValueError, '42'):
        load(edition(stories=[('42', 250)], regions={}))

def test_layout_is_stable_and_inside(self):
    e = edition(stories=[(str(i), 200 + i) for i in range(80)], regions={str(i): 'chips' for i in range(80)})
    a, b = load(e), load(e)
    self.assertEqual(a, b)
    (cx, cz), r = REGIONS['chips']['centre'], REGIONS['chips']['radius']
    self.assertTrue(all(math.hypot(p.x - cx, p.z - cz) <= r for p in a))
```

- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement. Place peaks on a sunflower spiral around the region's centre, highest in the middle. `height = sqrt(points / 4000)`, so that small stories stay visible.
- [ ] **Step 4:** Run the tests. Expected: PASS.
- [ ] **Step 5:** Assign all stories of 200 points or more (744 on 22 December) by reading each title, and the page where the title is unclear. A story about two regions goes where its discussion went: "Goldman Sachs is pulling Claude Code" is `anthropic`, "Nasdaq erases all 2026 gains" is `anthropic`, the Lean check of the Riemann hypothesis is `science`.
- [ ] **Step 6:** Check: `load` raises nothing, and `summarise` prints all ten regions. Read the ten largest stories of each region once more for mistakes.
- [ ] **Step 7:** Commit.

### Task 3: Facts and script

**Files:** Create `hn-2026-11-video/facts.json`, `script.py`, `tools/hn-weather/check_script.py`, `tests/test_script.py`

**Interfaces — Produces:**
- `facts.json`: `[{"id", "claim", "source", "read_on", "status"}]`, `status` one of `confirmed`, `alleged`, `open`
- `script.py`: `SAY`, and `SHOTS: list[(shot id, lead, lines, tail)]` with lines `(en, zh, pause, [fact ids])`; ` | ` marks caption breaks
- `check(shots, facts) -> list[str]`: problems, empty when good

- [ ] **Step 1: Write the failing tests**

```python
FACTS = [dict(id='f1', claim='c', source='https://example.com', read_on='2026-12-22', status='confirmed')]
def problems(*line): return ' '.join(check([('a', 0, [line], 0)], FACTS))

def test_good_line(self): self.assertEqual(problems('One | two', '一 | 二', .3, ['f1']), '')
def test_caption_breaks_must_match(self): self.assertIn('breaks', problems('One | two', '一二', .3, ['f1']))
def test_unknown_fact(self): self.assertIn('f9', problems('One', '一', .3, ['f9']))
def test_number_needs_a_fact(self): self.assertIn('fact', problems('It got 4,060 points.', '它得了4060分。', .3, []))
def test_shot_ids_are_unique(self): self.assertIn('twice', ' '.join(check([('a', 0, [], 0), ('a', 0, [], 0)], FACTS)))
```

- [ ] **Step 2:** Run them, implement `check`, run again. Expected: FAIL, then PASS.
- [ ] **Step 3:** Research. Read the original source of every claim in the eight sections of the spec. Already read on 22 December:
  - The Lean FRO and the Mathlib Initiative certified the statement and proof of the *Riemann hypothesis* on 21 November (`leanprover-community.github.io/blog/posts/riemann-hypothesis/`). Whether their check covers the *generalized* hypothesis, and what became of Alessandro Masullo's separate proof, must still be looked up.
  - The Cryptography Incident Review Group wrote on 30 November that the new attack on NIST's lattice standards needs far more computation than the best known attacks, and recommended continuing the move to post-quantum cryptography (`cirg.org/statements/1/`).
- [ ] **Step 4:** Write about 1,650 English words with Chinese captions, in the order of the spec. Each section: wrong forecast, what happened, what people argued about, one mention of the rest. Fixed content:
  - Opening: the weather joke, the date of the count, and that the film is not made by Hacker News.
  - Start of section 2, in these words or close to them: "A disclosure before we land. This film was made with Claude, and Claude is made by Anthropic. So the forecaster works for the weather."
  - Sabotage claims: say what users reported, that one small study looked at it, and that the company denies that Claude was trained to sabotage. Commenters also cite Anthropic's system card on limits for such work: read the card itself before repeating that. Status `alleged`.
  - Section 8 has no jokes and no forecast.
  - The end: a forecast for December, for the next edition to check.
- [ ] **Step 5:** Run `python tools/hn-weather/check_script.py hn-2026-11-video`. Expected: `0 problems`. Then read the script once only for fairness: does any sentence claim more than its source?
- [ ] **Step 6:** Commit.

### Task 4: Voice

**Files:** Create `tools/hn-weather/voice.py`

**Interfaces — Consumes:** `SHOTS`, `SAY`. **Produces:** `build/voice.wav` (48 kHz mono) and `build/timeline.json`, in the format of film 46 without the speaker: `{"duration", "shots": [{"id", "start", "end", "lines": [{"start", "end", "words", "caps"}]}]}`

- [ ] **Step 1:** Adapt film 46's `voice.py`: one speaker, `('af_heart', .97)`, edition folder as the argument, fact ids ignored.
- [ ] **Step 2:** Add pronunciations to `SAY`: Uio, Alpöge, Masullo, Huang, Qwen, Nginx, sshole, Ladybird, GrapheneOS.
- [ ] **Step 3:** Record. Expected: 11 to 13 minutes. Cut the script if it is longer.
- [ ] **Step 4:** Transcribe with faster-whisper. Expected: at least 97% of the words match. Listen to every line with a name.
- [ ] **Step 5:** Commit.

### Task 5: The map

**Files:** Create `tools/hn-weather/map.py`, `tests/test_map.py`

**Interfaces — Consumes:** `REGIONS`, `Peak`. **Produces:**
- `relief(peaks: list[Peak], size=1024) -> np.ndarray`: heights as float32, 0 at sea level
- `glyph_runs(text: str) -> list[tuple[str, str]]`: (face, part), using fallback faces
- `Map(peaks)` with `draw(t: float, eye, target, focus: str | None, weather: float) -> np.ndarray` (1080×1920×3, uint8)
- `Map.label(text, zh, peak_id, k)` and `Map.symbol(kind, x, z, k)`: `k` runs from 0 (hidden) to 1

- [ ] **Step 1: Write the failing tests**

```python
def test_empty_region_is_flat_land(self):
    h = relief([])
    self.assertTrue(np.isfinite(h).all())
    self.assertLess(h.max(), .1)

def test_higher_score_is_higher_ground(self):   # peak() makes a Peak at x, z with the height of its points
    h = relief([peak(-4, 0, points=4000), peak(4, 0, points=400)])
    self.assertGreater(h[:, :512].max(), h[:, 512:].max())

def test_headline_letters_all_have_a_face(self):
    text = 'Alpöge GPT‑6.2 Slack Emoji ÷ √Headcount 天气 🙂'
    self.assertEqual(''.join(p for _, p in glyph_runs(text)), text)
    self.assertNotIn(None, [f for f, _ in glyph_runs(text)])
```

- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement. Relief as a displaced grid with soft shadows; cloud as a few layers of moving noise whose thickness follows `weather`; rain and lightning only from `storm` upwards; labels drawn with Skia over the picture and tied to a peak. Take the camera, easing and colour helpers from film 46's `stage.py`.
- [ ] **Step 4:** Run the tests. Expected: PASS.
- [ ] **Step 5:** Draw one finished test shot: the Anthropic region on the day of the debut, with three labels, one hurricane symbol and a caption. Check at full size: it reads at once as a weather map, and it does not look like the star fields of films 36 and 40 or the relief maps of films 30 and 33.
- [ ] **Step 6:** Measure the time per frame. If the whole film would take more than three hours, lower the cloud quality first.
- [ ] **Step 7:** Commit.

### Task 6: Scenes and captions

**Files:** Create `tools/hn-weather/film.py`, `hn-2026-11-video/scenes.py`

**Interfaces — Consumes:** `timeline.json`, `Map`. **Produces:**
- `Shot` with `id, start, end, cue(word: str, n=0) -> float, line(i) -> dict`
- `SCENES: dict[str, Callable[[Shot, float, Map], np.ndarray]]`, one for every shot id
- commands `film.py <edition> sheet [ids]`, `still <seconds>`, `render`

- [ ] **Step 1:** Captions as in `docs/production/subtitles.md`: English 34 px over Chinese 31 px, at least 40 px from the bottom.
- [ ] **Step 2:** Write the scenes section by section. A forecast card opens each section and is stamped WRONG · 错 when the news comes. Huang's section shows only office weather, never people. The farewells are a clear evening with no symbols.
- [ ] **Step 3:** Encode each shot once at delivery quality (`-crf 20 -preset slow -tune film`, as in the export guidance), then join without encoding again.
- [ ] **Step 4:** Check contact sheets of all shots: every cue has its event on screen, each headline shown matches `stories.json`, nothing essential is under the captions.
- [ ] **Step 5:** Commit.

### Task 7: Score and mix

**Files:** Create `tools/hn-weather/score.py`

**Interfaces — Consumes:** `timeline.json`, and the weather of each shot. **Produces:** `build/mix.wav`, 48 kHz stereo

- [ ] **Step 1:** Write the bossa nova: electric piano, nylon guitar, bass, brushes. In a storm the tempo and tuning drift and wind and thunder take over; afterwards the band finds its place again. Silence and one held chord for the farewells.
- [ ] **Step 2:** Duck the music under the voice and mix to about −16 LUFS, peaks under −1 dB.
- [ ] **Step 3:** Transcribe the mix and compare it with the script. Expected: at least 95% of the words match.
- [ ] **Step 4:** Commit.

### Task 8: Covers, export and checks

**Files:** Create `tools/hn-weather/build.py`, `verify.py`, `hn-2026-11-video/covers.py`, and the edition's `build.py`, `build.ps1`, `build.sh`, `clean.py`, `clean.ps1`, `clean.sh`, `requirements.txt`

- [ ] **Step 1:** `build.py <edition> [step …]` with the steps `voice sound picture covers export verify`. The data is frozen, so fetching is not a build step.
- [ ] **Step 2:** `clean` removes `out/`, covers, `build/parts` and `build/check`. It keeps `stories.json`, `regions.json` and recorded speech.
- [ ] **Step 3:** Covers: the map from above with a storm over the title, composed separately for each format, 4:4:4 JPEG.
- [ ] **Step 4:** `verify.py` as in film 46 for one file: streams, frame count, frozen or black stretches, sound against the mix, loudness, captions, covers, and SSIM of at least 0.98 between sampled frames of the film and the same frames drawn again.
- [ ] **Step 5:** Run the whole build. Expected: every check prints `ok`. Then watch the film once from start to end.
- [ ] **Step 6:** Commit.

### Task 9: Papers and the next month

**Files:** Create `hn-2026-11-video/README.md`, `CREDITS.md`, `tools/hn-weather/README.md`, `tools/hn-weather/new_edition.py`, `tests/test_new_edition.py`; modify the root `README.md`

**Interfaces — Produces:** `new_edition(month: str, root: Path) -> Path`

- [ ] **Step 1: Write the failing test**

```python
def test_new_edition(self):
    folder = new_edition('2026-12', self.root)
    self.assertEqual(folder.name, 'hn-2026-12-video')
    self.assertTrue((folder / 'build.ps1').exists())
    self.assertFalse((folder / 'stories.json').exists())   # each month fetches its own data
    with self.assertRaises(FileExistsError): new_edition('2026-12', self.root)
```

- [ ] **Step 2:** Implement it: copy the build and cleanup scripts and write empty `script.py`, `scenes.py`, `regions.json` and `facts.json`. Run the test. Expected: PASS.
- [ ] **Step 3:** `tools/hn-weather/README.md`: the steps of a month, in order: `new_edition`, `fetch`, assign regions, facts, script (open by checking last month's forecast, and compare with last month's `summary.json`), voice, scenes, build.
- [ ] **Step 4:** Edition README with `## Goal`, `- **Narration:**` and `- **Subtitles:**`, and the commit of the engine it was built with. `CREDITS.md` lists every fact with its source and status, the data source, fonts, sound font and the Kokoro licence.
- [ ] **Step 5:** Root README: the next free row (48 if nothing else has been added), category `News`, status `Finished`, and a summary under `### November, with a Chance of Comments`.
- [ ] **Step 6:** Run `npm run check`. Expected: `0 error(s)`.
- [ ] **Step 7:** Commit. Do not push.
