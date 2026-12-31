# The Day We Leave · 启程那天

A nine-year-old and her grandfather get up before dawn to watch the first ship leave for another star. The narrator imagines the kind of civilization that could give them this morning together. The town, the dam and the flight are fictional.

**1:41 · 1920×1080 · 24 fps · stereo · English voice · English and Simplified Chinese captions**

- [Master](out/The-Day-We-Leave.mp4) and [compact copy](out/The-Day-We-Leave-compact.mp4)
- [An Hour Back](out/An-Hour-Back.wav), the original piano score with synthesized strings
- [English subtitles](out/subtitles/The-Day-We-Leave.en.srt) and [Chinese subtitles](out/subtitles/The-Day-We-Leave.zh.srt). Both languages are already visible in the picture.
- [Horizontal cover](out/cover.jpg) and [vertical cover](out/cover-vertical.jpg)

## Goal

Imagine a future of shared prosperity, human choice and ecological repair through a grandfather and granddaughter watching an interstellar launch.

- **Narration:** English, male voice
- **Subtitles:** English-Chinese

## Production

The film combines camera moves across fourteen painted illustrations with light, steam, drifting particles, an animated rocket and its reflection. The town meeting cuts to a procedural 3D model of rising water. It illustrates the decision facing the town and makes no prediction about an actual river. The characters are illustrated stills. The script, recording breaks and subtitle text live in [story.txt](story.txt), one shot name, pause in seconds, English line and Chinese line per row. The reading determines the edit, score cues and launch timing.

## Rebuild

Tested under Windows with Python 3.10, an OpenGL 3.3 graphics context and FFmpeg with libx264, AAC and ffprobe on PATH. Use a Python environment with the dependencies in [requirements.txt](requirements.txt). The shell scripts are provided for macOS and Linux with a working desktop OpenGL context. Those platforms are untested.

1. From this folder run `python -m pip install -r requirements.txt`. Use `python3` on Unix.
2. Keep the local `assets/` directory. It holds nine PNGs and 26 cached MP3 lines. A Git checkout omits them. Restore from the local `out/The-Day-We-Leave-assets.zip` by extracting here, or obtain the assets from the project owner. [ART.md](ART.md) gives the original filenames and prompts for regenerating the illustrations. New images may require adjusting camera positions, horizon and effects in render.py and film.frag. Check the two frames meet at the midpoint of each diptych. The script requests any missing voice lines from the online Microsoft Edge speech service. Regeneration may change the duration or performance.
3. The piano reads the shared cache at `../euphoria-video/assets/piano/`. If missing, run `python ../euphoria-video/assets.py` to download the Salamander samples. See [credits](CREDITS.md).
4. Install Georgia, Segoe UI Semibold and Microsoft YaHei locally, or set `FILM_TITLE`, `FILM_EN` and `FILM_ZH` to compatible font files with the necessary glyphs. Check the framing and typography after substitutions.
5. Run `./build.ps1` in PowerShell or `sh build.sh` on Unix. With all the assets and dependencies installed the build is offline. No paid API is required. It rebuilds the score, captions, covers and both films, and decodes each export for verification.

Run `python render.py --proof` after voice and sound generation for a contact sheet and covers. Use `./clean.ps1` or `sh clean.sh` to clear named intermediates. Both preserve source art, speech, piano recordings, covers and exports.
