# 荷马史诗 · The Iliad and the Odyssey

*伊利亚特与奥德赛 · 全中文讲述*

A film, entirely in Chinese, that tells the two Homeric epics from beginning to end. A Mandarin narrator takes the
viewer from the golden apple and the judgement of Paris, through the wrath of Achilles, the deaths of Patroclus and
Hector and Priam's night visit to Achilles' tent, to the wooden horse; then through Odysseus's ten years at sea and his
return to Ithaca as a beggar, the old dog Argos, the scar, the bow and the bed rooted in an olive tree.

**24 min · 1920×1080 · 30 fps · stereo · Mandarin narration (female voice) · Chinese subtitles**

## Goal

Tell the stories of the *Iliad* and the *Odyssey* clearly from beginning to end, entirely in Chinese, with one consistent, polished visual style built on John Flaxman's outline drawings.

- **Narration:** Mandarin, female voice
- **Subtitles:** Chinese only

## One look, one artist

To keep the pictures consistent the whole film uses a single set of drawings: **John Flaxman's outline compositions
for Homer** (Rome, 1793), engraved by Tommaso Piroli and later by Achille Réveil. Flaxman drew both poems in the
same severe, vase-painting line, so 52 plates can carry the story without a change of style. `plates.py` lifts each
line off the scanned paper and the film redraws it as light on black glaze, with a terracotta warmth gathering round
the figures, like a red-figure vase. The lines burn in from left to right as each plate appears; the camera moves
slowly across it; names appear beside the main figures when the narration first mentions them.

The maps (Greece and Troy, Helen's voyage, the Greek fleet, the fall of Troy and the whole of Odysseus's route) are
drawn in the same line from Natural Earth coastlines. Four key speeches appear as quotation cards over the dimmed
picture. Chapter titles name the part and episode in the top-left corner.

## Structure

| Time | Part |
|---|---|
| 0:00 | 序 — Homer and the Muse; title |
| 0:45 | 序章 · 金苹果 — the wedding, the apple, Paris, Helen, the fleet (map) |
| 2:06 | **伊利亚特** — 一 争吵 · 二 城下 · 三 船边的火 · 四 帕特洛克罗斯 · 五 新的盔甲 · 六 赫克托耳之死 · 七 普里阿摩斯 · 八 木马 |
| 12:09 | **奥德赛** — 一 伊塔卡 · 二 海上 · 三 漂泊 (map and plates) · 四 乞丐 · 五 弓 · 六 床 |
| 23:09 | 尾声 — wrath and homecoming; how the poems were sung; closing credit |

[script.md](script.md) has every spoken line with its time and plate.

## Output

| File | What it is |
|---|---|
| `out/Iliad-Odyssey.mp4` | The film: H.264 1920×1080 30 fps BT.709, AAC 256 kbps stereo, −16 LUFS |
| `out/subtitles/Iliad-Odyssey.zh.srt` | Chinese subtitles (also burned into the picture) |
| `out/Iliad-Odyssey-score.wav` | The score alone |
| `out/cover.jpg`, `out/cover-vertical.jpg` | 1920×1080 and 1080×1920 covers, JPEG 4:4:4 |

## Rebuild

Tested on Windows 11 with Python 3.10, an OpenGL 3.3 context and FFmpeg 9 (libx264, AAC, ffprobe) on PATH. The
shell scripts are provided for macOS and Linux with a desktop OpenGL context; those platforms are untested.

1. `python -m pip install -r requirements.txt` (use `python3` on Unix).
2. Install the Noto Serif SC variable font. On Windows it is expected at `C:/Windows/Fonts/NotoSerifSC-VF.ttf`;
   elsewhere set `FILM_SERIF` to the font file.
3. Run `./build.ps1` (PowerShell) or `sh build.sh`. The steps are:
   - `fetch.py` downloads the public-domain plates from Wikimedia Commons (about 65 pages at 3840 px and two PDFs,
     roughly 300 MB) and the Natural Earth coastlines into `assets/raw/`. It is gentle with Commons and waits when
     asked to; the first run takes some minutes.
   - `plates.py` lifts the lines from each plate; `maps.py` draws the maps.
   - `voice.py` reads each line with the online Microsoft Edge voice and caches it in `assets/voice/`; a fresh
     reading can differ slightly in timing.
   - `timeline.py` times shots, lines and subtitles from the recordings; `sound.py` composes and mixes the score;
     `render.py` draws and encodes the film (about 17 minutes on the test machine); `cover.py` makes the covers;
     `script_md.py` writes the script; `verify.py` checks the export.
4. `python render.py --proof` draws one frame per shot to `build/frames/proof.jpg`; `--at 120 300` draws chosen
   times. Set `DEBUG_LABELS=1` to show label anchors.

No paid service is needed; the voice uses Microsoft's free online endpoint. `clean.ps1` / `clean.sh` delete the
rebuildable files in `build/`; they never touch `assets/` (downloads and recorded voice), `out/` or the covers.

Keep `assets/` (sources and recorded lines) with the project; it is outside Git. See [CREDITS.md](CREDITS.md) for every
source and its terms.
