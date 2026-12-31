# What Is Art? · 什么是艺术？

A short personal essay about a lit window and the last train. What changes when the viewer learns who left the light on?

Watch `out/What-Is-Art.mp4` or `out/What-Is-Art-compact.mp4`. Both cuts run 1:50 at 1920 × 1080, 24 fps, with English narration, English and Chinese open captions, and 48 kHz stereo AAC. Matching subtitle files are in `out/subtitles/` and the uncompressed stereo mix is in `out/`. Both JPEG posters are in `out/`.

## Goal

Show how a small story changes the meaning of a lit window.

- **Narration:** English, female voice
- **Subtitles:** English-Chinese

## Production

`story.txt` pairs the spoken lines and their translations. `voice.py` produces the readings, including continuous takes across two subtitle breaks. `timing.py` sets the cue points. `paint.py` draws the architecture, objects and railway at different scales. `film.py` moves the camera through the painted layers and runs `rain.frag` for weather, light, ripples and the train. `sound.py` performs the original piano miniature and synthesizes the environment.

## Rebuild

Tested on Windows with Python 3.10, desktop OpenGL 3.3 and FFmpeg with libx264, AAC and FFprobe. Install `python -m pip install -r requirements.txt`. Keep the sibling `euphoria-video/assets.py` helper. Network access is needed for the initial piano samples and the Microsoft Edge speech service, which receives the English script. No paid service or account was needed for the reference build. A cached reading is reused if present. Set the environment variables `SERIF`, `ENGLISH` and `CHINESE` to installed font files if the reference fonts are unavailable. Check text fit after substituting fonts.

Run `./build.ps1` on Windows or `sh build.sh` on Linux or macOS with a compatible graphics context and fonts. Unix launchers are untested. The build replaces the generated files. Run `python verify.py` to check the two encodes and all audio cues. `./clean.ps1` or `sh clean.sh` removes generated deliverables and intermediate pictures. The narration cache, source and shared piano library are preserved.
