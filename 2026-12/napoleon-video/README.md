# Le Nom effacé · The Erased Name · 被抹去的名字

A film in French, with French and Chinese captions, about the life of Napoleon and what is left of it.

In a Vienna archive there is a page with a hole in it. It is the title page of Beethoven's third symphony, and the word scraped away is *Bonaparte*. The film follows that name: the *u* its owner dropped on the road to Italy, the crown that replaced it with a first name, the signature that shrank as the Empire grew, and the blank stone on Saint Helena, where his companions and his jailer could not agree on what to carve.

It sets the record beside the legend. Twenty thousand Russians drowned at Austerlitz in the official bulletin, and two or three bodies lay in the pond when it was drained. The laws, schools and institutions that still stand are here. So are the beach at Jaffa, the slavery restored by a decree that never uses the word, article 213, and three million dead soldiers.

| | Chapter | Years | |
|---|---|---|---|
| | La page | 1804 | The hole in the title page |
| 1 | Buonaparte | 1769–1796 | Corsica, Brienne, Toulon, Vendémiaire |
| 2 | Bonaparte | 1796–1799 | Italy, Egypt, Brumaire |
| 3 | Bonaparte, P. C. | 1799–1804 | The Civil Code, slavery restored, the Duke of Enghien |
| 4 | Napoléon | 1804–1807 | The coronation, Austerlitz, Eylau, the Empire at its height |
| 5 | Napol. | 1808–1812 | Censorship, Spain, conscription, Russia |
| 6 | Np | 1813–1815 | Leipzig, Elba, the Hundred Days, Waterloo |
| 7 | General Buonaparte | 1815–1821 | Saint Helena |
| 8 | Napoléon | 1821–2021 | The legend, the legacy, the count of the dead |
| | La page | 1806 | What Beethoven wrote in place of the name |

## Goal

Introduce Napoleon's life and impact in depth, in French, through the changes and erasures of his name: the record beside the legend, and the contested and dark sides beside the achievements.

- **Narration:** French, male voice (by request)
- **Subtitles:** French-Chinese

## How it looks and sounds

One painted lead soldier stands for a thousand men, from first to last. Thirty-eight of them cross into Italy. Austerlitz and Waterloo are played on modelled ground made from real elevation data. Four hundred and twenty-two march into Russia on an engraved map and ten come back, following the figures on Charles Minard's chart of 1869. At the end, three thousand stand in the dark.

Between the battles the camera moves into paintings by David, Gros, Goya, Girodet and others. Names are written on paper with a pen, and scraped off with a knife when the story removes them.

The score is the symphony itself, in a public-domain recording. Its Maggiore breaks out with the sun at Austerlitz, the coda of its first movement closes the years of victory, and its funeral march comes apart on the road from Moscow.

## Watch

After a build, `out/Le-Nom-efface.mp4` is the main film (1920 × 1080, 30 fps, stereo, open French and Chinese captions) and `out/Le-Nom-efface-compact.mp4` is a smaller copy. Caption files are `out/subtitles/napoleon.fr.srt`, `out/subtitles/napoleon.zh.srt` and, with both languages, `out/subtitles/napoleon.fr-zh.srt`. The covers are `out/cover.jpg` and `out/cover-vertical.jpg`. [translation.md](translation.md) sets the narration beside its English meaning and the Chinese captions. [CREDITS.md](CREDITS.md) lists the sources and the terms of every picture, clip and sound.

## Rebuild

Needs Python 3.10 or later, FFmpeg and FFprobe on PATH with libx264, Blender 5 on PATH or named in the `BLENDER` variable, and a GPU with OpenGL 4.3. Keep 12 GB of memory and 30 GB of disk free. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux install the same packages and run `./build.sh`. Only Windows was tested.

The first run downloads about 3 GB, so it needs an internet connection. Wikimedia Commons slows down busy clients, and the script waits when told to. Filming the table takes two to four hours on a mid-range GPU, and drawing the film about one more. Later runs start from the files in `build/`. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads, the speech and the filmed table. Add `frames` to remove that too.

Run one step with its name, for example `./build.ps1 sound`. The steps are `assets`, `prepare`, `table`, `sound`, `picture`, `covers`, `export` and `verify`. The picture is drawn in one-minute parts, so `python film.py part 12` followed by `./build.ps1 picture export` redoes one minute. `python film.py still 101.5` draws one frame into `build/look`.

| File | Purpose |
|---|---|
| `script.py` | the narration in French, Chinese and English |
| `shots.py` | every shot and every line of writing, tied to the spoken lines |
| `assets.json`, `assets.py` | the pictures and their notes, the footage, the sounds |
| `table/` | the figures, maps and battlefields, and the scenes played on them in Blender |
| `film.py`, `letters.py`, `shaders/` | the renderer, the lettering and the paper |
| `depth.py` | enlarges small pictures and estimates depth |
| `score.py` | the cut of the symphony, the sounds and the mix |
| `cover.py` | the covers |
| `readings.py` | optional: a speech recogniser writes down what the voices say |
| `verify.py` | decodes the exports and checks streams, sync, motion, captions, fonts and covers |

## Choices

- The film is 1080p. Several of the paintings exist online at little more than that size.
- The signatures are lettered for the film after the forms Napoleon used. They are not facsimiles.
- Minard's figures are for the main column. Detached corps are shown waiting beside the road, and rejoin where he says they did.
- Positions on the battlefields are simplified and heights are exaggerated. The map of the Empire is pieced together from modern regions.
- Many of the paintings were made long after the events. The note in the corner gives the date when it is known.
