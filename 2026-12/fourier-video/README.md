# Everything Is Circles · 一切都是圆

A lamp on a merry-go-round can only draw a circle. Put a small merry-go-round on its edge, another on that, and go on. Three circles make an egg, ten make a boot, and forty make a cat.

An evening at a fair, about the idea that any crooked line is a sum of plain rotations: the astronomers who used it for the sky, Joseph Fourier, who could never get warm again after Egypt, the mathematicians who told him no, an ear, a photograph and a hospital scanner. And whiskers, which are everything a circle isn't.

## Goal

Let a viewer see how a sum of plain rotations can become any shape, where that stops being quite true, and where it is at work in a phone.

- **Narration:** English, female voice (coin flip), Kokoro's `af_nova`
- **Subtitles:** English-Chinese

## How it looks and sounds

Photographs with a very long exposure. Every bright line in the film, the letters of the title included, is the trail of a lamp. `light.py` adds up a soft spot of light along the way it went, exactly, and shows it over a fairground at dusk and once more in the wet ground. It gets darker from the first shot to the last.

Nothing is traced. `cat.py` holds one closed line, works out the length of every arm from it (the Fourier series), and puts the arms on in order of size. When the film says forty circles, forty arms are turning, and when it stops adding circles the picture stays unfinished. The letters are made in the same way, and so is Monsieur Fourier with his coats. The tiled cat is put together from the ripples a JPEG file uses, and the scanner's picture from the ripples a scanner measures.

The organ of the merry-go-round has one waltz. Each new circle in the first shot brings a new voice. "One tone. Two. Three. Four." are pure waves, and then they are an organ. While the photograph throws away its finest ripples, the music loses its own.

On the ground sits a real cat, who watches.

## Watch

After a build, `out/Everything-Is-Circles.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 3:03). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics card with OpenGL 4.3. Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the sound font and the Kokoro voice model. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. `picture` draws only what is missing. While working on a shot:

- `python cat.py` prints what the cat costs in circles, with and without whiskers
- `python film.py sheet NAME corner,ear` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py render corner` renders only that shot again and joins the film

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions, and the film's settings |
| `cat.py` | the cat, and its circles |
| `voice.py`, `cues.py` | speech; the timeline, easing and captions |
| `light.py` | the open shutter: trails, lamps, dusk and wet ground |
| `fair.py` | tents, wheel, bulbs, the watching cat, the machine with its arms, and letters |
| `scenes.py` | one function for each shot |
| `score.py`, `band.py` | the organ, the tones and the mix; the tools for them |
| `gpu.py`, `film.py`, `covers.py` | the machinery round OpenGL, rendering, the covers |
| `checks.py`, `verify.py` | the checks on the finished file; among them the shapes, the horn and the numbers |

To see another shape, change the points in `cat.py`.

## Choices

- The film was going to say that each whisker costs a hundred circles. The calculation disagreed, so the film says what is true: at forty they are a moustache, at two hundred they begin to behave, and the tips are never sharp.
- "Any curve you like" is Fourier's claim, and the next chapter is about what is wrong with it.
