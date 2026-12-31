# Building Neuschwanstein · 新天鹅堡的建造

A 2 minute 55 second architectural short. A question about the castle's white walls leads beneath the stone facing and back to the ridge in 1868. Six animated studies alternate with a construction photograph, a painting, a wood engraving and two photochrom prints. English narration and English–Chinese subtitles accompany the score.

The diagrams explain sequence and function. They are not measured reconstructions. The terrain, machinery, foundation stone, masonry bond, openings and steelwork are illustrative. The two worksites share one simplified elevation to show their overlapping schedules. The cutaway isolates the brickwork before revealing the stone so both materials are legible. It does not establish the exact order in which the masons installed each facing block. See [sources and licences](CREDITS.md).

## Goal

Follow the construction from the ridge to the steel frame of the Throne Hall.

- **Narration:** English, female voice
- **Subtitles:** English-Chinese

## Watch

The main file is `out/Neuschwanstein.mp4`. The smaller `out/Neuschwanstein-compact.mp4` keeps the 1920 × 1080 frame and 24 fps. Both have stereo audio and open captions. The build also writes English and Chinese SRTs in `out/subtitles/`, the stereo mix `out/Ridge.wav`, and two JPEG covers in `out/`.

## Rebuild

Use the full repository including the neighbouring Euphoria sample downloader. Windows with Python 3.10, FFmpeg and FFprobe on PATH was used for production. FFmpeg must include libx264 and AAC. Install dependencies with `python -m pip install -r requirements.txt`, then run `./build.ps1`. No GPU or paid service is required. Keep several GB free for the piano sample library.

On macOS or Linux use Python 3, install the same packages and set SERIF, ENGLISH and CHINESE to readable font file paths before running `sh build.sh`. Use a serif, a bold Latin sans and a Simplified Chinese sans. Font metrics can affect layout. The defaults are Georgia, Segoe UI Bold and Microsoft YaHei. Only Windows was tested.

The first build contacts Wikimedia, Internet Archive and the Microsoft online speech service through edge-tts. The latter receives the English script. Service availability, voice and timing can change. Reuse cached speech MP3s in build/ to retain the original takes. The five numbered JPEGs in build/ correspond to [images.json](images.json). If a download is rate limited, save the specified file under the matching number and run the build again. Keep these inputs and the shared piano library outside Git.

Run `python film.py sample` after a build for a contact sheet. Run `python verify.py` to decode both exports, compare audio at each cue and check dimensions, movement, caption counts and cover sampling. Run `./clean.ps1` or `sh clean.sh` to remove generated exports and preview files while preserving cached inputs.
