# Sources and credits · Rubik's Cube Solving Tutorial

The narration, animation, simulator, covers and music are original to this film. Every image is drawn by code; the film uses no photographs, footage or third-party artwork.

## Puzzles and methods

Rubik's Cube is a trademark of Spin Master Ltd.; the name is used only to describe the puzzle, and the film shows no logos or packaging. The Pyraminx and the Megaminx are generic puzzle names. The solving methods are the widely taught beginner layer-by-layer methods; every algorithm and solve was checked against the project's own simulator (see the README's [Accuracy notes](README.md#accuracy-notes)).

## Narration, music, fonts and tools

- Narration: Microsoft *Ava* (`en-US-AvaMultilingualNeural`) neural voice through [`edge-tts`](https://github.com/rany2/edge-tts). Microsoft's terms for that service apply to the voice; review them before distributing the film commercially.
- Music: original, synthesized sample by sample in `tools/music.py`. No recordings or samples are used.
- Pictures: drawn in code (HTML Canvas) in `web/`, rendered frame by frame in headless Chrome through [Puppeteer](https://pptr.dev) (Apache-2.0) and encoded with [FFmpeg](https://ffmpeg.org).
- Fonts: [Cormorant Garamond](https://fonts.google.com/specimen/Cormorant+Garamond) and [Inter](https://rsms.me/inter/) through `@fontsource` (SIL Open Font License); [Noto Serif SC and Noto Sans SC](https://fonts.google.com/noto) as system fonts for the Chinese subtitles (SIL Open Font License).
- Made by Uio with Claude Code (Claude Opus 5.5).
