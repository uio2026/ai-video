# Sources and credits · From Stardust to Thought

The narration, animation, covers and music are original to this film. Every image is drawn by code or shaders; the film uses no photographs, footage or third-party artwork. The cosmic microwave background map is generated noise in the right projection and colour scale, not Planck data.

## Facts and references

- The periodic table of origins is a simplification of Jennifer A. Johnson, "Populating the periodic table: Nucleosynthesis of the elements", *Science* 363 (2019). The chart is redrawn from scratch, not reproduced.
- Neuron count: Azevedo et al., *Journal of Comparative Neurology* (2009).
- The cosmic calendar follows the idea popularised by Carl Sagan.
- Every other dated or numerical claim is listed with its basis in the README's [Accuracy notes](README.md#accuracy-notes).

## Narration, music, fonts and tools

- Narration: Microsoft *Ava* (`en-US-AvaMultilingualNeural`) neural voice through [`edge-tts`](https://github.com/rany2/edge-tts). Microsoft's terms for that service apply to the voice; review them before distributing the film commercially.
- Music: original, synthesized sample by sample in `tools/music.py`. No recordings or samples are used.
- Pictures: drawn in code (HTML Canvas) in `web/`, rendered frame by frame in headless Chrome through [Puppeteer](https://pptr.dev) (Apache-2.0) and encoded with [FFmpeg](https://ffmpeg.org).
- Fonts: [Cormorant Garamond](https://fonts.google.com/specimen/Cormorant+Garamond) and [Inter](https://rsms.me/inter/) through `@fontsource` (SIL Open Font License); [Noto Serif SC and Noto Sans SC](https://fonts.google.com/noto) as system fonts for the Chinese subtitles (SIL Open Font License).
- [KaTeX](https://katex.org) typesets the formulas (MIT License; its fonts under the SIL Open Font License).
- Made by Uio with Claude Code (Claude Opus 5.5).
