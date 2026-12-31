# The Standard Model · 标准模型

An introduction to the Standard Model of particle physics, narrated in English with English and Chinese captions. It opens on a real collision recorded at CERN at 12:45:27 on 6 September 2012. Nobody watching can read it yet. The film builds the theory one piece at a time, then comes back to the same tracks and reads them.

No physics is assumed. People who already know some will find real data, current values and the reasons behind the pieces.

| | Chapter | |
|---|---|---|
| | The collision | 168 tracks, four of which may come from a Higgs boson |
| 1 | What you are made of · 你由什么组成 | Electron, nucleus, quarks, neutrino |
| 2 | Ripples · 涟漪 | Fields, antimatter, the two families of particles |
| 3 | Three forces · 三种力 | Symmetry, light, gluons, where your weight comes from, the weak force |
| 4 | Three of everything · 一切都有三份 | The generations, 100,000 real muon pairs, why not four |
| 5 | The weight of empty space · 真空的分量 | The Higgs field, from 1964 to 2012 |
| 6 | All of it · 全部 | The equation on the stone at CERN, the full table, the particles heard in order |
| 7 | What it leaves out · 它没有说的 | Gravity, dark matter, neutrino mass, antimatter, nineteen numbers, the W |
| | The collision again | The same event, read line by line |

## Goal

Introduce the Standard Model of particle physics with its history and evidence, from the electron to the Higgs boson and what the theory leaves out, so that a viewer can read one real CERN collision.

- **Narration:** English, female voice
- **Subtitles:** English-Chinese

## How it looks and sounds

Everything is drawn in beads of light, like tracks in a bubble chamber, with the small crosses that such photographs carry for measuring. The collision, the muon pairs and the four-lepton events are drawn from the CMS record. Chapters open over real bubble-chamber photographs.

Each particle sounds a note set by its mass, and those notes make the tune of the score. The photon and the gluon have no mass and no note. In chapter 6 the rest are played from the electron to the top quark.

## Watch

After a build, `out/StandardModel.mp4` is the main film (1920 × 1080, 60 fps, stereo, open captions) and `out/StandardModel-compact.mp4` is a smaller copy. Caption files are `out/subtitles/standard-model.en.srt`, `out/subtitles/standard-model.zh.srt` and, with both languages, `out/subtitles/standard-model.en-zh.srt`. The covers are `out/cover.jpg` and `out/cover-vertical.jpg`. [CREDITS.md](CREDITS.md) lists the data, the sources and the licence of every picture.

## Rebuild

Needs Python 3.10 or later, FFmpeg and FFprobe on PATH with libx264, and a GPU with OpenGL 3.3. Keep about 8 GB of memory and 6 GB of disk free. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux install the same packages and run `./build.sh`. Only Windows was tested.

The first run downloads the collision data, pictures, type and speech, so it needs an internet connection. Wikimedia Commons slows down busy clients. The script waits when told to, which can take an hour. Later runs start from the files in `build/`. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and speech.

Run one step with its name, for example `./build.ps1 sound`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. `python film.py still 101.5` draws one frame into `build/check`, and `python film.py sheet` draws three frames of every shot.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, with the words the voice needs respelled |
| `physics.py` | the particles and their values, the notes, and the CMS data |
| `timeline.py` | times shared by picture, sound and captions, measured from the speech |
| `film.py` | the list of shots, the covers and the renderer's main loop |
| `scenes1.py`, `scenes2.py` | one function for each kind of shot |
| `parts.py`, `stage.py`, `shaders/` | shared pieces, and drawing on the GPU |
| `score.py` | the music, the sounds of each scene and the mix |
| `assets.json`, `assets.py`, `credits.py` | the pictures and data, and their licences |
| `readings.py` | optional: a speech recogniser writes down what the voice says |
| `verify.py` | decodes the exports and checks streams, sync, motion, captions and covers |

## Choices

- The film is 1080p at 60 frames a second, because most of it is moving points of light.
- Masses are those of the 2026 *Review of Particle Physics*.
- The final event is called a candidate. Other processes can leave the same four tracks, and the film says so.
- Particles have no look. [CREDITS.md](CREDITS.md) says which pictures are data and which are drawings.
