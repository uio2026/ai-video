# Maxwell's Equations · 麦克斯韦方程组

An introduction to Maxwell's equations, narrated in English with English and Chinese captions. Each of the four equations gets its own chapter, explained in plain words, with the experiment that led to it. At the end the equations shake a charge and send a wave away from it at the speed of light. No mathematics is assumed beyond knowing what an equation is.

| | Chapter | |
|---|---|---|
| | Three things | A compass by a wire, a charged balloon and a candle, and the man who joined them |
| 1 | Lines of force · 力线 | Charge, Coulomb's balance, Faraday's iron filings, what a field is |
| 2 | Where field lines begin · 场线从哪里开始 | Gauss's law: flux, bubbles, divergence, Coulomb's law inside it |
| 3 | No loose ends · 没有孤立的磁极 | Cutting a magnet, the missing monopole, closed field lines |
| 4 | Change makes a whirlpool · 变化生成旋涡 | Faraday's ring, induction, curl, Lenz's minus sign, generators |
| 5 | The missing term · 缺失的那一项 | Ørsted, Ampère, the capacitor paradox and the displacement current |
| 6 | Light · 光 | A shaken charge radiates, the wave equation, 1/√(μ₀ε₀), Hertz, the spectrum |
| 7 | Four lines · 四行 | Maxwell's twenty equations, Heaviside, the Lorentz force, Einstein |

## Goal

Explain Maxwell's four equations to a general audience, one at a time in plain words with their history, and show how together they predict light.

- **Narration:** English, female voice
- **Subtitles:** English-Chinese

## How it looks and sounds

Every field is calculated on the GPU from its sources and drawn as flowing grain, like iron filings on paper. Electric fields are gold and magnetic fields blue. The grain runs along the field and glows brighter where it is stronger. Magnets are modelled as current sheets, so their field lines really do close through the magnet. The radiating charge uses the exact field of an oscillating dipole, the solution Hertz drew in 1889. Portraits, Coulomb's balance, Faraday's ring and the first page of Maxwell's 1865 paper come from Wikimedia Commons. The score, the hum of the currents and the sparks are synthesized.

## Watch

After a build, `out/Maxwell.mp4` is the main film (1920 × 1080, 30 fps, stereo, open captions, 11:00) and `out/Maxwell-compact.mp4` is a smaller copy. Caption files are `out/subtitles/maxwell.en.srt`, `out/subtitles/maxwell.zh.srt` and, with both languages, `out/subtitles/maxwell.en-zh.srt`. The covers are `out/cover.jpg` and `out/cover-vertical.jpg`. [CREDITS.md](CREDITS.md) lists the sources and the licence of every picture.

## Rebuild

Needs Python 3.10 or later, FFmpeg and FFprobe on PATH with libx264, and a GPU with OpenGL 3.3. Keep about 8 GB of memory and 3 GB of disk free. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux install the same packages and run `./build.sh`. Only Windows was tested.

The first run downloads the pictures, type and speech, so it needs an internet connection. Later runs reuse the files in `build/`. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and speech.

Run one step with its name, for example `./build.ps1 sound`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. `python film.py still 101.5` draws one frame into `build/check`, and `python film.py sheet` draws three frames of every shot.

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, with respellings for the voice |
| `voice.py`, `timeline.py` | speech through edge-tts, and the times shared by picture, sound and captions |
| `gfx.py`, `shaders/field.frag` | the field renderer and the drawing on top of it |
| `scenes.py` | one function for each kind of shot |
| `film.py` | the list of shots, the covers and the renderer's main loop |
| `score.py` | the music, the scene sounds and the mix |
| `assets.json`, `assets.py`, `credits.py` | the pictures and their licences |
| `verify.py` | decodes the exports and checks streams, sync, motion, captions and covers |

## Choices

- The equations are in SI units, the form most courses teach.
- Fields are flat slices of three-dimensional fields. Point charges fall off as 1/r², as in space. Wires and magnets are treated as long, which is how textbooks draw them.
- Maxwell's own value for the wave speed, from Weber and Kohlrausch's measurements, was about 310,740 km/s. Fizeau's 1849 measurement of light was about 315,000 km/s.
- Feynman's remark about the nineteenth century is paraphrased, not quoted.
