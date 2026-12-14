"""Write translation.md: the narration with its English meaning and the Chinese captions, side by side."""

import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from script import CHAPTERS, LINES

HEADS = {"page": "La page · The page", "buonaparte": "Buonaparte, 1769–1796 · L'île · The island", "bonaparte": "Bonaparte, 1796–1799 · La victoire racontée · Victory, as told",
         "consul": "Bonaparte, P. C., 1799–1804 · Les masses de granit · Blocks of granite", "napoleon": "Napoléon, 1804–1807 · Le sommet · The summit",
         "napol": "Napol., 1808–1812 · L'usure · Wear", "n": "Np, 1813–1815 · La chute · The fall", "general": "General Buonaparte, 1815–1821 · Petite île · Small island",
         "nom": "Napoléon, 1821–2021 · Le nom seul · The name alone", "fin": "La page, de nouveau · The page again"}
out = ["# Le Nom effacé · The Erased Name · 被抹去的名字\n\nThe narration is in French. Each row gives the spoken French, its English meaning and the Chinese caption. Lines in italics are read by a second voice: "
       "quotations, with the two Italian, one German and one Spanish phrase in their own languages.\n"]
heads = dict(CHAPTERS)
for i, x in enumerate(LINES):
    if i in heads:
        out.append(f"\n## {HEADS[heads[i]]}\n\n| Français | English | 中文 |\n|---|---|---|\n")
    cell = ["<br>".join(x[k]) for k in ("fr", "en", "zh")]
    if x["voice"] != "n":
        cell[0] = "<br>".join(f"*{p}*" for p in x["fr"])
    out.append("| " + " | ".join(cell) + " |\n")
Path("translation.md").write_text("".join(out), encoding="utf8", newline="\n")
print("translation.md", len(LINES), "lines")
