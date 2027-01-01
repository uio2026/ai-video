# Тёмный слой · The Dark Layer · 深色的那一层

An introduction to Catherine the Great, in Russian, cut into one piece of layered stone.

In 1767 the deputies of her own commission wanted to call her "the Great". She left that to posterity, which is us. So an old gem cutter takes a stone with a white layer, a honey-coloured one and a dark one, and begins to carve. Catherine collected cameos until four men could hardly carry half of them, in two baskets made for firewood. She called it "cameo fever".

## Goal

Introduce Catherine II to somebody who knows only her name: how a German princess became Empress of Russia, what she built, and who paid for it, so that viewers can judge the word "Great" for themselves.

- **Narration:** Russian (by request), male voice (coin flip), invented for this film with Qwen3-TTS from a written description: an old gem cutter who talks while he works
- **Subtitles:** Russian-Chinese (by request); an English `.srt` file lies beside them, and [translation.md](translation.md) has the whole script in Russian, English and Chinese
- **Input:** Code + sampled instruments
- **Origin:** Requested

## Design brief

**The idea.** A white profile on a cameo can only be seen because the stone behind it is dark. Her reign is shown in the same way: the bright figure and the dark ground belong to one stone, and neither can be cut away.

**The device.** Every scene begins as uncut stone and is carved while we watch. The cutter goes through white to honey and from honey to dark. Whoever the official picture leaves out is in the dark layer, from the first shot on, and the light finds them in the eighth scene.

**Material and light.** Banded agate, polished and a little translucent. Where the white is cut thin, the layer below shines through it, as it does in real cameos. One lamp stands at the side and moves slowly. Nothing is drawn: a shape is a height, and its colour is the layer that the height reaches.

**Colour.** Milk white, warm honey and a deep blue-green, all from the stone. Coral is the one accent and belongs to the cutter's wax pencil, which marks what is going to be cut.

**Type.** Golos Text, a modern typeface that was drawn for Cyrillic first, with Noto Sans SC for Chinese.

**Composition.** People are in profile, as on a cameo, large and often cut off by the edge of the stone. Distances change from the whole stone to a single eyelash.

**What it will not do.** No oil portraits, gold frames or double-headed eagles. No gossip about lovers, and nothing of the legend about her and a horse. It doesn't look like moulded chocolate, pressed paper or gold relief, which earlier films have used: here depth changes the colour.

**Humour.** The cutter's own, and hers. It stops in the eighth scene.

**Sound.** A chisel, a wax pencil, a rope that creaks, and a small court band with a harpsichord. One bass line of eight notes runs under the whole film. In the eighth scene everything above it is taken away, and what is left was there all the time. At the end the tune stops one note early, because that place is empty too.

## The scenes

| | Scene | What is cut |
|---|---|---|
| 1 | The order | An uncut stone, and a title she would not take |
| 2 | Sophie | A girl from Stettin learns Russian at night with bare feet, and nearly dies of it |
| 3 | The rat | Her husband's court martial of a rat that had eaten two of his sentries |
| 4 | The uniform | 28 June 1762, and what happened at Ropsha, as far as it is known |
| 5 | The law book | 564 deputies are asked for laws and offer her titles |
| 6 | The scratch | She is inoculated first, while fast horses wait for the doctor |
| 7 | Cameo fever | The Hermitage, a school for girls, and two baskets for firewood |
| 8 | The dark layer | The serfs and Pugachev. No jokes, and hardly any music |
| 9 | The map | Crimea, Poland and the villages that were mostly a legend |
| 10 | Posterity | Her son buries her beside the husband she overthrew, and the cutter puts down his tool |

[CREDITS.md](CREDITS.md) lists the source of every fact and what the film simplifies or leaves out.

## Watch

After a build, `out/The-Dark-Layer.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 7:12). Caption files lie in `out/subtitles/`, in Russian, Chinese, both, and English. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and about 16 GB of memory for the voice. Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The narrator comes from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first. An invented voice comes out a little different on another computer; keep `build/voice/ref.wav` to keep this one.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces, the map data (54 MB) and the sound font. `BATCH=2` in the environment lets the voice record with less memory. `./clean.ps1` and `./clean.sh` remove rendered output, and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `art`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a scene, `python film.py sheet NAME rat,law` puts a frame for each caption on `build/check/NAME.jpg`, `python art.py rider` cuts one relief again, and `python film.py render rat` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in Russian, Chinese and English, the description of the voice, and the film's settings |
| `look.py` | the stone: reliefs, cutting, light, type and captions |
| `art.py` | everything that is cut into it: profiles, crowds, horses, the map |
| `scenes.py` | what is cut when, tied to the spoken words, and where the camera stands |
| `voice.py` | the narrator, the time of every word, and the timeline |
| `score.py`, `band.py` | music, noises and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `translation.py` | writes `translation.md` from the script |
| `verify.py` | the checks on the finished file |
