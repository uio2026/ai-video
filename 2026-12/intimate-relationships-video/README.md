# Some Assembly Required · 需自行组装

A toaster comes with a forty-page manual. The person you'll share your life with comes with nothing. As it happens, though, somebody did write one: *Intimate Relationships*, a psychology textbook now in its ninth edition. This film introduces it as what it might have been, an instruction sheet with seven steps, two puzzled people and one screw that is always left over.

| Section | |
|---|---|
| The manual | Rowland S. Miller's textbook, its fourteen chapters, and its tools, each of them a little bent |
| 1 to 3 | Who we meet, how kindly we look, and why strangers understand us as well as our partners do |
| 4 and 5 | What holds it together, and love in three parts |
| 6 | It wobbles: five to one, and the chapter nobody has written yet |
| One page | Without jokes, about violence |
| Taken apart, and step 7 | Break-ups, and upkeep |
| 1× | What the screw is for |

## Goal

Introduce the book *Intimate Relationships* to people who have never opened a psychology textbook: what it is, who wrote it, how it knows what it knows, and enough of its findings to make them curious about the rest.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's `am_puck`, chosen for its friendly, slightly dry tone
- **Subtitles:** English-Chinese

## How it looks and sounds

The film is a flat-pack instruction sheet: black outlines on paper, exploded views, arrows, crosses for the wrong way, and one red. The sheet is really a 3D scene. Everything on it is solid, and a second pass over depth, direction and part number finds the edges and draws the lines.

The band is a guitar, a bass, a whistle, a toy piano and a workbench: hammer, wood block, sandpaper and a box of screws. Its tune has no last note. Every step ends one note early, and where the note should be, a screw drops on the floor. The note comes when the screw goes in. The page about violence has no number, no tools and no tune.

## Watch

After a build, `out/Some-Assembly-Required.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 5:29). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet a=near b=look,talk` puts frames of each shot on the contact sheets `build/check/a.jpg` and `b.jpg`
- `python film.py at c near:12 talk:9.8` draws moments of your choice on `build/check/c.jpg`
- `python film.py render near` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `leaflet.py` | the drawing kit: solids, outlines, shadows, lettering |
| `cast.py` | the people, the bench and the screw |
| `scenes.py`, `scenes_b.py` | one function for each shot |
| `film.py`, `covers.py` | captions, transitions, rendering and the covers |
| `score.py` | the music, the effects and the mix, all synthesized |
| `assets.py` | the typefaces |
| `verify.py` | decodes the film and checks streams, motion, sound, captions, covers and picture quality |

## Choices

- The film recommends a book and is not a substitute for it. It uses no page, figure, cover or longer quotation from it; the red cover on screen is drawn for the film.
- It reports findings about averages and gives no advice for a particular couple.
- The people are of many ages and kinds, and nobody has a name.
- The page about violence is quiet and says that repair is not the job of the person who is hurt. The film names no telephone number, because helplines differ from country to country.
- Each shot is encoded once, at delivery quality, so there is no separate master.
