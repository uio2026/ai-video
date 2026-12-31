# The Fly in the Bottle · 瓶中之蝇

A short introduction to Ludwig Wittgenstein (1889–1951), the philosopher who solved the problems of philosophy, quit, came back and took his own solution apart. It opens on a Friday night in Cambridge in 1946, when he may or may not have threatened Karl Popper with a poker in front of about thirty professional seekers after truth, who could not agree on what they had just seen. From there it asks his lifelong question, *how do words connect to the world at all?*, and lets each of his two answers have its turn. No philosophy is assumed.

The sections of the first half are numbered as in the *Tractatus*, down to a proposition 7 that is kept literally. Those of the second half are numbered as in the *Philosophical Investigations*.

| | Section | |
|---|---|---|
| | Opening | The poker, in all its versions; the question; the title |
| 1 | The world he was born into | The Palais Wittgenstein, the brothers, the kites, the propeller |
| 2 | The rhinoceros | Russell's study, 1911 |
| 3–5 | The picture, the sentence, the limits | The war, toy cars in a Paris court, a sentence as a picture, and what no picture can hold |
| 6 | The ladder | The *Tractatus Logico-Philosophicus* |
| 7 | | Silence |
| 7.1, 7.2 | The man who quit, God on the 5.15 | The village schools, the house in the Kundmanngasse, Keynes, the doctorate, Sraffa's gesture |
| § 1 | The toolbox | Meaning as use, the builders' slab, the old city, language-games, family resemblance |
| § 2 | The beetle | The beetle in the box |
| § 3 | Seeing | The duck-rabbit and the fly-bottle |
| | Closing | The deck chair and the cinema, the hospital, his last words; the poker again; the way out |

## Goal

Introduce Wittgenstein's life and his two philosophies to a general audience, accurately and with some of his own deadpan, so that a viewer leaves with the picture theory, meaning as use and a question worth asking in the next argument: *what are we doing with this word?*

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's British voice `bf_emma`
- **Subtitles:** English-Chinese

## How it looks and sounds

Everything is drawn in code with inked lines that move a little, as in a hand-made cartoon, in three worlds. The poker night is firelight on dark wood. The young Wittgenstein lives in a cool, ruled blueprint of white lines, because that is what he thought language was. When Sraffa brushes his chin, the blueprint tears and the later philosophy arrives in warm gouache whose colours are printed slightly off their outlines. The ending goes back to the night room, which is empty except for the fly. Nine archive photographs appear among the drawings.

Some things keep coming back: the fly, the poker, and a rhinoceros that turns into a hippopotamus by 1951, as it did in Russell's memory.

The music is Schubert and Brahms: Brahms played at the family's house, and Wittgenstein was known for whistling Schubert, so the piano is joined now and then by a whistler. It is performed in code from Mutopia Project editions on the Salamander Grand Piano. Proposition 7 gets eight seconds without music, and a fly. The sound effects are synthesized.

## Watch

After a build, `out/The-Fly-in-the-Bottle.mp4` is the full-quality master (1920 × 1080, 30 fps, stereo, open captions, 8:45) and `out/The-Fly-in-the-Bottle_compressed.mp4` is the copy for sharing and uploading. Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources, their terms, and which stories are well attested and which are not.

## Rebuild

Needs Python 3.10 or later and FFmpeg with libx264 on PATH. No GPU is needed. Keep about 6 GB of memory and 4 GB of disk free. Tested on Windows 11; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the photographs, typefaces, scores, piano samples (about 700 MB, of which a small part is kept) and the Kokoro voice model, so it needs an internet connection; later runs reuse them. On a 12-core computer the picture takes about 25 minutes and the exports a few more. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet kite rhino` puts six frames of each shot on a contact sheet in `build/check`
- `python film.py still 101.5` draws one frame
- `python film.py render kite` renders only that shot again and joins the film
- `python check_sound.py levels` lists the music and effects under each shot, and `python check_sound.py words` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions, with pronunciations for the names |
| `voice.py` | speech, and the time of every word, which the drawings use as cues |
| `ink.py` | the drawing engine: the three worlds, inked lines, flat fills, type, photographs, grain and shot time |
| `cast.py` | the people, the fly, the poker, the rhinoceros, the bottle and the other props |
| `scenes_a.py`, `scenes_b.py` | one function for each shot, before and after proposition 7 |
| `film.py`, `covers.py` | captions, transitions, rendering and the covers |
| `score.py` | the piano, the whistling, the effects and the mix |
| `assets.json`, `assets.py` | the downloads |
| `verify.py` | decodes the exports and checks streams, motion, sound, captions, covers and the compressed copy |

## Choices

- The narrator is a female voice, chosen by coin flip.
- The people are drawn as cartoons. The photographs are only cropped, toned and slowly moved, never altered.
- His brothers' suicides, the boy he struck in 1926 and his death are told plainly, without jokes.
- The hook, the poker, is told as a disagreement because it is one: Popper's version is his own, written down decades later, and other people in the room contradicted it.
- Quotations are short. Those from the *Tractatus* follow the English of the 1922 edition; the ideas of the *Philosophical Investigations* are paraphrased.
