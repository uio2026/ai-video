# The Seventeen · 十七种对称

An introduction to the seventeen wallpaper groups, the only ways a pattern can repeat across a flat plane, for curious viewers with school mathematics. It is narrated in English by a male voice, with English and Chinese captions, and runs 22:28. By the end a viewer can name the symmetry group of a real repeating pattern and explain why there are exactly seventeen, including why a repeating pattern can only turn by a half, a third, a quarter or a sixth.

History runs through it: Owen Jones's *Grammar of Ornament* (1856), Jordan and Klein, Haüy's calcite and Bravais's lattices, Kepler's pentagons, Penrose tiles, Shechtman's quasicrystal and the girih of Isfahan, Fedorov's proof (1891), Pólya's plates (1924) and Escher's notebooks, Thurston's orbifolds and Conway's magic theorem, Schattschneider's recognition chart (1978), the Alhambra debate and von Laue's X-rays (1912).

| | Chapter | |
|---|---|---|
| | Opening | Patterns older than writing; Owen Jones; only seventeen kinds |
| I | Moves that change nothing · 什么也不改变的移动 | Translation, rotation, reflection, glide reflection; why there are no others; Jordan and Klein; the symmetry group |
| II | The lattice · 晶格 | Haüy's calcite, Bravais's five plane lattices, the unit cell |
| III | Why never five · 为什么没有五重 | Kepler's pentagons, the crystallographic restriction in a picture and an equation, Penrose, Shechtman, the Darb-i Imam |
| IV | The seventeen · 十七种 | Every group grown from one motif, with its symmetry elements, both names and a real example; Fedorov and Schoenflies |
| V | Why exactly seventeen · 为什么恰好十七种 | Pólya and Niggli, Escher's story, Thurston's orbifolds, Conway's notation and the magic theorem |
| VI | Spot the group · 认出它的群 | Schattschneider's questions, a quiz of four photographs, the Alhambra question |
| | Closing | Von Laue's X-rays and the 230 space groups |

## Goal

Introduce the 17 two-dimensional symmetry (wallpaper) groups to curious viewers with school maths, with their history, so that a viewer can name the group of a real pattern and explain why there are exactly 17, including why rotations are limited to 2, 3, 4 and 6-fold.

- **Narration:** English, male voice (coin flip)
- **Subtitles:** English-Chinese

## How it looks and sounds

The reasoning is animated with [Manim Community](https://www.manim.community/): the four moves acting on a tiled floor, three points fixing a move, lattices morphing into one another, the shortest-centre argument and the trace 2cos(2π/n), Conway's costs adding up to 2, and the recognition chart. The patterns are drawn on the GPU with ModernGL, each one computed per pixel from its group's operations and grown from one motif, with its rotation centres, mirrors and glide axes overlaid in the usual notation and its two names, the crystallographic (IUC) symbol and Conway's orbifold symbol. History is told over public-domain plates and photographs under free licences, with slow camera moves and dated labels. The narration is spoken by Kokoro; the score is an original piece synthesized in Python, a theme in D major moved the way the film moves a pattern (transposed, rotated, inverted and played backwards), with a small sound for each move and each group.

## Accuracy

- **Operations from the International Tables.** `groups.py` gives every group as its symmetry operations, coset representatives in the conventional cell as in the *International Tables for Crystallography*, Vol. A. Every pattern in the film is the orbit of one motif under these operations, and the tests check that each pattern is invariant under its group's operations and not under the extra ones of a larger group.
- **p3m1 and p31m.** The two are the classic pair to swap. In p3m1 every 3-fold centre lies on a mirror; in p31m one class of 3-fold centres lies off the mirrors. Both the operations and the overlaid symmetry elements are tested for this, and the two real examples (figures from Owen Jones's Persian plate) were checked by eye.
- **Why exactly seventeen.** The count is done with Conway's orbifold magic theorem: the costs of the features of a signature (o = 2, × = 1, * = 1, a gyration point of order n costs (n−1)/n and a corner point (n−1)/2n) must add up to exactly 2, and the film lists every solution. Fedorov's 1891 proof is named as the first.
- **Colour.** The groups of the real examples and the quiz are counted with colour: a move is a symmetry only if it keeps the colours as well as the shapes. The Persian tiles shown for p3m1 would be p6m without their triangles in two alternating colours, and the tests check that the p4 example has quarter-turns in colour and no mirrors. The opening's "forget colour" sets aside colour as decoration, not as a difference between tiles. The patterns drawn for the film colour every copy of the motif alike, so their colours have exactly their group's symmetry; the Alhambra debate turns partly on this choice, as the film says.
- **Contested history.** The claim that all seventeen groups occur in the Alhambra is presented as contested (Grünbaum, 2006). Escher's works are not shown, and Pólya's 1924 plate is redrawn rather than reproduced (see [CREDITS.md](CREDITS.md)).

Every dated claim in the narration has a source in [CREDITS.md](CREDITS.md).

## Watch

After a build, `out/The-Seventeen.mp4` is the full-quality master (1920 × 1080, 30 fps, stereo AAC, captions burned in, 22:28) and `out/The-Seventeen_compressed.mp4` is the copy for sharing and uploading, encoded from the master. Caption files are `out/subtitles/seventeen.en.srt`, `out/subtitles/seventeen.zh.srt` and, with both languages, `out/subtitles/seventeen.en-zh.srt`. The covers are `out/cover.jpg` and `out/cover-vertical.jpg`. None of these are in Git; the build makes them.

## Rebuild

Prerequisites:

- Python 3.10 with the packages in `requirements.txt`, and PyTorch for the CPU (`python -m pip install torch --index-url https://download.pytorch.org/whl/cpu`). No NVIDIA GPU is needed: speech and speech recognition run on the CPU.
- FFmpeg and FFprobe on PATH, with libx264.
- A TeX distribution for Manim's formulas: [MiKTeX](https://miktex.org/) on Windows (`winget install --id MiKTeX.MiKTeX -e`, then `initexmf --set-config-value=[MPM]AutoInstall=1` so missing packages install themselves), TeX Live or MacTeX elsewhere.
- A GPU with OpenGL 3.3 for ModernGL (an integrated GPU will do).
- An internet connection on the first run: the Kokoro model (about 330 MB) and the Whisper `base` model come from Hugging Face and OpenAI, the fonts from Adobe's GitHub releases and the pictures from Wikimedia Commons.
- About 6 GB of free disk for the intermediate shots and picture. Nothing is paid for.

Tested on Windows 11. macOS and Linux should work with the same packages but were not tested.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. Both call `python build.py`, which runs these steps in order; run one with its name, for example `./build.ps1 picture`:

| Step | Runs | Makes |
|---|---|---|
| `assets` | `assets.py`, `credits.py` | the pictures in `build/assets/` and the fonts in `build/fonts/`; the picture table in `CREDITS.md` |
| `voice` | `voice.py`, `timeline.py`, `check_voice.py` | the speech in `build/voice/`, the timeline `build/timeline.json`, and an ASR report of every line |
| `manim` | `render_manim.py` | the reasoning shots in `build/shots/` (lossless, each as long as its stretch of narration) |
| `sound` | `score.py` | `out/mix.wav`, the music, cues and voice at −16 LUFS |
| `picture` | `film.py` | `build/picture.mp4`, every shot with crossfades and burned-in captions, drawn in four parts side by side |
| `covers` | `film.py covers` | `out/cover.jpg` and `out/cover-vertical.jpg` (4:4:4 JPEG) |
| `srt` | `build.py` | the three caption files in `out/subtitles/` |
| `export` | FFmpeg | the master and the compressed copy |
| `verify` | `verify.py` | checks of streams, lengths, loudness, black and frozen frames, captions, covers and the compressed copy |

A step whose inputs have not changed since it last ran is skipped (`build/stamps.json`); add `--force` to run it anyway. The speech is reused line by line, so changing a line of `script.py` speaks only that line again. The render steps refuse to run on estimated timings: if a line has not been spoken yet, run the `voice` step first.

The first build takes about an hour and a half: Wikimedia Commons limits scripted downloads, so `assets.py` asks only for its standard thumbnail widths (3840, 1920, 1280, 960 or 500 pixels), fetches about one file a minute and waits when told to, which takes about an hour for the 43 pictures; drawing the picture takes about 20 minutes on a 12-thread CPU. Later builds reuse the downloads.

`./clean.ps1` and `./clean.sh` (`python clean.py`, `--dry-run` to list without removing) delete the rendered output (`out/`, the covers, Manim's `media/` and everything in `build/` but the downloads) and keep `build/assets`, `build/voice` and `build/fonts`, with the speech timings measured from them. They touch nothing outside this folder.

Useful by hand: `python film.py --png 12.5,640` draws single frames into `build/frames/`, `python film.py --from 600 --to 640` renders a preview of that span, `python patterns.py --sheet build/sheet.png` draws all seventeen patterns, and `python render_manim.py --preview five_trace` renders one Manim shot at half size. Run the tests with `python -m pytest tests -q`.

| File | Purpose |
|---|---|
| `groups.py` | the seventeen groups as symmetry operations, their lattices, names and symmetry elements |
| `script.py` | the narration in English and Chinese, broken into captions, with the spoken form of symbols and names |
| `voice.py`, `timeline.py`, `check_voice.py` | Kokoro speech (voice `am_michael`), the times shared by picture, sound and captions, and the ASR round trip |
| `manim_scenes/`, `render_manim.py` | the Manim shots of chapters I, II, III, V and VI |
| `patterns.py`, `motifs.py` | the ModernGL pattern renderer and the seventeen motifs; Penrose and girih tilings |
| `assets.json`, `assets.py`, `credits.py`, `fonts.py` | the archive pictures and fonts, and their licences |
| `shots.py`, `subtitles.py`, `film.py`, `style.py` | the shot list, archive and title shots, the burned-in captions, the render loop and covers |
| `score.py` | the music, the cues and the mix |
| `build.py`, `verify.py`, `clean.py` | the build, its checks and the cleanup |

## Licence

Code follows the [MIT licence](../../LICENSE). The film, covers, script, captions and music follow [CC BY-NC 4.0](../../LICENSE-CONTENT.md). Third-party pictures, fonts and the voice model keep their own terms, listed in [CREDITS.md](CREDITS.md), which also notes the terms that may limit publishing the film.
