# The Age of AI · 智能时代

An introduction to artificial intelligence in three movements: where it came from, what the boom of 2022–2026 actually consists of, and what it may mean for work, science, learning, creativity, risk and government. It is narrated in English by a female neural voice, with English and Chinese captions.

The film complements [*A History of Artificial Intelligence*](../ai-history-video/) (film 12). That film tells the history in five minutes and stops at ChatGPT. This one keeps the history to about a quarter of its length and tells it as a contest between two ideas, giving the machine rules or letting it learn. The rest is the boom, with dated figures to December 2026, and the future, where every forecast is marked on screen with a **SPECULATION · 推测** tag.

| | Chapter | |
|---|---|---|
| | Opening | A globe of points, what AI does today, and three questions |
| I | Two ideas · 两种思路 | Lovelace's loom and her objection, Turing's child machine: rules or learning |
| II | Rules · 规则 | Dartmouth 1956, symbolic AI, Simon's prediction, the first winter, expert systems, the second winter |
| III | Learning · 学习 | The perceptron, backpropagation, cheque-reading networks, ImageNet and AlexNet, AlphaGo, the Transformer, scaling laws |
| IV | The conversation · 对话 | GPT-3's few-shot example, ChatGPT's first two months, 800 million weekly users, the rivals |
| V | Scale · 规模 | Training compute up 4–5× a year, prices down 280×, DeepSeek-R1, reasoning models and the IMO |
| VI | Beyond words · 不止文字 | Diffusion (the *Great Wave* denoising out of points), video with sound |
| VII | Agents · 智能体 | Tools, coding agents, METR's doubling task length, mistakes |
| VIII | Money and power · 资本与电力 | $345 billion of private investment, Microsoft's quarterly capex, Nvidia at $5 trillion, data-centre electricity, bubble or not |
| IX | Everyday use · 日常 | 88% of organisations, uneven depth, strange failures |
| X | What comes next · 接下来 | Measured versus forecast; jobs exposed, a 14% productivity gain, early-career employment 19% behind |
| XI | Science and medicine · 科学与医学 | AlphaFold, the 2024 Nobel Prizes, FDA-authorised devices, the hope of faster discovery |
| XII | Learning and creating · 学习与创作 | An AI tutor pilot in Nigeria, the risk to critical thinking, artists and the courts |
| XIII | Risks · 风险 | Fraud and bias, cyber and biological misuse, concentration and energy, control |
| XIV | Rules for AI · 治理 | Safety research, the EU AI Act and its delay, China, the US, the summits |
| XV | Futures · 未来 | Three paths, a fan of forecasts, the choices that decide; Turing's last sentence |

## Goal

Introduce AI's history, the boom of 2022–2026 with dated and sourced facts, and its possible futures and effects on work, science, education, creativity, risk and governance, with speculation marked as such.

- **Narration:** English, female voice
- **Subtitles:** English-Chinese

## How it looks and sounds

Every picture is made of the same 64,000 points of light. Photographs, type, charts, a globe of Natural Earth land, MNIST digits and an AlphaFold protein are sampled into target positions; between shots each point flies to its next place along its own swirling path, so pictures settle out of noise the way a diffusion model's images do, and the narration says so. Archival photographs show faintly beneath their points once they have formed. Crisp type, chart axes and the captions are drawn over the points. The score is synthesized in Python: pads and bell-like plucks for the history, a soft pulse for the boom, open fifths for the future, a swell under every chapter card and a breath of air at each change of picture. The music ducks under the voice.

## Watch

After a build, `out/the-age-of-ai.mp4` is the film (1920 × 1080, 30 fps, H.264, stereo AAC, open captions, 15:27). `out/the-age-of-ai-compact.mp4` is a smaller copy. Caption files are `out/subtitles/the-age-of-ai.en.srt`, `out/subtitles/the-age-of-ai.zh.srt` and `out/subtitles/the-age-of-ai.en-zh.srt`. The covers are `out/cover.jpg` (1920 × 1080) and `out/cover-vertical.jpg` (1080 × 1920), both 4:4:4 JPEG. Media stays out of Git, so these files exist only after a build.

## Rebuild

### Prerequisites

- Python 3.10 or later, with the packages in `requirements.txt` (`edge-tts`, NumPy, SciPy, Pillow, OpenCV, Matplotlib, fontTools)
- FFmpeg and FFprobe on `PATH`, with libx264 and AAC
- An internet connection for the first run, which downloads the pictures, fonts, data and speech (about 90 MB) into `build/`
- About 6 GB of free memory and 3 GB of disk. No GPU is needed. Nothing here is paid for.

Windows 11 was used and tested. macOS and Linux run the same Python code through `build.sh`; they were not tested.

### One command

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux, install the same packages and run `./build.sh`. The picture is drawn in parallel parts. Set `WORKERS` to the number of processes (default 6), for example `$env:WORKERS = 8` in PowerShell or `WORKERS=8 ./build.sh`. Eight workers took about 45 minutes on a 12-thread laptop (about 1.6 frames a second each).

### Step by step

`./build.ps1 STEP` (or `./build.sh STEP`) runs one step:

| Step | What it does |
|---|---|
| `assets` | `assets.py` fetches the pictures (checking each Commons licence), fonts, Natural Earth land, MNIST digits and the AlphaFold model into `build/` |
| `voice` | `voice.py` speaks each line through edge-tts with word timings; `timeline.py` works out the clock and writes the three SRT files |
| `sound` | `score.py` composes the score, places the voice and writes `out/mix.wav` at about −16 LUFS |
| `picture` | `film.py` draws every frame into `build/picture.mp4` |
| `covers` | `film.py covers` draws both covers |
| `export` | muxes picture and sound into the two MP4 files |
| `verify` | `verify.py` decodes the exports and checks streams, frame count, audio sync at every line, frozen or black frames, caption glyphs and widths, SRT freshness, loudness and the covers; it writes `build/verify.log` |

For checking pictures, `python film.py still 12.5 300` draws single frames and `python film.py sheet` draws three frames of every shot into `build/check`.

`./clean.ps1` or `./clean.sh` removes the rendered output (`out/`, the covers, the drawn picture and the checks) and keeps the downloads and speech in `build/`, so a rebuild does not need the network again.

### Files

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, phrase breaks, respellings for the voice, the lines marked as speculation |
| `voice.py`, `timeline.py` | speech and word timings; the times shared by picture, sound and captions |
| `engine.py` | the particle stage: point sampling from pictures, type and geometry, splatting and glow, overlays and captions |
| `shots.py` | one function for each kind of shot |
| `film.py` | the shot list, the flight of the points between shots, the render loop and the covers |
| `score.py` | the music, the sound of the transitions and the mix |
| `assets.json`, `assets.py` | the third-party pictures and data, and the licence check |
| `verify.py` | the checks on the finished film |

## Choices

- The narrator was picked by a coin flip (female) and is Microsoft Emma through edge-tts. Keep that voice on rebuilds.
- OpenAI's own most recent weekly-user figure that could be confirmed is from October 2025, so the film uses it rather than larger 2026 numbers that circulate second-hand.
- The EU high-risk delay is taken from a law firm's summary of the Digital Omnibus on AI, not from the Official Journal text.
- Charts that show a shape rather than plotted data are labelled "schematic" or "illustration" on screen, and every line of forecast carries the speculation tag.

## Sources and credits

Facts, pictures, data and fonts, with their licences, are listed in [CREDITS.md](CREDITS.md). Several pictures are under ShareAlike licences; see the note there before publishing.
