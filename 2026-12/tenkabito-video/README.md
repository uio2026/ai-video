# If the Cuckoo Won't Sing · 鳴かぬなら · 杜鹃不啼

A film in Japanese, with Japanese and Chinese captions, about the three men who brought Japan's century of war to an end: Oda Nobunaga, Toyotomi Hideyoshi and Tokugawa Ieyasu.

Everyone in Japan knows them by three verses about a bird that will not sing. Kill it, says Nobunaga. Make it sing, says Hideyoshi. Wait, says Ieyasu. None of them wrote a word of it. The verses were set down some two hundred years later. The film asks what the men in the records did, and stamps a seal on the screen wherever the two part ways: 伝承 (legend) in red, 史料 (historical record) in blue. The invasion of Korea and the people it destroyed have their place in the story too.

| | Chapter | |
|---|---|---|
| 序 | 三つの句 | The three verses and the silent bird |
| 一 | 戦国 | A country no one can govern |
| 二 | 織田信長 | Okehazama, the seal, Mount Hiei, Nagashino, Azuchi, Honnoji |
| 三 | 豊臣秀吉 | The march back, one realm, the land survey, Korea, Hidetsugu |
| 四 | 徳川家康 | The hostage, Sekigahara, Edo, the bell, Osaka |
| 結 | 天下餅とほととぎす | A forbidden print, the three verses turned round, and the bird |

## Goal

Introduce Oda Nobunaga, Toyotomi Hideyoshi and Tokugawa Ieyasu through the three cuckoo verses, setting the records against the later legends.

- **Narration:** Japanese, female voice
- **Subtitles:** Japanese-Chinese

## How it looks and sounds

Paintings stand as folding screens in a dark room, with lamplight moving over their gold, or fill the frame under a slow camera. Between chapters, gold clouds like those in the screens close over the picture and open again. A relief map of Japan takes each ruler's colour as it spreads. The moonlit valley and the little cuckoo are drawn in code.

The score is synthesized: koto, biwa, shakuhachi, drums and strings. Each ruler has his own scale and tune. A female voice reads the Japanese.

## Watch

After a build, `out/Tenkabito.mp4` is the main film (1920 × 1080, 30 fps, stereo, open Japanese and Chinese captions) and `out/Tenkabito-compact.mp4` is a smaller copy. Caption files are `out/subtitles/tenkabito.ja.srt`, `out/subtitles/tenkabito.zh.srt` and, with both languages, `out/subtitles/tenkabito.ja-zh.srt`. The covers are `out/cover.jpg` and `out/cover-vertical.jpg`. [translation.md](translation.md) sets the narration beside its English meaning and the Chinese captions. [CREDITS.md](CREDITS.md) lists the historical sources and the licence of every picture.

## Rebuild

Needs Python 3.10 or later, FFmpeg and FFprobe on PATH with libx264, and a GPU with OpenGL 3.3 that accepts textures 16,384 pixels wide. Keep about 10 GB of memory and several GB of disk free. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux install the same packages and run `./build.sh`. Only Windows was tested.

The first run downloads the pictures, map data, type, depth model and speech, so it needs an internet connection. Wikimedia Commons slows down busy clients. The script waits when told to, which can take an hour. Later runs start from the files in `build/`. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and speech.

Run one step with its name, for example `./build.ps1 sound`. The steps are `assets`, `prepare`, `sound`, `picture`, `covers`, `export` and `verify`. `python film.py still 101.5` draws one frame into `build/check`.

| File | Purpose |
|---|---|
| `script.py` | the narration in Japanese, Chinese and English, and the words the voice needs in kana |
| `shots.py` | every shot, slip, seal and map colour, tied to the spoken lines |
| `assets.json` | the Wikimedia Commons file and on-screen note for each picture |
| `terrain.py`, `provinces.py` | the relief map and the old provinces |
| `film.py`, `shaders/` | the renderer |
| `letters.py`, `bird.py`, `cover.py` | lettering and paper, the cuckoo, the covers |
| `score.py` | the music, the sounds of each scene and the mix |
| `readings.py` | optional: a speech recogniser writes down in kana what the voice says |
| `verify.py` | decodes the exports and checks streams, sync, cuts, captions, fonts and covers |

## Choices

- The film is 1080p. Several of the paintings exist online at little more than that size.
- Names follow the Japanese order. Ages are counted the old way, from one at birth.
- Days and months are those of the Japanese calendar of the time.
- The inner borders of the old provinces are worked out from modern prefectures and are approximate, as are the spheres of power. The map says so.
- Many of the pictures were made long after the events. The note in the corner gives the date when it is known.
