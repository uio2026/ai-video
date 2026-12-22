# A Very Small Cut · 一道小伤口

A paper cut, and the war that follows it inside the finger, told as an old newsreel about a very well-organized government department. The cells of the immune system arrive in the order in which they really do, and every form they fill in stands for a real step: the alarm, the sample, the match, the second signature, the label and the file. No biology is assumed.

## Goal

Show a general audience what the immune system does after a small cut, step by step, so that a viewer can say who arrives in which order, why the first tailored response takes days and the second does not, and why a vaccine works.

- **Narration:** English, female voice (coin flip), synthesized with Kokoro's `af_bella`
- **Subtitles:** English-Chinese

## Status

In production. The [batch plan](../docs/superpowers/specs/2026-12-22-six-films-design.md) and the [build plan](../docs/superpowers/plans/2026-12-22-immune-film.md) say what is finished.

## Rebuild

Needs Python 3.10 or later and FFmpeg with libx264 on PATH. No graphics card is needed. Nothing is paid for.

```powershell
python -m pip install -r requirements.txt
./build.ps1
```

On macOS or Linux run `./build.sh`. `./clean.ps1` and `./clean.sh` remove rendered output and keep the downloads and the recorded speech.
