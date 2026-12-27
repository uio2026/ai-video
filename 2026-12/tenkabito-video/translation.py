"""Write translation.md, the script in Japanese, English and Chinese."""

import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from script import CHAPTERS, LINES

NAMES = {
    "poems": "序 · 三つの句 · The three verses", "age": "一 · 戦国 · The age of warring states",
    "nobunaga": "二 · 織田信長 · Oda Nobunaga", "hideyoshi": "三 · 豊臣秀吉 · Toyotomi Hideyoshi",
    "ieyasu": "四 · 徳川家康 · Tokugawa Ieyasu", "after": "結 · 天下餅とほととぎす · The rice cake and the cuckoo",
}
text = """# 鳴かぬなら · 杜鹃不啼 · If the Cuckoo Won't Sing

The film is narrated in Japanese, with Japanese and Chinese captions. This file sets every spoken line beside its
English meaning and the Chinese shown on screen. The Japanese is also in `script.py`, from which this file is written.
"""
start = dict(CHAPTERS)
for i, x in enumerate(LINES):
    if i in start:
        text += f"\n## {NAMES[start[i]]}\n\n| 日本語（ナレーションと字幕） | English | 中文（字幕） |\n|---|---|---|\n"
    text += f"| {x['ja'].replace('|', '')} | {x['en']} | {x['zh'].replace('|', '')} |\n"
Path("translation.md").write_text(text, encoding="utf8", newline="\n")
