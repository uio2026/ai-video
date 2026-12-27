"""The shot list of The Seventeen and the drawing of every shot.

SHOTS runs from 0 to timeline.TOTAL without gaps: each shot starts at a
spot on the narration timeline (timeline.when: "key", "key|n", "key>",
"#chapter"; or "key@word", when that word of the line is spoken) and ends where the next one starts.  kind is one of

    manim    a clip from render_manim.py, frame-exact to its span
    pattern  the ModernGL pattern renderer (the seventeen, Penrose, girih ...)
    archive  a picture from build/assets (assets.json), with a slow camera
    title    a card: chapter titles, name cards, the film's title

Painter draws any shot at any time (float32 RGB, 0..255, 1920x1080); film.py
crossfades neighbours and burns the captions.  Overlays on real pictures are
placed by hand: EXAMPLES gives, for each picture, the pixels of the
fractional lattice points (0,0), (1,0), (0,1), (1,1) of its group, checked by
eye and by the symmetry test in tests/test_film.py.  Where a photograph is
too irregular for that (the herringbone, the quiz photographs), the elements
are shown on an exact drawing of the same pattern beside it instead.
"""
import functools
import math
import subprocess
from collections import namedtuple
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import timeline
from groups import BASIS, GROUPS, elements
from script import CHAPTERS
from style import FONT_EN, FONT_ZH, PALETTE, SAFE_BOTTOM

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "build" / "assets"
CLIPS = HERE / "build" / "shots"
W, H = 1920, 1080
SAFE_Y = H * (1 - SAFE_BOTTOM)          # nothing essential below this line
# Pictures sit in a box right of the label column (labels top left).
BOX_X, BOX_Y, BOX_W, BOX_H = 600, 66, 1250, 784


def box_place(w, h):
    """Top-left corner that centres a w x h picture in the picture box."""
    return BOX_X + (BOX_W - w) // 2, BOX_Y + (BOX_H - h) // 2
FADE = 0.5                              # crossfade between shots, seconds
INK = (5, 6, 15)

Shot = namedtuple("Shot", "start end kind params")


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


GOLD, TEAL, ROSE, IVORY, INDIGO = (rgb(PALETTE[k]) for k in ("gold", "teal", "rose", "ivory", "indigo"))


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ramp(t, a, d=0.8):
    """0 before a, eased to 1 over d seconds."""
    return ease((t - a) / d)


# ================================================================== shot list
def _chapter(key):
    for _, k, en, zh in CHAPTERS:
        if k == key:
            return en, zh
    raise KeyError(key)


def _chapter_card(key, hue):
    en, zh = _chapter(key)
    if " · " in en:
        num, en = en.split(" · ", 1)
        zh = zh.split(" · ", 1)[1]
    else:
        num = ""
    return Shot("#" + key, None, "title", dict(style="chapter", num=num, en=en, zh=zh, hue=hue))


def _pic(start, asset, date, name, note="", **kw):
    return Shot(start, None, "archive", dict(asset=asset, date=date, name=name, note=note, **kw))


def _manim(start, clip):
    return Shot(start, None, "manim", dict(clip=clip))


def _pat(start, mode, **kw):
    return Shot(start, None, "pattern", dict(mode=mode, **kw))


JONES = "Owen Jones, The Grammar of Ornament"

# Symmetry elements on a picture fade in this long after it appears, over OVERLAY_FADE
# seconds, so that each stays fully visible for at least 3 s (tests/test_film.py).
OVERLAY_DELAY, OVERLAY_FADE = 0.4, 0.5

# Real-world examples of chapter IV.  pts: pixels (in the asset) of the
# fractional points (0,0), (1,0), (0,1), (1,1) of the group's conventional
# cell, placed by eye on the picture and refined by maximising its symmetry
# correlation; crop: the part shown (asset pixels); R: glyph size.
EXAMPLES = {
    "p1": dict(asset="jones_middleages", kind="plate", fig=(606, 918, 854, 1244),
               source=f"{JONES}, 1856: Middle Ages No. 3, fig. 19"),
    "pm": dict(asset="ex_pm", crop=(8, 16, 728, 736),
               pts=[[128.5, 136.3], [368.1, 136.3], [128.5, 376.2], [368.1, 376.2]],
               source=f"{JONES}, 1856: Egyptian No. 8, fig. 2"),
    "pg": dict(kind="drawing", drawing="footprints", source="footprints, drawn"),
    "cm": dict(asset="ex_cm", crop=(300, 180, 2560, 1420), feature="rgb",
               pts=[[1447.8, 165.8], [1932.0, 165.8], [1456.6, 847.1], [1940.8, 847.1]],
               source="silk with fleurs-de-lis, France, 17th century (Cooper Hewitt)"),
    "p2": dict(asset="ex_p2", crop=(100, 95, 860, 855),
               pts=[[481.8, 474.4], [671.4, 474.4], [481.8, 849.7], [671.4, 849.7]],
               source=f"{JONES}, 1856: Egyptian No. 7, fig. 20"),
    "pmm": dict(asset="ex_pmm", crop=(1480, 1660, 2340, 2440),
                pts=[[1809.9, 1948.7], [1925.5, 1948.7], [1809.9, 2332.9], [1925.5, 2332.9]],
                source="wall tiles in stack bond (Poly Haven scan)"),
    "pmg": dict(asset="ex_pmg", crop=(0, 0, 960, 946),
                pts=[[608.2, 470.6], [1095.0, 470.6], [608.2, 951.0], [1095.0, 951.0]],
                source=f"{JONES}, 1856: Egyptian No. 7, fig. 13"),
    "pgg": dict(kind="split", asset="ex_pgg", crop=(700, 700, 2900, 2700), drawing="herringbone",
                source="brick herringbone (Poly Haven scan), and the pattern drawn exactly"),
    "cmm": dict(asset="ex_cmm", crop=(1470, 1090, 2075, 2150), feature="edge", R=12.0,
                pts=[[1668.8, 1310.3], [1877.8, 1310.3], [1668.8, 1586.2], [1877.8, 1586.2]],
                source="leaded window, West Runton, Norfolk"),
    "p4": dict(kind="split", asset="q_hopscotch", crop=(80, 0, 1840, 1273), drawing="pythagorean",
               source="tiled entrance floor, Nijmegen (hopscotch), and the pattern drawn exactly"),
    "p4m": dict(asset="ex_p4m", crop=(0, 0, 960, 964),
                pts=[[684.2, 690.0], [1102.1, 690.0], [684.2, 1112.5], [1102.1, 1112.5]],
                source=f"{JONES}, 1856: Persian No. 2, fig. 23"),
    "p4g": dict(asset="ex_p4g", crop=(0, 0, 1280, 1280),
                pts=[[645.7, 953.8], [956.9, 1262.8], [334.6, 1262.3], [645.8, 1571.4]],
                source="basket-weave floor tiling"),
    "p3": dict(asset="ex_p3", crop=(0, 0, 960, 922), feature="edge",
               pts=[[469.0, 496.7], [685.6, 621.2], [258.7, 632.4], [476.9, 756.9]],
               source="street pavement, Zakopane"),
    "p3m1": dict(asset="ex_p3m1", crop=(0, 0, 960, 1174),
                 pts=[[218.8, 649.9], [473.3, 1052.7], [-290.4, 649.9], [-35.9, 1052.7]],
                 source=f"{JONES}, 1856: Persian No. 2, fig. 14"),
    "p31m": dict(asset="ex_p31m", crop=(0, 0, 960, 1097),
                 pts=[[464.2, 750.3], [759.8, 917.4], [169.6, 926.9], [465.2, 1094.0]],
                 source=f"{JONES}, 1856: Persian No. 2, fig. 19"),
    "p6": dict(asset="ex_p6", crop=(0, 0, 1280, 915),
               pts=[[639.8, 812.6], [1232.0, 1154.1], [50.9, 1155.7], [643.1, 1497.2]],
               source=f"{JONES}, 1856: Moresque No. 4, fig. 5"),
    "p6m": dict(asset="ex_p6m", crop=(330, 280, 880, 830),
                pts=[[629.9, 579.7], [803.4, 681.9], [456.5, 680.0], [629.9, 782.2]],
                source=f"{JONES}, 1856: Chinese No. 1, fig. 13"),
}

# The spot in each group's line where its real example begins.
EXAMPLE_AT = {
    "p1": "g_p1|4", "pm": "g_pm|4", "pg": "g_pg|3", "cm": "g_cm|4", "p2": "g_p2|5",
    "pmm": "g_pmm|4", "pmg": "g_pmg|5", "pgg": "g_pgg|4", "cmm": "g_cmm|4", "p4": "g_p4|5",
    "p4m": "g_p4m|4", "p4g": "g_p4g|4", "p3": "g_p3|4", "p3m1": "g_p3m1|4", "p31m": "g_p31m|4",
    "p6": "g_p6|4", "p6m": "g_p6m|4",
}

# The quiz: photo, the part shown, and the exact drawing of the same pattern.
QUIZ = {
    1: dict(asset="q_brick", crop=(900, 1100, 2700, 2700), drawing="brick", group="cmm"),
    2: dict(asset="q_honeycomb", crop=(250, 0, 1650, 1215), drawing="honeycomb", group="p6m"),
    3: dict(asset="q_octagons", crop=(260, 180, 3600, 3100), drawing="octagons", group="p4m"),
    4: dict(asset="q_herringbone", crop=(600, 600, 3000, 2800), drawing="herringbone", group="pgg"),
}

# Pixels per unit of each exact drawing beside a photograph.
DRAW_UNIT = {"brick": 150, "honeycomb": 230, "octagons": 210, "pythagorean": 80, "herringbone": 80,
             "footprints": 230}

GROUP_ORDER = ["p1", "pm", "pg", "cm", "p2", "pmm", "pmg", "pgg", "cmm",
               "p4", "p4m", "p4g", "p3", "p3m1", "p31m", "p6", "p6m"]


def _build():
    S = []
    # ---------------------------------------------------------- opening
    S.append(_pat("#open", "field", group="p31m", grow=(1.5, 11.0), fade_in=2.0, drift=(0.010, 0.004)))
    S.append(_pic("o_old|2", "jones_egyptian", "1856", "Egyptian tomb ceilings",
                  f"{JONES}, Egyptian No. 7", focus=(0.5, 0.3)))
    S.append(_pic("o_old|4", "jones_roman", "1856", "A Roman mosaic floor, Pompeii", f"{JONES}, Pompeian No. 3",
                  focus=(0.5, 0.5)))
    S.append(_pic("o_world", "jones_chinese", "1856", "Chinese lattice ornament", f"{JONES}, Chinese No. 1",
                  focus=(0.4, 0.4)))
    S.append(_pic("o_world|2", "jones_moresque", "1856", "Moresque tilework, from the Alhambra",
                  f"{JONES}, Moresque No. 1", focus=(0.5, 0.4)))
    S.append(_pic("o_world|4", "jones_persian", "1856", "Persian ornament", f"{JONES}, Persian No. 2",
                  focus=(0.5, 0.6)))
    S.append(_pic("o_jones", "jones_middleages", "1856", "Owen Jones, The Grammar of Ornament",
                  "Middle Ages No. 3", focus=(0.5, 0.35)))
    S.append(_pic("o_jones|3", "jones_egyptian8", "1856", "A hundred plates, printed in colour",
                  f"{JONES}, Egyptian No. 8", focus=(0.5, 0.6)))
    S.append(_pat("o_hidden", "field", group="p4g", grow=(0.0, 6.0), overlay_at="o_hidden|3", zoom=1.15,
                  drift=(0.012, -0.006)))
    S.append(_pat("o_seventeen", "grid", appear="o_seventeen", count=True))
    S.append(Shot("o_title", None, "title", dict(style="title", hue=0.0)))
    # ---------------------------------------------------------- I
    S.append(_chapter_card("moves", 0.0))
    S.append(_manim("m_move", "moves_four"))
    S.append(_manim("m_why", "moves_why"))
    S.append(_pic("m_artisans", "jones_moresque4", "1856", "Moresque ornament, drawn by eye",
                  f"{JONES}, Moresque No. 4", focus=(0.5, 0.45)))
    S.append(_pic("m_jordan", "jordan", "1868", "Camille Jordan", "photograph by Eugène Pirou, 1888",
                  focus=(0.5, 0.3)))
    S.append(_pic("m_klein", "klein", "1872", "Felix Klein, Erlangen", "photograph by Gebr. Noelle, before 1897",
                  focus=(0.5, 0.3)))
    S.append(_manim("m_combine", "moves_group"))
    # ---------------------------------------------------------- II
    S.append(_chapter_card("lattice", 0.17))
    S.append(_manim("l_points", "lattice_points"))
    S.append(_pic("l_hauy", "hauy", "1780s", "René Just Haüy", "engraving after Tardieu", focus=(0.5, 0.3)))
    S.append(_pic("l_bricks", "hauy_molecules", "1822", "Haüy's integrant molecules",
                  "crystals built from tiny identical blocks", focus=(0.5, 0.5)))
    S.append(Shot("l_bravais", None, "title", dict(style="card", name="Auguste Bravais", dates="1811 – 1863",
                                                    line="1848 · five lattices in the plane, fourteen in space",
                                                    group="p2", hue=0.17)))
    S.append(_manim("l_five", "lattice_five"))
    S.append(_manim("l_cell", "lattice_cell"))
    # ---------------------------------------------------------- III
    S.append(_chapter_card("five", 0.33))
    S.append(_pic("f_kepler", "kepler", "1619", "Johannes Kepler", "portrait in the Uffizi", focus=(0.5, 0.35)))
    S.append(_pic("f_kepler|2", "kepler_tilings", "1619", "Kepler, Harmonices Mundi, Book II",
                  "tilings by regular shapes", focus=(0.5, 0.5)))
    S.append(_pic("f_pentagon|1", "kepler_pentagons", "1619", "Kepler's pentagons and stars",
                  "Harmonices Mundi, Book II", focus=(0.5, 0.3)))
    S.append(_manim("f_rule", "five_rule"))
    S.append(_manim("f_shortest", "five_shortest"))
    S.append(_manim("f_trace", "five_trace"))
    S.append(_pat("f_penrose", "penrose", reveal=(0.0, 8.0), date="1974", name="Penrose tiles",
                  note="ordered, but never repeating", hue=0.0))
    S.append(_pic("f_shechtman", "shechtman", "1982", "Dan Shechtman", "photographed in Stockholm, 2011",
                  focus=(0.5, 0.3)))
    S.append(_pat("f_nobel", "penrose", reveal=None, date="2011", name="Nobel Prize in Chemistry",
                  note="a quasicrystal: ordered, but never repeating", hue=0.55, zoom=1.35))
    S.append(_pic("f_isfahan", "darb_portal", "1453", "Darb-i Imam shrine, Isfahan", "photograph 2023",
                  focus=(0.5, 0.35)))
    S.append(_pic("f_isfahan|2", "darb_iwan", "1453", "Darb-i Imam: girih in the spandrels",
                  "photograph 2021", focus=(0.5, 0.3)))
    S.append(_pat("f_lu|2", "girih", reveal=(0.0, 7.0), date="girih", name="girih tiles, five-fold",
                  note="drawn in code from the five girih shapes, not the shrine's own panel"))
    # ---------------------------------------------------------- IV
    S.append(_chapter_card("seventeen", 0.5))
    S.append(_pat("s_intro", "names", group="p4g", iuc_at="s_intro|2", conway_at="s_intro|3"))
    S.append(_pat("s_key", "legend", glyphs_at="s_key", lines_at="s_key|2"))
    for g in GROUP_ORDER:
        S.append(_pat("g_" + g, "group", group=g, example=EXAMPLE_AT[g]))
    S.append(_pic("s_fedorov", "fedorov", "1891", "Evgraf Fedorov", "photograph, 1890s", focus=(0.5, 0.3)))
    S.append(_pat("s_230", "grid", appear=None, caption=("1891", "seventeen in the plane · 230 in space")))
    # ---------------------------------------------------------- V
    S.append(_chapter_card("why17", 0.67))
    S.append(_pic("w_polya", "polya", "1924", "George Pólya", "photograph before 1935, ETH Library",
                  focus=(0.5, 0.3)))
    S.append(_pat("w_polya|2", "polya", appear="w_polya|2"))
    S.append(_pic("w_escher", "alhambra_wall", "1922 · 1936", "The Alhambra, Granada",
                  "tile dado; photograph 2010", focus=(0.5, 0.5)))
    S.append(Shot("w_notebooks", None, "title", dict(style="card", name="1941 – 1942",
                                                      dates="notebooks in wartime",
                                                      line="his own system for dividing the plane",
                                                      group="p3", hue=0.75)))
    S.append(Shot("w_thurston", None, "title", dict(style="card", name="William Thurston", dates="1946 – 2012",
                                                     line="late 1970s · orbifolds", group="p4m", hue=0.67)))
    S.append(_pat("w_fold", "fold", group="p4m", cut_at="w_fold|2", names_at="w_fold|3"))
    S.append(_manim("w_conway", "why17_cost"))
    S.append(_manim("w_count", "why17_count"))
    # ---------------------------------------------------------- VI
    S.append(_chapter_card("spot", 0.83))
    S.append(Shot("p_doris", None, "title", dict(style="card", name="Doris Schattschneider", dates="born 1939",
                                                  line="1978 · a chain of questions to name any pattern",
                                                  group="p31m", hue=0.83)))
    S.append(_manim("p_steps", "spot_chart"))
    for q in sorted(QUIZ):
        S.append(Shot(f"q{q}_ask", None, "archive", dict(mode="quiz", q=q, **QUIZ[q])))
    S.append(_pic("p_alhambra", "alhambra_lindaraja", "14th century", "The Alhambra, Granada",
                  "tilework of the Mirador de Lindaraja; photograph 2015", focus=(0.5, 0.5)))
    S.append(_pic("p_dispute", "alhambra_wall", "contested", "All seventeen in the Alhambra?",
                  "claimed by some; Grünbaum (2006) and others could not find them all", focus=(0.5, 0.5)))
    # ---------------------------------------------------------- closing
    S.append(_chapter_card("close", 0.08))
    S.append(_pic("c_laue", "laue", "1912", "Max von Laue", "photograph 1914, Nobel Foundation",
                  focus=(0.5, 0.3)))
    S.append(_pic("c_laue|3", "laue_photo", "1912", "Friedrich, Knipping and Laue",
                  "an X-ray diffraction photograph", focus=(0.5, 0.5)))
    S.append(_pat("c_space", "lattice3d", date="230", name="space groups",
                  note="the three-dimensional cousins of the seventeen"))
    S.append(_pic("c_walls", "darb_portal", "Isfahan", "Tile cutters", "Darb-i Imam shrine, 1453",
                  focus=(0.5, 0.25)))
    S.append(_pic("c_walls|1", "jones_chinese", "China", "Carpenters and painters", f"{JONES}, Chinese No. 1",
                  focus=(0.6, 0.6)))
    S.append(_pic("c_walls@weavers", "ex_cm", "France", "Weavers", "silk, 17th century (Cooper Hewitt)",
                  focus=(0.35, 0.35)))
    S.append(_pat("c_walls|3", "grid", appear=None))
    S.append(_pat("c_look", "field", group="p4m", grow=None, overlay_at="c_look|2", zoom=0.9,
                  drift=(0.008, 0.012)))
    S.append(Shot("c_credit", None, "title", dict(style="end", hue=0.0)))
    out = []
    for i, s in enumerate(S):
        end = S[i + 1].start if i + 1 < len(S) else "END"
        out.append(s._replace(end=end))
    return out


SHOTS = _build()


def when(spot):
    """A spot as timeline.when reads it, or "END", or "key@word": the moment that word of the line is spoken."""
    if spot == "END":
        return timeline.TOTAL
    if "@" in spot:
        return word_time(*spot.split("@"))
    return timeline.when(spot)


@functools.lru_cache(maxsize=None)
def word_time(key, word):
    """When the first `word` of line `key` begins: from Kokoro's word times in build/voice when they are there,
    else interpolated by its place in the text between the caption breaks around it."""
    import json

    import voice
    from script import KEYS, LINES
    i = KEYS[key]
    line = LINES[i]
    text = voice.spoken(line)
    meta = voice.source(line).with_suffix(".json")
    if meta.exists() and voice.source(line).exists() and not timeline.ESTIMATED:
        cut = voice.load(line)[1]
        for start, _, w, _ in json.loads(meta.read_text(encoding="utf8")):
            if w.strip().lower() == word.lower():
                return float(timeline.CUES[i] + start - cut)
        raise KeyError(f"{word!r} not spoken in {key}")
    at = text.lower().find(word.lower())
    if at < 0:
        raise KeyError(f"{word!r} not in {key}")
    parts = (line.get("read") or line["en"]).split("|")
    edges = [0.0, *timeline.BREAKS[i], timeline.LENGTH[i]]
    seen = 0
    for n, part in enumerate(parts):
        if at < seen + len(part):
            u = (at - seen) / max(1, len(part))
            return timeline.CUES[i] + edges[n] + u * (edges[n + 1] - edges[n])
        seen += len(part)
    return timeline.CUES[i] + timeline.LENGTH[i]


def spans():
    """[(start s, end s)] of every shot."""
    return [(when(s.start), when(s.end)) for s in SHOTS]


# ================================================================== drawing helpers
@functools.lru_cache(maxsize=None)
def font(which, size):
    return ImageFont.truetype(FONT_ZH if which == "zh" else FONT_EN, size)


@functools.lru_cache(maxsize=512)
def text_rgba(text, size, colour, which="en", shadow=0.85, spacing=0):
    """Text with a soft dark shadow, as a float32 RGBA array (alpha 0..1)."""
    f = font(which, size)
    l, t, r, b = f.getbbox(text)
    pad = int(size * 0.6)
    w = int(r - l + 2 * pad + spacing * len(text))
    h = int(b - t + 2 * pad)
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    if spacing:
        x = pad - l
        for ch in text:
            d.text((x, pad - t), ch, font=f, fill=255)
            x += f.getlength(ch) + spacing
    else:
        d.text((pad - l, pad - t), text, font=f, fill=255)
    a = np.asarray(m, np.float32) / 255
    sh = np.asarray(m.filter(ImageFilter.GaussianBlur(size * 0.16)), np.float32) / 255
    sh = np.clip(sh * 1.6, 0, 1) * shadow
    alpha = a + sh * (1 - a)
    col = np.array(colour, np.float32)
    ink = np.array(INK, np.float32)
    rgb_ = (col * a[..., None] + ink * (sh * (1 - a))[..., None]) / np.maximum(alpha[..., None], 1e-6)
    out = np.dstack([rgb_, alpha]).astype(np.float32)
    out.flags.writeable = False
    return out, pad


def paste(dst, rgba, x, y, opacity=1.0):
    """Alpha-blend an RGBA float array (alpha 0..1) onto dst at (x, y)."""
    if opacity <= 0:
        return dst
    h, w = rgba.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, dst.shape[1]), min(y + h, dst.shape[0])
    if x1 <= x0 or y1 <= y0:
        return dst
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = src[..., 3:4] * opacity
    reg = dst[y0:y1, x0:x1]
    reg *= 1 - a
    reg += src[..., :3] * a
    return dst


def put_text(dst, text, x, y, size, colour, which="en", opacity=1.0, anchor="la", spacing=0):
    """Draw text with its top-left (anchor "la"), centre ("ma") or right ("ra") at x, y."""
    arr, pad = text_rgba(text, size, colour, which, spacing=spacing)
    w = arr.shape[1] - 2 * pad
    if anchor == "ma":
        x -= w / 2
    elif anchor == "ra":
        x -= w
    paste(dst, arr, x - pad, y - pad, opacity)
    return w


def text_width(text, size, which="en"):
    return font(which, size).getlength(text)


def date_block(dst, date, name, note="", opacity=1.0, x=84, y=58):
    """The archive label, top left: date in ivory, name in gold, note in small ivory."""
    put_text(dst, date, x, y, 58, IVORY, opacity=opacity)
    names = wrap_words(name, 34, BOX_X - x - 40)
    for k, line in enumerate(names):
        put_text(dst, line, x + 2, y + 80 + 44 * k, 34, GOLD, opacity=opacity)
    if note:
        y2 = y + 86 + 44 * len(names)
        for k, line in enumerate(wrap_words(note, 25, BOX_X - x - 40)):
            put_text(dst, line, x + 2, y2 + 36 * k, 25, tuple(int(c * 0.84) for c in IVORY), opacity=opacity)


def wrap_words(text, size, max_w, which="en"):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if cur and text_width(trial, size, which) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + ([cur] if cur else [])


def names_block(dst, group, opacity=1.0, x=84, y=52, source=None, src_opacity=None):
    """Both names of a group, top left: IUC symbol in gold, Conway's in ivory,
    each with a small label; the example's source below, in the left column."""
    g = GROUPS[group]
    w = put_text(dst, g.iuc, x, y, 88, GOLD, opacity=opacity)
    put_text(dst, "crystallographic", x + 2, y + 112, 22, TEAL, opacity=opacity, spacing=1)
    x2 = x + max(w, text_width("crystallographic", 22) + 18) + 44
    put_text(dst, g.conway, x2, y + 14, 70, IVORY, opacity=opacity)
    put_text(dst, "orbifold", x2 + 2, y + 112, 22, TEAL, opacity=opacity, spacing=1)
    if source:
        o = opacity if src_opacity is None else src_opacity
        for k, line in enumerate(wrap_words(source, 25, BOX_X - x - 40)):
            put_text(dst, line, x + 2, y + 168 + 36 * k, 25, tuple(int(c * 0.86) for c in IVORY), opacity=o)


@functools.lru_cache(maxsize=4)
def corner_shade(w=W, h=H):
    """Darkening towards the top-left corner, behind labels (multiplier)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx / (0.42 * w)) ** 2 + (yy / (0.36 * h)) ** 2)
    m = 1 - 0.8 * np.clip(1.25 - d, 0, 1) ** 0.9
    return m[..., None].astype(np.float32)


@functools.lru_cache(maxsize=4)
def vignette(w=W, h=H, k=0.45):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h * 0.45) / (h / 2)) ** 2)
    return (1 - k * np.clip(d - 0.35, 0, 1) ** 1.5)[..., None].astype(np.float32)


@functools.lru_cache(maxsize=4)
def band_shade(w=W, h=H, k=0.55):
    """Darken the caption band a little, so captions read over pictures."""
    y = np.arange(h, dtype=np.float32)
    m = 1 - k * np.clip((y - (SAFE_Y - 0.05 * h)) / (0.12 * h), 0, 1)
    return m[:, None, None].astype(np.float32)


def bg(colour=INDIGO):
    return np.full((H, W, 3), colour, np.float32)


# ================================================================== overlays
def homography(pts):
    """3x3 map from fractional lattice coordinates to pixels, given the pixel
    positions of the fractional points (0,0), (1,0), (0,1) and (1,1)."""
    src = [(0, 0), (1, 0), (0, 1), (1, 1)]
    M = []
    for (x, y), (u, v) in zip(src, pts):
        M.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u])
        M.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    _, _, Vt = np.linalg.svd(np.array(M, float))
    Hm = Vt[-1].reshape(3, 3)
    return Hm / Hm[2, 2]


def apply_h(Hm, p):
    p = np.atleast_2d(np.asarray(p, float))
    q = np.c_[p, np.ones(len(p))] @ Hm.T
    return q[:, :2] / q[:, 2:3]


def _phis(group):
    from patterns import group_data
    return [phi for _, _, phi in group_data(group)["rots"]]


def overlay_layer(group, Hm, size, clip=None, R=16.0, ss=2, parts=7):
    """RGBA image of `group`'s symmetry elements drawn through the homography
    Hm (fractional -> pixels of an image of `size`), in the renderer's
    notation: ivory lens, triangle, square or hexagon at 2-, 3-, 4- and
    6-fold centres (a vertex towards the glyph's angle, as in the shader),
    solid gold mirrors and dashed teal glides, each with a dark ink halo.
    R plays the role of the shader's glyphR.  clip: polygon (pixels) outside
    which nothing is drawn."""
    w, h = size
    S = ss
    Hs = np.diag([S, S, 1.0]) @ Hm
    Hi = np.linalg.inv(Hs)
    img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    corners = apply_h(Hi, [(0, 0), (w * S, 0), (0, h * S), (w * S, h * S)])
    lo = np.floor(corners.min(0)) - 2
    hi = np.ceil(corners.max(0)) + 2
    el = elements(group)
    Binv = np.linalg.inv(BASIS[GROUPS[group].lattice])
    lw = 3.0 * S
    span = float(np.max(hi - lo)) + 4

    def draw_line(p, u, colour, width, dashed):
        ts = np.linspace(-span, span, 64 * int(span) + 2)
        P = apply_h(Hs, p[None, :] + ts[:, None] * u[None, :])
        m = (P[:, 0] > -60 * S) & (P[:, 0] < (w + 60) * S) & (P[:, 1] > -60 * S) & (P[:, 1] < (h + 60) * S)
        if m.sum() < 2:
            return
        P = P[m]
        a, b = P[0], P[-1]
        L = float(np.hypot(*(b - a)))
        if L < 1:
            return
        if not dashed:
            d.line([tuple(a), tuple(b)], fill=colour, width=int(round(width)))
            return
        period = 22.0 * S
        e = (b - a) / L
        for i in range(int(L // period) + 1):
            s0, s1 = i * period, min(i * period + 0.6 * period, L)
            if s1 > s0:
                d.line([tuple(a + e * s0), tuple(a + e * s1)], fill=colour, width=int(round(width)))

    def lines(kind):
        seen, out = set(), []
        for p, u in el[kind]:
            for i in range(int(lo[0]) - 1, int(hi[0]) + 2):
                for j in range(int(lo[1]) - 1, int(hi[1]) + 2):
                    q = p + np.array([i, j], float)
                    n = np.array([-u[1], u[0]]) / float(np.hypot(*u))
                    key = (round(u[0], 4), round(u[1], 4), round(float(q @ n), 5))
                    if key not in seen:
                        seen.add(key)
                        out.append((q, u))
        return out

    glides = lines("glides") if parts & 4 else []
    mirrors = lines("mirrors") if parts & 2 else []
    for p, u in glides:
        draw_line(p, u, (*INK, 150), lw * 0.85 + 4 * S, True)
    for p, u in mirrors:
        draw_line(p, u, (*INK, 170), lw + 4 * S, False)
    for p, u in glides:
        draw_line(p, u, (*TEAL, 255), lw * 0.85, True)
    for p, u in mirrors:
        draw_line(p, u, (*GOLD, 255), lw, False)
    if parts & 1:
        for (c, n), phi in zip(el["rotations"], _phis(group)):
            df = Binv @ np.array([math.cos(phi), math.sin(phi)])
            for i in range(int(lo[0]) - 1, int(hi[0]) + 2):
                for j in range(int(lo[1]) - 1, int(hi[1]) + 2):
                    f = c + np.array([i, j], float)
                    P = apply_h(Hs, f)[0]
                    if not (-40 * S < P[0] < (w + 40) * S and -40 * S < P[1] < (h + 40) * S):
                        continue
                    Q = apply_h(Hs, f + 1e-3 * df)[0]
                    glyph(d, P, n, math.atan2(Q[1] - P[1], Q[0] - P[0]), 0.72 * R * S, S)
    out = img.resize((w, h), Image.LANCZOS)
    if clip is not None:
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).polygon([tuple(map(float, q)) for q in clip], fill=255)
        a = np.asarray(out).copy()
        a[..., 3] = (a[..., 3].astype(np.uint16) * np.asarray(m) // 255).astype(np.uint8)
        out = Image.fromarray(a, "RGBA")
    return out


def _glyph_pts(P, n, ang, R):
    if n == 2:
        L, Wd = 1.40 * R, 0.60 * R
        Rc = 0.5 * (Wd + L * L / Wd)
        off = 0.5 * (L * L / Wd - Wd)
        half = math.asin(min(1.0, L / Rc))
        pts = []
        for k in range(25):
            t = -half + 2 * half * k / 24
            pts.append((Rc * math.sin(t), -off + Rc * math.cos(t)))
        for k in range(25):
            t = -half + 2 * half * k / 24
            pts.append((-Rc * math.sin(t), off - Rc * math.cos(t)))
        c, s = math.cos(ang), math.sin(ang)
        return [(P[0] + c * x - s * y, P[1] + s * x + c * y) for x, y in pts]
    r = {3: 1.55, 4: 1.30, 6: 1.18}[n] * R
    return [(P[0] + r * math.cos(ang + 2 * math.pi * k / n),
             P[1] + r * math.sin(ang + 2 * math.pi * k / n)) for k in range(n)]


def glyph(d, P, n, ang, R, S=1):
    d.polygon(_glyph_pts(P, n, ang, R + 3.2 * S), fill=(*INK, 140))
    d.polygon(_glyph_pts(P, n, ang, R + 1.4 * S), fill=(*INK, 255))
    d.polygon(_glyph_pts(P, n, ang, R - 0.9 * S), fill=(*IVORY, 255))


def rgba_array(im):
    a = np.asarray(im.convert("RGBA"), np.float32)
    out = a.copy()
    out[..., 3] /= 255
    return out


# ================================================================== exact drawings
def _poly_rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _drawing_spec(name):
    """World geometry of an exactly drawn pattern: (group, origin, a, b, rot,
    unit, polygons(fn of lattice cell i, j) -> [(points, colour)], gap)."""
    sq3 = math.sqrt(3)
    if name == "brick":                       # running bond: cmm
        Lb, hb = 2.0, 0.72
        a, b, O = np.array([Lb, 0.0]), np.array([0.0, 2 * hb]), np.array([0.0, 0.0])

        def polys(i, j):
            out = []
            for k in (0, 1):
                cx = i * Lb + k * Lb / 2
                cy = j * 2 * hb + k * hb
                out.append((_poly_rect(cx - Lb / 2, cy - hb / 2, cx + Lb / 2, cy + hb / 2), "brick"))
            return out
        return "cmm", O, a, b, 0.0, 1.0, polys, 0.04
    if name == "honeycomb":                   # p6m
        a, b, O = np.array([1.0, 0.0]), np.array([-0.5, sq3 / 2]), np.array([0.0, 0.0])

        def polys(i, j):
            c = i * a + j * b
            r = 1 / sq3
            return [([tuple(c + r * np.array([math.cos(math.radians(30 + 60 * k)),
                                               math.sin(math.radians(30 + 60 * k))])) for k in range(6)], "cell")]
        return "p6m", O, a, b, 0.0, 1.0, polys, 0.05
    if name == "octagons":                    # p4m
        e = 1.0 / (1 + math.sqrt(2))
        a, b, O = np.array([1.0, 0.0]), np.array([0.0, 1.0]), np.array([0.0, 0.0])
        Ro = e / (2 * math.sin(math.pi / 8))

        def polys(i, j):
            c = np.array([i, j], float)
            octo = [tuple(c + Ro * np.array([math.cos(math.pi / 8 + k * math.pi / 4),
                                              math.sin(math.pi / 8 + k * math.pi / 4)])) for k in range(8)]
            s = c + 0.5
            sqr = [tuple(s + e / math.sqrt(2) * np.array([math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)]))
                   for k in range(4)]
            return [(octo, "oct"), (sqr, "sq")]
        return "p4m", O, a, b, 0.0, 1.0, polys, 0.035
    if name == "pythagorean":                 # hopscotch: p4
        a, b, O = np.array([2.0, 1.0]), np.array([-1.0, 2.0]), np.array([0.0, 0.0])

        def polys(i, j):
            c = i * a + j * b
            s = c + np.array([1.5, -0.5])
            return [(_poly_rect(c[0] - 1, c[1] - 1, c[0] + 1, c[1] + 1), "big"),
                    (_poly_rect(s[0] - 0.5, s[1] - 0.5, s[0] + 0.5, s[1] + 0.5), "small")]
        return "p4", O, a, b, math.radians(12), 1.0, polys, 0.035
    if name == "herringbone":                 # 2:1 bricks: pgg
        t1, t2 = np.array([1.0, 1.0]), np.array([2.0, -2.0])

        def polys(i, j):
            o = i * t1 + j * t2
            return [(_poly_rect(o[0], o[1], o[0] + 2, o[1] + 1), "h"),
                    (_poly_rect(o[0] + 2, o[1] - 1, o[0] + 3, o[1] + 1), "v")]
        return "pgg", np.array([1.0, 0.5]), t1, t2, math.radians(45), 1.0, polys, 0.03
    if name == "footprints":                  # pg: trails of left and right feet
        a, b, O = np.array([1.0, 0.0]), np.array([0.0, 1.6]), np.array([0.0, 0.0])
        foot = _foot()

        def polys(i, j):
            out = []
            base = np.array([i * 1.0, j * 1.6])
            for P in foot:                           # left foot, left of the axis
                out.append(([tuple(base + np.array([-0.2 + x, y])) for x, y in P], "foot"))
                out.append(([tuple(base + np.array([0.2 - x, 0.8 + y])) for x, y in P], "foot"))
            return out
        return "pg", O, a, b, 0.0, 1.0, polys, 0.0
    raise KeyError(name)


def _foot():
    """A left footprint, toes up (+y), about 0.5 long: polygons in world units."""
    def ell(cx, cy, rx, ry, ang=0.0, n=40):
        c, s = math.cos(ang), math.sin(ang)
        return [(cx + c * rx * math.cos(t) - s * ry * math.sin(t), cy + s * rx * math.cos(t) + c * ry * math.sin(t))
                for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    sole = []
    # outline of the sole: heel, a narrow arch on the inner (right) side, ball
    for t in np.linspace(0, 2 * math.pi, 80, endpoint=False):
        y = 0.24 * math.sin(t)                       # -0.24 .. 0.24 along the foot
        wdt = 0.085 + 0.03 * (y + 0.24) / 0.48
        if -0.08 < y < 0.08 and math.cos(t) > 0:     # the arch bites into the inner side
            wdt *= 0.55 + 0.45 * (abs(y) / 0.08)
        sole.append((wdt * math.cos(t), y))
    toes = [ell(0.055, 0.31, 0.04, 0.05), ell(-0.005, 0.315, 0.027, 0.034), ell(-0.05, 0.30, 0.024, 0.03),
            ell(-0.088, 0.275, 0.021, 0.027), ell(-0.118, 0.24, 0.019, 0.024)]
    return [sole] + toes


_DRAW_COL = {
    "brick": [(150, 70, 62), (166, 82, 70), (138, 66, 60)], "cell": [(232, 181, 74), (214, 160, 58)],
    "oct": [(226, 109, 125), (206, 96, 110)], "sq": [(243, 234, 216)], "big": [(60, 198, 192), (52, 176, 170)],
    "small": [(232, 181, 74)], "h": [(200, 140, 70), (186, 128, 64), (176, 116, 58)], "v": [(200, 140, 70), (190, 132, 66), (176, 116, 58)],
    "foot": [(232, 181, 74)],
}


def drawing(name, size, unit_px, centre=None, vary=True):
    """An exact drawing of a pattern: (RGB image, homography fractional -> px,
    group).  vary: give the tiles slightly different shades, like real ones."""
    group, O, a, b, rot, _, polys, gap = _drawing_spec(name)
    w, h = size
    S = 2
    c, s = math.cos(rot), math.sin(rot)
    Rm = np.array([[c, -s], [s, c]])
    centre = np.zeros(2) if centre is None else np.asarray(centre, float)

    def to_px(p):                                   # world -> pixels (y down)
        q = Rm @ (np.asarray(p, float) - centre) * unit_px
        return (w / 2 + q[0], h / 2 - q[1])

    dark = tuple(int(v * 0.55) for v in INDIGO)
    img = Image.new("RGB", (w * S, h * S), dark)
    d = ImageDraw.Draw(img)
    n = int(max(w, h) / unit_px / min(np.linalg.norm(a), np.linalg.norm(b))) + 4
    rng = np.random.default_rng(7)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            for pts, kind in polys(i, j):
                P = np.array([to_px(p) for p in pts]) * S
                if P[:, 0].max() < -20 or P[:, 0].min() > w * S + 20 or P[:, 1].max() < -20 or P[:, 1].min() > h * S + 20:
                    continue
                cols = _DRAW_COL[kind]
                col = cols[int(rng.integers(len(cols)))] if vary else cols[0]
                if gap > 0:                          # an even joint all round
                    d.polygon([tuple(p) for p in P], fill=col, outline=dark,
                              width=max(1, int(round(gap * unit_px * S))))
                else:
                    d.polygon([tuple(p) for p in P], fill=col)
    img = img.resize((w, h), Image.LANCZOS)
    Hm = homography([to_px(O), to_px(O + a), to_px(O + b), to_px(O + a + b)])
    return img, Hm, group


# ================================================================== pictures
class Pic:
    """A picture from build/assets, with a small pyramid for clean downscales."""

    def __init__(self, asset):
        path = next(ASSETS.glob(asset + ".*"))
        im = Image.open(path).convert("RGB")
        self.size = im.size
        self.levels = [(1, im)]
        f = 1
        while min(im.size) > 1200:
            im = im.reduce(2)
            f *= 2
            self.levels.append((f, im))

    def view(self, box, out):
        """The source box (x0, y0, x1, y1, floats) resized to out (w, h)."""
        x0, y0, x1, y1 = box
        sw, sh = self.size
        dx = max(0.0, -x0) - max(0.0, x1 - sw)          # slide the box inside the picture
        dy = max(0.0, -y0) - max(0.0, y1 - sh)
        x0, x1, y0, y1 = x0 + dx, x1 + dx, y0 + dy, y1 + dy
        x0, y0, x1, y1 = max(0.0, x0), max(0.0, y0), min(float(sw), x1), min(float(sh), y1)
        k = (x1 - x0) / out[0]
        f, im = self.levels[0]
        for ff, lv in self.levels:
            if ff <= k * 0.9:
                f, im = ff, lv
        return im.resize(out, Image.BILINEAR, box=(x0 / f, y0 / f, x1 / f, y1 / f))


@functools.lru_cache(maxsize=12)
def pic(asset):
    return Pic(asset)


def fit(w, h, bw, bh):
    k = min(bw / w, bh / h)
    return k, int(round(w * k)), int(round(h * k))


def aspect_crop(box, aspect):
    """Shrink box (x0, y0, x1, y1) about its centre to the aspect w/h."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if w / h > aspect:
        nw = h * aspect
        return (x0 + (w - nw) / 2, y0, x0 + (w + nw) / 2, y1)
    nh = w / aspect
    return (x0, y0 + (h - nh) / 2, x1, y0 + (h + nh) / 2)


@functools.lru_cache(maxsize=8)
def backdrop(asset):
    """A dark, soft, full-frame version of a picture, behind its frame."""
    p = pic(asset)
    f, im = p.levels[-1]
    k = max(W / im.width, H / im.height)
    small = im.resize((max(1, int(im.width * k / 8)), max(1, int(im.height * k / 8))), Image.BILINEAR)
    small = small.filter(ImageFilter.GaussianBlur(6))
    big = small.resize((int(small.width * 8), int(small.height * 8)), Image.BICUBIC)
    x0, y0 = (big.width - W) // 2, (big.height - H) // 2
    a = np.asarray(big.crop((x0, y0, x0 + W, y0 + H)), np.float32)
    a = a * 0.22 + np.array(INDIGO, np.float32) * 0.55
    return (a * vignette()).astype(np.float32)


@functools.lru_cache(maxsize=16)
def frame_layer(x, y, w, h):
    """A gold hairline frame and a soft shadow around a picture at (x, y, w, h)."""
    pad = 60
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([pad - 4, pad + 8, pad + w + 4, pad + h + 16], fill=(*INK, 200))
    im = im.filter(ImageFilter.GaussianBlur(16))
    d = ImageDraw.Draw(im)
    d.rectangle([pad - 13, pad - 13, pad + w + 12, pad + h + 12], outline=(*GOLD, 210), width=2)
    return rgba_array(im), x - pad, y - pad


# ================================================================== manim clips
class Clip:
    """Sequential reader of a PNG-in-MOV clip; reopens (with an exact seek) when asked to go back."""

    def __init__(self, name):
        self.path = CLIPS / f"{name}.mov"
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
                              "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(self.path)],
                             capture_output=True, text=True, check=True).stdout.strip()
        self.n = int(out.split(",")[0])
        self.proc, self.pos, self.last = None, None, None

    def _open(self, i):
        self.close()
        self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{i / 30:.6f}", "-i", str(self.path),
                                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                     stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)
        self.pos = i

    def get(self, i):
        i = min(max(int(i), 0), self.n - 1)
        if self.last is not None and self.last[0] == i:
            return self.last[1]
        if self.proc is None or i < self.pos or i > self.pos + 90:
            self._open(i)
        while True:
            data = self.proc.stdout.read(W * H * 3)
            if len(data) < W * H * 3:                  # past the end: hold the last frame
                self.close()
                return self.last[1] if self.last else np.zeros((H, W, 3), np.uint8)
            frame = np.frombuffer(data, np.uint8).reshape(H, W, 3)
            self.pos += 1
            if self.pos - 1 == i:
                self.last = (i, frame)
                return frame

    def close(self):
        if self.proc:
            self.proc.stdout.close()
            self.proc.kill()
            self.proc.wait()
        self.proc = None


# ================================================================== painter
class Painter:
    """Draws any shot at any time.  frame(i, t) -> float32 (H, W, 3), 0..255."""

    def __init__(self):
        import patterns
        self.patterns = patterns
        self.r = patterns.Renderer(W, H)
        self.small = patterns.Renderer(480, 270)
        self.spans = spans()
        self.clips = {}
        self.cache = {}

    # ------------------------------------------------------------ dispatch
    def frame(self, i, t):
        shot = SHOTS[i]
        a, b = self.spans[i]
        fn = getattr(self, "_" + (shot.params.get("mode") if shot.kind in ("pattern", "archive")
                                   and "mode" in shot.params else shot.kind))
        out = fn(shot, t, a, b)
        return out

    def close(self):
        for c in self.clips.values():
            c.close()

    def _cached(self, key, fn):
        if key not in self.cache:
            if len(self.cache) > 40:
                self.cache.pop(next(iter(self.cache)))
            self.cache[key] = fn()
        return self.cache[key]

    # ------------------------------------------------------------ manim
    def _manim(self, shot, t, a, b):
        name = shot.params["clip"]
        if name not in self.clips:
            for c in self.clips.values():
                c.close()
            self.clips = {name: Clip(name)}
        f = self.clips[name].get(round((t - a) * timeline.FPS))
        return f.astype(np.float32)

    # ------------------------------------------------------------ archive
    def _archive(self, shot, t, a, b):
        p = shot.params
        P = pic(p["asset"])
        sw, sh = P.size
        k, w, h = fit(sw, sh, BOX_W, BOX_H)
        k = min(k, 2.0)
        w, h = int(round(sw * k)), int(round(sh * k))
        x, y = box_place(w, h)
        out = backdrop(p["asset"]).copy()
        fr, fx, fy = frame_layer(x, y, w, h)
        paste(out, fr, fx, fy)
        # slow camera: up to 5% closer over the shot, towards the focus
        u = ease((t - a + FADE / 2) / (b - a + FADE))
        z = 1 + 0.05 * u
        fx_, fy_ = p.get("focus", (0.5, 0.5))
        bw, bh = sw / z, sh / z
        cx = min(max(fx_ * sw, bw / 2), sw - bw / 2)
        cy = min(max(fy_ * sh, bh / 2), sh - bh / 2)
        cx = sw / 2 + (cx - sw / 2) * u
        cy = sh / 2 + (cy - sh / 2) * u
        view = P.view((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), (w, h))
        out[y:y + h, x:x + w] = np.asarray(view, np.float32)
        out *= corner_shade()
        o = ramp(t, a + 0.3, 0.8)
        date_block(out, p["date"], p["name"], p.get("note", ""), opacity=o)
        return out

    # ------------------------------------------------------------ title cards
    def _bgfield(self, t, group, hue, dim=0.32, scale_k=1.6, spin=0.012):
        f = self.r.frame(group, t=t, grow=1.0, overlay=0.0, hue=hue, rot=spin * t, band=0.0,
                         scale=self.r.default_scale(group) * scale_k, anchor=(W / 2, H / 2), safe=False)
        return f.astype(np.float32) * dim * vignette()

    def _title(self, shot, t, a, b):
        p = shot.params
        style = p["style"]
        rel = t - a
        if style == "chapter":
            out = self._bgfield(t, "p6m", p["hue"], dim=0.30)
            o = ramp(rel, 0.4, 1.0)
            if p["num"]:
                put_text(out, p["num"], W / 2, 300, 46, GOLD, opacity=o, anchor="ma", spacing=6)
            put_text(out, p["en"], W / 2, 390, 80, IVORY, opacity=o, anchor="ma")
            put_text(out, p["zh"], W / 2, 520, 50, GOLD, which="zh", opacity=ramp(rel, 0.8, 1.0), anchor="ma")
            return out
        if style == "card":
            out = self._bgfield(t, p.get("group", "p6m"), p["hue"], dim=0.22, scale_k=1.3)
            out *= corner_shade()
            put_text(out, p["name"], 160, 330, 84, IVORY, opacity=ramp(rel, 0.3, 1.0))
            put_text(out, p["dates"], 164, 450, 40, GOLD, opacity=ramp(rel, 0.7, 1.0))
            put_text(out, p["line"], 164, 530, 32, TEAL, opacity=ramp(rel, 1.1, 1.0))
            return out
        if style == "title":
            out = self._bgfield(t, "p6m", 0.0, dim=0.36, scale_k=1.8, spin=0.02)
            put_text(out, "The Seventeen", W / 2, 300, 120, IVORY, opacity=ramp(rel, 0.2, 1.2), anchor="ma")
            put_text(out, "十七种对称", W / 2, 470, 64, GOLD, which="zh", opacity=ramp(rel, 0.8, 1.2), anchor="ma")
            put_text(out, "the symmetry groups of the plane", W / 2, 590, 34, TEAL,
                     opacity=ramp(rel, 1.4, 1.2), anchor="ma", spacing=2)
            return out
        if style == "end":
            out = self._bgfield(t, "p6m", 0.5, dim=0.30, scale_k=1.8, spin=0.02)
            o = ramp(rel, 0.3, 1.2)
            put_text(out, "The Seventeen", W / 2, 330, 104, IVORY, opacity=o, anchor="ma")
            put_text(out, "十七种对称", W / 2, 480, 58, GOLD, which="zh", opacity=o, anchor="ma")
            out *= 1 - ramp(t, b - 1.8, 1.8)            # fade to black at the very end
            return out
        raise KeyError(style)

    # ------------------------------------------------------------ patterns
    def _field_shot(self, shot, t, a, b):
        p = shot.params
        g = p["group"]
        rel = t - a
        grow = 1.0 if p.get("grow") is None else ease((rel - p["grow"][0]) / (p["grow"][1] - p["grow"][0]))
        ov = 0.0 if not p.get("overlay_at") else ramp(t, when(p["overlay_at"]), 1.2)
        gd = self.patterns.group_data(g)
        mc = gd["B"] @ gd["mf"]
        dx, dy = p.get("drift", (0.0, 0.0))
        scale = self.r.default_scale(g) * p.get("zoom", 1.0) * (1.25 - 0.2 * ease(rel / 12))
        f = self.r.frame(g, t=t, grow=grow, overlay=ov, offset=(mc[0] + dx * rel, mc[1] + dy * rel), scale=scale)
        out = f.astype(np.float32)
        if p.get("fade_in"):
            out *= ramp(rel, 0.0, p["fade_in"])
        return out

    def _grid_panels(self):
        def make():
            pw, ph = 272, 196
            rr = self.patterns.Renderer(pw, ph)
            panels = {}
            for g in GROUP_ORDER:
                panels[g] = rr.frame(g, grow=1.0, overlay=0.0, band=0.0, safe=False, anchor=(pw / 2, ph / 2),
                                     scale=rr.default_scale(g) * 1.25).astype(np.float32)
            return panels
        return self._cached("panels", make)

    def _grid(self, shot, t, a, b):
        p = shot.params
        panels = self._grid_panels()
        out = bg()
        pw, ph = 272, 196
        gx, gy = 20, 58
        x0 = (W - (6 * pw + 5 * gx)) // 2
        y0 = 60
        start = when(p["appear"]) if p.get("appear") else None
        dim = 0.35 if p.get("caption") else 1.0
        for n, g in enumerate(GROUP_ORDER + [None]):
            cx, cy = x0 + (n % 6) * (pw + gx), y0 + (n // 6) * (ph + gy)
            o = 1.0 if start is None else ramp(t, start + 0.3 + 0.28 * n, 0.6)
            if g is None:
                if p.get("count") or start is None:
                    put_text(out, "17", cx + pw / 2, cy + 18, 130, GOLD, anchor="ma",
                             opacity=(ramp(t, start + 0.6 + 0.28 * 17, 0.8) if start is not None else 1.0) * dim)
                continue
            if o <= 0:
                continue
            panel = panels[g] * (o * dim)
            out[cy:cy + ph, cx:cx + pw] = out[cy:cy + ph, cx:cx + pw] * (1 - o) + panel
            put_text(out, f"{g}   {GROUPS[g].conway}", cx + 4, cy + ph + 10, 26, IVORY, opacity=o * dim)
        if p.get("caption"):
            d, line = p["caption"]
            put_text(out, d, W / 2, 300, 110, IVORY, opacity=ramp(t, a + 0.4, 1.0), anchor="ma")
            put_text(out, line, W / 2, 460, 46, GOLD, opacity=ramp(t, a + 1.0, 1.0), anchor="ma")
        return out

    def _polya(self, shot, t, a, b):
        def make():
            panels = self._grid_panels()
            pw, ph = 240, 170
            cols, rows, gx, gy = 6, 3, 22, 52
            Wp, Hp = cols * pw + (cols - 1) * gx + 120, rows * ph + (rows - 1) * gy + 150
            paper = np.full((Hp, Wp, 3), (236, 226, 204), np.float32)
            for n, g in enumerate(GROUP_ORDER):
                im = Image.fromarray(np.clip(panels[g], 0, 255).astype(np.uint8)).resize((pw, ph), Image.LANCZOS)
                f = np.asarray(im, np.float32)
                lum = f @ np.array([0.3, 0.55, 0.15], np.float32)
                k = np.clip((lum - 28) / 120, 0, 1)[..., None]
                ink = np.array([236, 226, 204], np.float32) * (1 - k) + np.array([48, 40, 36], np.float32) * k
                cx, cy = 60 + (n % cols) * (pw + gx), 60 + (n // cols) * (ph + gy)
                paper[cy:cy + ph, cx:cx + pw] = ink
            img = Image.fromarray(paper.astype(np.uint8))
            d = ImageDraw.Draw(img)
            for n, g in enumerate(GROUP_ORDER):
                cx, cy = 60 + (n % cols) * (pw + gx), 60 + (n // cols) * (ph + gy)
                d.rectangle([cx - 1, cy - 1, cx + pw, cy + ph], outline=(48, 40, 36), width=2)
                d.text((cx + pw / 2, cy + ph + 10), g, font=font("en", 24), fill=(48, 40, 36), anchor="ma")
            return np.asarray(img, np.float32)
        plate = self._cached("polya", make)
        p = shot.params
        out = bg()
        ph_, pw_ = plate.shape[:2]
        k = min(BOX_W / pw_, BOX_H / ph_)
        u = ease((t - a) / (b - a))
        k *= 0.97 + 0.03 * u
        w, h = int(pw_ * k), int(ph_ * k)
        im = Image.fromarray(plate.astype(np.uint8)).resize((w, h), Image.BILINEAR)
        x, y = box_place(w, h)
        fr, fx, fy = frame_layer(x, y, w, h)
        o = ramp(t, a, 0.8)
        paste(out, fr, fx, fy, o)
        reg = out[y:y + h, x:x + w]
        reg[:] = reg * (1 - o) + np.asarray(im, np.float32) * o
        out *= corner_shade()
        date_block(out, "1924", "Seventeen patterns, one for each group", "redrawn here in code",
                   opacity=ramp(t, a + 0.6, 0.8))
        return out

    def _penrose(self, shot, t, a, b):
        p = shot.params
        rel = t - a
        rev = 1.0 if p.get("reveal") is None else ease((rel - p["reveal"][0]) / (p["reveal"][1] - p["reveal"][0]))
        f = self.r.penrose(t, reveal=rev, hue=p.get("hue", 0.0), scale=H / 13.0 * p.get("zoom", 1.0))
        out = f.astype(np.float32) * band_shade() * corner_shade()
        date_block(out, p["date"], p["name"], p.get("note", ""), opacity=ramp(rel, 0.6, 0.8))
        return out

    def _girih(self, shot, t, a, b):
        p = shot.params
        rel = t - a
        rev = ease((rel - p["reveal"][0]) / (p["reveal"][1] - p["reveal"][0]))
        f = self.r.girih(t, reveal=rev)
        out = f.astype(np.float32) * band_shade() * corner_shade()
        date_block(out, p["date"], p["name"], p.get("note", ""), opacity=ramp(rel, 0.6, 0.8))
        return out

    def _names(self, shot, t, a, b):
        p = shot.params
        g = p["group"]
        rel = t - a
        gd = self.patterns.group_data(g)
        mc = gd["B"] @ gd["mf"]
        f = self.r.frame(g, t=t, grow=ease(rel / 5), overlay=0.0,
                         offset=(mc[0] + 0.01 * rel, mc[1]), scale=self.r.default_scale(g) * 0.95)
        out = f.astype(np.float32)
        k = 0.62 * ramp(t, when(p["iuc_at"]) - 0.6, 1.0)
        out *= (1 - k)
        o1, o2 = ramp(t, when(p["iuc_at"]), 0.8), ramp(t, when(p["conway_at"]), 0.8)
        put_text(out, GROUPS[g].iuc, W / 2 - 330, 280, 150, GOLD, opacity=o1, anchor="ma")
        put_text(out, "the crystallographers' symbol", W / 2 - 330, 500, 34, TEAL, opacity=o1, anchor="ma")
        put_text(out, GROUPS[g].conway, W / 2 + 330, 290, 140, IVORY, opacity=o2, anchor="ma")
        put_text(out, "Conway's orbifold symbol", W / 2 + 330, 500, 34, TEAL, opacity=o2, anchor="ma")
        return out

    def _legend(self, shot, t, a, b):
        p = shot.params
        rel = t - a
        f = self.r.frame("p6m", t=t, grow=1.0, overlay=ramp(rel, 0.3, 1.2), pattern=0.35,
                         anchor=(620, 420), scale=self.r.default_scale("p6m") * 1.1, rot=0.01 * rel)
        out = f.astype(np.float32)

        def make():
            im = Image.new("RGBA", (620, 640), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle([0, 0, 619, 639], 22, fill=(*INK, 205), outline=(*GOLD, 90), width=2)
            return im
        panel = self._cached("legend_panel", lambda: rgba_array(make()))
        px, py = 1220, 110
        paste(out, panel, px, py, ramp(rel, 0.2, 0.8))
        rows = [(2, "two-fold centre"), (3, "three-fold centre"), (4, "four-fold centre"), (6, "six-fold centre"),
                ("m", "mirror"), ("g", "glide axis")]
        t_g, t_l = when(p["glyphs_at"]), when(p["lines_at"])
        for n, (kind, label) in enumerate(rows):
            start = (t_g + 0.6 + 0.55 * n) if n < 4 else (t_l + 0.4 + 0.8 * (n - 4))
            o = ramp(t, start, 0.6)
            if o <= 0:
                continue
            icon = self._cached(("icon", kind), lambda kind=kind: rgba_array(self._icon(kind)))
            y = py + 60 + n * 96
            paste(out, icon, px + 50, y - 30, o)
            put_text(out, label, px + 170, y - 22, 36, IVORY, opacity=o)
        return out

    @staticmethod
    def _icon(kind):
        S = 2
        im = Image.new("RGBA", (100 * S, 60 * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if kind == "m":
            d.line([(4 * S, 30 * S), (96 * S, 30 * S)], fill=(*INK, 170), width=10 * S // 2 * 2)
            d.line([(4 * S, 30 * S), (96 * S, 30 * S)], fill=(*GOLD, 255), width=int(2.6 * S + 1))
        elif kind == "g":
            for x in range(4, 96, 22):
                d.line([(x * S, 30 * S), (min(x + 13, 96) * S, 30 * S)], fill=(*INK, 150), width=8 * S // 2 * 2)
                d.line([(x * S, 30 * S), (min(x + 13, 96) * S, 30 * S)], fill=(*TEAL, 255), width=int(2.4 * S + 1))
        else:
            ang = {2: 0.0, 3: -math.pi / 2, 4: math.pi / 4, 6: 0.0}[kind]
            glyph(d, (50 * S, 30 * S), kind, ang, 0.72 * 22 * S, S)
        return im.resize((100, 60), Image.LANCZOS)

    def _fold(self, shot, t, a, b):
        p = shot.params
        g = p["group"]
        rel = t - a
        scale = 900.0 * (1.0 - 0.06 * ease(rel / (b - a)))
        offset = (0.36, 0.17)
        f = self.r.frame(g, t=t, grow=1.0, overlay=ramp(rel, 0.2, 1.0), offset=offset, scale=scale)
        out = f.astype(np.float32)
        cut = ramp(t, when(p["cut_at"]), 1.2)
        if cut > 0:
            yy, xx = np.mgrid[0:H:2, 0:W:2]
            q = self.r.pattern_xy(xx, yy, scale, offset)
            inside = (q[..., 1] >= -0.004) & (q[..., 0] <= 0.504) & (q[..., 1] <= q[..., 0] + 0.004)
            m = np.repeat(np.repeat(inside, 2, 0), 2, 1)[:H, :W].astype(np.float32)[..., None]
            out *= 1 - cut * 0.78 * (1 - m)
        o = ramp(t, when(p["names_at"]), 0.8)
        if o > 0:
            def at(fx, fy):
                return (W / 2 + (fx - offset[0]) * scale, (1 - SAFE_BOTTOM) * H / 2 - (fy - offset[1]) * scale)
            for (fx, fy), lab, dx, dy in (((0, 0), "corner 4", -190, -10), ((0.5, 0.5), "corner 4", 30, -60),
                                          ((0.5, 0), "corner 2", 30, 0)):
                x, y = at(fx, fy)
                put_text(out, lab, x + dx, y + dy, 34, IVORY, opacity=o)
            x, y = at(0.25, 0.0)
            put_text(out, "mirror → edge", x, y + 30, 32, GOLD, opacity=o, anchor="ma")
            put_text(out, "*442", W - 120, 90, 90, GOLD, opacity=o, anchor="ra")
        return out

    def _lattice3d(self, shot, t, a, b):
        p = shot.params
        rel = t - a
        out = bg()
        S = 1
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        n = 2
        pts = np.array([(i, j, k) for i in range(-n, n + 1) for j in range(-n, n + 1) for k in range(-n, n + 1)],
                       float)
        basis = np.array([[1.0, 0.0, 0.0], [0.28, 0.96, 0.0], [0.18, 0.22, 0.9]])
        X = (pts - pts.mean(0)) @ basis
        ay, ax = 0.6 + 0.07 * t, 0.42 + 0.04 * math.sin(0.15 * t)
        Ry = np.array([[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]])
        Rx = np.array([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]])
        Y = X @ (Rx @ Ry).T
        zc = 14.0
        f = 120.0 * zc / (zc + Y[:, 2])
        sx = BOX_X + BOX_W / 2 + Y[:, 0] * f
        sy = BOX_Y + BOX_H / 2 - Y[:, 1] * f
        depth = np.clip((Y[:, 2] + 5) / 10, 0, 1)
        idx = {tuple(map(int, q)): m for m, q in enumerate(pts)}
        for m, q in enumerate(pts):
            for e in np.eye(3, dtype=int):
                nb = idx.get(tuple((q + e).astype(int)))
                if nb is not None:
                    al = int(110 * (1 - 0.6 * (depth[m] + depth[nb]) / 2))
                    d.line([(sx[m], sy[m]), (sx[nb], sy[nb])], fill=(*TEAL, al), width=2)
        for m in np.argsort(-Y[:, 2]):
            r = 6 + 6 * (1 - depth[m])
            col = GOLD if (pts[m] % 2 == 0).all() else IVORY
            al = int(255 * (1 - 0.6 * depth[m]))
            d.ellipse([sx[m] - r, sy[m] - r, sx[m] + r, sy[m] + r], fill=(*col, al))
        paste(out, rgba_array(im), 0, 0, ramp(rel, 0.0, 1.0))
        out *= corner_shade() * band_shade()
        date_block(out, p["date"], p["name"], p.get("note", ""), opacity=ramp(rel, 0.5, 0.8))
        return out

    # ------------------------------------------------------------ chapter IV
    def _group(self, shot, t, a, b):
        p = shot.params
        g = p["group"]
        rel = t - a
        t_ex = when(p["example"])
        gd = self.patterns.group_data(g)
        mc = gd["B"] @ gd["mf"]
        mix = ramp(t, t_ex - FADE / 2, FADE)
        out = None
        if mix < 1:
            grow = ease((rel - 0.6) / 8.0)
            ov = ramp(rel, 7.0, 1.4)
            scale = self.r.default_scale(g) * (1.35 - 0.35 * ease((rel - 0.6) / 9.0))
            f = self.r.frame(g, t=t, grow=grow, overlay=ov, offset=(mc[0] + 0.006 * rel, mc[1] + 0.003 * rel),
                             scale=scale)
            out = f.astype(np.float32)
            out *= corner_shade()
        if mix > 0:
            ex = self._example(g, t, t_ex, b)
            out = ex if out is None else out * (1 - mix) + ex * mix
        names_block(out, g, opacity=ramp(rel, 0.3, 0.8), source=EXAMPLES[g]["source"],
                    src_opacity=ramp(t, t_ex + 0.3, 0.8))
        return out

    def _ex_backdrop(self, g):
        def make():
            f = self.small.frame(g, grow=1.0, overlay=0.0, band=0.0, safe=False,
                                 scale=self.small.default_scale(g) * 0.8, anchor=(240, 135))
            im = Image.fromarray(f).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC)
            return np.asarray(im, np.float32) * 0.2 * vignette()
        return self._cached(("exbg", g), make)

    def _example(self, g, t, t0, b):
        e = EXAMPLES[g]
        kind = e.get("kind", "photo")
        out = self._ex_backdrop(g).copy()
        if kind == "photo":
            layers = self._cached(("ex", g), lambda: self._photo_layers(e, g))
            img, (x, y), ovl, fr = layers
            paste(out, fr[0], fr[1], fr[2])
            out[y:y + img.shape[0], x:x + img.shape[1]] = img
            paste(out, ovl, x, y, ramp(t, t0 + OVERLAY_DELAY, OVERLAY_FADE))
        elif kind == "plate":
            self._plate(out, e, g, t, t0, b)
        elif kind == "drawing":
            layers = self._cached(("exd", g), lambda: self._drawing_layers(e["drawing"], (BOX_W, BOX_H), 230))
            img, ovl = layers
            x, y = box_place(img.shape[1], img.shape[0])
            fr = frame_layer(x, y, img.shape[1], img.shape[0])
            paste(out, *fr)
            out[y:y + img.shape[0], x:x + img.shape[1]] = img
            paste(out, ovl, x, y, ramp(t, t0 + OVERLAY_DELAY, OVERLAY_FADE))
        elif kind == "split":
            self._split(out, e["asset"], e["crop"], e["drawing"], t, t0 + OVERLAY_DELAY)
        out *= corner_shade()
        return out

    def _photo_layers(self, e, g):
        P = pic(e["asset"])
        x0, y0, x1, y1 = e["crop"]
        k, w, h = fit(x1 - x0, y1 - y0, BOX_W, BOX_H)
        k = min(k, 2.0)
        w, h = int(round((x1 - x0) * k)), int(round((y1 - y0) * k))
        img = np.asarray(P.view((x0, y0, x1, y1), (w, h)), np.float32)
        x, y = box_place(w, h)
        Hd = np.array([[k, 0, -x0 * k], [0, k, -y0 * k], [0, 0, 1.0]]) @ homography(e["pts"])
        ovl = rgba_array(overlay_layer(g, Hd, (w, h), R=e.get("R", 16.0)))
        return img, (x, y), ovl, frame_layer(x, y, w, h)

    def _drawing_layers(self, name, size, unit):
        im, Hm, group = drawing(name, size, unit, vary=False)   # exact colours: the group's own symmetry
        return np.asarray(im, np.float32), rgba_array(overlay_layer(group, Hm, size, R=15.0))

    def _plate(self, out, e, g, t, t0, b):
        """The whole plate, then a slow zoom to the figure; the overlay once there."""
        P = pic(e["asset"])
        sw, sh = P.size
        k0, w, h = fit(sw, sh, BOX_W, BOX_H)
        x, y = box_place(w, h)
        fx0, fy0, fx1, fy1 = aspect_crop(e["fig"], w / h)
        dur = b - t0
        u = ease((t - t0 - 0.4) / max(1.0, 0.62 * dur - 0.4))
        # interpolate the view box in log scale: centre and size
        full = np.array([sw / 2, sh / 2, sw])
        fig = np.array([(fx0 + fx1) / 2, (fy0 + fy1) / 2, fx1 - fx0])
        fig[2] = max(fig[2], w / 2.0)                     # never more than 2x the source pixels
        size = math.exp(math.log(full[2]) * (1 - u) + math.log(fig[2]) * u)
        # the centre follows so that the figure grows smoothly into the frame
        s = (full[2] - size) / max(full[2] - fig[2], 1e-6)
        cx = full[0] + (fig[0] - full[0]) * s
        cy = full[1] + (fig[1] - full[1]) * s
        bw, bh = size, size * h / w
        view = P.view((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), (w, h))
        fr = frame_layer(x, y, w, h)
        paste(out, *fr)
        out[y:y + h, x:x + w] = np.asarray(view, np.float32)
        if "pts" in e:
            o = ramp(t, t0 + 0.62 * dur + 0.3, 1.0)
            if o > 0:
                def make():
                    kk = w / fig[2]
                    X0, Y0 = fig[0] - fig[2] / 2, fig[1] - fig[2] * h / w / 2
                    Hd = np.array([[kk, 0, -X0 * kk], [0, kk, -Y0 * kk], [0, 0, 1.0]]) @ homography(e["pts"])
                    return rgba_array(overlay_layer(g, Hd, (w, h), R=e.get("R", 16.0)))
                paste(out, self._cached(("plateov", g), make), x, y, o)

    def _split(self, out, asset, crop, drawing_name, t, t_ov, photo_o=1.0, draw_o=1.0):
        """Photo on the left, the exact drawing with its elements on the right."""
        bw, bh = 600, 640
        P = pic(asset)
        box = aspect_crop(crop, bw / bh)

        def make_photo():
            return np.asarray(P.view(box, (bw, bh)), np.float32)
        photo = self._cached(("split", asset), make_photo)
        img, ovl = self._cached(("splitd", drawing_name),
                                lambda: self._drawing_layers(drawing_name, (bw, bh), DRAW_UNIT[drawing_name]))
        xl, xr, y = BOX_X + 10, BOX_X + BOX_W - bw - 10, BOX_Y + (BOX_H - bh) // 2
        if photo_o > 0:
            paste(out, *frame_layer(xl, y, bw, bh), photo_o)
            reg = out[y:y + bh, xl:xl + bw]
            reg[:] = reg * (1 - photo_o) + photo * photo_o
        if draw_o > 0:
            paste(out, *frame_layer(xr, y, bw, bh), draw_o)
            reg = out[y:y + bh, xr:xr + bw]
            reg[:] = reg * (1 - draw_o) + img * draw_o
            paste(out, ovl, xr, y, ramp(t, t_ov, OVERLAY_FADE) * draw_o)

    # ------------------------------------------------------------ quiz
    def _quiz(self, shot, t, a, b):
        p = shot.params
        q = p["q"]
        t_ask_end = when(f"q{q}_ask>")
        t_ans = when(f"q{q}_ans")
        out = bg()
        out *= vignette()
        move = ramp(t, t_ans - 0.2, 0.9)
        # the photo, big and alone while the question stands
        P = pic(p["asset"])
        big_w, big_h = BOX_W, BOX_H
        box = aspect_crop(p["crop"], big_w / big_h)
        photo = self._cached(("quizbig", q), lambda: np.asarray(P.view(box, (big_w, big_h)), np.float32))
        if move < 1:
            o = 1 - move
            x, y = BOX_X, BOX_Y
            paste(out, *frame_layer(x, y, big_w, big_h), o)
            reg = out[y:y + big_h, x:x + big_w]
            reg[:] = reg * (1 - o) + photo * o
        if move > 0:
            self._split(out, p["asset"], p["crop"], p["drawing"], t, t_ans + OVERLAY_DELAY,
                        photo_o=move, draw_o=ramp(t, t_ans + 0.2, 0.8))
        out *= corner_shade()
        put_text(out, f"{q} / {len(QUIZ)}", 88, 60, 30, TEAL, opacity=ramp(t, a + 0.2, 0.6) * (1 - move), spacing=2)
        put_text(out, "Which group?", 86, 100, 56, IVORY, opacity=ramp(t, a + 0.2, 0.6) * (1 - move))
        # the pause: a thin gold ring runs out while you think
        if t_ask_end - 0.2 < t < t_ans:
            u = (t - t_ask_end) / max(t_ans - t_ask_end, 0.1)
            o = ramp(t, t_ask_end - 0.2, 0.3) * (1 - ramp(t, t_ans - 0.25, 0.25))
            ring = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
            d = ImageDraw.Draw(ring)
            d.ellipse([10, 10, 130, 130], outline=(*INK, 160), width=10)
            if u < 1:
                d.arc([12, 12, 128, 128], -90 + 360 * max(u, 0), 270, fill=(*GOLD, 255), width=6)
            paste(out, rgba_array(ring), W - 220, 60, o)
        if move > 0:
            names_block(out, p["group"], opacity=ramp(t, t_ans + 0.2, 0.8))
        return out


# dispatch names for pattern modes
Painter._field = Painter._field_shot
