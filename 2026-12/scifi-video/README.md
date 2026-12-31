# Tomorrow, Imagined · 想象明天

A history of science fiction for everyone, narrated in English with English and Chinese captions. It begins with the Moon and with Lucian of Samosata, who sent a ship there on a whirlwind in the second century and called his story a pack of lies. It follows the question at the heart of the genre, *what if?*, through eight ages, each drawn in its own manner, and ends where it began, under the Moon, with the question still open. No background is assumed.

| | Chapter | |
|---|---|---|
| | Opening | The Moon over a night sea; Lucian's *A True Story*; "what if?"; the Moon as each age drew it |
| I | Other worlds · 别处的世界 | Kepler's *Somnium* and the view of the Earth from the Moon, Godwin's swans, Cyrano's fireworks, Margaret Cavendish's *Blazing World*, Mercier's year 2440 |
| II | The Modern Prometheus · 现代普罗米修斯 | The summer without a summer, the Villa Diodati, Mary Shelley, *Frankenstein* and the question of what we owe to what we build, *The Last Man* |
| III | Extraordinary voyages · 奇异旅行 | Verne and Hetzel, the balloon, the centre of the Earth, the Nautilus, the shot to the Moon and the splashdown, the machines that followed, Robida's téléphonoscope, Wells's Time Machine and Martians |
| IV | Machines and dreams · 机器与梦 | Méliès's *A Trip to the Moon*, Rokeya Sakhawat Hossain's Ladyland, Forster's Machine, Čapek's robots, Zamyatin's *We*, Tsiolkovsky and Goddard, Lu Xun |
| V | The golden age · 黄金时代 | Gernsback and *Amazing Stories*, the pulps and the first Worldcon, Campbell, Asimov's laws, Clarke's orbit, the atomic bomb, Huxley and Orwell, Godzilla, Sputnik |
| VI | Inner space · 内太空 | The New Wave, *Dune*, Le Guin, Lem, the Strugatskys, *Star Trek* and the Shuttle Enterprise, *2001* and Earthrise, Apollo 11, Dick, Delany, Butler, *Star Wars* |
| VII | Cyberspace · 赛博空间 | Home computers, Gibson's *Neuromancer*, cyberpunk and *Blade Runner*, *Akira* and *Ghost in the Shell*, *Parable of the Sower* and Afrofuturism, the Web and the metaverse |
| VIII | Many worlds · 众声 | Liu Cixin's *Three-Body Problem*, the Hugo in translation, Worldcon in Chengdu, Jemisin, Okorafor, Ted Chiang, Hao Jingfang, climate fiction, machines that talk |
| | Closing | Rehearsing tomorrow; Lucian, Aldrin and Earthrise; the Moon and the question |

## Goal

Introduce the history of science fiction to a general audience, from Lucian's voyage to the Moon through Shelley, Verne and Wells, the pulps and golden age, the New Wave and Apollo, and cyberpunk to the world-wide science fiction of today, each age shown in its own visual style.

- **Narration:** English, male voice (coin flip)
- **Subtitles:** English-Chinese

## How it looks and sounds

Every age imagined the future in its own style, so the film changes its look with each chapter while the narration and captions stay the same. The seventeenth century is printed on old paper, with an engraved Moon whose lines follow the globe and cross in its shadows; the Gothic chapter is a rainy night with lightning; Verne's age sits in Hetzel's red-and-gold bindings and wood engravings; the silent-film age flickers through a projector, scratched and dusty, with a black Art Deco intertitle; the pulps are printed in two-ink halftone under a sunburst; the space age is warm Kodachrome; the eighties glow on a curved cathode-ray tube with scanlines and a vector-wireframe Moon; and the present is clean and clear. Each chapter card shows the Moon as its age drew it: engraved, storm-wrapped, as Bayard and de Neuville's engraving, as Méliès's Man in the Moon, in pulp halftone, as a photograph, in wireframe and as it looks today. The covers cut one Moon into those eight strips.

The pictures are real: Beardsley's Lucian, the first printings of Kepler, Godwin, Cyrano and Mercier, the 1831 *Frankenstein*, Hetzel's Verne, Robida's airships, Corrêa's Martians, Méliès's own film, the R.U.R. robots on stage in 1923, Goddard's first rocket, the first *Amazing Stories*, Frank R. Paul's covers, the Shuttle Enterprise rolled out with the cast of *Star Trek*, Earthrise, Aldrin on the Moon, Chiba and Kabukichō at night, the first web server, and photographs of the writers. Between them the film draws what the stories imagined: Kepler's Earth hanging in the Moon's sky, Cavendish's second world joined at the pole, Ladyland's sun, Forster's cells, Zamyatin's glass city, Clarke's ring of relay satellites, the ocean of Solaris, cyberspace, and the three suns of Trisolaris, whose chaotic orbits are integrated for real.

The score sets one question to music: a rising five-note motif that stops short of home. Each age plays it in its own voice: a lyre under the Moon, harpsichord and recorder, a music box in the storm, a waltz on the piano, a silent-film pianist, a theremin over vibraphone and walking bass, analogue synthesizers, eighties polysynths and drum machines, and at last a piano with strings, where the motif comes home. Beneath it run the sounds of the stories: wind, fireworks, a clock running years forward, thunder, a cannon, the sea, a projector, a typewriter, Sputnik's beeps, Apollo's radio tone, a dead television channel and a modem's handshake. All of it is synthesized except the piano, which is the Salamander Grand Piano.

## Watch

After a build, `out/Tomorrow-Imagined.mp4` is the full-quality master (1920 × 1080, 30 fps, stereo, open captions, 15:15) and `out/Tomorrow-Imagined_compressed.mp4` is the copy for sharing and uploading. Caption files are `out/subtitles/scifi.en.srt`, `out/subtitles/scifi.zh.srt` and, with both languages, `out/subtitles/scifi.en-zh.srt`. The covers are `out/cover.jpg` and `out/cover-vertical.jpg`. [CREDITS.md](CREDITS.md) lists the sources and licence of every picture and clip, the facts the script relies on, and the terms that may limit publishing.

## Rebuild

Needs Python 3.10 or later, FFmpeg and FFprobe on PATH with libx264, and a GPU with OpenGL 3.3. Keep about 8 GB of memory, 2 GB of video memory and 3 GB of disk free. Tested on Windows 11; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the pictures, the Méliès film, the Moon and Earth maps, the type and the speech, so it needs an internet connection; later runs reuse the files in `build/`. Wikimedia Commons refuses scripted downloads of many original files and limits how fast a script may ask, so the build asks for its standard thumbnail widths (3840, 1920, 1280, 960 or 500 pixels), waits when asked to, and can take an hour the first time. The piano samples are shared with [Euphoria](../euphoria-video/) in `../euphoria-video/assets/piano`; if they are missing, the sound step downloads them with that film's `assets.py`. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and speech.

Run one step with its name, for example `./build.ps1 sound`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. `python film.py still 101.5` draws one frame into `build/check`, and `python film.py sheet` draws three frames of every shot. The picture is drawn in five parts side by side; after a change to one stretch of the film, `python film.py redo 3` draws only that part again and splices it into `build/picture.mp4` without re-encoding the rest. Set `DRAFT=1` to draw grey stand-ins for pictures that have not been downloaded yet.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions, with spellings for the voice where names mislead it |
| `voice.py`, `timeline.py` | speech through edge-tts, and the times shared by picture, sound and captions |
| `cues.py` | moments both picture and sound need: fireworks, the years running on, lightning, the cannon, the splashdown, the typewriter, Sputnik, Apollo, the static |
| `assets.json`, `assets.py`, `credits.py` | the pictures, footage, maps and type, and their licences |
| `engine.py` | the GPU renderer: pictures, prints and footage, globes (photographic, engraved or in halftone), lines, points, type, bloom and grain, and the looks of the eras |
| `kit.py` | shared pieces: shot time, the looks, labels, mounted prints, starfields, the Moon of each age and the chapter cards |
| `scenes_a.py`, `scenes_b.py` | one function for each shot, from the opening to the silent-film age, and from the pulps to the closing |
| `film.py` | the list of shots and their looks, the covers and the render loop |
| `score.py` | the music, the sounds of the stories and the mix |
| `verify.py` | decodes the exports and checks streams, sync, motion, captions, covers and the compressed copy |

## Choices

- The narrator is a male voice, chosen by coin flip.
- The film gives each work a short label in English and Chinese with its author and year; most of the works it names after 1930 are still under copyright, so it shows their authors, the real world around them, or pictures drawn for the film, never their covers or stills.
- Asimov's Three Laws and Lucian's line are paraphrased; nine words of *Neuromancer*'s first sentence are quoted.
- Clarke's ring of satellites is drawn at about half the true distance so that the Earth stays large in the frame; the three-body orbits are real integrations, scaled to fit.
- Sputnik's beeps, the Apollo tone and the modem are synthesized sketches, not recordings.
- The lightning in the Gothic chapter flashes at most twice in any second, inside the usual limit of three flashes a second for viewers sensitive to flashing light.
- The compressed copy is encoded at CRF 19 with x264's fast P-skip turned off and dark-area adaptive quantization (`no-fast-pskip=1:aq-mode=3`), so that the slow drift of stars and the dark seas keep their motion; it measures SSIM 0.993 against the master.
