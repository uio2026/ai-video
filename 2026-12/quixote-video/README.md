# The Wrong Don Quixote · 冒牌堂吉诃德

In 1614, Miguel de Cervantes opened a book, and in it he met Don Quixote. He hadn't written it. Somebody had grown tired of waiting for the second part and had brought one out himself, with a preface that made fun of Cervantes for being old and having one hand. Cervantes didn't go to court. He sent Don Quixote. In the real second part, a man in a book finds a book about himself, changes his route to prove it wrong, hears how devils play tennis with it, borrows one of its people, and has him swear before the mayor that they have never met.

| Section | |
|---|---|
| The windmill | In one minute |
| Waiting | Somebody else writes it |
| The hand | Lepanto, 1571 |
| The inn | Sancho's wife is called Teresa |
| The road | Not to Zaragoza |
| The gates of hell | Tennis |
| Don Álvaro | A character changes books |
| The bed | So that nobody can do this again |
| The pen | "For me alone was Don Quixote born" |

## Goal

Let a viewer see why the second part of *Don Quixote*, of 1615, is such a modern book, and want to read it.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's British voice `bm_george`, a teller of stories
- **Subtitles:** English-Chinese

## How it looks and sounds

Pen and ink on an old page. The print is the beginning of the novel in the spelling of 1605, and it does more than lie there: the plain of La Mancha, and the sea at Lepanto, are paragraphs with hills and waves in them. What Cervantes made up gets off the page and throws a shadow on it. Every stroke swells and trembles, and is drawn again seven times a second. There is one colour in the film, a rust red, and nearly all of it belongs to Don Quixote. The other Don Quixote was drawn by somebody who had only heard of him, and who pressed too hard.

The music is a set of variations on *La Folía*, an old tune of Spain and Portugal whose name means madness. The false Don Quixote has it too, but he wasn't listening: his instrument is out of tune and he guesses the ends. When the real one comes to his senses, it is played once more, slowly, and stops a bar early.

## Watch

After a build, `out/The-Wrong-Don-Quixote.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 4:14). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=inn,road` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py at NAME devils:12 end:12` draws single moments
- `python film.py render end` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `quill.py` | strokes, hatching, print that bends, paper, shadows and the captions |
| `cast.py` | the knight, the squire, the horse, the donkey, the windmill, the devils, and the wrong one |
| `scenes.py` | one function for each shot |
| `film.py`, `covers.py` | rendering and the covers |
| `score.py` | the variations, the wrong ones, the hooves and pens and the mix, all synthesized |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- What the people in the book say is shortened from the translation by John Ormsby, and follows it closely.
- The battle, the deathbed and the pen have no jokes.
- Each shot is encoded once, at delivery quality, so there is no separate master.
