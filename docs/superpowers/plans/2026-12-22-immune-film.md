# A Very Small Cut · 一道小伤口: build plan (film 47)

**Goal:** a film of about 9 minutes after which a viewer can say what happens after a cut, in order, and why a vaccine works.

**Architecture:** the house pipeline. The script gives lines and captions; Kokoro speaks them and gives a time for every word; drawing functions, one for each shot, use those word times as cues; the score is written as notes and played by a sound font; FFmpeg joins everything.

**Tools:** Python 3.10, skia-python, Kokoro 0.9.4, tinysoundfont, SciPy, FFmpeg. Skia suits flat poster shapes and runs on the processor, so no graphics card is needed.

**Design:** [the batch plan](../specs/2026-12-22-six-films-design.md)

The user approved the batch plan and asked for the work to run by itself, so there is no separate review of this file.

## Rules for this film

- Folder `immune-video`; one compressed export, `out/A-Very-Small-Cut.mp4`, without a master.
- 1920×1080, 30 fps, about −16 LUFS, peaks under −1 dB.
- Narrator: female, Kokoro `af_bella`, fixed on rebuilds. `bf_emma` is already the voice of film 45.
- Flat shapes without outlines, in a small set of poster inks: navy, teal, cream, mustard, coral. It must not look like the inked cartoon of film 45.
- The germ is never named as a species. The film makes no claim about how fast it multiplies.
- No jokes in the autoimmune section. No medical advice.

## Facts and where they come from

| Claim in the film | Source |
|---|---|
| About 100 billion neutrophils a day, after about a week of maturing; how long they live is still debated | reviews on neutrophil kinetics (PMC10050134, *The Neutrophil Life Cycle* 2019) |
| Macrophages build up over the first two days and are needed for healing | Ellis, Lin and Tartar 2018 (PMC6244748) |
| Neutrophils can cast nets of their own DNA; whether they always die doing it is debated | reviews on extracellular traps (PMC4923183) |
| Roughly 1 to 100 in a million killer T cells fit a given target, helpers fewer; a dendritic cell meets at least 500 T cells an hour | Obst 2015 (PMC4633513); Bousso and Robey |
| Only a few in a hundred trainee T cells leave the thymus | *Nature Reviews Immunology* (nri1085); Chao 2005 |
| The first tailored response takes about 4 to 7 days; the second is faster and larger | *Immunobiology*, 5th edition (NBK27090, NBK27158) |
| A plasma cell makes hundreds to thousands of antibodies a second | StatPearls (NBK556082) |
| 32 survivors of the 1918 flu, aged 91 to 101, still had antibodies in 2008 | Yu and others 2008 (doi 10.1038/nature07231) |
| Allergy: antibodies of the IgE kind arm mast cells against harmless things | StatPearls (NBK560561) |
| After a win about nine in ten of the new T cells die; the rest stay as memory | reviews on contraction (PMC3552183, PMC2908916, PMC4212218) |
| Type 1 diabetes, multiple sclerosis and rheumatoid arthritis are autoimmune | NIH News in Health, 2022 |
| Adults are offered a tetanus booster every ten years (United States) | CDC |

## Files

| File | Responsibility | What others use |
|---|---|---|
| `script.py` | `SHOTS`, `SAY` | same shape as in film 45 |
| `voice.py` | speech and `build/timeline.json` | shots, lines, words, captions |
| `poster.py` | drawing engine: inks, shapes, type, paper print, newsreel wear, `Shot` with `cue(word, n)` and `line(i)` | everything drawn |
| `cells.py` | the cast: `redcell`, `platelet`, `mast`, `neutrophil`, `macrophage`, `dendritic`, `tcell`, `bcell`, `antibody`, `germ`, and the props `form`, `stamp`, `cabinet` | scenes |
| `scenes.py` | `SCENES: dict[id, fn(shot, u)]` | `film.py` |
| `film.py` | captions, transitions, `sheet`, `still`, `render` | build |
| `score.py` | march, effects, mix | build |
| `covers.py`, `build.py`, `assets.py`, `clean.py`, `verify.py`, `check_sound.py` | as in films 45 and 46 | |

## Steps

- [x] **1 Script.** English and Chinese have the same number of caption breaks in every line; about 1,250 English words. Check: a small script asserts equal ` | ` counts and unique shot ids.
- [x] **2 Look.** Draw the counter in the lymph node as the test shot. Check: a still at full size reads clearly and looks unlike film 45.
- [x] **3 Voice.** Record. It runs 7:33, a little under the 8 to 10 minutes planned, and stays that way instead of being padded. Check: at least 97% of the words recognised when transcribed.
- [x] **4 Picture.** Draw every shot. Check: contact sheets for all shots; every cue in the script has its event on screen; nothing important under the captions.
- [x] **5 Sound.** March, stamps, bells. Check: levels for each shot, and the transcript of the mix.
- [x] **6 Export.** Covers, one compressed video, `.srt` files. Check: `verify.py` passes.
- [x] **7 Papers.** README, `CREDITS.md`, scripts, root README row 47 and summary. Check: `npm run check` has no errors.
- [x] **8 Commit** after every step, with the progress table updated.

## Most likely to go wrong

- A viewer reads a cartoon cell as the wrong kind. Every cell gets a name badge at its first entrance, and keeps its colour and outline shape all through.
- The bureaucracy joke crowds out the biology. Each form must stand for a real step: alarm, sample, match, second signature, label, file.
- Captions cover the counter or the forms. Nothing essential goes below y = 880.
- The music fights the voice. The band drops while the narrator speaks and stops for the autoimmune section.
- The false ending makes people stop watching. The card stays up under three seconds before the interruption.
