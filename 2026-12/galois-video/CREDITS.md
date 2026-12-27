# Sources and credits · Why There Is No Quintic Formula

The narration, proofs as presented, animation, covers and music are original to this film. Every image is drawn by code; the film uses no photographs, footage or third-party artwork.

## Mathematics

The proof follows the standard Galois-theoretic argument (tower law, the fundamental theorem of Galois theory, solvable groups and the 3-cycle commutator lemma) found in algebra textbooks. Every computed claim is checked by `tools/verify.py`; see the README's [Notes on the mathematics](README.md#notes-on-the-mathematics).

## Narration, music, fonts and tools

- Narration: Microsoft *Ava* (`en-US-AvaMultilingualNeural`) neural voice through [`edge-tts`](https://github.com/rany2/edge-tts). Microsoft's terms for that service apply to the voice; review them before distributing the film commercially.
- Music: original, synthesized sample by sample in `tools/music.py`. No recordings or samples are used.
- Pictures: drawn in code (HTML Canvas) in `web/`, rendered frame by frame in headless Chrome through [Puppeteer](https://pptr.dev) (Apache-2.0) and encoded with [FFmpeg](https://ffmpeg.org).
- Fonts: [Cormorant Garamond](https://fonts.google.com/specimen/Cormorant+Garamond) and [Inter](https://rsms.me/inter/) through `@fontsource` (SIL Open Font License); [Noto Serif SC and Noto Sans SC](https://fonts.google.com/noto) as system fonts for the Chinese subtitles (SIL Open Font License).
- [KaTeX](https://katex.org) typesets the formulas (MIT License; its fonts under the SIL Open Font License).
- Made by Uio with Claude Code (Claude Opus 5.5).
