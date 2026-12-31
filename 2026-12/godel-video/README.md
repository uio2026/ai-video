# This Sentence Has No Proof · 此句无法证明

In September 1930 David Hilbert told the radio that in mathematics we must know, and we will know. The day before, in the same city, Kurt Gödel had mentioned that it couldn't work. This film explains what he had found, with a small office, a clerk who owns two stamps, and a sentence that waits at the counter for eight minutes.

| Section | |
|---|---|
| The plan | Hilbert on the radio; mathematics as an office that stamps every sentence PROVED or DISPROVED |
| The fright | Sentences about themselves, a catalogue that can't decide about itself, and a rule book that needs 379 pages for 1 + 1 = 2 |
| Numbers | How a sentence becomes a number and comes back, worked through with 0 = 0, which is 90 |
| The sentence | How it can talk about itself without saying "I", and why the clerk can use neither stamp |
| The theorems | The first with its conditions, why adding a rule doesn't help, and the certificate no office can write for itself |
| After it | What the theorem does not say, Turing, and a true statement about ordinary numbers that ordinary arithmetic can't prove |

## Goal

Let a viewer without mathematical training follow the idea of Gödel's first incompleteness theorem from start to finish, know what the second one adds, and know what neither of them says.

- **Narration:** English, male voice (coin flip), synthesized with Kokoro's `bm_george`, chosen for its dry manner
- **Subtitles:** English-Chinese

## How it looks and sounds

The film is a set of Viennese posters from the 1920s. Everything is drawn on four plates, one for each ink: black, vermilion, petrol blue and ochre. A shader prints the plates over each other on cream paper, a few pixels out of register, and each new shot is printed plate by plate. The captions stand in the paper margin under the picture. Sentences are cards with legs and a hat.

The music is a café waltz in F, written for this film. It always stops on the chord before the last. The last chord is played once, near the end.

## Watch

After a build, `out/No-Proof.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 8:32). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics driver with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet counter end` puts six frames of each shot on a contact sheet in `build/check`
- `python film.py still 101.5` draws one frame
- `python film.py render counter` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the drawings use as cues |
| `press.py` | the printing press: plates, inks, type, and the cast |
| `scenes.py`, `scenes_b.py` | one function for each shot |
| `film.py`, `covers.py` | captions, transitions, rendering and the covers |
| `score.py` | the waltz, the effects and the mix |
| `assets.py` | the downloads |
| `verify.py` | decodes the film and checks streams, motion, sound, captions, covers and picture quality |

## Choices

- The numbers on screen are computed, not invented: the code numbers of the sentences, the run 4, 26, 41, 60, 83, and the 121,210,695 digits in the number of steps.
- The theorem is stated with its three conditions. The film says "no proof in this office" throughout, because the sentence can be proved in a stronger system.
- Gödel's illness and death are left out. They have nothing to do with the theorem.
- Each shot is encoded once, at delivery quality, so there is no separate master.
