# Twilight of the Gods · 诸神的黄昏

*The Norse myths, retold through real art · 北欧神话 · 从虚空到诸神黄昏*

A 20-minute retelling of the Norse myths as one story: the world made from a murdered giant, the great ash tree that holds the nine worlds, Odin's eye and the runes, Loki's gifts and his monstrous children, the binding of the wolf, Thor dressed as a bride, the death of Baldr, Loki bound, Ragnarök, and the green earth rising again from the sea. The seeress of the poem *Völuspá*, who tells Odin the whole history of the world, frames it, and her question returns at the turning points: *Vituð ér enn, eða hvat?* Would you know more?

Every picture is real, and they share one look: 56 public-domain colour paintings and colour plates from Wikimedia Commons, filmed by a virtual camera that moves through them on the narrator's words. Most are Nordic Romantic oils (Peter Nicolai Arbo, J. C. Dahl, Peder Balke, Theodor Kittelsen, Mårten Eskil Winge, C. W. Eckersberg, Nicolai Abildgaard) and Emil Doepler's colour plates for *Walhall* (1905). Line drawings, manuscript sketches and photographs of carved stones are left out, except for the two manuscripts that the last chapter is about. Each picture fills the frame. A picture that is taller or smaller than the frame sits on a blurred, darkened extension of its own colours instead of a bare wall. The retelling follows Snorri Sturluson's *Prose Edda* and the *Poetic Edda*. Where the two disagree, it follows Snorri.

Everything except the pictures is made by code in this folder:

* **Pictures**: `tools/fetch_art.py` downloads the works listed in `art/catalog.json` and records each one's author, licence and source. It trims scan margins and captions (`crop`) and stretches the levels of a dark museum photograph (`levels`). It also gives the few monochrome plates it keeps a warm or cold tone (`tone`) so that they sit with the paintings: Dollman's, Dorothy Hardy's, and Louis Moe's etchings of Baldr's pyre and of Ragnarök. `tools/check_art.py` then checks every picture: a public-domain or free licence, an attribution, an artist who died before 1956, a usable size, and every story moment covered. The build stops if any picture fails. Each picture's credit is shown while it is on screen, and all are listed in [`CREDITS.md`](CREDITS.md).
* **Picture**: every frame is drawn by a deterministic web page (Canvas 2D) with a camera that pans and zooms through the artworks, cued to the words of the narration. Chapter cards, name tags in Old Norse, English and Chinese (Óðinn · Odin · 奥丁), colour grades for firelight, Fimbulwinter, Surtr's fire and the dawn, a map of the nine worlds that burns at Ragnarök, and Odin's runes are all drawn in code. The runes are drawn as strokes, so no runic font is needed. A guard warns if a picture would ever be drawn bigger than its pixels allow.
* **Narration**: a neural female voice (Microsoft *Ava*, `en-US-AvaMultilingualNeural`, through [edge-tts](https://github.com/rany2/edge-tts)). Old Norse names have spoken forms, so *Mjölnir* is said "Myol-neer". `tools/check_script.py` checks the script's length, names, refrain and closing lines.
* **Subtitles**: bilingual English and Chinese, burned into the picture and also written as `.srt` files.
* **Music**: an original score in dark Nordic folk colours at 72 BPM, synthesized in Python with no samples:
  * a drone, a bowed string, a plucked lyre, frame and deep drums, a horn and a wordless choir;
  * the seeress's theme returns with her refrain, and Heimdall's horn answers the Gjallarhorn;
  * Ragnarök drives on deep drums, and the world's rising turns to D major.

## Goal

Retell the Norse myths as one story, from creation to Ragnarök, through real public-domain art.

- **Narration:** English, female voice
- **Subtitles:** English-Chinese

## Output

| File | What it is |
|---|---|
| `out/twilight_of_the_gods.mp4` | 1920×1080, 30 fps, H.264 High (BT.709), AAC 256 kbps stereo, −16 LUFS / −1.5 dBTP, 20:25 |
| `out/cover.jpg`, `out/cover-vertical.jpg` | Covers: Emil Doepler's Odin riding against the wolf, with the bilingual title from `web/cover.html`; 1920×1080 and 1080×1920 JPEG |
| `out/subtitles/subtitles_en.srt`, `out/subtitles/subtitles_zh.srt`, `out/subtitles/subtitles_bilingual.srt` | Subtitles |

## Chapters

| Time | Chapter | The story, and some of the pictures |
|---|---|---|
| 0:00 | Opening | Arbo's *Wild Hunt of Odin*; Doepler's Odin in the hall; the seeress over Doepler's *Casting the Lots*, in firelight. Title card. |
| 0:42 | I · Fire and Ice 火与冰 | Ginnungagap between Niflheim's ice (Friedrich's *Sea of Ice*) and Muspelheim's fire (Hendrich); Ymir and the cow Auðumbla (Abildgaard); the world built from Ymir's body over Balke's *Stetind in Fog*; Midgard (Fearnley's *Gudvangen*); Ask and Embla on Balke's shore at Hammerfest |
| 2:41 | II · The Tree 世界树 | Yggdrasil as Dahl's *Birch Tree in a Storm*, and the nine worlds named one by one on a map; the Norns (Delug); the gods descending the rainbow bridge (Collingwood); the eagle, Níðhöggr and Ratatoskr in the tree; it trembles |
| 4:05 | III · The Price of Wisdom 智慧的代价 | Odin at the window of heaven (Doepler); Mímir's well (Engels) and Odin's eye (Winge); nine nights on Balke's winter tree and the runes, drawn in light; Huginn and Muninn in Doepler's grove; the wolves in Valhalla |
| 5:32 | IV · Loki 洛基 | Zahrtmann's Loki; Sif's golden hair (Dollman); Thor (Winge); the dwarfs' forge fire and Mjölnir; Loki's children Fenrir, Jörmungandr and Hel (Doepler's *Loki's Brood*), Fuseli's serpent |
| 7:57 | V · The Binding of Fenrir 束缚芬里尔 | Two chains broken (Dorothy Hardy); Gleipnir's six impossible ingredients; Tyr's hand (George Wright's colour plate) |
| 9:41 | VI · The Theft of the Hammer 神锤失窃 | Thor wakes without his hammer (Winge); Freyja (Doepler) and her necklace (Blommér); Jotunheim in Dahl's *Winter at the Sognefjord*; the wedding feast in Doepler's hall; the hammer back. The gods' last laugh. |
| 11:53 | VII · The Death of Baldr 巴德尔之死 | Baldr (Doepler); his dreams (Hendrich's moonlit sea); Frigg's oaths (Dollman); the game and the mistletoe (Cramer, Zahrtmann); Baldr's death (Eckersberg); the burning ship (Louis Moe); Hermod before Hel (Dollman); Þökk, in Kittelsen's *Water Sprite* |
| 14:35 | VIII · Loki Bound 被缚的洛基 | The salmon in Balke's waterfall; Loki bound, the serpent's venom and Sigyn's bowl (Winge, Eckersberg); the earth shakes |
| 15:34 | IX · Ragnarök 诸神黄昏 | Fimbulwinter (Dahl, Arbo's battle in the snow); the wolves swallow the sun and moon (Dollman); Fenrir free; the serpent (Doepler); Naglfar (Dicksee); Surtr's fire (Doepler); Heimdall's horn; the Valkyrie (Arbo); Odin, Víðarr, Thor and the serpent; the nine worlds burn |
| 18:16 | X · The World Rises 世界重生 | The green earth rising from the sea (Doepler's *After Ragnarök*); Baldr returns; Líf and Lífþrasir and the sun's daughter (Kittelsen, Balke); Gimlé as Kittelsen's *Soria Moria Palace*; the dragon flies (Louis Moe), and the seeress sinks |
| 19:30 | XI · Where the Stories Live 故事留存之处 | The *Codex Regius* and Snorri's *Edda*: the few pages these stories passed through |
| 20:15 | End card | Created by Uio and Claude, the picture credits, and an invitation to subscribe |

### Notes on the sources

* The story follows Snorri's *Gylfaginning* and *Skáldskaparmál*, with *Völuspá*, *Hávamál*, *Þrymskviða* and *Baldrs draumar* from the *Poetic Edda*. Where they disagree, the film follows Snorri. For example, Snorri has the giant Hrym steer Naglfar, so the film says that Loki comes with the giants rather than that he steers.
* No pop-culture inventions: Loki is Odin's blood-brother, not Thor's brother, and no picture shows a horned helmet.
* Some moments have no colour painting of their own, so they use a related work, and the on-screen credit always names the real one:
  * Yggdrasil: Dahl's *Birch Tree in a Storm*. Gimlé: Kittelsen's *Soria Moria Palace*, a fairy-tale palace of gold.
  * Muspelheim and the dwarfs' forge: Hendrich's fire scene from Wagner's *Ring*.
  * Thrym's wedding feast: Doepler's feast in Valhalla. Jotunheim: Dahl's *Winter at the Sognefjord*.
  * Naglfar: Dicksee's *Vikings Heading for Land*. Víðarr: Dorothy Hardy's *Odin and Fenrir*. Þökk: Kittelsen's *Water Sprite*.
  * Thor's last fight uses Doepler's *Thor and the Midgard Serpent*, and Fuseli's *Thor Battering the Midgard Serpent* shows the earlier fishing trip.

## How it works

```
art/catalog.json ──fetch_art.py──► build/art + web/art.js + CREDITS.md ──check_art.py──(licences, credits, coverage)
script.json ──check_script.py──► tts.py ──► narration + word timings ──► web/timeline.js ──► music.py
                                                                             │
web/norse.js + web/scenes_*.js ◄─────────────────────────────────────────────┘  (camera moves cued to words)
        │ render.mjs: headless Chrome, frame by frame
        ▼
   build/video.mp4 ──mix.py --mux──► out/twilight_of_the_gods.mp4
```

## Requirements

* **Python 3.10+** with `edge-tts` (7.x), `numpy`, `scipy` and `Pillow`
* **Node.js 18+** (tested with 26). `npm install` adds `puppeteer-core` and the Cormorant Garamond and Inter fonts. Packages go into the one `node_modules` folder shared by all videos (in the parent folder), whether you run `npm install` here or there.
* **Google Chrome** (or Chromium). `render.mjs` looks in the usual install location on Windows, macOS and Linux; set `CHROME_PATH` if yours is somewhere else.
* **ffmpeg and ffprobe** on `PATH`
* **Noto Serif SC** and **Noto Sans SC** installed as system fonts for the Chinese text, plus a KaiTi-style font (STKaiti or KaiTi) for the chapter cards; Noto Serif SC is used if neither is present.
* **An internet connection, for the fetch and narration steps only.** Wikimedia rate-limits large downloads, so the first fetch takes 20–40 minutes. The catalogue asks Commons for thumbnails at its standard widths (1280, 1920 or 3840 px) where it can, because original files are rate-limited much more strictly. The downloads are cached in `build/art_src` and never fetched twice.

## Build

### In one step

```powershell
./build.ps1
```

On Linux or macOS: `./build.sh` (or `pwsh ./build.ps1`). The film is written to `out/twilight_of_the_gods.mp4`, and the covers to `out/cover.jpg` and `out/cover-vertical.jpg`. To start again from nothing, run `./clean.ps1` (or `./clean.sh`) first. It keeps the downloaded pictures and the cached narration; add `-All` (`--all`) to remove those too.

### Step by step

`build.ps1 -Step <name>` runs one step and `build.ps1 -From <name>` runs a step and everything after it (`build.sh <name>` and `build.sh --from <name>`). The steps are `fetch`, `tts`, `music`, `mix`, `render`, `mux` and `cover`. To run them by hand, use these commands from this video's folder. On macOS and Linux, type `python3` where these commands say `python`.

```powershell
npm install
```
```powershell
pip install edge-tts numpy scipy pillow
```
```powershell
python tools/fetch_art.py
```
```powershell
python tools/tts.py
```
```powershell
python tools/music.py
```
```powershell
python tools/mix.py
```
```powershell
node tools/render.mjs video --workers 6
```
```powershell
python tools/mix.py --mux
```
```powershell
node tools/render.mjs cover
```

`python tools/check_art.py` (also run by the fetch step) and `python tools/check_script.py` can be run on their own at any time. `web/art.js` and `web/timeline.js` are committed, but the pictures themselves are not, so the fetch step must run once before the picture can be rendered.

### Previewing

* `node tools/render.mjs snap 100 200 300`: render single frames to `build/snaps/` and report console errors, any picture drawn bigger than its pixels (`ART SCALE`), and any word cue that could not be found in the narration.
* Open `web/index.html` through a local web server run from the repository root (for example `npx http-server -p 8080`, then `http://localhost:8080/2026-12/norse-video/web/index.html`) for a live preview with sound (after the `mix` step), scrubbing, the arrow keys, and `?t=900` to start at 15:00.

## Project layout

```
script.json          narration and subtitles, scene by scene (English, Chinese, and how to say the Old Norse names)
art/catalog.json     the pictures: Commons file, story moments covered, bilingual labels, the artist's death year
art/credits.json     author, licence and source of every picture (written by fetch_art.py)
CREDITS.md           the picture credits, as a table
tools/
  fetch_art.py       downloads and prepares the pictures, then runs check_art.py
  check_art.py       licences, attributions, sizes and story coverage
  check_script.py    length, names, refrain, closing lines and pop-culture slips
  tts.py             narration, timeline, subtitles
  music.py           the score
  mix.py             mix and mux
  render.mjs         frame renderer, snapshots and the cover
web/
  core.js            palette, the artwork camera and shots, credits, scene timing, background, subtitles
  norse.js           chapter cards, name tags, the refrain, colour grades, the nine worlds, embers, runes
  scenes_a.js        opening and chapters I-IV
  scenes_b.js        chapters V-VIII
  scenes_c.js        chapters IX-XI and the end card
  cover.html         the cover's title layer
build.ps1, build.sh  build the film in one step, or step by step
clean.ps1, clean.sh  remove the last build's output
```

## License

Created by Uio and Claude. The code is under the [MIT License](../../LICENSE); the film, its narration, subtitles and music are under [CC BY-NC 4.0](../../LICENSE-CONTENT.md). The pictures keep their own status: all are public domain or CC0 (see [CREDITS.md](CREDITS.md)). Fonts and the narration voice keep their own licenses (see [LICENSE-CONTENT.md](../../LICENSE-CONTENT.md)).
