# Sources and credits · Attention Is All You Need, Explained

The narration, animation, worked examples, covers and music are original to this film, except the paper's figures and tables below.

## The paper

A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, Ł. Kaiser and I. Polosukhin, "Attention Is All You Need", NIPS 2017, [arXiv:1706.03762](https://arxiv.org/abs/1706.03762), version 7. Figures 1–5 and Tables 1–4 appear on screen, each credited while shown, under the permission printed on page 1 of the paper: Google grants permission to reproduce the tables and figures *solely for use in journalistic or scholarly works*, with proper attribution. **This limits publishing:** the film is an educational, scholarly work; check that any other use of it stays within that permission. The PDF and the renders are fetched at build time and never committed.

## Other facts

Each outside fact (the arXiv date, GPT, BERT, the Vision Transformer, pre-norm) is cited in the README's [Notes on the facts](README.md#notes-on-the-facts) and in `tools/facts.json`.

## Narration, music, fonts and tools

- Narration: Microsoft *Andrew* (`en-US-AndrewMultilingualNeural`) neural voice through [`edge-tts`](https://github.com/rany2/edge-tts), pinned in `script.json` at Uio's request. Microsoft's terms for that service apply to the voice; review them before distributing the film commercially.
- Music: original, synthesized sample by sample in `tools/music.py`. No recordings or samples are used.
- Pictures: drawn in code (HTML Canvas) in `web/`, rendered frame by frame in headless Chrome through [Puppeteer](https://pptr.dev) (Apache-2.0) and encoded with [FFmpeg](https://ffmpeg.org).
- Fonts: [Cormorant Garamond](https://fonts.google.com/specimen/Cormorant+Garamond) and [Inter](https://rsms.me/inter/) through `@fontsource` (SIL Open Font License); [Noto Serif SC and Noto Sans SC](https://fonts.google.com/noto) as system fonts for the Chinese subtitles (SIL Open Font License).
- [KaTeX](https://katex.org) typesets the formulas (MIT License; its fonts under the SIL Open Font License).
- Made by Uio with Claude Code (Claude Opus 5.5).
