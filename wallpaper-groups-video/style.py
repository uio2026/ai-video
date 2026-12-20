"""Shared look of The Seventeen."""
from pathlib import Path

PALETTE = {
    "indigo": "#0d1024",   # background
    "gold": "#e8b54a",
    "teal": "#3cc6c0",
    "rose": "#e26d7d",
    "ivory": "#f3ead8",
}

_FONTS = Path(__file__).resolve().parent / "build" / "fonts"
# Downloaded into build/fonts by the asset step (Task 6); not committed.
FONT_EN = str(_FONTS / "SourceSerif4-Regular.ttf")
FONT_ZH = str(_FONTS / "SourceHanSerifSC-Regular.otf")

# Patterns and diagrams keep the bottom 18% of the frame free for captions.
SAFE_BOTTOM = 0.18
