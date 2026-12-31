# Who Is Dreaming? · 谁在做梦

A man dreams that he is a butterfly. Then somebody wakes up, and it isn't certain who. The film meets Zhuangzi, who lived more than 2,300 years ago, through eight of his stories: a fish that becomes a bird, a tree that nobody cuts down, a knife that never gets blunt, some fish who are not consulted, a turtle, a wife's death, a grave and a dream. His friend Hui Shi, the logician, wins every argument and misses every point. It stops being a joke when he is no longer there.

| Section | Chapter of the *Zhuangzi* |
|---|---|
| The fish and the bird; the useless tree | 1, Free and easy wandering 逍遙遊 |
| The cook | 3, Nourishing life 養生主 |
| The bridge; the turtle | 17, Autumn floods 秋水 |
| The bowl | 18, Perfect joy 至樂 |
| The axe | 24, Xu Wugui 徐无鬼 |
| The butterfly | 2, On making things equal 齊物論 |

## Goal

Meet Zhuangzi as a storyteller, know a handful of his stories, and leave with a question instead of a doctrine.

- **Narration:** Mandarin, female voice (coin flip), Microsoft's `zh-CN-XiaoxiaoNeural` through edge-tts, slowed down a little. His own words are quoted in classical Chinese and followed by plain modern speech.
- **Subtitles:** Chinese-English, with Chinese first because it is what is spoken

## How it looks and sounds

The film is ink on paper, in the spirit of the brush-painted films of the Shanghai studio. Every line is a brushstroke drawn by a graphics card: the hairs part when the brush runs dry, wet ink gathers at its edge and creeps into the paper, and the drawing is made anew twelve times a second. Most of the paper stays empty. There is one colour, and it belongs to the butterfly.

A qin, a silk-stringed zither, plays for Zhuangzi. A darker string answers for Hui Shi, always on the beat and always the same five notes. At the grave the qin asks its question twice and leaves room for the answer. A bamboo flute belongs to the butterfly and to the song he sings for his wife. All of it is synthesized, with water, wind and an axe.

## Watch

After a build, `out/Who-Is-Dreaming.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 6:43). Caption files lie in `out/subtitles/`, in Chinese, English and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [translation.md](translation.md) has the whole script side by side, and [CREDITS.md](CREDITS.md) lists the sources and where the film departs from them.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, a graphics card with OpenGL 4.3, and an internet connection for the first run. Tested on Windows 11 with an AMD card. Linux should work with the same packages but was not tested; macOS stops at OpenGL 4.1 and can't draw the picture. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On Linux run `./build.sh`. The first run downloads the typefaces and has the narration spoken by Microsoft's online voice. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet NAME=bridge,wife` puts a frame for each caption on `build/check/NAME.jpg`
- `python film.py at NAME grave:10 grave:34` shows chosen seconds of a shot
- `python film.py render grave` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in Chinese and English, broken into captions; ※ marks his own words |
| `voice.py` | speech, and the time of every word, which the pictures use as cues |
| `ink.py` | brush, ink, water and paper |
| `cast.py` | the people, animals, trees and hills |
| `scenes.py` | one function for each shot |
| `film.py`, `covers.py` | rendering, captions and the covers |
| `score.py` | the music, the sounds and the mix, all synthesized |
| `translate.py` | writes `translation.md` from the script |
| `assets.py`, `verify.py` | the typefaces; the checks on the finished file |

## Choices

- The film doesn't explain what the stories mean. Hui Shi would have.
- The death of his wife is told quietly, with no joke in it.
- The fish made no comment.
