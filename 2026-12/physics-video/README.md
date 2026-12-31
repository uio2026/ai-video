# How the World Works · 万物之理

An introduction to physics for everyone, narrated in English with English and Chinese captions. It starts with a drop of water falling into a pool and asks why things happen as they do. Then it follows four centuries of answers: Galileo's ramps and Newton's laws, gravity from the apple to Neptune, energy and its conservation, heat as the motion of atoms, electricity, magnetism and light, waves and interference, relativity, the quantum and the inside of the atom. It ends with what physics still does not know, and back at the water. No background is assumed.

| | Chapter | |
|---|---|---|
| | Opening | A drop falls into still water; the Sun; the language of mathematics; the Earth, the Solvay Conference, the Earth at night |
| I | Motion · 运动 | Aristotle, Galileo's ramp with bells at 1, 4, 9 and 16, the hammer and the feather on the Moon, inertia, Newton's three laws, Artemis I |
| II | Gravity · 引力 | The apple and the Moon, Newton's cannon, the inverse square, the discovery of Neptune |
| III | Energy · 能量 | A pendulum trading motion for height, the forms of energy, Newton's cradle and momentum, Emmy Noether's symmetries |
| IV | Heat · 热 | Atoms shaking in metal, Brownian motion, a gas under pressure, mixing and entropy, the arrow of time |
| V | Electricity and magnetism · 电与磁 | Charges and field lines, Faraday's lines of force and iron filings, induction and generators, Maxwell's equations, the electromagnetic wave and spectrum |
| VI | Waves and light · 波与光 | Two sources interfering on water, Young's two slits, the speed of light |
| VII | Relativity · 相对论 | The same speed of light for everyone, Einstein in 1905, the light clock, E = mc², curved spacetime, GPS, LIGO |
| VIII | The quantum · 量子 | Planck's glowing metal, photons, atomic energy levels and spectra, electrons through two slits one at a time, uncertainty, chips and lasers |
| IX | Inside matter · 物质深处 | Rutherford's gold foil, the atom as a stadium, protons, neutrons and quarks, the four forces, the Standard Model and the Higgs boson |
| X | What we don't know · 未解之谜 | Dark matter in the Bullet Cluster, gravity and the quantum, a last drop |

## Goal

Introduce physics to a general audience, from motion, gravity, energy and heat through electricity, magnetism and light to relativity, the quantum and the inside of matter, with the most polished visuals possible.

- **Narration:** English, male voice (coin flip)
- **Subtitles:** English-Chinese

## How it looks and sounds

The experiments are rendered on the GPU in two original engines written for this film. A small raymarched studio lights polished objects on a dark stage with soft shadows and reflections: Galileo's wooden ramp with brass gates, a brass pendulum, a chrome Newton's cradle, a copper coil with a magnet, a ball of metal heated until it glows, and a nucleus of protons and neutrons opening onto three quarks. An analytic water surface carries real wave physics: drops send out spreading packets of rings, two steady sources interfere, and a plane wave passes two slits and spreads into bands. Fields, orbits, gases and electrons are simulated and drawn as fine lines and glowing points; the formulas are typeset in Computer Modern. Real photographs and NASA footage carry the history and the wider world: portraits from Aristotle to Rutherford, the Apollo 15 hammer and feather, the Artemis I launch, the Sun, LIGO and the ATLAS detector. The score is synthesized: slow pads and glass bells with a soft, clockwork pulse, and the sounds of the experiments themselves (drops, Galileo's bells a second apart, the cradle's clicks, two light clocks ticking at different rates, LIGO's chirp).

## Watch

After a build, `out/How-the-World-Works.mp4` is the full-quality master (1920 × 1080, 30 fps, stereo, open captions, 11:44) and `out/How-the-World-Works_compressed.mp4` is the copy for sharing and uploading. Caption files are `out/subtitles/physics.en.srt`, `out/subtitles/physics.zh.srt` and, with both languages, `out/subtitles/physics.en-zh.srt`. The covers are `out/cover.jpg` and `out/cover-vertical.jpg`. [CREDITS.md](CREDITS.md) lists the sources and licence of every picture and clip, and the facts the script relies on.

## Rebuild

Needs Python 3.10 or later, FFmpeg and FFprobe on PATH with libx264, curl, and a GPU with OpenGL 3.3. Keep about 8 GB of memory, 2 GB of video memory and 3 GB of disk free. Tested on Windows 11; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the pictures, footage, textures, type and speech, so it needs an internet connection; later runs reuse the files in `build/`. Wikimedia Commons refuses scripted downloads of many original files, so the build asks for its standard thumbnail widths (3840, 1920 or 1280 pixels) and its transcoded video renditions. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and speech.

Run one step with its name, for example `./build.ps1 sound`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. `python film.py still 101.5` draws one frame into `build/check`, and `python film.py sheet` draws three frames of every shot.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py`, `timeline.py` | speech through edge-tts, and the times shared by picture, sound and captions |
| `cues.py` | moments both picture and sound need: drops, the ramp's bells, the cradle, the pendulum, the clocks, the chirp |
| `assets.json`, `assets.py`, `credits.py` | the pictures, footage and textures, and their licences |
| `engine.py` | the GPU renderer: the raymarched studio, the water, pictures, footage, globes, lines, type, formulas, bloom and grain |
| `kit.py` | shared pieces: shot time, labels, portraits, chapter cards, field lines, gases |
| `scenes_a.py`, `scenes_b.py`, `scenes_c.py` | one function for each kind of shot, by chapter |
| `film.py` | the list of shots, the covers and the render loop |
| `score.py` | the music, the sounds of the experiments and the mix |
| `verify.py` | decodes the exports and checks streams, sync, motion, captions, covers and the compressed copy |

## Choices

- The narrator is a male voice, chosen by coin flip.
- The atom diagrams, the magnet's field (two poles standing in for a dipole), the gas and the Brownian grain are drawn for the eye, not to scale. The electron pattern and the two-slit bands follow the two-slit intensity.
- The LIGO waveform and its chirp are sketches of the signal's shape, raised in pitch to be heard, not the recorded data.
- The hammer and feather footage is NASA's 1971 television, shown small in a frame because the only rendition Commons serves to scripts is 480 lines.
