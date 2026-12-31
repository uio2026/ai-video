# Twelve Days in France · 法国十二日

A five-minute travel guide for a first trip built around the railway: Paris, Strasbourg, Lyon, Avignon and Nice in twelve days, without a car. It covers when to go, when to book, which days the big museums close, what to order and which side of the train to sit on. English narration with English and Chinese captions.

The camera appears to move through still photographs. A depth map is estimated for each one, and the renderer shifts near and far parts by different amounts. Drone footage, a relief map built from elevation data, and enamel street-sign plaques carry the rest. The waltz is written for the film. Chapters begin on its bar lines and cuts fall on its beats.

Travel facts were checked in December 2026. [CREDITS.md](CREDITS.md) lists the sources for them and the author and licence of every picture. Opening days, fares and train times change.

## Goal

A practical first-trip guide to France by train (Paris, Strasbourg, Lyon, Avignon, Nice): when to go, what to book, what to eat, with a polished look built on real photographs, footage and a relief map.

- **Narration:** English, female voice
- **Subtitles:** English-Chinese

## Watch

After a build, `out/Twelve-Days-in-France.mp4` is the main film (1920 × 1080, 30 fps, stereo, open captions) and `out/Twelve-Days-in-France-compact.mp4` is a smaller copy. Caption files are `out/subtitles/france.en.srt` and `out/subtitles/france.zh.srt`. The covers are `out/cover.jpg` and `out/cover-vertical.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg and FFprobe on PATH with libx264, and a GPU with OpenGL 3.3. Keep about 10 GB of memory and several GB of disk free. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux install the same packages, set `CHINESE` to the path of the variable Noto Sans SC font, and run `./build.sh`. The default path is the copy that ships with Windows 11. Only Windows was tested.

The first build downloads the pictures and clips from Wikimedia Commons, elevation tiles from AWS Open Data, map lines from Natural Earth, the Bricolage Grotesque font, the Depth Anything V2 Small model and the piano samples shared with `euphoria-video`. Commons limits how fast large files can be fetched, so the script pauses between clips and waits eleven minutes when asked to slow down. Run it again if it stops, since finished files are kept. The English script is sent to Microsoft's speech service through edge-tts. Keep `build/voice` to preserve the original takes.

Run one or more steps by name, for example `./build.ps1 sound export`. The steps are `assets`, `prepare`, `sound`, `picture`, `covers`, `export` and `verify`. For a quick look, `python film.py sample` writes contact sheets and `python film.py still 12 34.5` writes single frames to `build/check`.

`./clean.ps1` or `./clean.sh` removes rendered output and keeps downloads and speech.

## Files

| File | Purpose |
| --- | --- |
| `plan.py` | Every shot, plaque and spoken line, in running order |
| `assets.json`, `assets.py`, `credits.py` | Pictures and clips, how they are fetched, and the credits |
| `voice.py`, `timeline.py` | Narration, and the timing shared by picture and sound |
| `depth.py`, `terrain.py` | Depth maps for the photographs, and the relief map |
| `film.py`, `signs.py`, `shaders/` | The renderer, plaques and captions |
| `score.py` | The waltz, location sound and mix |
| `verify.py` | Checks on the finished exports |
