# The TOEFL, Mapped · 托福考试路线图

A 10 minute 12 second guide for people who plan to take the TOEFL iBT. It covers the test as it has been since its update on 21 January 2026. It explains what TOEFL is and who accepts it, the test centre and Home Edition, and what changed in 2026. It then sets out the shape of the test (four sections, just under two hours, no scheduled break, two-stage adaptive Reading and Listening). Every task type is shown with a worked example: Complete the Words, Read in Daily Life, an academic passage, Listen and Choose a Response, Build a Sentence, an email, an academic discussion post, Listen and Repeat and the interview. The film explains the 1–6 score scale, how the overall score is rounded, how it lines up with CEFR levels and the old 0–120 scale, and when scores arrive. It closes with a six-step preparation plan, booking, ID, retakes and test day.

A female American neural voice narrates in English, with English and Chinese subtitles. Every picture is drawn in code in the style of a transit map. The test is a train line with one colour per section: blue Reading, green Listening, orange Writing, purple Speaking. The adaptive modules are a junction, and each chapter opens like a station sign. The score is original, composed in Python.

> This is an independent educational film. It is not made or endorsed by ETS. Test details, fees and policies change by country and over time, so check the official TOEFL pages at [ets.org/toefl](https://www.ets.org/toefl) before you book. Facts were checked on 15 December 2026; see [`CREDITS.md`](CREDITS.md).

## Goal

Help people planning to take the TOEFL iBT understand the 2026 test (sections, every task type, adaptive modules, the 1–6 scores and CEFR levels, booking and test day) and prepare for it with a practical plan.

- **Narration:** English, female voice
- **Subtitles:** English-Chinese

## Chapters

- 00:00 — Opening: a stop called TOEFL
- 00:19 — What TOEFL is
- 01:28 — The shape of the test
- 02:31 — Reading
- 03:33 — Listening
- 04:22 — Writing
- 05:27 — Speaking
- 06:15 — How scores work
- 07:33 — How to prepare
- 09:02 — Booking and test day
- 09:49 — Closing

## Build it

### Prerequisites

- Windows (PowerShell 5.1 or 7), macOS or Linux. Only Windows was tested.
- Python 3.10+ with `edge-tts` and `numpy` (`python -m pip install edge-tts numpy`)
- Node.js 18+ and the repository's shared `node_modules` (run `npm install` in the repository root to get `puppeteer-core`)
- Google Chrome or Chromium (set `CHROME_PATH` if it is not in the usual place)
- FFmpeg with libx264 and AAC on the `PATH`
- Internet access the first time, for the narration voice (Microsoft Ava Multilingual through `edge-tts`). Clips are cached in `build/tts`.
- Fonts: the page asks for Bahnschrift, Segoe UI and Microsoft YaHei, which ship with Windows 10 and 11. On macOS or Linux the browser substitutes similar fonts, so the layout may shift slightly.

No downloaded assets or paid services are needed.

### One command

```powershell
./build.ps1
```

On macOS or Linux, run `./build.sh`. The film is written to `out/toefl_mapped.mp4` (1920×1080, 30 fps, AAC stereo). The build also writes `out/subtitles/subtitles_en.srt`, `subtitles_zh.srt` and `subtitles_bilingual.srt`, plus `out/cover.jpg` (1920×1080) and `out/cover-vertical.jpg` (1080×1920) in this folder. On a smaller machine, use `./build.ps1 -Workers 3` (or `WORKERS=3 ./build.sh`).

### Step by step

```powershell
python tools/tts.py                      # narration, word timings, timeline, subtitles
python tools/music.py                    # original score fitted to the timeline
python tools/mix.py                      # voice + score, -16 LUFS
node tools/render.mjs video --workers 6  # every frame in headless Chrome -> build/video.mp4
python tools/mix.py --mux                # final MP4
node tools/cover.mjs                     # both covers
```

`./build.ps1 -Step render` runs one step, and `./build.ps1 -From music` runs a step and every step after it. To preview single moments, run `node tools/render.mjs snap 12.5 80 300`, which writes `build/snaps/*.jpg`.

`./clean.ps1` (or `./clean.sh`) removes the build output, the film and the covers. It keeps the cached narration, the committed subtitles and `web/timeline.js`. Add `-All` (`--all`) to remove all of `build/`.

## How it is made

- `script.json` holds every narrated statement in English and Chinese, with matching ` | ` phrase breaks for the captions. A `say` list gives the spoken wording where it differs from the caption, such as "E.T.S." or "C.E.F.R.". Each statement names a `shot`.
- `tools/tts.py` synthesizes the narration with word timings and lays out the timeline. Each caption phrase starts on its first spoken word.
- `web/core.js` is the drawing kit: routes with rounded corners, stations, roundels, a train, signs, a simplified test screen, avatars, waveforms and icons. `web/shots-a.js` to `shots-d.js` draw one animated shot per statement, with each element cued to its phrase. `web/main.js` draws the map paper, the route strip in the header (one station per chapter, with the train at the current time), the "next stop" chapter cards, the cross-fades and the captions in the dark band at the bottom.
- `tools/music.py` composes an F-major score at 104 BPM from a synthesized pad, marimba, plucked bass and soft hats. It adds a two-note chime on every chapter card, dips 5 dB under the voice and finishes with an FFT reverb. `tools/mix.py` mixes voice and music to −16 LUFS, −1.5 dBTP.
- `web/cover.html` is the cover. One page lays out both formats by orientation.
- The sample questions, notices, passages, emails, posts, score reports and university requirements in the film were written for it. They show the format, not real test content or real admission rules.

The build and clean scripts are generated from this film's entry in [`../../tools/gen-scripts.mjs`](../../tools/gen-scripts.mjs).
