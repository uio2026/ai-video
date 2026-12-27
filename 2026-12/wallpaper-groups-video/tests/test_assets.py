"""assets.json says where each picture is shown, and CREDITS.md is generated from it: check it against the shots."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import shots  # noqa: E402
from script import CHAPTERS, KEYS, LINES  # noqa: E402

HERE = os.path.join(os.path.dirname(__file__), "..")
FIRST = {key: i for i, key, *_ in CHAPTERS}


def line_of(spot, end=False):
    """Index of the narration line a shot's start spot falls in, or (end=True) the last line before its end spot."""
    if spot == "END":
        return len(LINES) - 1
    if spot[0] == "#":
        return FIRST[spot[1:]] - (1 if end else 0)
    if "@" in spot:                        # "key@word": inside line key
        return KEYS[spot.split("@")[0]]
    key, _, part = spot.partition("|")
    return KEYS[key] - (1 if end and part in ("", "0") else 0)


def shown():
    """{(asset, line, group)} for every picture the shot list puts on screen: archive pictures (the opening and
    closing montages, portraits, plates), the quiz photographs (tagged with their group) and the real examples
    of chapter IV (plates, photographs and split photo/drawing shots, tagged with their group)."""
    out = set()
    for s in shots.SHOTS:
        p, found = s.params, []
        if s.kind == "archive":
            found.append((p["asset"], p.get("group") if p.get("mode") == "quiz" else None))
        elif s.kind == "pattern" and p.get("mode") == "group" and shots.EXAMPLES[p["group"]].get("asset"):
            found.append((shots.EXAMPLES[p["group"]]["asset"], p["group"]))
        for asset, group in found:
            for i in range(line_of(s.start), line_of(s.end, end=True) + 1):
                out.add((asset, LINES[i]["key"], group))
    return out


def listed():
    items = json.load(open(os.path.join(HERE, "assets.json"), encoding="utf8"))
    return items, {(x["id"], u["line"], u.get("group")) for x in items for u in x["uses"]}


def test_uses_match_the_shots():
    _, uses = listed()
    on_screen = shown()
    assert not on_screen - uses, f"shown but not listed in assets.json uses: {sorted(on_screen - uses, key=str)}"
    assert not uses - on_screen, f"listed in assets.json uses but not shown: {sorted(uses - on_screen, key=str)}"


def test_every_listed_picture_is_shown():
    items, _ = listed()
    seen = {a for a, _, _ in shown()}
    assert [x["id"] for x in items if x["id"] not in seen] == []
