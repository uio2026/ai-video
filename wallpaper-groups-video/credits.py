"""Write the picture sources of CREDITS.md from assets.json.

Replaces the "## Third-party material" section with a table of every
archive picture: what it is, where it is used, author, date, licence and
source page. Fails if any picture lacks a licence or a source page.
Run `python credits.py` after editing assets.json.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CREDITS = HERE / "CREDITS.md"
HEAD = "## Third-party material"

INTRO = """\
Every archive picture is listed in `assets.json` and fetched by `python assets.py`
into `build/assets/` (not committed). All are in the public domain or under free
licences (CC0, CC BY, CC BY-SA); attribution is given below as each licence asks.
No artworks by M. C. Escher are shown.

**Flag before publishing:** George Pólya's 1924 plate of seventeen patterns is
public domain in the United States (published 1924, before 1930), but Pólya died
in 1985, so in the European Union it may stay protected until about 2055. No
scan of it under a free licence was found on Wikimedia Commons, so it is not
among the pictures below; the film redraws it in code. If a scan is added
later, mark it "PD-US; may be protected in the EU until ~2055 (Pólya d. 1985)".
"""

KIND = {"history": "History", "example": "Real-world example", "quiz": "Quiz photograph",
        "portrait": "Portrait", "opening": "Opening"}


def cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ").strip()


def table(items):
    rows = ["| Picture | Used in | Author | Date | Licence | Source |", "|---|---|---|---|---|---|"]
    for i in items:
        lic = i["licence"]
        if i.get("licence_url"):
            lic = f"[{lic}]({i['licence_url']})"
        if i.get("licence_note"):
            lic += f"; {i['licence_note']}"
        lines = ", ".join(f"`{u['line']}`" for u in i.get("uses", []))
        used = KIND.get(i.get("kind"), "") + (f": {lines}" if lines else "")
        groups = sorted({u["group"] for u in i.get("uses", []) if u.get("group")})
        what = i["title"] + (f" (group {', '.join(groups)})" if groups else "")
        rows.append("| " + " | ".join(cell(x) for x in (
            what, used, i.get("author", "unknown"), i.get("date", "unknown"), lic,
            f"[{i.get('source', 'Wikimedia Commons')}]({i['page']})")) + " |")
    return "\n".join(rows)


def main():
    items = json.loads((HERE / "assets.json").read_text(encoding="utf8"))
    bad = [i["id"] for i in items if not i.get("licence") or not i.get("page") or not i.get("title")]
    if bad:
        sys.exit("missing licence, page or title: " + ", ".join(bad))
    section = f"{HEAD}\n\n{INTRO}\n{table(items)}\n"
    text = CREDITS.read_text(encoding="utf8")
    pattern = re.compile(re.escape(HEAD) + r".*?(?=\n## |\Z)", re.S)
    if not pattern.search(text):
        sys.exit(f"{HEAD} not found in CREDITS.md")
    text = pattern.sub(lambda _: section, text, count=1)
    CREDITS.write_text(text, encoding="utf8", newline="\n")
    print(f"wrote {len(items)} pictures to {CREDITS.name}")


if __name__ == "__main__":
    main()
