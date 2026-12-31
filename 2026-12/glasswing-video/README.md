# Glasswing

A note travels down a silver string and sets a clockwork garden in motion. A butterfly appears between the chimes. When the bass fractures the mechanism, its pieces make a tunnel back to the garden, now in gold.

## Goal

An electronic instrumental brings a glass butterfly to life inside a clockwork garden.

- **Narration:** None
- **Subtitles:** None

## Watch and listen

- `out/Glasswing.mp4` and `out/Glasswing-compact.mp4` are the high-bitrate and compact cuts. Each runs 2:40 at 1920 × 1080, 30 fps with stereo AAC. There are fast camera moves and brief bright transitions.
- `out/Glasswing.wav` is the 48 kHz stereo master. `out/Glasswing.mp3` is the 320 kb/s listening copy.
- `out/cover.jpg` and `out/cover-vertical.jpg` are the separately framed posters.
- [Reference breakdown and reusable prompts](STYLE.md) describes the visual approach. [Credits](CREDITS.md) covers the sample licence.

## From sound to motion

The score is 96 bars in 4/4 at 144 BPM. Two bars occupy exactly 100 frames. The high D that opens the principal theme descends to G, then climbs back up through the chord. The melody is passed between a sampled grand, plucked synthesis, strings and a detuned saw lead. At 1:46.67 the rhythm breaks into a syncopated bass solo. At 2:00 the returning theme climbs a whole step into A minor.

`music.py` writes the track and measures three frequency bands on each frame of the finished mix. The bass changes the size of the jewel and the angle of the wings, midrange shapes the clock's moving teeth, and the treble catches the dust. `film.py` controls camera paths, geometry and the GPU passes. The shaders generate the surfaces, optical effects and particles. `record.py` samples two shutter positions per frame at 2880 × 1620 and composites the titles. No frames or audio from the reference are required for the build.

## Rebuild

Tested on Windows with Python 3.10, AMD Radeon RX 6750 XT, desktop OpenGL 3.3, FFmpeg and FFprobe. Use FFmpeg with libx264, AAC and MP3 encoding. On a fresh checkout retain the adjacent `euphoria-video/assets.py` downloader. The first build needs network access for the free piano library if the shared sample cache is absent. Allow several GB of free space. The posters and titles use Garamond with Georgia and DejaVu Serif fallbacks. Set `GLASS_FONT` to a local font path to override. Check title fit when changing fonts.

Install with `python -m pip install -r requirements.txt`. From this directory run `./build.ps1` or `sh build.sh` on Linux or macOS with a suitable graphics context. Unix launchers are untested. Building replaces the named outputs. To see a contact sheet after making the track, run `python film.py 2 11 18 27 40 57 61 80 93 110 137 145` and open `build/proof.jpg`. Run `python verify.py` to decode both copies, check motion, compare audio alignment at four times and check poster sampling. To remove generated deliverables run `./clean.ps1` or `sh clean.sh`. The shared sample cache and source are retained.
