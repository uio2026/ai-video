# Music Theory, Heard · 听见乐理

An introduction to music theory for anyone who listens to music, with every idea shown and played at the same time. A male narrator explains in English, with English and Chinese captions. Each concept is drawn on a keyboard, a staff, a circle or a graph and played on a sampled grand piano or a synthesized instrument. The notes drawn and the notes heard come from the same note data, and the finished film is checked against it.

| | Chapter | |
|---|---|---|
| | Opening | A short piano phrase and the six ideas the film is built from |
| 1 | Sound and pitch · 声音与音高 | Vibration and pressure waves; 220 Hz and 440 Hz; loudness; the same A as a pure tone, a piano and a plucked string, with their overtones measured from the film's own audio |
| 2 | The octave and the harmonic series · 八度与泛音列 | Two A's at 2 : 1; a string vibrating in halves, thirds and quarters; the first eight harmonics of C2 built up as one tone; 3 : 2, 4 : 3 and 5 : 4 as Lissajous figures |
| 3 | Notes and the keyboard · 音名与键盘 | Twelve semitones per octave, whole tones, letter names, sharps and flats |
| 4 | Writing it down · 记谱 | The staff, the treble clef, middle C, and the *Ode to Joy* read note by note |
| 5 | Intervals · 音程 | Ten intervals from C, played one after the other and then together; open and tense intervals |
| 6 | Scales and keys · 音阶与调 | The major scale's steps, G major's F♯ and key signature, the tonic and the leading tone, natural minor, *Twinkle, Twinkle* in major and in minor, the black-key pentatonic and 宫商角徵羽 |
| 7 | The circle of fifths · 五度圈 | Twelve fifths that visit every note, key signatures, neighbouring and distant keys, relative minors |
| 8 | Chords · 和弦 | Triads as stacked thirds; major, minor, diminished and augmented; the seven chords of C major in Roman numerals |
| 9 | Harmony and cadences · 和声与终止式 | Tonic, subdominant, dominant; G7 and its tritone resolving; authentic, plagal, half and deceptive cadences; I–V–vi–IV and ii–V–I |
| 10 | Rhythm, meter and tempo · 节奏、节拍与速度 | Beat and tempo (60 and 120 BPM), 4/4 and 3/4, note values, time signatures, a plain rhythm and a syncopated (3 + 3 + 2) one |
| 11 | Melody and form · 旋律与曲式 | Contour, steps and leaps, Beethoven's Fifth motif, question and answer phrases, ABA, AABA, verse and chorus |
| 12 | Modes · 调式 | The white keys from D, E, F and G over a drone: Dorian, Phrygian, Lydian, Mixolydian; Aeolian and Locrian |
| 13 | Tension and resolution · 张力与解决 | Suspensions, the leading tone, and a short original piece in ABA′ form with its chords, sections and tension drawn as it plays |
| 14 | Beyond twelve equal notes · 十二平均律之外 | The Pythagorean comma, equal temperament and its cost in cents, a pure and a tempered third (the beats measured from the audio), maqam Rast, gamelan slendro, raga Yaman over a tanpura drone |
| | Closing | The opening phrase again, now with its chords named, and the credit line |

## Goal

Explain music theory to a general audience, every concept heard as well as seen: sound and pitch, the harmonic series, notes and notation, intervals, scales and keys, the circle of fifths, chords and harmony, rhythm and meter, melody and form, modes, and tunings beyond equal temperament.

- **Narration:** English, male voice (coin flip)
- **Subtitles:** English-Chinese

## How it looks and sounds

The film takes place inside a grand piano at night, lit by one warm lamp; the full art direction is in [ART.md](ART.md). The picture is drawn in Python with [Skia](https://skia.org/) over a ground of figured rosewood, a real texture from Poly Haven, with golden strings out of focus at the top of the frame. Each of the twelve pitch classes has one colour, taken from a hue wheel laid out in circle-of-fifths order: C is gold, and each fifth turns the hue by 30°. These colours are the film's palette. A struck key takes on its note's colour, and every sounding note throws a pool of that colour onto the wood, so a chord colours the room.

- The keyboard is drawn as an instrument, with ivory and ebony keys, a red felt strip and a wood key slip. A struck key turns fully into its note's colour. The chapters about intervals, scales, chords and modes each have their own keyboard, cut to the notes they play, so the keys are large: one octave across the frame for intervals, C4 to A5 for chords, C4 to C6 for modes and C3 to F5 for scales.
- The camera frames the subject. A pre-pass (`film.py framing`) records where each chapter's drawing sits over time, and the camera fills the screen with it, looking a few seconds ahead so new elements arrive already in frame. It is smoothed so it never jitters, and every chapter also pushes in and drifts slowly. In the keyboard chapter the camera moves in close and glides along the keys with the chromatic scale.
- The sound wave is a wide ribbon of light, the melody contour is drawn as light, and chords are filled with the colour of their root.
- The harmonic series is played on wound metal strings between brass bridge pins.
- The circle of fifths is a large wheel of the twelve colours that glow as their notes sound.
- Notation is engraved in ink on cream cards, using the Bravura music font (SMuFL).
- Titles and labels are set in Fraunces and Noto Serif SC. Captions sit at the bottom in Inter and Noto Sans SC, English over Chinese.

Western examples are played on the [Salamander Grand Piano](https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html), a Yamaha C5 sampled in minor thirds. The build measures every sample and corrects its tuning so that each note lands on A440 equal temperament. Notes between the samples are pitch-shifted by at most a semitone and a half, and three velocity layers are blended for loudness. The other voices are synthesized from exact frequencies, so the microtonal examples are as precise as the tempered ones:

- pure tones, and steady tones with harmonics for the ratio and tuning comparisons;
- a plucked string, oud-like, for maqam Rast;
- bronze keys in detuned pairs that beat, as a gamelan's do, with a gong;
- a breathy flute that glides between notes over a buzzing tanpura drone;
- a drum kit and a woodblock for the rhythm chapter.

There is no background score. The music is the examples themselves, with narration in the gaps, and a short chime on each chapter card. The examples are mixed about 2.5 dB under the speech, and the whole film is mastered to −16 LUFS with a true-peak limiter. The chimes climb the circle of fifths, one key per chapter.

## Watch

After a build, `out/music-theory-heard.mp4` is the film: 1920 × 1080, 30 fps, H.264, stereo AAC at 48 kHz, open captions, 18:36. The caption files are `out/subtitles/music-theory-heard.en.srt`, `out/subtitles/music-theory-heard.zh.srt` and `out/subtitles/music-theory-heard.en-zh.srt`. The covers are `out/cover.jpg` (1920 × 1080) and `out/cover-vertical.jpg` (1080 × 1920), both 4:4:4 JPEG. Media stays out of Git, so these files exist only after a build.

## Rebuild

### Prerequisites

- Python 3.10 or later, with the packages in `requirements.txt`: `edge-tts`, NumPy, SciPy, `skia-python`, `pyloudnorm`, Pillow and fontTools.
- FFmpeg and FFprobe on `PATH`, with libx264 and AAC.
- An internet connection for the first run. It downloads the fonts, the rosewood texture, the speech and the 394 MiB piano archive into `build/`; only three of the archive's sixteen velocity layers (about 210 MB) are kept.
- About 4 GB of free memory and 2 GB of disk. No GPU is needed and nothing is paid for.

Windows 11 was used and tested. macOS and Linux run the same Python code through `build.sh`; they were not tested.

### One command

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux, install the same packages and run `./build.sh`. The picture is drawn in parallel. Set `WORKERS` to the number of processes (default 8), for example `$env:WORKERS = 10` in PowerShell or `WORKERS=10 ./build.sh`. Twelve workers drew the 33,472 frames in about 30 minutes on a 12-thread laptop. The narration takes longest, at about 10 s a line from the speech service, so a first build takes about 30 minutes.

### Step by step

`./build.ps1 STEP` (or `./build.sh STEP`) runs one step:

| Step | What it does |
|---|---|
| `assets` | `assets.py` fetches the fonts, the rosewood texture and the piano archive, keeps three velocity layers, measures each sample and writes the tuning corrections (`build/piano/tuning.json`, with a log in `build/piano_tuning.log`) |
| `voice` | `voice.py` speaks each line through edge-tts with word timings; `timeline.py` lays out the film's clock and writes the three SRT files |
| `sound` | `sound.py` renders every example from its note data, places examples and narration on the clock and masters `out/mix.wav` at −16 LUFS; it also writes `build/notes.json`, every sounding note with its exact time and frequency |
| `picture` | `film.py framing` measures where each chapter's drawing sits, for the camera (`build/framing.json`); `film.py` then draws every frame into `build/picture.mp4` |
| `covers` | `film.py covers` draws both covers |
| `export` | muxes picture and sound into `out/music-theory-heard.mp4` |
| `verify` | `verify.py` decodes the film and checks it; it writes `build/verify.log` |

`python verify.py audio` runs the audio checks on `out/mix.wav` before any picture exists. For looking at pictures, `python film.py still 334 940` draws single frames, and `python film.py sheet` draws contact sheets of every scene into `build/check`.

`./clean.ps1` or `./clean.sh` removes the rendered output: the film and the mix in `out/`, the covers, the drawn picture, the example renders and the checks. The caption files in `out/subtitles/` are kept, since they are in Git. It keeps the downloads, the tuning and the speech in `build/`, so a rebuild does not need the network again. Add `--all` to remove `build/` as well.

### What verify checks

- The stream: 1920 × 1080, H.264, yuv420p, 30 fps; AAC stereo at 48 kHz; duration and frame count against the timeline.
- Sync: the film's decoded soundtrack lines up with the mix at every narration line.
- Pitch: every pitched note is measured from the decoded soundtrack, about 1,090 of them. The check searches the spectrum near the expected frequency, or near the clearest partials for a piano note, and compares the peak with the note data. Piano chords are also checked by their loudest pitch classes. The last build measured a median error of 0.96 cents.
- Picture against sound: 516 frames are decoded at the onsets of 774 piano notes, and the check tests that the key of each sounding note is lit on screen at that moment. A silent key next to each one serves as a control and must not look lit (765 of 767 pass; the other two are crossed by the gold window outline in the modes chapter).
- Frames: no black frames, no long frozen stretches, no flashes.
- Captions: glyph coverage for both languages, width, timing against the spoken words, and the SRT files.
- Loudness (−16 LUFS), true peak, and the covers' size and 4:4:4 chroma.

### Files

| File | Purpose |
|---|---|
| `script.py` | chapters, narration in English and Chinese with caption phrase breaks, respellings for the voice, and the examples between lines |
| `music.py` | every music example as note data (times, exact frequencies, instruments) and the marks the picture reads |
| `instruments.py` | the sampled piano and the synthesized voices, and the room reverb |
| `assets.py` | downloads, sample selection and the tuning measurement |
| `voice.py`, `timeline.py` | speech with word timings; the clock shared by picture, sound and captions |
| `sound.py` | example rendering, mixing and mastering |
| `stage.py`, `clock.py` | the drawing toolkit (the wood ground, the light from the notes, colours, type, keyboard, staff on paper, captions) and access to the clock and notes |
| `ART.md` | the art direction |
| `look.py`, `sheet_of.py` | measure a film's brightness, colourfulness and lit area; contact sheets of any video |
| `scenes1.py`, `scenes2.py` | one drawing function per chapter |
| `film.py` | the frame loop, the camera, parallel rendering, stills, contact sheets and covers |
| `pitchcheck.py`, `verify.py` | pitch measurement and the checks on the finished film |

## Choices

- **Narrator.** The narrator was picked by a coin flip (`secrets.choice`), which came up male. The voice is Microsoft Andrew (`en-US-AndrewMultilingualNeural`) through edge-tts, at a rate of −3%. Keep that voice on rebuilds.
- **Tuning of the examples.** Western examples are in A440 equal temperament. The ratio examples in chapter 2 and the pure third in chapter 14 are tuned to exact whole-number ratios. Raga Yaman is tuned to just ratios against its drone (Re 9/8, Ga 5/4, Ma♯ 45/32, Pa 3/2, Dha 5/3, Ni 15/8), which is one common reading.
- **Simplified tunings.** Maqam Rast uses the textbook values: E and B half-flat at 350 and 1050 cents. Real intonation varies by region and performer. Slendro is drawn and played with idealized steps of 240 cents, and the screen says so. Real gamelans each have their own tuning, which is the point the narration makes. The gamelan's base pitch (290 Hz) is arbitrary.
- **Notation.** The Beethoven motif is shown in its original key of C minor and 2/4, with the second fermata simplified to a single half note. The *Ode to Joy* is in C major so that it needs no key signature at this point in the film.
- **Pitch measurement.** A piano's fundamental can be weak, especially in the bass, and the unison strings beat at the start of a note. The check therefore reads the median of the clear partials 1 to 3. It allows a wider tolerance where an octave doubling makes partials coincide, and for the gamelan's deliberately detuned pairs.

## Sources and credits

Facts, the piano samples, fonts and melodies are listed with their licences in [CREDITS.md](CREDITS.md). See the note there on the narration voice before publishing.
