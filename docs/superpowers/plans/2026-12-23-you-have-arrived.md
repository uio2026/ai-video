# You Have Arrived · 您已到达 (film 79): production plan

**Goal:** a sci-fi animated short of six to seven minutes about the man a teleporter leaves behind.
**Design:** [you-have-arrived-design](../specs/2026-12-23-you-have-arrived-design.md). Folder `you-have-arrived-video`. Made in one session, without subagents.
**Order:** `cars-video` is still rendering. Until its row reads `Finished`: only writing, downloads and single test frames here. No edits outside this folder and these two files.

## Architecture

| File | Does |
|---|---|
| `script.py` | dialogue in English and Chinese, the speaker, how the line is said, and the pause before it |
| `voice.py` | designs the voices, records takes, picks one by recogniser and voice likeness; writes `build/voice/` |
| `timeline.py` | shots and cues in seconds, from the recorded lines; read by picture, sound and subtitles |
| `shapes.py` | modelling: solids from distance fields, lathes, bevelled boxes, tubes, lettering |
| `engine.py`, `shaders/` | renderer: shape and shadow passes, floor reflection, ink, hatching, colour, glow |
| `cast.py` | people: bodies on curves, hands, drawn faces, lip movement, walks |
| `sets.py` | the hall, the staff room, the Moon room, the beach, the ferry, props |
| `shots.py` | one function for each shot: camera, light and acting |
| `howto.py` | the company film, drawn flat |
| `score.py` | music, effects, voices in their rooms, mix |
| `film.py`, `covers.py` | rendering in parts, captions, join; the covers |
| `verify.py`, `build.py`, `clean.py` | checks, build, cleanup |

## Tasks

- [ ] 1 Script in both languages, equal phrases
- [ ] 2 Renderer: one solid with ink, shadow and hatching looks drawn, not computed
- [ ] 3 Otis: model sheet with front, side and six expressions. Done when he is likeable in all of them
- [ ] 4 Maud, Mina, the lobster and the rest of the staff
- [ ] 5 Sets, each with an establishing frame
- [ ] 6 Voices: every line read back correctly by a recogniser, one speaker sounds like one person
- [ ] 7 All shots as stills at their real times, then as a rough film with sound; fix timing there
- [ ] 8 Music, effects, mix at -16 LUFS, true peak under -1 dB, every word clear
- [ ] 9 Render, join without a second encode, subtitles, covers
- [ ] 10 `verify.py`: frame count, no black or frozen stretch that isn't meant, sound where the picture says, glyphs, SSIM at least 0.98, covers 4:4:4. Then watch all of it in frames and read a transcript of the mix against the script
- [ ] 11 README, CREDITS, translation, root row 79 once row 78 is finished, `npm run check`, commit

## What could go wrong for a viewer

- They don't follow why Otis is still here: the company film says it in four pictures, and lamp two is seen to fail
- They miss that Maud took the lamp out: the ladder in the first scene, the warm lamp in the drawer, and her answer
- They ask why he doesn't go again, or go home: both are asked and answered
- Two men who look the same: the one from the Moon has a paper hat, the one who stayed has a uniform jacket
- Voices that don't act: dry lines suit Maud and the booth; Otis gets the most takes
- A joke that only works in English: "receipt" is 存根, the stub that stays; "it takes me" is 去的是我
- Captions over faces: the lower fifth stays free of eyes, mouths and props that matter
