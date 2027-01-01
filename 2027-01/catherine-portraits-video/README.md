# Екатерина Великая в десяти портретах · Catherine the Great in Ten Portraits · 叶卡捷琳娜大帝：十幅肖像

Her life, in Russian, told through ten portraits from her own lifetime, and through what each of them leaves out.

## Goal

Tell the life and the reign of Catherine II in depth to somebody who knows little about her, with real faces, places and documents: how a girl from Stettin took the Russian throne, how she governed, whom she loved, what she built, what it cost and who paid, and why she is still argued about.

- **Narration:** Russian (by request), female voice (coin flip). Her own letters and memoirs are read by a second, older female voice. Both are invented with Qwen3-TTS from written descriptions
- **Subtitles:** Russian-Chinese (by request); an English `.srt` file lies beside them, and `translation.md` has the whole script in Russian, English and Chinese
- **Input:** Code + pictures + sampled instruments
- **Origin:** Requested

Uio had asked for more detail and for realistic pictures after watching [The Dark Layer](../../2026-12/catherine-video/), which stays as it is.

## Design brief

**The idea.** She was painted at every age, and each portrait says what somebody wanted her to be seen as. The camera goes close to it, then leaves the frame and looks for what isn't there.

**The device.** From one portrait to the next her eyes stay at the same place on the screen, at the same size. The dress, the crown and the years change round them. The first portrait has no picture: at fifteen she wrote it, and at twenty-nine she burned it.

**Material and light.** Real canvas, paper, silk, gold and stone, in the best reproductions that can be found, with photographs of the places as they are today. Light moves slowly over the paint as it does in a room with a window. Nothing is invented: if no picture exists, the film says so.

**Colour.** It comes from the paintings. The ground between them is the pale grey-green of a palace wall in daylight, and not black.

**Type.** One family for Cyrillic, large and quiet, with Noto Sans SC for Chinese. Every picture carries a small note: who made it, when, and where it hangs.

**Composition.** Faces fill the screen. Pictures run off the edges, and a whole frame is only shown when it is the point.

**What it will not do.** No sepia, no fake photographs of her, no faces that are made to move, no carved stone. It names the gossip about her and says which of it has a source.

**Humour.** Hers, mostly. She is funny in her letters. It stops for the serfs, for Pugachev's war and for Poland.

**Sound.** One minuet grows older with her: the girl has it on a flute, the Empress with a trumpet, and at the end a cello plays it alone. While the film tells of people who were sold, it is silent. In front of the wall there are steps on parquet.

## The ten portraits

| | Portrait | What isn't in it |
|---|---|---|
| 1 | The Portrait of a Philosopher of Fifteen, written by herself | Everything: she burned it in 1758 |
| 2 | As a girl, by Lisiewska, 1742 | A journey under a false name, and Baron Munchausen at the door |
| 3 | The Grand Duchess, after Grooth | A husband who loves somebody else, and a child taken away at birth |
| 4 | The couple, by Lisiewska, 1756 | Two love affairs, English money and a house on fire |
| 5 | On horseback, by Eriksen, 1762 | The ruin at Ropsha |
| 6 | In front of a mirror, by Eriksen | The other woman is in it: one wrote about freedom, the other signed the decree |
| 7 | In profile, by Rokotov, 1763 | The men, what they cost, and a horse that never was |
| 8 | The supposed Pugachev | She is underneath. And the people who believed him, because they could be bought |
| 9 | The Legislatress, by Levitsky, 1783 | Villages that became towns overnight, and a king whose country disappeared |
| 10 | The walk in the park, by Borovikovsky, 1794 | Fear |

After that comes the epitaph that she wrote for herself, which she didn't burn.

[CREDITS.md](CREDITS.md) lists the source of every fact, what the film simplifies, and all 83 pictures with their authors and licences.

## Watch

After a build, `out/Catherine-the-Great-in-Ten-Portraits.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 15:52). Caption files lie in `out/subtitles/`, in Russian, Chinese, both, and English. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and about 16 GB of memory for the voices. Tested on Windows 11 with an AMD card; Linux should work with the same packages but was not tested, and macOS has no OpenGL 4.3. Nothing is paid for.

The voices come from [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), which lives in its own Python environment. `voice.py` uses the environment and the models that [You Have Arrived](../../2026-12/you-have-arrived-video/README.md#rebuild) sets up, so follow that film's steps for the voice first. Invented voices come out a little different on another computer; keep `build/voice/ref-*.wav` to keep these.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the pictures from Wikimedia Commons, one after the other because the archive asks for patience, so allow an hour. It also fetches the typefaces, the sound font and two small neural networks. The recording takes about an hour and a half with `BATCH=2`, which needs less memory. `./clean.ps1` and `./clean.sh` remove rendered output, and keep the downloads, the prepared pictures and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `prepare`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a scene, `python film.py sheet NAME mirror,walk` puts a frame for each caption on `build/check/NAME.jpg`, and `python film.py render mirror` renders only that shot again and joins the film.

| File | Purpose |
|---|---|
| `script.py` | the narration in Russian, Chinese and English, the descriptions of the two voices, and the film's settings |
| `pictures.json`, `assets.py` | the pictures with their licences; the downloads |
| `prepare.py` | enlarges small pictures and estimates the distances in them |
| `look.py` | the gallery wall, the camera in front of the paintings, type, notes and captions |
| `scenes.py` | which picture is seen when, tied to the spoken words, and where her eyes are |
| `voice.py` | the two voices, the time of every word, and the timeline |
| `score.py`, `band.py` | music, sounds and the mix; filters and the sound-font player |
| `film.py`, `covers.py` | rendering; the covers |
| `credits.py`, `translation.py` | write `CREDITS.md` and `translation.md` |
| `verify.py` | the checks on the finished file |
