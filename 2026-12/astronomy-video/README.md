# Looking Up · 仰望星空

An introduction to astronomy, narrated in English with English and Chinese captions. It begins with the sky anyone can see on a dark night and follows the light outward: the turning sky and the constellations, how we found our place around the Sun, what starlight tells us, the planets, the lives of stars, the galaxies and the universe as a whole. It ends with how to start observing tonight. No background is assumed.

| | Chapter | |
|---|---|---|
| | Opening | The Milky Way over ALMA, a stargazer, the Cosmic Cliffs |
| I | The turning sky · 转动的天空 | Daily motion, the celestial pole and Polaris, star trails, the celestial sphere, Orion and the 88 constellations, the ecliptic, the loop of Mars, the phases of the Moon |
| II | Finding our place · 找到我们的位置 | Ptolemy's epicycles, Copernicus, Kepler's ellipses and equal areas, Galileo's Moon and Jupiter's moons, Newton's gravity and his cannon |
| III | Messages in light · 光里的信息 | Telescopes as light buckets, the spectrum and its dark lines, Cecilia Payne, redshift and blueshift, the wavebands and the Pillars of Creation by Hubble and Webb, light-years and looking back in time |
| IV | The Sun's family · 太阳的家族 | The Sun, the rocky planets, the asteroid belt, the giants, the ice giants, Pluto and the comet cloud, the beach-ball scale, the Pale Blue Dot |
| V | The lives of stars · 恒星的一生 | Star birth, the Hertzsprung–Russell diagram, mass and lifetime, red giants and white dwarfs, supernovae and the guest star of 1054, neutron stars and black holes, stardust |
| VI | Island universes · 宇宙岛 | The Milky Way, Sagittarius A*, Leavitt's Cepheids, Hubble and Andromeda, Webb's First Deep Field, the expanding universe |
| VII | The whole universe · 整个宇宙 | The Big Bang, the microwave background, dark matter and dark energy, exoplanets, open questions |
| VIII | Your turn · 轮到你了 | Dark skies, star charts and binoculars |

## Goal

Introduce astronomy to a general audience, from the sky anyone can see tonight through the planets, the lives of stars and the galaxies to the universe as a whole, with the most beautiful real imagery available.

- **Narration:** English, female voice (coin flip)
- **Subtitles:** English-Chinese

## How it looks and sounds

The film is built on real pictures and real data. Photographs from Webb, Hubble, the ESO observatories, the Event Horizon Telescope, Voyager, Cassini, New Horizons and SDO carry the deep-space views. The night sky is drawn on the GPU from 41,000 stars of the HYG catalogue, each in its real place, brightness and colour, over the ESO Milky Way panorama aligned to the same sky. The star trails, the celestial sphere, Orion seen from the side, the loop of Mars in 2022–23, and the Pleiades and Jupiter in binoculars all come from that sky. The planets are lit, turning globes with clouds, night lights and Saturn's shadowed rings, painted with the Solar System Scope maps. Diagrams are drawn as fine gold lines on the dark, like the engraving on an astrolabe. The score is synthesized: slow pads, glass bells and deep blooms at the chapter turns, the supernova and the Big Bang.

## Watch

After a build, `out/Looking-Up.mp4` is the main film (1920 × 1080, 30 fps, stereo, open captions, 12:24) and `out/Looking-Up-compact.mp4` is a smaller copy. Caption files are `out/subtitles/astronomy.en.srt`, `out/subtitles/astronomy.zh.srt` and, with both languages, `out/subtitles/astronomy.en-zh.srt`. The covers are `out/cover.jpg` and `out/cover-vertical.jpg`. [CREDITS.md](CREDITS.md) lists the sources and the licence of every picture and data set.

## Rebuild

Needs Python 3.10 or later, FFmpeg and FFprobe on PATH with libx264, curl, and a GPU with OpenGL 3.3. Keep about 10 GB of memory, 4 GB of video memory and 3 GB of disk free. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux install the same packages and run `./build.sh`. Only Windows was tested.

The first run downloads the pictures, textures, star data, type and speech, so it needs an internet connection. Later runs reuse the files in `build/`. The texture host sometimes drops connections, and the download retries until each file opens. On Windows the build prefers Git's curl when the system curl fails. Set `CURL` to another curl if needed. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and speech.

Run one step with its name, for example `./build.ps1 sound`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. `python film.py still 101.5` draws one frame into `build/check`, and `python film.py sheet` draws three frames of every shot.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, with respellings for the voice |
| `voice.py`, `timeline.py` | speech through edge-tts, and the times shared by picture, sound and captions |
| `assets.json`, `assets.py`, `credits.py` | the pictures, textures and data, and their licences |
| `sky.py` | the star catalogue, constellation figures, cameras and planetary orbits |
| `engine.py` | the GPU renderer: pictures, the sky, globes, lines, type, bloom and grain |
| `scenes.py` | one function for each kind of shot |
| `film.py` | the list of shots, the covers and the render loop |
| `score.py` | the music, the sound of the big moments and the mix |
| `verify.py` | decodes the exports and checks streams, sync, motion, captions and covers |

## Choices

- The narrator is a female voice, chosen by coin flip.
- Orion's distances follow recent measurements (about 550 and 860 light-years). The 3D view places the stars at the catalogue distances, which differ a little.
- The Milky Way in chapter VI is a drawn spiral, not a map. The Sun's place and the scale are right; the arms are schematic.
- The Moon, Jupiter and the Pleiades in binoculars are drawn from the same data as the rest of the sky, with the Moon's terminator and Jupiter's moons placed for the picture.
