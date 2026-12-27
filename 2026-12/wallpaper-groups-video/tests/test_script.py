import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from groups import GROUPS  # noqa: E402
from script import CHAPTERS, KEYS, LINES  # noqa: E402

CLOSING = "This video was created by Uio and Claude. Thanks for watching!"
ORDER = ["open", "moves", "lattice", "five", "seventeen", "why17", "spot", "close"]
IUC = ["p1", "p2", "pm", "pg", "cm", "pmm", "pmg", "pgg", "cmm", "p4", "p4m", "p4g",
       "p3", "p3m1", "p31m", "p6", "p6m"]


def words(text):
    return len(text.replace("|", " ").split())


def test_line_fields():
    for line in LINES:
        assert set(line) >= {"key", "en", "zh", "read", "gap"}, line["key"]
        assert line["gap"] >= 0


def test_keys_unique_and_indexed():
    keys = [line["key"] for line in LINES]
    assert len(keys) == len(set(keys))
    assert KEYS == {k: i for i, k in enumerate(keys)}


def test_caption_chunks_align():
    for line in LINES:
        n = line["en"].count("|")
        assert line["zh"].count("|") == n, line["key"]
        assert line["read"].count("|") == n, line["key"]
        for field in ("en", "zh", "read"):
            assert all(part.strip() for part in line[field].split("|")), (line["key"], field)


def test_chapters_in_spec_order():
    assert [c[1] for c in CHAPTERS] == ORDER
    starts = [c[0] for c in CHAPTERS]
    assert starts[0] == 0
    assert starts == sorted(set(starts))
    assert starts[-1] < len(LINES)
    for c in CHAPTERS:
        assert len(c) == 4


def test_every_group_named_in_captions():
    assert list(GROUPS) == IUC
    for name, g in GROUPS.items():
        assert any(re.search(rf"(?<![\w*×]){re.escape(name)}(?![\w*×])", l["en"]) for l in LINES), name
        assert any(g.conway in l["en"] for l in LINES), g.conway


def test_each_group_has_its_line_in_chapter_four():
    start = dict((c[1], c[0]) for c in CHAPTERS)
    lo, hi = start["seventeen"], start["why17"]
    for name in GROUPS:
        key = f"g_{name}"
        assert key in KEYS, key
        assert lo <= KEYS[key] < hi, key


def test_read_is_speakable():
    for line in LINES:
        r = line["read"]
        for sym in IUC:
            assert not re.search(rf"\b{sym}\b", r), (line["key"], sym)
        for ch in "*×π²°−/":
            assert ch not in r, (line["key"], ch)


def test_closing_line():
    assert LINES[-1]["en"] == CLOSING


def test_length():
    total = sum(words(l["read"]) for l in LINES)
    assert 2900 <= total <= 3500, total
