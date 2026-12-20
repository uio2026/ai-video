# Design: The Seventeen · 十七种对称 (film No. 43, `wallpaper-groups-video`)

Date: 2026-12-20. Status: approved approach (hybrid C); content approved in conversation.

## Intent

An educational film, about 22 minutes, that introduces the 17 two-dimensional
symmetry groups (wallpaper groups, plane crystallographic groups) to curious
viewers with school mathematics. By the end a viewer can:

1. name the symmetry group of a real repeating pattern, and
2. explain *why* there are exactly 17, including why rotations are limited to
   2, 3, 4 and 6-fold.

History runs through the whole film as a thread: each idea arrives with the
people and objects behind it.

It is also the first film to use the new open-source toolset (Manim, Kokoro,
WhisperX) alongside the house ModernGL approach. Earlier films are not changed.

## Goals

- Full treatment: isometries, lattices, the crystallographic restriction, all 17
  groups one by one, Conway's orbifold "magic theorem" counting argument, and a
  recognition method.
- Every pattern on screen is mathematically exact: generated from the group's
  symmetry operations, with rotation centres, mirrors and glide axes overlaid
  correctly.
- Every historical claim is sourced in `CREDITS.md`; contested claims (the
  Alhambra) are presented as contested.
- Polished, distinctive look: crisp explainer chapters and rich, jewel-like
  tilework.

## Non-goals

- Frieze groups (7), 3D space groups (230) beyond a closing mention, colour
  (antisymmetry) groups, hyperbolic/spherical tilings beyond a passing image.
- Formal group-theory prerequisites (cosets, extensions). Equations appear only
  where they carry an argument (2cos(2π/n) ∈ ℤ; the cost sum = 2).
- Changing any existing film or the shared house engines.

## Anti-goals (failure even if it renders)

- Any group drawn or labelled wrongly, or a symmetry element misplaced.
- Showing M.C. Escher's artworks (copyright, M.C. Escher Company) without a licence.
- Stating "all 17 groups are in the Alhambra" as fact.
- A slideshow: archive images without motion or explanation.
- Narration and visuals out of sync, or subtitles covering pattern details.

## Audience, language, voice

- General audience with school maths. English narration, bilingual English-Chinese
  burned-in subtitles plus `.srt` files (per `docs/production/subtitles.md`).
- Narrator: **male** (coin flip on 2026-12-20). Voice: **Kokoro** (Apache-2.0
  weights), an American English male voice (builder picks among Kokoro's male
  voices by listening; keep it fixed on rebuilds). Fallback if Kokoro is
  unusable: edge-tts male voice, recorded in README and CREDITS.
- Closing credit line, spoken and subtitled: "This video was created by Uio and
  Claude. Thanks for watching!"

## Content (chapters, approximate times)

| ~Time | Chapter | Content and history |
|---|---|---|
| 0:00 | Opening | Patterns older than writing: Egyptian ceilings, Roman mosaics, Chinese lattice windows, Islamic tilework; Owen Jones, *The Grammar of Ornament* (1856). "Every one of them is one of only 17 kinds." Title. |
| 1:45 | I · Moves that change nothing | The four isometries of the plane: translation, rotation, reflection, glide reflection; why there are no others (an isometry is fixed by three points; composition of reflections). Artisans used them by eye; Jordan (1868) and Klein's Erlangen Program (1872) made symmetry a group of motions. Group = the set of moves that leave a pattern unchanged. |
| 4:30 | II · The lattice | Translations form a lattice. Haüy's cleaved calcite and "integrant molecules" (1780s–1801). Bravais (1848): 5 plane lattices (oblique, rectangular, centred rectangular, square, hexagonal), 14 in space. Unit cell. |
| 6:15 | III · Why never five | Kepler, *Harmonices Mundi* (1619), and his pentagon attempts. The crystallographic restriction, shown two ways: shortest-vector argument (picture) and the trace 2cos(2π/n) must be an integer (one equation). Then the exception that isn't periodic: Penrose tiles (1974), Shechtman's quasicrystal (1982; Nobel 2011), the Darb-i Imam shrine, Isfahan (1453) and Lu & Steinhardt (2007). |
| 9:30 | IV · The seventeen | Each group in turn, grouped by highest rotation order (1, 2, 4, 3, 6): one motif grows into the full pattern, the symmetry elements are overlaid in standard notation, both names shown (IUC short symbol and Conway orbifold symbol), then one real-world example. Fedorov (1891) proves there are exactly 17; the same year Fedorov and Schoenflies complete the 230 space groups. |
| 16:00 | V · Why exactly 17 | Pólya (1924) and his 17 plates; Escher's brother sends him the paper, Escher's notebooks (1941–42) — story told, his works not shown. Thurston's orbifolds; Conway's notation. The "magic theorem": costs (o = 2, × = 1, * = 1, gyration n = (n−1)/n, corner n = (n−1)/2n) must sum to exactly 2; enumerate every solution → 17. |
| 19:00 | VI · Spot the group | Schattschneider's recognition flowchart (1978) animated; quiz of 4–5 real photos with a pause before each answer. The Alhambra question: claims of all 17 vs Grünbaum (2006) and others; presented as a real disagreement. |
| 20:45 | Closing | Von Laue (1912): X-ray diffraction shows lattices inside crystals. From walls to the 230 space groups. Credits line. |

The 17 groups and their orbifold symbols (reference for the builder):
p1 o · p2 2222 · pm ** · pg ×× · cm *× · pmm *2222 · pmg 22* · pgg 22× ·
cmm 2*22 · p4 442 · p4m *442 · p4g 4*2 · p3 333 · p3m1 *333 · p31m 3*3 ·
p6 632 · p6m *632.

## Visual design

- **Reasoning chapters (I, II, III proof, V, VI flowchart): Manim Community.**
  Clean, dark-background explainer style; motion that shows transformations
  happening. Formulas via LaTeX.
- **Pattern scenes (opening montage, IV, Penrose/girih, closing): ModernGL
  shaders** in Python. Each group's pattern is computed from its symmetry
  operations (coset representatives, *International Tables for
  Crystallography*), dense and glowing, with animated growth from one motif.
  The 17 motifs are original, Escher-inspired interlocking or asymmetric shapes
  (an asymmetric motif is required so the symmetry is exactly the group's).
- **History:** public-domain archive images (Owen Jones plates, Kepler 1619,
  Haüy, Bravais, Fedorov, Pólya 1924 plates, portraits, Alhambra and Isfahan
  photographs under free licences) with slow camera moves and labelled dates.
- One colour palette and type system across both renderers so Manim and shader
  scenes read as one film. Chinese and English fonts with verified coverage.
- 1920×1080, 30 fps. Covers `cover.jpg` and `cover-vertical.jpg` per
  `docs/production/export-and-covers.md`.

## Sound

- Kokoro narration, sentence by sentence; WhisperX (or stable-ts) word timings
  drive visual cues and subtitles.
- Original score synthesized in Python (house practice), restrained under the
  narration; small sound cues for each symmetry operation. Loudness −16 LUFS,
  −1.5 dBTP like earlier films.

## Pipeline (how the pieces fit)

1. `script.py`: narration text with cue markers, English and Chinese.
2. `voice.py`: Kokoro TTS → WAV per line; alignment → word timestamps.
3. `timeline.py`: from the timings, the start/end of every shot and cue.
4. Manim scenes rendered per shot to fixed durations taken from the timeline;
   ModernGL shots rendered frame by frame; archive shots composed in Python.
5. FFmpeg joins shots, subtitles, music → master MP4; compressed copy encoded
   from the master.
6. `verify.py`: technical probes plus frame checks (including a check that
   each wallpaper panel is invariant under its group's operations).

Build and clean scripts for Windows (`.ps1`) and macOS/Linux (`.sh`); cleanup
protects downloaded originals.

## Constraints

- Public repo: no media, credentials, local paths or emails in Git. Code MIT,
  film content CC BY-NC 4.0; third-party terms recorded in `CREDITS.md`.
- Commons downloads: thumbnail widths only (3840/1920/1280/960/500), ~1 file per
  minute, back off on 429.
- No NVIDIA GPU on the build PC: Kokoro and WhisperX run on CPU (slower but
  fine); no local AI video generation.
- New installs needed: Manim Community, a LaTeX distribution (MiKTeX or
  TinyTeX), Kokoro (+ PyTorch CPU), WhisperX or stable-ts. All free. Document
  them in the film README.
- Root README and AGENTS.md tables: add row 43, status In progress → Finished.
  `npm run check` before committing.

## Approaches considered

| Approach | Trade-off | Decision |
|---|---|---|
| A · All Manim | Clear, one style; but dense tilings are slow and sparse in Manim, history scenes look like slides | Rejected |
| B · House Python/ModernGL engine only | Proven and fastest; proofs and formulas hand-built; looks like earlier films | Rejected |
| C · Hybrid: Manim for reasoning, ModernGL for patterns, Kokoro + WhisperX for sound | Best tool per chapter, tries the new tools; two renderers to keep in sync, new installs | **Chosen by the user** |

## Decided by the user

- Fuller treatment, about 20 minutes (now ~22 with history).
- More history, woven through every chapter.
- Hybrid approach C.

## My calls (correctable)

- Folder `wallpaper-groups-video`; working title **The Seventeen · 十七种对称**.
- Both notations (IUC and Conway) for every group.
- Escher's story told, his works not shown; original Escher-style motifs instead.
- Alhambra presented as contested.
- Pólya's 1924 plates are public domain in the US but may be protected in the
  EU until about 2055 (Pólya died 1985). Record this in `CREDITS.md` and flag it
  before delivery; if it is a problem, redraw the 17 plates in code instead.
- Chapter IV gives roughly 20–25 s per group. If that feels rushed in the
  animatic, borrow time from other chapters rather than drop groups; total may
  stretch to ~23 min.
- Kokoro male voice; edge-tts as fallback.

## Left to the builder

- Exact narration wording, shot list and timings within the chapter plan.
- Choice of real-world example per group and of quiz photos (freely licensed).
- Motif designs, palette, typefaces, music themes.
- Manim/ModernGL integration details (render to video clips vs frame sequences).
