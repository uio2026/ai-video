# The Seventeen · 十七种对称 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build film No. 43, a ~22-minute English-narrated, English-Chinese-subtitled film on the 17 wallpaper groups, in `wallpaper-groups-video/`.

**Architecture:** Narration timings drive everything. `script.py` holds the lines; `voice.py` speaks them with Kokoro and records word times; `timeline.py` turns these into shot times written to `build/timeline.json`. Three shot renderers read that file: Manim scenes (reasoning), a ModernGL pattern renderer (the 17 groups, Penrose, girih), and an archive-image renderer (history). `film.py` stitches shots, burns subtitles and writes `build/picture.mp4`; `score.py` writes `out/mix.wav`; `build.py` exports, makes covers and runs `verify.py`.

**Tech Stack:** Python 3.10, Manim Community ≥0.19 + MiKTeX (LaTeX), ModernGL 5.x, numpy, Pillow, Kokoro (CPU PyTorch), stable-ts (fallback alignment), FFmpeg, pytest.

**Spec:** `docs/superpowers/specs/2026-12-20-wallpaper-groups-design.md`

## Global Constraints

- Folder `wallpaper-groups-video`; title **The Seventeen · 十七种对称**; film No. 43 in both README.md and AGENTS.md tables.
- 1920×1080, 30 fps; master `out/The-Seventeen.mp4`, compressed `out/The-Seventeen_compressed.mp4` encoded from the master (see `docs/production/export-and-covers.md`).
- Covers `cover.jpg` 1920×1080 and `cover-vertical.jpg` 1080×1920, 4:4:4 JPEG.
- Narration: English, male, Kokoro voice fixed in `voice.py` (constant `VOICE`); fallback edge-tts `en-US-AndrewMultilingualNeural`, documented if used.
- Subtitles: English + Chinese burned in and as `.srt` (`out/seventeen.en.srt`, `.zh.srt`, `.en-zh.srt`), per `docs/production/subtitles.md`; never over pattern details being explained.
- Loudness −16 LUFS integrated, −1.5 dBTP true peak.
- Closing line spoken and subtitled: "This video was created by Uio and Claude. Thanks for watching!"
- Every pattern generated from its group's operations (table in Task 1); both names (IUC, Conway) shown.
- No Escher artworks. Alhambra presented as contested. Pólya plates' EU status recorded in CREDITS.md and flagged before delivery.
- Commons: thumbnail widths only (3840/1920/1280/960/500), ~1 file/min, back off on 429.
- Git: no media, local paths, emails; `build/`, `out/`, covers ignored. `npm run check` before each commit. Commit on branch `uio-codex-2026-12-09`; do not push.
- Existing films untouched.

## Review Focus

1. **p3m1 vs p31m swapped** — the classic error; in p3m1 every 3-fold centre lies on a mirror, in p31m one class does not. Test in Task 1.
2. **Symbol pronunciation** — Kokoro reading "p4g", "*442", "2cos(2π/n)", "Fedorov", "Schattschneider", "Haüy" wrongly; each line has a `read` spoken form. Test in Task 2.
3. **Manim clip drifts from narration** — a clip longer/shorter than its shot by >1 frame. Test in Task 4.
4. **Chinese glyphs missing** (e.g. 镜, 滑, 晶, 准) in the subtitle font. Test in Task 7.
5. **Subtitles covering the explained detail** — patterns and diagrams keep the bottom 18% of frame as a caption-safe band. Test in Task 7 (layout check on keyframes).

---

### Task 1: Folder scaffold and the 17 groups

**Files:**
- Create: `wallpaper-groups-video/groups.py`, `wallpaper-groups-video/style.py`, `wallpaper-groups-video/requirements.txt`, `wallpaper-groups-video/.gitignore`, `wallpaper-groups-video/tests/test_groups.py`

**Interfaces:**
- Produces: `groups.GROUPS: dict[str, Group]` in order p1…p6m; `Group = namedtuple(iuc, conway, lattice, ops, rot_order)`; `ops` is a list of `(A: 2×2 int ndarray, t: 2-vector)` in fractional coordinates; `groups.BASIS[lattice] -> 2×2 float ndarray` (columns are lattice vectors); `groups.apply(op, xy_frac)`; `groups.elements(name) -> dict` with keys `rotations: list[(xy_frac, n)]`, `mirrors: list[(p, dir)]`, `glides: list[(p, dir)]` inside one unit cell; `groups.orbifold_cost(conway: str) -> Fraction`.
- Produces: `style.PALETTE` (dict of named RGB hex), `style.FONT_EN`, `style.FONT_ZH` (paths), `style.SAFE_BOTTOM = 0.18`.

- [ ] **Step 1: Write failing tests** in `tests/test_groups.py`:
  - `test_seventeen`: `len(GROUPS) == 17` and conway symbols exactly `{"p1":"o","p2":"2222","pm":"**","pg":"××","cm":"*×","pmm":"*2222","pmg":"22*","pgg":"22×","cmm":"2*22","p4":"442","p4m":"*442","p4g":"4*2","p3":"333","p3m1":"*333","p31m":"3*3","p6":"632","p6m":"*632"}`.
  - `test_closed`: for each group, composing any two ops gives an op in the list modulo integer translations.
  - `test_isometry`: each `A` is orthogonal in the Cartesian metric of `BASIS[lattice]`.
  - `test_costs`: `orbifold_cost(c) == 2` for all 17; and `orbifold_cost("55") != 2` style sanity: `orbifold_cost("5555")` exists but 5-fold is rejected by `crystallographic(5) is False`, `crystallographic(n)` True only for 1,2,3,4,6.
  - `test_enumeration`: `enumerate_signatures()` (all orbifold signatures with cost exactly 2 using rotation orders ≤ 6 and the allowed features) returns exactly the 17 symbols.
  - `test_p3m1_vs_p31m`: every 3-fold centre of p3m1 lies on a mirror; p31m has a 3-fold centre on no mirror.
  - `test_rot_order`: `rot_order` is 1,2,1,1,1,2,2,2,2,4,4,4,3,3,3,6,6 in table order.
- [ ] **Step 2:** `python -m pytest wallpaper-groups-video/tests/test_groups.py -q` → FAIL (module missing).
- [ ] **Step 3: Implement `groups.py`.** Port the operations from `algebra-video/web/gl.js` (`WALLPAPER.G`, ITA Vol. A, hexagonal axes at 120°). Costs: `o`=2, `×`=1, `*`=1, gyration n before `*` = (n−1)/n, corner n after `*` = (n−1)/(2n). `elements()` derives rotation centres, mirrors and glides from ops (fixed points; reflections with translation component along the axis = glides), reduced to one unit cell, duplicates removed. `style.py`: palette (deep indigo background `#0d1024`, gold `#e8b54a`, teal `#3cc6c0`, rose `#e26d7d`, ivory `#f3ead8`), fonts (Source Serif 4 / Source Han Serif SC, downloaded by Task 6's `assets.py` into `build/fonts`).
- [ ] **Step 4:** Re-run tests → PASS.
- [ ] **Step 5:** `.gitignore` has `build/ out/ *.jpg __pycache__/ media/`; `requirements.txt` lists `numpy scipy Pillow moderngl manim>=0.19 kokoro>=0.9 soundfile stable-ts pytest fonttools`. Commit: `git add -- wallpaper-groups-video && git commit -m "Start The Seventeen with the 17 wallpaper groups and their tests"`.

### Task 2: Script

**Files:** Create `wallpaper-groups-video/script.py`, `wallpaper-groups-video/tests/test_script.py`

**Interfaces:**
- Produces: `LINES: list[dict]` each `{key, en, zh, read, gap}` (`en`/`zh` captions split by `|` into caption chunks, same count; `read` spoken text with the same `|` splits); `CHAPTERS: list[(line_index, key, en_title, zh_title)]` with keys `open, moves, lattice, five, seventeen, why17, spot, close`; `KEYS: dict[str,int]`.

- [ ] **Step 1: Write failing tests:** keys unique; every line has same number of `|` parts in `en`, `zh`, `read`; 8 chapters in the spec order; every name in `GROUPS` appears in some `en`; `read` contains none of `* × π ²` and no IUC symbol written as `p4g`-style tokens (regex `\bp\d?[mg0-9]+\b` absent from `read`); last line's `en` is exactly the closing credit sentence; total words of `read` between 2,900 and 3,500 (≈ 22 min at ~150 wpm).
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Write the narration following the spec's chapter table and its history points (Owen Jones 1856; Jordan 1868; Klein 1872; Haüy; Bravais 1848; Kepler 1619; Penrose 1974; Shechtman 1982/Nobel 2011; Darb-i Imam 1453, Lu & Steinhardt 2007; Fedorov 1891, Schoenflies; Pólya 1924; Escher's brother and notebooks 1941–42, works not shown; Thurston, Conway; Schattschneider 1978; Alhambra claims vs Grünbaum 2006; von Laue 1912). Chapter IV: one line block per group, ~20–25 s each. Spoken forms, e.g. "p4g" → "p four g", "*442" → "star four four two", "Haüy" → "Ah-oo-ee". Chinese captions: natural modern Chinese, standard terms (平移, 旋转, 反射, 滑移反射, 晶格, 晶体学限制, 壁纸群, 轨形).
- [ ] **Step 4:** Run → PASS. Also write a fact table at the top of `CREDITS.md` draft (Task 9 finishes it) with a source for each dated claim.
- [ ] **Step 5:** Commit.

### Task 3: Voice and timeline

**Files:** Create `voice.py`, `timeline.py`, `tests/test_timeline.py`

**Interfaces:**
- Consumes: `script.LINES, CHAPTERS, KEYS`.
- Produces: `voice.VOICE` (Kokoro voice id, American male, chosen by listening among `am_*` voices; fixed), `voice.SR = 48000`, `voice.load(line) -> (np.float32 array, trim_s)`, `voice.breaks(line) -> list[float]`; `timeline.FPS=30`, `CUES, LENGTH, BREAKS, STARTS, TOTAL`, `when(spot, shift=0.0) -> float` with the same spot grammar as `scifi-video/timeline.py` (`"key"`, `"key|1"`, `"key>"`, `"#chapter"`), `captions(lang) -> list[(start, end, text)]`; `python timeline.py` writes `build/timeline.json` `{cues, length, starts, total, shots}`.

- [ ] **Step 1: Write failing tests** (using a fixture of fake durations, not real speech): cues strictly increase; every caption ≥ 1.0 s and ≤ 7 s; no two captions overlap; `when("#seventeen") < when(first group key)`; `TOTAL` equals last cue + length + closing tail, rounded to a frame.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** `voice.py`: Kokoro `KPipeline(lang_code="a")`, speed 0.95, one WAV per line cached by SHA1 of `VOICE + read`, resampled 24k→48k; word times from Kokoro's token timestamps (`result.tokens[*].start_ts`); if a line has none, align with `stable_whisper.load_model("base").align(audio, text, language="en")`. Trim/fade like `scifi-video/voice.py:load`. `timeline.py`: structure of `scifi-video/timeline.py` with `HUSH = {"open": 6, "close": 2, others 4.5}`.
- [ ] **Step 4:** `python -m pytest ... -q` → PASS; then `python voice.py && python timeline.py` → prints line count and total ≈ 1,250–1,400 s. Listen to 5 lines with hard terms; fix `read` where wrong.
- [ ] **Step 5:** Commit (code only; `build/` ignored).

### Task 4: Manim scenes for the reasoning chapters

**Files:** Create `manim_scenes/common.py`, `manim_scenes/moves.py`, `manim_scenes/lattice.py`, `manim_scenes/five.py`, `manim_scenes/why17.py`, `manim_scenes/spot.py`, `render_manim.py`, `tests/test_manim.py`

**Interfaces:**
- Consumes: `build/timeline.json`, `style.PALETTE`, `groups` (for exact geometry, enumeration, costs).
- Produces: `render_manim.py [scene ...]` writes `build/shots/<shot>.mov` (ProRes 4444 or PNG-in-MOV, alpha not needed) at 1920×1080/30 fps, one per shot listed in `SHOTS: dict[shot_id, (scene_module, SceneClass, start_spot, end_spot)]`; each scene class reads its beat times from `common.beats(shot_id) -> dict[str, float]` (seconds from shot start).

- [ ] **Step 1: Failing test:** for each rendered clip, `ffprobe` duration × 30 equals `round((when(end)-when(start))*30)` frames exactly; a test that `common.beats` returns times inside the shot.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Implement scenes (calm, dark-background, gold/teal strokes; formulas via `MathTex`):
  - `moves`: four isometries acting on an asymmetric flag motif; three-point argument; two reflections = rotation/translation.
  - `lattice`: lattice vectors, unit cell, the five Bravais lattices morphing into each other.
  - `five`: shortest-vector argument for n=5 and n≥7 (picture); rotation matrix and `2\cos(2\pi/n)\in\mathbb Z` → n ∈ {1,2,3,4,6}.
  - `why17`: cost table, a "budget of 2" bar filling, then all 17 signatures appear from `groups.enumerate_signatures()`.
  - `spot`: Schattschneider flowchart animated (highest rotation → mirrors → glides / mirror-centre positions).
  Each scene pads with `self.wait()` so its length equals the shot exactly (last wait = remainder rounded to frames). Render with `manim render -r 1920,1080 --fps 30 --format mov`.
- [ ] **Step 4:** Install MiKTeX (`winget install MiKTeX.MiKTeX`) and `pip install manim`; run `python render_manim.py` then pytest → PASS. Inspect 3 frames per scene.
- [ ] **Step 5:** Commit.

### Task 5: ModernGL pattern renderer

**Files:** Create `patterns.py`, `motifs.py`, `tests/test_patterns.py`

**Interfaces:**
- Consumes: `groups.GROUPS, BASIS, elements`, `style.PALETTE`.
- Produces: `patterns.Renderer(w=1920, h=1080)` with `frame(group: str, motif: str, t: float, *, grow: float, scale: float, offset: (x,y), overlay: float, hue: float) -> np.uint8[h,w,3]`, where `grow ∈[0,1]` reveals orbit copies from the central motif outward, `overlay ∈[0,1]` fades in rotation-centre glyphs (○△□⬡ ellipse/triangle/square/hexagon), solid mirror lines and dashed glide lines; `Renderer.penrose(t, ...)` and `Renderer.girih(t, ...)` for chapter III; `motifs.MOTIFS: dict[str, signed-distance GLSL snippet]`, 17 original asymmetric interlocking motifs (birds, leaves, fish, lizards-style silhouettes — none traced from Escher).

- [ ] **Step 1: Failing tests:**
  - `test_invariance`: for each group with `grow=1, overlay=0`, render at 512×512 in pattern space; for each op, resample the image through the op (Cartesian) and assert mean absolute difference < 2/255 over the central 60%.
  - `test_not_more_symmetric`: for each group, a symmetry from a strictly larger group (e.g. p4's 4-fold for p2; a mirror for p6) makes the difference > 20/255 — catches symmetric motifs.
  - `test_overlay_positions`: overlay glyph pixels coincide (±2 px) with `elements()` positions transformed to screen.
  - `test_safe_band`: with default framing, no overlay glyph centre lies in the bottom `SAFE_BOTTOM` of the frame.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Fragment shader: map pixel → fractional coords, reduce to unit cell, evaluate motif SDF in each op's preimage, colour by op index with jewel shading (soft glow, thin gold rim). Growth: copies sorted by distance from origin, revealed by `grow`. Penrose: P3 rhombs by de Bruijn pentagrid; girih: five tile types on the Darb-i Imam decagonal layout (reference image in Task 6).
- [ ] **Step 4:** Run → PASS. `python patterns.py --sheet build/sheet.png` renders all 17 in a 6×3 sheet with labels; inspect it.
- [ ] **Step 5:** Commit.

### Task 6: Archive assets and credits list

**Files:** Create `assets.py`, `assets.json`, `credits.py`

**Interfaces:**
- Produces: `assets.json` list of `{id, url, page, author, date, licence, width}`; `python assets.py` downloads to `build/assets/<id>.<ext>` and fonts to `build/fonts/`; `credits.py` writes the source table section of `CREDITS.md` from `assets.json`.

- [ ] **Step 1:** Collect items: Owen Jones plates (Egyptian, Roman, Moresque, Chinese), Haüy's crystal figures, Bravais 1848 plate, Kepler *Harmonices Mundi* tilings, Fedorov portrait, Pólya 1924 plate page, portraits (Jordan, Klein, Bravais, Kepler, Pólya, Conway, Thurston, Shechtman, Schattschneider if free), Alhambra and Darb-i Imam photographs, von Laue diffraction photo, one free real-world photo per group (17) and 5 quiz photos. Record licence for each; reject anything not public domain or free-licensed; mark Pólya plates "PD-US; EU until ~2055".
- [ ] **Step 2:** `python assets.py` respecting Commons limits (thumb widths, 60 s between files, back-off on 429). Verify: every id has a file and `width ≥ 1280` (except portraits ≥ 500).
- [ ] **Step 3:** `python credits.py` → `CREDITS.md` table; check no file lacks a licence.
- [ ] **Step 4:** Commit `assets.json`, scripts, `CREDITS.md`.

### Task 7: Shots and picture assembly

**Files:** Create `shots.py`, `film.py`, `subtitles.py`, `tests/test_film.py`

**Interfaces:**
- Consumes: timeline, `render_manim` clips, `patterns.Renderer`, archive assets, fonts.
- Produces: `shots.SHOTS: list[Shot(start_spot, end_spot, kind in {"manim","pattern","archive","title"}, params)]` covering 0…TOTAL with no gaps; `film.py` renders `build/picture.mp4` (FFmpeg pipe, rawvideo → libx264 CRF 12, yuv420p, BT.709 tags) and `python film.py covers` writes both covers; `subtitles.draw(img, t)` burns two-line captions (English above, Chinese below) inside the bottom band.

- [ ] **Step 1: Failing tests:** shots cover the timeline without gaps/overlaps; every group key's shot is `kind="pattern"` with that group; `test_font_coverage`: every character in all `zh` and `en` captions has a glyph in `FONT_ZH`/`FONT_EN` (fontTools cmap); caption box never exceeds `SAFE_BOTTOM` band at width 1920 for the longest caption (wrap ≤ 2 lines per language).
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Implement. Archive shots: slow Ken Burns (≤ 6% zoom over the shot), date label top-left in ivory. Pattern shots for chapter IV: motif appears → grows (≈8 s) → overlay fades in with both names → crossfade to the real example with the same group's overlay drawn by hand coordinates in `shots.py`. Crossfades 0.5 s. Chapter cards: title EN/ZH over a slowly rotating p6m field.
- [ ] **Step 4:** Run tests → PASS; `python film.py` → `build/picture.mp4`; extract frames at each chapter start +3 s and at 10 group midpoints; inspect.
- [ ] **Step 5:** Commit.

### Task 8: Score and mix

**Files:** Create `score.py`

**Interfaces:**
- Consumes: timeline, voice audio.
- Produces: `out/mix.wav` 48 kHz stereo, length = `TOTAL`.

- [ ] **Step 1:** Synthesize score in numpy: a theme whose phrases are transformed by symmetry (transposition = translation, inversion = mirror, retrograde = glide-like), lighter under narration (−18 dB ducking under speech), chapter swells on `STARTS`; soft chime/whoosh cues for each operation in chapter I and each group reveal in chapter IV.
- [ ] **Step 2:** Mix voice + music; normalize with FFmpeg `loudnorm` two-pass to −16 LUFS / −1.5 dBTP.
- [ ] **Step 3:** Verify: `ffmpeg -i out/mix.wav -af ebur128=peak=true -f null -` reports I = −16 ± 0.5 LUFS and true peak ≤ −1.5 dBTP; duration equals `TOTAL` ± 1 frame.
- [ ] **Step 4:** Commit.

### Task 9: Build, export, covers, verification, docs

**Files:** Create `build.py`, `build.ps1`, `build.sh`, `clean.py`, `clean.ps1`, `clean.sh`, `verify.py`, `README.md`, finish `CREDITS.md`; Modify root `README.md`, `AGENTS.md`

- [ ] **Step 1:** `build.py` steps `assets, voice, manim, sound, picture, covers, export, verify` modelled on `scifi-video/build.py`; export as there with names `out/The-Seventeen.mp4` / `_compressed.mp4`, metadata title "The Seventeen: The Wallpaper Groups". `clean.py` removes `out/`, `build/shots`, `build/picture.mp4`, `media/`, keeps `build/assets`, `build/voice`, `build/fonts`.
- [ ] **Step 2:** `verify.py` checks: streams 1920×1080, 30 fps, H.264 + AAC, durations equal ±1 frame, loudness as Task 8, no black frames > 0.5 s outside fades (`blackdetect`), no frozen frames > 8 s (`freezedetect`) except planned holds, covers 4:4:4 via the export guidance, compressed copy checked per `docs/production/export-and-covers.md#compressed-copy`.
- [ ] **Step 3:** Root README and AGENTS.md: add row 43 (`wallpaper-groups-video`, The Seventeen · 十七种对称, status `In progress`) and the `### The Seventeen` summary. Film README: intro, chapters, accuracy notes (operations from ITA; p3m1/p31m check; enumeration), prerequisites (Python, FFmpeg, MiKTeX, Kokoro model download ~330 MB, CPU-only OK), Windows tested / macOS-Linux untested, one-command build. `npm run check` → no errors. Commit.
- [ ] **Step 4:** Full build `./build.ps1`; `python verify.py` → all pass. Watch the master end to end (sampled frames every 10 s plus listening at chapter starts and every group); fix defects and rebuild.
- [ ] **Step 5:** Set status `Finished` in both tables, fill in length; `npm run check --covers` passes; commit. Report Pólya EU terms and any other limiting terms to the user before delivery.
