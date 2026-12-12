# Lightspan

In 2841, two orbital construction crews are working fourteen light-years apart. At Pelago and Orison they fit the final sections of two enormous gates. A field of solar collectors opens like flowers. The first ships leave Pelago and reach Orison before the last ship has departed.

## Watching

- `out/Lightspan.mp4` is the high-bitrate master. `out/Lightspan-compact.mp4` is the smaller viewing copy. Both are 1920 × 1080 H.264 at 24 fps with 48 kHz stereo AAC and run for 74⅔ seconds. The film has brief English location titles, no dialogue and two bright transitions.
- `out/Two Shores.wav` contains the original score and effects mix at 48 kHz, 16-bit stereo.
- `cover.jpg` and `cover-vertical.jpg` are separately framed 4:4:4 JPEG posters. All media is generated locally and excluded from Git.

## Rebuilding

The reference build used Windows, Python 3.10, an AMD Radeon RX 6750 XT, FFmpeg and FFprobe. Install Python 3.10 or later and FFmpeg with libx264, AAC and FFprobe on PATH. Use desktop OpenGL 3.3 or later with a 4096-pixel shadow texture and floating-point render targets. The reference titles use Segoe UI and Segoe UI Light. DejaVu Sans and Arial are fallbacks. To use a different font, set `LIGHTSPAN_FONT` to the path of a local TrueType file and check the text fit. There are no external media assets, subscriptions or paid services.

From this folder, install the packages with `python -m pip install -r requirements.txt`. Run `./build.ps1` in PowerShell to synthesize the sound, print both covers, render the picture, encode the films and verify them. On Linux or macOS with a suitable OpenGL context, use `python3` and `sh build.sh`. The Unix launchers are untested. A working graphics context may require a desktop session. Allow several minutes and at least 1 GB of free space. The build replaces generated media of the same names.

For a contact sheet, run `python render.py 3 10 17 23 28 35 41 46 51 56 61 69` and open `build/proof.jpg`. Run `python verify.py` against an existing build to decode both files and check timing, dimensions, motion, audio length and JPEG sampling. To remove the rendered media and picture intermediate, use `./clean.ps1` or `sh clean.sh`. Save any edits to those outputs elsewhere first.

## Inside the production

- `yard.py` generates the hulls, tower districts, induction tracks, tugs and articulated solar leaves. `cut.py` choreographs the two gates and the 16-beat solar sequence. Each main ring has 48 sectors and two counter-rotating tracks.
- `render.py` draws the instanced geometry with shadow maps. The GLSL shaders shade the metal and glass, build the planets and stars, animate the vortex and apply the optical effects. `record.py` combines three shutter samples per frame, each rendered at 3840 × 2160 and reduced to 1080p. It also places the titles and renders both posters.
- `score.py` synthesizes the score at 90 bpm, including a four-note bell figure, evolving strings, a brass line and industrial percussion. The score pauses before the gates open and again before the camera crosses. `publish.py` muxes the mix with the picture and encodes the compact version locally.

See [credits and licensing](CREDITS.md).
