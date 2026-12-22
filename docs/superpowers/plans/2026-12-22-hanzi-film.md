# Film 48 · Dragon Bones: build plan

**Goal:** the viewer understands how Chinese characters work, above all that most pair a meaning part with a sound part and are not pictures, and can take a new one apart.

**Spec:** [batch plan](../specs/2026-12-22-six-films-design.md). Narrator: female by coin flip, Kokoro `bf_isabella`, speed .93, 8:26.

## Rules for this film

- Ancient forms come only from the Wikimedia Commons drawings listed in `hanzi-video/assets.py` (public domain, traced from published inscriptions). Modern forms come from fonts.
- The 1899 story is told as a story; the wheat, the crack and the Lady Hao inscription are standard readings; no other etymology is claimed.
- Simplification is told evenly. Nothing essential below y = 880.
- Colour code from `machine` onward: the meaning part is red, the sound part is blue-black.
- The turtle is a character in the film. It is always its own written form of the time, and it walks.

## The picture

`matter.py`: Skia draws four layers for each frame (`body`: the object's outline; `cut`: red = carved, green = raised, blue = hot; `ink`: colour on the surface; `top`: captions). A ModernGL shader turns them into a material seen under a raking light: bone, bronze, bamboo, rubbed stone, paper, lead type, wood or a screen. Letterforms are distance fields, so that one can turn into another, and can be written stroke by stroke by their distance along the shape.

| Shot | Material | Picture |
|---|---|---|
| packet | wood, paper, bone | medicine drawers; a packet labelled 龍骨; bones under a raking light that finds the writing |
| title | bone | the title is carved |
| legend | paper, bone | a scholar and his cup in ink; three versions of the cup; an ox shoulder blade and a turtle shell |
| turtle | bone | 龜 in oracle script, with its parts labelled; it walks off |
| ask | bone | rain, halberds, a bad tooth; heat; the crack; the crack becomes 卜 |
| hao | bone | the inscription and its outcome; 女; halberds |
| pictures | bone | 日月山馬, 木林森, 休, old above new |
| stuck | bone | an empty frame; a hundred dots with four lit |
| wheat | bone, stone | 來 as wheat; plaques for Egypt (duck, son), Mesopotamia (reed, repay) and the Maya |
| machine, voice, whale | paper | the two-part machine: 媽 嗎 碼 螞 鯨 氧 |
| drift | paper, lead | 江; KNIGHT |
| bronze | bone to bronze | the sun with corners, then round |
| qin | bronze, bamboo, stone | seven attested horses; the stone with one |
| clerk | bamboo | 日 and 馬 turn into strokes; the turtle alone |
| book | paper, earth | 9,353 counted; bones under a field |
| press | lead | a case and a room of type; the turtle's number, 7898, in correct Morse |
| typewriter | lead | a tray of 2,450 sorts; Lin Yutang's machine in a basement |
| simple | paper | pairs old and new; both sides of the argument |
| break | paper | 龜, 16 strokes, becomes 龟, 7 |
| typing, emoji | screen | typing "ma"; a sentence that emoji cannot say; the eye |
| rain | bone, paper | 雨 on bone and in a school exercise book |
| end, credit | wood | the packet again; the turtle |

## Steps

- [x] Facts and script
- [x] Voice
- [x] Engine and letterforms
- [x] Picture (drawn; rendering)
- [x] Sound: scratching, casting, brush, type as percussion; an original score for plucked strings
- [x] Export, covers, checks
- [x] Papers and commit

## Sources found while writing

- The discovery story and its versions: [China Heritage](https://chinaheritage.net/journal/oracle-bones-that-dangerous-supplement/), [Wikipedia, Oracle bone](https://en.wikipedia.org/wiki/Oracle_bone)
- The king's toothache: [ISAW](https://isaw.nyu.edu/publications/newsletters/023/late-shang-health). Heat, hollows and cracks: [Smithsonian](https://si.edu/object/3d/inscribed-turtle-plastron:58be9e1e-9966-4f22-8eb8-b62a0205c697)
- Lady Hao: [Smarthistory](https://smarthistory.org/?p=59817). The birth is Heji 14002
- 來, wheat and "come": [Language Log](https://languagelog.ldc.upenn.edu/nll/?p=28770), [Dong Chinese](https://blog.dong-chinese.com/2019/12/15/twisted-story-of-come-and-wheat.html)
- Share of phono-semantic characters and of pictographs: [Wikipedia, Chinese character classification](https://en.wikipedia.org/wiki/Chinese_character_classification); weak modern sound cues: [Scientific Reports 2017](https://www.nature.com/articles/s41598-017-15536-w)
- *Shuowen Jiezi*, 9,353 entries: [Wikipedia](https://en.wikipedia.org/wiki/Shuowen_Jiezi)
- Telegraph code: [Wikipedia](https://en.wikipedia.org/wiki/Chinese_telegraph_code); 7898, and 16 and 7 strokes: Unicode Unihan database
- Typewriter tray: [The Mao Era in Objects](https://maoeraobjects.ac.uk/object-biographies/chinese-typewriters); Lin Yutang's machine: [NPR 2025](https://www.npr.org/2025/07/05/nx-s1-5405452/chinese-typewriter-mingkwai-stanford)
- Simplification: [Wikipedia](https://en.wikipedia.org/wiki/Chinese_Character_Simplification_Scheme)
- Emoji as gesture: [McCulloch and Gawne 2019](https://scholarworks.iu.edu/journals/index.php/li/article/view/37786)
- Reward and unread characters: [CGTN](https://news.cgtn.com/news/3445444d35517a6333566d54/index.html), [Smithsonian magazine](https://www.smithsonianmag.com/smart-news/museum-offers-15000-letter-deciphering-oracle-bones-180964213/) (the figures differ)
