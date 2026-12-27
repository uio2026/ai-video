# Sources and credits · The Beauty of Mathematics

The narration, animation, covers and music are original to this film. Every image is drawn by code; the film uses no photographs, footage or third-party artwork.

## Facts

The historical and mathematical claims are explained in the README's [Chapters](README.md#chapters) section. The Riemann Hypothesis segment reflects the announcement of 20 November 2026 and the Lean FRO and Mathlib Initiative confirmation of 21 November 2026, described in the README; the narration says only that a proof was announced and checked by machine.

## Narration, music, fonts and tools

- Narration: Microsoft *Ava* (`en-US-AvaMultilingualNeural`) neural voice through [`edge-tts`](https://github.com/rany2/edge-tts). Microsoft's terms for that service apply to the voice; review them before distributing the film commercially.
- Music: original, synthesized sample by sample in `tools/music.py`. No recordings or samples are used.
- Pictures: drawn in code (HTML Canvas) in `web/`, rendered frame by frame in headless Chrome through [Puppeteer](https://pptr.dev) (Apache-2.0) and encoded with [FFmpeg](https://ffmpeg.org).
- Fonts: [Cormorant Garamond](https://fonts.google.com/specimen/Cormorant+Garamond) and [Inter](https://rsms.me/inter/) through `@fontsource` (SIL Open Font License); [Noto Serif SC and Noto Sans SC](https://fonts.google.com/noto) as system fonts for the Chinese subtitles (SIL Open Font License).
- [KaTeX](https://katex.org) typesets the formulas (MIT License; its fonts under the SIL Open Font License).
- Made by Uio with Claude Code (Claude Opus 5.5).
