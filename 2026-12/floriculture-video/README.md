# The Flower Calendar · 花历

*Floriculture and Floral Culture* is a 5:10 illustrated documentary by Uio and Codex. In a Dutch still life, a winter flower lies beneath a spring iris. Could you bring the seasons together in a real vase? Take a February tulip order, follow a chrysanthemum through a long night, then read a wish sewn into silk. The last journey follows marigold petals to a family table.

English narration by a synthetic male voice, English and simplified Chinese captions, and an original piano score. The historical artworks and short excerpts of real footage are intercut with newly imagined scenes and animated diagrams. The example schedules and the fictional family illustrate the ideas. [Credits and sources](CREDITS.md) distinguish the historical objects, footage, research and illustrations.

## Goal

Introduce floriculture and floral culture through a Dutch bouquet, forcing tulips, timing chrysanthemums, Chinese embroidery, Japanese hanami and Mexican marigold offerings.

- **Narration:** English, male voice (coin flip)
- **Subtitles:** English-Chinese

## Watch and share

| Local file | Contents |
|---|---|
| `out/flower-calendar.mp4` | Master, 1920 × 1080, 24 fps, H.264 CRF 14, BT.709, stereo AAC 48 kHz |
| `out/flower-calendar_compressed.mp4` | Smaller copy from the master with the same sound and burned-in captions |
| `out/subtitles/flower-calendar.srt` | Timed bilingual transcript. Enabling it over the film will duplicate the visible captions. |
| `out/five-petals.wav` | Original score and sound effects without speech, 24-bit stereo |
| `out/cover.jpg`, `out/cover-vertical.jpg` | Separate 16:9 and 9:16 cover compositions, 4:4:4 JPEG |
| `out/flower-calendar-originals.zip` | Ten original PNGs, narration WAVs, timing files, script, prompts and credits |

The film follows the repository’s [CC BY-NC 4.0 license](../../LICENSE-CONTENT.md). Include [CREDITS.md](CREDITS.md) with the film or soundtrack. Keep the adapted piano sample credit and DVIDS disclaimer. No paid service or account is required to rebuild from the local art.

## Chapters

| Start | Subject |
|---|---|
| 0:00 | The seasons in Bosschaert’s vase |
| 0:38 | The flower market and a February order |
| 1:02 | Bulbs, cooling, forcing and harvest |
| 2:16 | Pinching and photoperiod in chrysanthemums |
| 2:56 | Floral culture and the Chinese rebus |
| 3:38 | A meeting under Japanese cherry blossoms |
| 4:05 | A path of marigolds in Mexico |
| 4:44 | Return to the vase |

## Rebuild

Built and checked on Windows with Python 3.10, FFmpeg and FFprobe on PATH, and an OpenGL 3.3 driver. The Python and shell scripts also support Linux and macOS with a working desktop GL context and suitable fonts. Those platforms were not tested. Install FFmpeg with libx264 and the SSIM filter, then install dependencies in a Python virtual environment with `python -m pip install -r requirements.txt`. CPU PyTorch is sufficient.

1. On a new machine, restore `out/flower-calendar-originals.zip` from the local production backup and extract it into this directory, retaining the `assets/` structure. The PNGs are required. The [prompts](ART.md) can produce alternatives, which will require fresh framing in `shots.py` and `graphics.py`. A public checkout alone lacks the original artwork.
2. The build fetches missing museum files and DVIDS footage from the direct URLs in `build.py`. If a URL has moved, use the corresponding institution’s page in [CREDITS.md](CREDITS.md). It copies any existing Salamander velocity layers 4 and 6 from the sibling Euphoria production, otherwise downloads the 44.1 kHz, 16-bit archive. No redistribution of the library is required. Missing voice takes are generated locally using Kokoro, which may need network access on first use. Keep the saved takes for exact timing.
3. The default fonts are Garamond regular, italic and bold, Segoe UI Semibold, Microsoft YaHei and SimSun. For alternate installations set `FLOWER_ROMAN`, `FLOWER_IT`, `FLOWER_BOLD`, `FLOWER_EN`, `FLOWER_CN` and `FLOWER_SONG` to font file paths. The last two need simplified Chinese. Review the proof sheet after changes.
4. Run `./build.ps1` in PowerShell or `sh build.sh` on macOS/Linux. This regenerates the timing, audio, proof frames, covers, master and smaller file, then compares the exports. Existing generated outputs are replaced. Use `--proof` to stop before encoding. Use `--archive` to refresh the local art and narration ZIP. Preserve a separate copy of the ZIP when moving the project.

Use `./clean.ps1` or `sh clean.sh` to clear reproducible timeline, mix, proof and comparison intermediates. Cleanup preserves all source assets, voice cache, covers and exports. Media and intermediates are excluded from Git.

## Editing and review

- `script.txt` holds one breath group per block. Keep the English and Chinese phrase counts equal. Each heading names its camera cue and the silence following the reading.
- `voice.py` fixes the original coin flip to `am_michael` at 0.935 speed. Word positions determine subtitle breaks. `score.py` sets the length of each phrase of music from the spoken cues.
- `film.py` renders OpenGL camera moves, lighting, transitions and captions. `graphics.py` checks font coverage. Inspect `build/sheet.jpg` and the full-size proofs before release.
- `python export.py --check` rechecks the pair against the current timeline. Checks include frame count, duration, encoded audio identity, one full-resolution SSIM pair per second, and cover chroma. For a changed cut, listen to the mix and inspect the transitions and the last frame of each borrowed clip as well.
