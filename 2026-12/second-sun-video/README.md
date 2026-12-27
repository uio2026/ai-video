# Second Sun

A comet passes the camera, an icy blue tail turns to fire, and a salt basin sees two dawns. The camera returns to orbit as a luminous ring spreads across Earth. The film is wordless.

**Release** · `out/Second-Sun-4K.mp4` · 30 seconds · 3840×2160 · 24 fps · Rec. 709 H.264 · 48 kHz stereo AAC. The two untitled covers are extracted from the movie. There is a bright flash and a sudden impact sound at 16.5 seconds.

## Goal

Follow a comet from orbit to a salt basin and watch its blast spread across Earth.

- **Narration:** None
- **Subtitles:** None

## Production

The GPU renderer traces a rotating, irregular solid against a textured globe. A turbulent trail, a bow shock and particles follow the nucleus. The ground shot composites the incoming body, reflected light, a ray-marched fireball, ballistic fragments and an expanding dust front over a dawn landscape. The orbit shot places a second wave on the globe. Scale, timing, sound and geography are expressive choices. The simulation is illustrative. Each release frame combines three temporal samples in a floating-point buffer before bloom and tone mapping.

`sound.py` synthesizes the score, entry, impact and debris from oscillators and filtered noise. There are no external audio samples. Picture and sound share the contact time of frame 396 counting from zero.

## Rebuild

Tested on Windows with Python 3.10, an AMD Radeon RX 6750 XT, OpenGL, FFmpeg and FFprobe 9.1. Install the Python packages with `python -m pip install -r requirements.txt`. Put FFmpeg and FFprobe on PATH. Use a desktop OpenGL 3.3 or newer context with a maximum texture size of at least 13500, floating-point render targets and enough memory for the Earth maps. The standard build uses libx264. The release used FFmpeg's AMD AMF hardware encoder. There are no paid rendering services.

Media files are separate from Git. The local `out/Second-Sun-Source.zip` contains the four inputs under `second-sun-video/assets/` and the build sources. Extract the archive and enter that folder. For a Git checkout, copy the four inputs there from the archive. See [credits and asset notes](CREDITS.md) for alternate sources.

- Windows PowerShell · `./build.ps1 -Amf` for the release configuration, or `./build.ps1` for software encoding.
- macOS or Linux · `sh build.sh` with the packages in Python 3 and a working ModernGL standalone context. These platforms are untested. Linux may need an active X display. Graphics drivers and encoders may vary.
- Run `python render.py --stills 2 9.5 16.45 18 25` to inspect single exposures without synthesizing audio. Run `python render.py --preview --height 720 --samples 1` after sound synthesis to make a quick preview.
- `finish.py` checks dimensions, duration and streams, decodes the release and writes 4:4:4 JPEG covers. `./clean.ps1` or `sh clean.sh` removes the standard mix, preview, movie and covers. It preserves the assets, source archive and manual test stills.

The release was checked by full decode, frame sampling across the cuts and impact, frame difference analysis and a listening pass. The measured mix was −16.1 LUFS integrated, −2.0 dBTP.
