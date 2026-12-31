# Don't Stop the Line · 别停线

A history of the car industry, told through the people who stopped it.

In 1984, in a plant in Fremont, California, some experienced car workers were shown a rope and told that they might pull it. For seventy years there had been one rule above all the others: don't stop the line. The film follows that line from a horse in New York to a hall in Beijing where the robots could work in the dark, and looks at everyone who brought it to a halt: strikers who sat down in Flint, a war, an oil embargo, a loom, a bank, a missing chip.

An electric car has been parked beside the line since 1900, when more than a third of American-made cars were electric. In every age it asks whether it is time.

| | Chapter | Years | |
|---|---|---|---|
| | The cord | 1984 | A rope, and a question |
| 1 | The Horse | 1769–1899 | Benz, a drive without permission, and Paris |
| 2 | Three Ways to Go | 1896–1912 | Steam, electricity and petrol |
| 3 | Ninety-Three Minutes | 1903–1914 | Ford's line, and what the five dollars cost |
| 4 | Any Colour | 1920–1929 | Sloan, credit, last year's model, and lead |
| 5 | Sit Down | 1930–1937 | The Hunger March and Flint |
| 6 | Europe Takes Notes | 1919–1939 | Citroën, Lingotto, the Austin Seven |
| 7 | No Cars Today | 1938–1945 | The KdF car, forced labour, Willow Run |
| 8 | Small Cars | 1945–1972 | A major, a Beetle, eggs, and an engine sideways |
| 9 | Fins | 1948–1965 | Dynamic obsolescence and the Utopian Turtletop |
| 10 | The Second Collision | 1955–1975 | Belts, Nader, and a man who smelled the smog |
| 11 | The Cord | 1924–1990 | Toyota, Lordstown, oil, Vincent Chin, NUMMI |
| 12 | Everywhere | 1956–2009 | Brazil, India, Korea, mergers and trucks with carpets |
| 13 | The Bank | 2008–2015 | Three jets, a bankruptcy, and a car that told lies |
| 14 | Is It Time? | 1990–2026 | The EV1, China, a chip, and who pulls the cord |

## Goal

Tell the history of the whole car industry in depth, for curious general viewers: who made cars, who worked, who paid and who asked questions, and why the industry moved from Europe to Detroit, to Japan and Korea, and to China.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's British voice `bm_george`, dry and unhurried
- **Subtitles:** English-Chinese

The film is funny where the subject allows. The Hunger March, forced labour, the children of Rühen, crash deaths, Vincent Chin and the workers of Bayway are told in plain words, with photographs and type instead of toys. Legends are called legends: the manure article nobody has found, Bertha Benz's drive as the family told it, the stranger with the crank, the black paint.

## How it looks and sounds

The history is played by tin toys on one conveyor that never quite ends. The cars are made the way tin toys were made: a flat sheet is printed first, with windows, doors and passengers, and bent into shape afterwards. There are thirty of them, from an electric brougham to a robotaxi, and two that were never built, the Intelligent Whale and the Utopian Turtletop. The factory changes its walls with the decade.

Between the toys there is real film: Ford's own reels from Highland Park and Willow Run, *Master Hands* of 1936 from a 4K scan, General Motors' dream cars dancing in 1956. A small plate says what is on the screen when it is from another year or place than the sentence.

There is one tune. Its first four notes say the title: short, short, short, long. Every age plays it in the manner of its day. The music has the same rule as the line, so when somebody stops the line, the music stops too.

## Watch

After a build, `out/Dont-Stop-the-Line.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 15 chapter marks, 46:41). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg` and `out/cover-vertical.jpg`. [translation.md](translation.md) sets the narration beside the Chinese subtitles. [CREDITS.md](CREDITS.md) lists every picture, film and sound with its terms; the sources of the facts are in the [production plan](../../docs/superpowers/plans/2026-12-23-cars-film.md#facts-as-the-film-will-say-them).

## Rebuild

Needs Python 3.10 or later, FFmpeg and FFprobe with libx264 on PATH, Blender 5 on PATH or named in the `BLENDER` variable, a graphics card with 6 GB of memory, and 25 GB of disk. Nothing is paid for. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads about 4 GB. Wikimedia Commons slows down busy clients, and the script waits when told to. Rendering the toys is the long step: about three and a half hours on a mid-range card. Drawing the film takes another hour or more, and it can run beside the toys. Set `WORKERS` to the number of Blender processes; each needs about 2 GB of graphics memory, and too many are slower than two. A build that is stopped goes on where it was.

`./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads, the recorded speech and the toy frames. Add `toys` to remove those frames too.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `print`, `toys`, `clips`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet 09` puts a frame of every picture of chapter 9 on `build/look/film_09.jpg`
- `python film.py still 1512.4` draws one frame
- `blender -b --factory-startup -P toys/run.py -- still 09.grow.grow@3,11` draws a toy scene at two moments
- `python readings.py build/mix.wav` lets a speech recogniser write down the finished sound and lists what differs from the script
- `python score.py master` repeats only the last step of the sound, loudness and peaks

| File | Purpose |
|---|---|
| `script.txt`, `script.py` | the narration in English and Chinese, and how names are pronounced |
| `shots.py` | which picture belongs to which sentence |
| `voice.py` | speech, and the time of every word and caption |
| `archive.json`, `photos.json`, `sounds.py`, `assets.py` | archive films, photographs and sounds, and their download |
| `toys/cars.py`, `print.py`, `tin.py`, `build_cars.py` | the cars as numbers, the printed sheets, the bending, the assembly |
| `toys/props.py`, `labels.py`, `scene.py` | people, horse, robots, rope and line; signs; clock and camera |
| `toys/scenes_a.py`, `scenes_b.py`, `scenes_c.py` | one function for each toy scene |
| `cards.py`, `film.py` | captions, type and diagrams; the renderer |
| `score.py` | music, noises and the mix |
| `cover.py`, `verify.py`, `papers.py` | covers; checks of the export; credits and the bilingual script |

## Choices

- The film is 1080p. Most of the archive film exists only at 480 lines, so 4K would have enlarged grain.
- Old film shot at 16 to 18 frames a second is slowed to a natural pace.
- The well-known claim that Ford found a loss of 30 pounds on every Mini is left out, because it is disputed.
- Figures for 2026 are forecasts and are called that. They are from December 2026.
