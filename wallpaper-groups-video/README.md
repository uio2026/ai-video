# The Seventeen · 十七种对称

**Status: in progress.** This film is in production and does not build yet; the steps below will be completed when the pipeline is in place.

An introduction to the seventeen wallpaper groups, the only ways a pattern can repeat across a flat plane, for curious viewers with school mathematics. It is narrated in English by a male voice, with English and Chinese captions. History runs through it: Owen Jones's *Grammar of Ornament* (1856), Jordan and Klein, Haüy's calcite and Bravais's lattices, Kepler's pentagons, Penrose tiles, Shechtman's quasicrystal and the girih of Isfahan, Fedorov's proof (1891), Pólya's plates (1924) and Escher's notebooks, Thurston's orbifolds and Conway's magic theorem, Schattschneider's recognition chart (1978), the Alhambra debate and von Laue's X-rays (1912).

| | Chapter | |
|---|---|---|
| | Opening | Patterns older than writing; Owen Jones; only seventeen kinds |
| I | Moves that change nothing · 什么也不改变的移动 | Translation, rotation, reflection, glide reflection; why there are no others; Jordan and Klein; the symmetry group |
| II | The lattice · 晶格 | Haüy's calcite, Bravais's five plane lattices, the unit cell |
| III | Why never five · 为什么没有五重 | Kepler's pentagons, the crystallographic restriction in a picture and an equation, Penrose, Shechtman, the Darb-i Imam |
| IV | The seventeen · 十七种 | Every group grown from one motif, with its symmetry elements, both names and a real example; Fedorov and Schoenflies |
| V | Why exactly seventeen · 为什么恰好十七种 | Pólya and Niggli, Escher's story, Thurston's orbifolds, Conway's notation and the magic theorem |
| VI | Spot the group · 认出它的群 | Schattschneider's questions, a short quiz, the Alhambra question |
| | Closing | Von Laue's X-rays and the 230 space groups |

## Files so far

- `groups.py`: the seventeen groups as symmetry operations (International Tables for Crystallography), with tests.
- `script.py`: the narration, English and Chinese captions and the spoken form of each line.
- `build.ps1` / `build.sh`, `clean.ps1` / `clean.sh`: wrappers for `build.py` and `clean.py`, which are still to come.
- `fonts.py`: downloads the two fonts (Source Serif 4 and Source Han Serif SC, both SIL Open Font License) from Adobe's GitHub releases into `build/fonts/`.
- `manim_scenes/` and `render_manim.py`: the reasoning shots of chapters I, II, III, V and VI drawn with [Manim Community](https://www.manim.community/) (the four isometries, lattices, the crystallographic restriction, Conway's costs and the seventeen solutions, the recognition chart). `python render_manim.py` renders every shot in `render_manim.SHOTS` to `build/shots/<shot>.mov` (lossless PNG-in-MOV, 1920×1080, 30 fps), each exactly as long as its stretch of narration; `--preview` renders at 960×540 into `build/shots_preview/`. It needs the real narration timings (`python timeline.py`) and LaTeX for the formulas: [MiKTeX](https://miktex.org/) on Windows (`winget install --id MiKTeX.MiKTeX -e`, then `initexmf --set-config-value=[MPM]AutoInstall=1` so missing packages install themselves), or TeX Live / MacTeX on Linux and macOS. On a CPU the twelve shots take a few minutes.

Run the tests with `python -m pytest tests` in this folder (Python 3.10, see `requirements.txt`).
