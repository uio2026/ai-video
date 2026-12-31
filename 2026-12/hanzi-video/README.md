# Dragon Bones · 龙骨

In 1899, so the story goes, a sick scholar in Beijing looked closely at his medicine and found that it could write. This film follows Chinese characters from those bones to a phone, through every surface they have been written on. It starts with little pictures, shows why pictures run out, and gets out of trouble with a pun. A turtle comes along for the whole three thousand years and is the last to be told about anything. No Chinese is needed.

| Section | |
|---|---|
| Bone | The medicine, the legend and its versions; a king's questions, a heated shell and a crack; Lady Hao has a baby |
| Pictures | A dozen characters in a minute, and then "because", "perhaps" and "the day after tomorrow" |
| The pun | Wheat and "come", and the same bad joke in Egypt, Mesopotamia and among the Maya |
| The machine | Half a sound and half a hint: mother, horse, whale, oxygen, and why the sounds have drifted |
| Tools | Bronze, seven kinds of horse, the seal script, the clerks and their brushes, a dictionary of 9,353 |
| Machines | Type, the telegraph, the typewriter, the simplified forms, the keyboard, emoji |
| Rain | The signs that nobody can read, and the one that every child can |

## Goal

Show viewers who may not read Chinese how the characters work and why they look as they do, so that they can say why pictures were not enough, what the two halves of most characters do, and how bone, bronze, bamboo, paper, lead and screens each left their mark on the shapes.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's `bf_isabella`
- **Subtitles:** English-Chinese

There is also a [Chinese edition](#the-chinese-edition), *差点被喝掉的汉字*, with Mandarin narration and Chinese subtitles only.

## How it looks and sounds

Every shot is a surface under a moving lamp. The shapes are drawn as flat layers, and a shader turns them into bone, bronze, bamboo, stone, paper, lead, wood or a screen, with carving, casting, ink and light. The old forms of the characters are real ones, taken from drawings on Wikimedia Commons. They are kept as distance fields, so they can be written stroke by stroke and one form can turn into the next. In the section on how characters are built, the part with the meaning is red and the part with the sound is blue.

The music, written for this film, is for plucked strings, wood blocks and drums, on the five notes G A B D E. A plodding tune belongs to the turtle. The tools are the percussion: scratching, a crack, poured metal, a brush, type, Morse code, keys. All the effects are synthesized.

## Watch

After a build, `out/Dragon-Bones.mp4` is the film (1920 × 1080, 30 fps, stereo, open captions, 8:26). Caption files lie in `out/subtitles/`, in English, Chinese and both. The covers are `out/cover.jpg`, `out/cover-vertical.jpg`, `out/cover-4x3.jpg` and `out/cover-3x4.jpg`. [CREDITS.md](CREDITS.md) lists the sources of the facts and the letterforms, and what the film simplifies.

## Rebuild

Needs Python 3.10 or later, FFmpeg with libx264 on PATH, and a graphics driver with OpenGL 3.3. Tested on Windows 11 with an AMD card; macOS and Linux should work with the same packages but were not tested. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. The first run downloads the letterforms, the typefaces, the sound font and the Kokoro voice model, so it needs an internet connection; later runs reuse them. Wikimedia Commons limits how fast files may be fetched, so the 41 letterforms take a quarter of an hour or more. If the server refuses for too long, run the step `assets` again later. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.

Run one step with its name, for example `./build.ps1 sound export`. The steps are `assets`, `voice`, `sound`, `picture`, `covers`, `export` and `verify`. While working on a shot:

- `python film.py sheet wheat qin` puts six frames of each shot on a contact sheet in `build/check`
- `python film.py still 101.5` draws one frame
- `python film.py render wheat` renders only that shot again and joins the film
- `python check_sound.py` transcribes the finished mix with Whisper and compares it with the script

| File | Purpose |
|---|---|
| `script.py` | the narration in English and Chinese, broken into captions |
| `voice.py` | speech, and the time of every word, which the drawings use as cues |
| `matter.py` | the engine: layers, letterforms as distance fields, materials and light |
| `scenes.py`, `scenes_b.py` | one function for each shot |
| `film.py`, `covers.py` | captions, transitions, rendering and the covers |
| `score.py` | the music, the effects and the mix |
| `assets.py` | the downloads |
| `verify.py` | decodes the film and checks streams, motion, sound, captions, covers and picture quality |

## The Chinese edition

*差点被喝掉的汉字* ("The Writing That Was Nearly Drunk") is the same film for people who do read Chinese. Uio asked for it in December 2026, beside the original, which is unchanged. After a build it is `out/Dragon-Bones-zh.mp4` (1920 × 1080, 30 fps, stereo, open captions, 9:40) with its caption file `out/subtitles/Dragon-Bones-zh.srt` and its four covers in `out/zh/`.

- **Narration:** Mandarin, a female voice like the original's, invented for this edition with Qwen3-TTS from a written description
- **Subtitles:** Chinese only. Labels in the pictures are Chinese only too. What is left in Latin letters is pinyin, the makers' names, and three exhibits: the word *knight*, the printer's alphabet and the keyboard

What is different:

- The example for the two halves of a character is 猫 (cat) and no longer 媽 (mother) with its horse. The meaning half is 犭, a dog, and the sound half is 苗, a seedling. Li Shizhen wrote in the *Bencao Gangmu*, the book of medicines that also lists dragon bone, that the cat calls its own name. 喵, 瞄 and 描 follow, the keyboard types *mao*, and the message in pictures is about the cat. The horse stays where the film shows how one character changed its look over three thousand years.
- 猫 and its relatives are shown in the forms that are standard on the mainland, because the older 貓 has another animal on its left and not the dog.
- The English pun on *I* and *eye* is now a duck sent for 呀, which people do write.
- The whale is introduced with "pretend you have never seen this character", because these viewers have.

It needs the original's downloads (`./build.ps1 assets` or `./build.sh assets`), the packages in `requirements.txt` with `pypinyin`, and Qwen3-TTS in its own Python environment. `zh/voice.py` uses the environment and the models that [You Have Arrived](../you-have-arrived-video/README.md#rebuild) sets up. Then one command builds it, on any system:

```powershell
python zh/make.py
```

The steps are `voice`, `sound`, `picture`, `covers`, `export` and `check`, and `python zh/make.py clean` removes what was rendered. `zh/script.py` holds the title and the narration, `zh/edition.py` the shots that differ. Everything else is drawn by the original's own code, which the edition loads without changing it.

## Choices

- The captions are in simplified characters. The characters the film explains are shown in their full forms, because their parts are easier to see there.
- The simplification of 1956 is told with both sides of the argument and without a verdict.
- The discovery of 1899 is called a story told in several versions, because it is one.
- Each shot is encoded once, at delivery quality, so there is no separate master.
