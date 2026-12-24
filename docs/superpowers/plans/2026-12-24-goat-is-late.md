# The Goat Is Late · 羊来晚了: production plan

> **For agentic workers:** made inline in one session with superpowers:executing-plans, without subagents. Steps use checkboxes for tracking.

**Goal:** a wordless short of about two and a half minutes in which the viewer laughs at a goat, and then finds it beautiful.

**Architecture:** Skia draws every paper figure anew for each frame as a flat sheet (where there is paper, how far it stands off the glass, where it is creased). A shader looks at those sheets through a real camera: window frame, frosted glass, curled paper, its shadows, and the night behind. A second shader draws the snowy hill and throws the light of the lantern through the same sheets onto it.

**Tech stack:** Python 3.10, Skia, ModernGL (OpenGL 4.3), NumPy, SciPy, OpenCV, Pillow, SoundFile, tinysoundfont, FFmpeg.

**Spec:** [twelve more films](../specs/2026-12-23-twelve-more-films-design.md#1--the-goat-is-late), method and constraints in [ten films](../specs/2026-12-22-ten-films-design.md#how-each-film-is-made). Approved by the user on 2026-12-24: "Approve, start the Goat".

## Global constraints

- Folder `goat-is-late-video`, output `out/The-Goat-Is-Late.mp4`, 1920×1080, 30 fps, H.264 CRF 19–20, one encode, no master
- No speech and no captions. The only words are the title, the 福 on the window and the closing credit
- Covers `cover.jpg` 1920×1080 and `cover-vertical.jpg` 1080×1920, JPEG 4:4:4
- Free tools only. No media, local paths or e-mail addresses in Git. Commit locally, don't push
- 羊 is goat, sheep or ram: the film shows a goat and leaves it at that
- Ready before 6 February 2027

## The story, on a beat of 120 a minute

The window has five panes by three. The middle three are one wide pane. The twelve around it are the zodiac, clockwise from the Rat at the top, so the Horse stands at the bottom and the Goat's place is to its left. On each stroke of midnight the next pane lights up, beginning after the Goat: Monkey 1, Rooster 2, and so on round to the Horse 11 and the Goat 12. That is the clock.

| Shot | Time | What happens |
|---|---|---|
| `roll` | 0:00–0:14 | Crunching in the dark. The camera passes the Rat to the Horse, each answering the drum. Then a goat-shaped patch where no frost grew, and hoofprints |
| `title` | 0:14–0:26 | The whole window. All look at the gap. The title unfolds in the middle: The Goat Is Late · 羊来晚了. Behind everybody's back the Goat eats "Is L" and 晚, which leaves *The Goat ate* · 羊来了, "the Goat is here" |
| `strike` | 0:26–0:34 | Strokes 1 and 2. The light reaches the Monkey, then the Rooster, who finds out about its tail. The lantern burns lower |
| `standins` | 0:34–0:50 | The Ox has horns. The Dragon has horns and a beard, and far too much of everything else. The Pig has a beard on a string. Strokes 3 to 5 |
| `gallop` | 0:50–1:04 | The Horse searches from window to window, and gallops straight past the Goat, which stands still like a decoration. Strokes 6 and 7 |
| `eater` | 1:04–1:20 | The Goat eats a butterfly and gets a butterfly-shaped hole; then a fish, a firework, 福. Stroke 8 |
| `found` | 1:20–1:30 | The Horse arrives. The Goat, caught with a spark in its mouth, slowly sucks it in. Stroke 9 |
| `home` | 1:30–1:40 | Back at full speed, with the Goat standing on the Horse's back. Strokes 10 and 11 |
| `hand` | 1:40–1:54 | The Goat fits its gap, and is in tatters. Silence. The lantern is an ember. The Horse hands it over |
| `light` | 1:54–2:18 | Stroke 12. Light goes through the holes, and the camera goes with it, through the butterfly and out over the snow: twelve animals as large as the hill, and everything the Goat ate, in light. The Rooster gets its tail back |
| `morning` | 2:18–2:36 | Day. A bite is missing from the lantern. The Monkey, who is next, nails down its peach. Credit. Then bites come out of the picture itself, until it is gone |

Outside there is no moon: on the last night of a lunar year there can't be one.

## Files

| File | Does |
|---|---|
| `timing.py` | shots, strokes, bites and every other moment, in seconds; picture and sound both read it |
| `paper.py` | scissors: smooth outlines, saw-teeth, crescents, blossoms, spirals, folds, bites |
| `zodiac.py` | the twelve animals with joints, the lantern, the decorations, the lettering |
| `lattice.py` | the four windows, and the frost that grows on them by a crystal-growth simulation |
| `window.py`, `glass.glsl`, `hill.glsl` | the renderer and its two shaders |
| `scenes.py` | one function for each shot |
| `score.py` | the tune, the percussion, paper noises, the glass between us and the band. Each picture that is eaten takes an instrument with it, and in the light they come back |
| `film.py`, `covers.py`, `assets.py`, `build.py`, `clean.py`, `verify.py` | the usual |

## Review focus: what is most likely to go wrong for a viewer

- They don't see that a place is empty, or whose: the gap has the Goat's outline and the Goat always has the same outline → checked in `verify.py story`
- They don't connect eating with holes: the first one is shown slowly, in close-up, with the same shape before and after → every eaten thing is a hole in the Goat in every later shot (`verify.py story`)
- They can't tell the animals apart, as all are red: each must be named correctly from its silhouette alone on the model sheet
- They lose the count: a stroke is heard within one frame of the pane lighting up → `verify.py strokes` measures it in the finished film
- They don't understand Chinese: the plot never depends on reading; 福 and 晚 are extras

## Tasks

- [x] **1 Timing.** `timing.py`: `SHOTS: list[tuple[str, float]]`, `STROKES: list[float]` (12), `EATEN: dict[str, float]` (thing → moment it is swallowed), `RING: list[str]` (rat … pig, clockwise), `END`. `verify.py story` asserts: shots on whole beats; 12 strokes, increasing, the k-th for `RING[(7 + k) % 12]` (k from 1); every `EATEN` moment before the last stroke
- [x] **2 Scissors and one animal.** `paper.py`, and the Goat in `zodiac.py`: `goat(b, x, y, k, pose, eaten: set[str])`. Done when the Goat is likeable standing, chewing, running, caught and proud, on `build/check/goat.jpg`
- [x] **3 The look.** `window.py`: `Stage.draw(state) -> uint8 array`; frost, glass, frame, curl, shadow, lantern. One finished test shot of Horse, lantern and gap. Done when it reads as paper on a frosted window and not as flat vector art
- [x] **4 The other animals and the decorations.** Model sheet `build/check/zodiac.jpg`, in colour and as silhouettes
- [x] **5 Moving storyboard with sound.** All shots at half size with drum, gong and bites in place. Watch it, and fix story and timing here, before finish
- [x] **6 The hill.** Light through the sheets onto snow, with beams in the falling snow; the flight through the hole
- [x] **7 Shots.** Every scene to finish, checked on contact sheets at the real times
- [x] **8 Sound.** Gongs and cymbals from the Beijing Opera Percussion Instrument Dataset (CC BY 4.0), tune and paper from code. The band is heard through glass until the camera goes through it. −16 LUFS ±1.5, peak under −1 dB
- [x] **9 Export and covers.** `film.py render`, `build.py export`, `covers.py`
- [x] **10 Checks.** `python verify.py` passes: story, strokes (sound against picture, at most one frame apart), streams, no frozen stretch, loudness, SSIM of at least .97 against frames drawn again, covers. Then watch the finished film in dense frames
- [x] **11 Papers.** README with goal, `CREDITS.md`, scripts for Windows and macOS/Linux, row 80 and summary in the root README, progress table in the design, `npm run check` without errors, local commit
