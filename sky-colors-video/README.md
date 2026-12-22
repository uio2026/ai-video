# Why Is the Sky Blue? · 为什么天空是蓝色的？

An 11 minute 10 second journey from a molecule of air to Neptune. The film pairs English narration with Chinese and English subtitles. It uses animated diagrams, illustrated landscapes and rotating planets. See [sources and interpretation](CREDITS.md).

## Goal

Explain scattering and human color vision on Earth, then compare surface skies and atmospheric views across the other seven planets.

- **Narration:** English, female voice
- **Subtitles:** English-Chinese

## Chapters

- 00:00 — Two paths for sunlight
- 00:45 — The scale of a wave
- 02:14 — Rayleigh's law and color vision
- 03:56 — Polarization, haze, clouds and sunset
- 05:52 — Mercury, Venus and Mars
- 07:56 — Jupiter and Saturn
- 09:21 — Uranus and Neptune
- 10:40 — How to interpret a sky

## Build

Supported platforms: Windows (tested), and macOS or Linux with the fonts below supplied through `FONT_DIR`.

Use Python 3.10, FFmpeg with libx264 and AAC on PATH, an OpenGL 4.3 GPU, and the Windows fonts Segoe UI, Segoe UI Semibold, Constantia and Microsoft YaHei Bold. Install dependencies with `python -m pip install numpy pillow moderngl edge-tts`. The first narration pass sends the English script to the online speech service. Subsequent builds reuse cached clips. render.py reads the fonts from `C:/Windows/Fonts`. On macOS or Linux, set `FONT_DIR` to a folder holding `segoeui.ttf`, `seguisb.ttf`, `msyhbd.ttc` and `constan.ttf`.

Run `.\build.ps1` (Windows) or `./build.sh` (Git Bash, macOS, Linux; `./build.sh tts` runs one step) from this directory. The result is `out/why-the-sky-is-blue.mp4` at 1920×1080, 24 fps. To rebuild manually, follow these steps.

1. Edit `script.json`, retaining matching phrase breaks in both languages. Run `python tools/tts.py` for the timed narration, timeline and three SRT files.
2. Use `python render.py stills` to preview each passage. Run `python render.py` to render and encode the film.
3. Run `python render.py covers` for both poster formats.

Run `.\clean.ps1` or `./clean.sh` to clear cached speech, intermediate files, the export and covers. It preserves the script and tracked subtitles.
