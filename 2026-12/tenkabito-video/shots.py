"""The film in running order: every shot, the lettering over it and the ink on the map.

Times are given as a spoken line: "key" (its start), "key|1" (its second caption), "key>" (its end)
or "#chapter" (the turn of the picture before a chapter). shift moves them, in seconds.
"""

SHOTS, MARKS, INKS = [], [], []
RED, GOLD, GREEN, BLUE = (0.76, 0.22, 0.15), (0.93, 0.68, 0.20), (0.18, 0.47, 0.34), (0.30, 0.40, 0.60)
CLOSED = dict(clouds=True)  # the gold clouds close and open over this cut


def shot(kind, at, src="", shift=-0.3, **view):
    SHOTS.append({"kind": kind, "at": at, "src": src, "shift": shift, **view})


def plate(src, at, a, b, shift=-0.3, gold=1.0, **k):
    """a and b are (centre x, centre y, zoom) in the picture."""
    shot("plate", at, src, shift, a=a, b=b, gold=gold, **k)


def photo(src, at, a, b, push=(0.02, 0, 0.05), shift=-0.3, **k):
    shot("photo", at, src, shift, a=a, b=b, push=push, **k)


def screen(src, at, a, b, shift=-0.3, **k):
    """a and b are (across -1..1, height, distance, turn in degrees) for a camera before the screen."""
    shot("screen", at, src, shift, a=a, b=b, **k)


def scroll(src, at, a, b, shift=-0.3, **k):
    shot("scroll", at, src, shift, a=a, b=b, **k)


def atlas(at, a, b, shift=-0.3, spots=(), roads=(), **k):
    """a and b are (longitude, latitude, distance, pitch, bearing)."""
    k.setdefault("note", "勢力範囲と旧国の境は概略　地形：Terrain Tiles")
    k.setdefault("rim", 1.0)
    shot("map", at, "", shift, a=a, b=b, spots=spots, roads=roads, **k)


def spot(ja, zh, lon, lat, wait=0.4, side=1, lift=0.8, size=38, color=RED):
    return dict(ja=ja, zh=zh, at=(lon, lat), wait=wait, side=side, lift=lift, size=size, color=color)


def road(way, wait=0.5, dur=3.0, color=RED):
    return dict(way=way, wait=wait, dur=dur, color=color)


def mark(kind, at, x, y, shift=0.0, hold=4.5, **k):
    """x from the left; negative from the right; 0 centres."""
    MARKS.append({"kind": kind, "at": at, "x": x, "y": y, "shift": shift, "hold": hold, **k})


def slip(ja, zh, at, shift=0.2, x=-70, y=56, hold=5.0, **k):
    mark("slip", at, x, y, shift, hold, ja=ja, zh=zh, **k)


def seal(what, at, shift=0.1, x=-52, y=44, hold=9.0, **k):
    mark("seal", at, x, y, shift, hold, what=what, **k)


def ink(at, color, lands, shift=0.0, dur=2.0):
    INKS.append({"at": at, "color": color, "lands": lands.split(), "shift": shift, "dur": dur})


# ---------------------------------------------------------------- the three verses
shot("night", "#poems", zoom=(1.0, 1.05))
for key, words in (("p1", "殺してしまえ、"), ("p2", "鳴かせてみせよう、"), ("p3", "鳴くまで待とう、")):
    mark("poem", key, 64, 66, -0.1, 0, ja=f"鳴かぬなら、\n{words}\nほととぎす。", size=76, steps=(0, 1.0, 2.6),
         write=3.4, until={"p1": "p2", "p2": "p3", "p3": "three"}[key])
plate("nobunaga", "three", (0.50, 0.55, 1.50), (0.50, 0.545, 1.62), gold=0.5)
plate("hideyoshi", "three", (0.45, 0.28, 1.75), (0.45, 0.28, 1.88), shift=1.15, gold=0.5)
plate("ieyasu", "three", (0.50, 0.46, 1.30), (0.50, 0.45, 1.42), shift=2.60, gold=0.5)
plate("moon", "temper", (0.50, 0.20, 1.02), (0.50, 0.42, 1.02), gold=0)
plate("moon", "yawa|1", (0.50, 0.42, 1.02), (0.52, 0.40, 1.55), shift=0.0, gold=0, dissolve=0)
shot("night", "ask", zoom=(1.12, 1.0))
mark("title", "ask>", 150, 40, 0.55, 4.35, ja="鳴かぬなら", size=176)
slip("信長・秀吉・家康", "杜鹃不啼", "ask>", 1.5, x=392, y=560, hold=3.4, size=40, small=32)

# ---------------------------------------------------------------- the age
screen("kyoto_r", "#age", (-0.75, 0.50, 1.25, 24), (0.10, 0.50, 1.75, 4), shift=0, **CLOSED)
slip("戦国時代", "战国时代", "#age", 1.0, size=52, small=34, hold=6)
plate("onin", "onin", (0.30, 0.55, 1.15), (0.66, 0.58, 1.35), shift=3.6, gold=0)
screen("kyoto_l", "nobody", (0.65, 0.50, 1.15, -20), (-0.35, 0.50, 1.35, 8))
atlas("born", (137.6, 36.6, 0.90, 58, 2), (137.2, 35.25, 0.24, 50, -4), spots=())
atlas("near", (137.2, 35.25, 0.24, 50, -4), (137.15, 35.05, 0.17, 48, 4), dissolve=0, spots=(
    spot("信長　勝幡", "信长", 136.73, 35.21, 0.9, side=-1, color=RED),
    spot("秀吉　中村", "秀吉", 136.86, 35.17, 2.0, lift=1.0, color=GOLD),
    spot("家康　岡崎", "家康", 137.16, 34.96, 4.1, color=GREEN)))
ink("born", (0.80, 0.55, 0.30), "尾張 三河", 3.0, 3.5)

# ---------------------------------------------------------------- Nobunaga
scroll("nobunaga", "#nobunaga", (0.0, 0.72, 2.5, 16), (0.0, 0.62, 1.6, 2), shift=0, silk=(0.30, 0.07, 0.05), **CLOSED)
mark("name", "#nobunaga", -110, 70, 1.2, 8, ja="織田信長", years="一五三四〜一五八二", zh="织田信长")
plate("kyoto_r", "n_fool", (0.56, 0.60, 4.2), (0.68, 0.58, 3.6))
plate("nobunaga", "n_fool|1", (0.50, 0.58, 1.02), (0.50, 0.545, 1.45), gold=0.5)
atlas("n_imagawa", (137.9, 35.1, 0.30, 52, 0), (137.35, 35.12, 0.22, 48, -5), spots=(
    spot("駿府　今川義元", "骏府", 138.38, 34.97, 0.6, color=BLUE),
    spot("清洲　織田信長", "清洲", 136.84, 35.22, 6.2, side=-1)),
    roads=(road([(138.38, 34.97), (137.95, 34.80), (137.73, 34.73), (137.39, 34.77), (137.16, 34.95), (136.99, 35.04)], 2.2, 3.6, BLUE),))
ink("n_imagawa", BLUE, "駿河 遠江 三河", 0.2, 1.8)
ink("n_imagawa", RED, "尾張", 4.6, 1.8)
plate("okehazama", "n_imagawa|1", (0.36, 0.46, 1.02), (0.56, 0.48, 1.10), gold=0, weather=(1.0, 0, 0), shift=1.6)
slip("一五六〇年　桶狭間", "桶狭间", "n_okehazama", 0.2, hold=4)
plate("okehazama", "n_okehazama", (0.42, 0.46, 1.35), (0.24, 0.42, 1.75), gold=0, weather=(0.9, 0, 0))
plate("okehazama", "n_detour", (0.86, 0.28, 2.1), (0.74, 0.34, 1.7), gold=0, weather=(0.7, 0, 0))
seal("legend", "n_detour", 1.6)
plate("okehazama", "n_front", (0.50, 0.42, 1.0), (0.46, 0.42, 1.7), gold=0, weather=(1.0, 0, 0), storm=(2.6, 1.8))
seal("record", "n_front", 0.3)
photo("gifu", "n_gifu", (0.50, 0.46, 1.02), (0.50, 0.42, 1.16), (0.012, 0, 0.06), sat=0.82, warm=0.03)
slip("一五六七年　岐阜", "岐阜", "n_gifu", 0.6)
mark("title", "n_gifu|1", 150, 96, 1.6, 5, ja="天下布武", size=168)
atlas("n_tenka", (137.0, 35.6, 0.72, 58, 0), (135.75, 34.75, 0.20, 50, 3), spots=(spot("京", "京都", 135.77, 35.01, 5.0, size=40),))
ink("n_tenka", RED, "美濃", -0.3, 0.6)
ink("n_tenka|1", GOLD, "山城 大和 河内 和泉 摂津", 0.2, 2.2)
screen("kyoto_l", "n_shogun", (-0.9, 0.5, 0.95, 26), (0.35, 0.5, 1.15, -6))
slip("一五七三年　室町幕府、終わる", "室町幕府告终", "n_shogun|1", 0.8, size=36)
photo("enryakuji", "n_hiei", (0.50, 0.56, 1.05), (0.46, 0.60, 1.30), (0.02, 0, 0.06), sat=0.25, gain=0.62, warm=0.10, weather=(0, 0, 0.7))
slip("一五七一年　比叡山", "比叡山", "n_hiei", 1.6)
atlas("n_ikko", (136.3, 35.5, 0.34, 52, -6), (136.35, 35.45, 0.28, 48, 5), spots=(
    spot("越前", "越前", 136.22, 35.95, 1.0, size=36), spot("長島", "长岛", 136.70, 35.09, 0.4, size=36)))
ink("n_ikko", RED, "伊勢 近江 山城 大和 河内 和泉 摂津", -0.3, 1.2)
ink("n_ikko", RED, "越前 若狭", 2.6, 2.4)
screen("nagashino", "n_nagashino", (0.55, 0.5, 1.5, -22), (-0.30, 0.5, 1.0, 10), silk=(0.10, 0.13, 0.22))
slip("一五七五年　長篠", "长篠", "n_nagashino", 0.3)
plate("nagashino", "n_volley", (0.30, 0.42, 2.9), (0.42, 0.46, 2.6), gold=0, weather=(0, 0, 0.9))
seal("legend", "n_volley", 1.8)
plate("nagashino", "n_volley|1", (0.46, 0.50, 3.0), (0.36, 0.44, 2.3), gold=0, weather=(0, 0, 0.4))
seal("record", "n_volley|1", 0.3)
screen("nanban", "n_trade", (-0.8, 0.5, 1.0, 22), (0.2, 0.5, 1.25, 0), silk=(0.24, 0.09, 0.08))
plate("nanban", "n_trade|1", (0.60, 0.62, 2.6), (0.82, 0.58, 2.3))
plate("azuchi", "n_azuchi", (0.50, 0.46, 1.02), (0.50, 0.40, 1.35), gold=0.4)
slip("安土城", "安土城", "n_azuchi", 0.3, size=48, small=30)
photo("azuchi_steps", "n_azuchi|1", (0.50, 0.62, 1.02), (0.50, 0.50, 1.14), (0, 0.02, 0.07), shift=2.4, sat=0.85)
plate("kyoto_r", "n_honnoji", (0.40, 0.46, 2.6), (0.46, 0.50, 3.6), gold=0.2, sat=0.55, gain=0.50, warm=-0.16)
slip("一五八二年六月二日　本能寺", "本能寺之变", "n_honnoji", 0.6, size=36)
plate("mitsuhide", "n_akechi", (0.46, 0.60, 1.02), (0.45, 0.55, 1.40), gold=0.3)
slip("明智光秀", "明智光秀", "n_akechi", 1.2, size=48, small=30)
plate("honnoji", "n_zehi", (0.36, 0.50, 1.10), (0.46, 0.46, 1.45), gold=0, weather=(0, 0.55, 0))
mark("title", "n_zehi", 130, 72, 1.1, 6, ja="是非に及ばず", size=120)
plate("flames", "n_death", (0.50, 0.72, 1.06), (0.54, 0.36, 1.16), gold=0, weather=(0, 1.0, 0))
photo("azuchi_base", "n_death|1", (0.50, 0.55, 1.02), (0.50, 0.50, 1.15), (0.015, 0, 0.05), sat=0.45, gain=0.80)

# ---------------------------------------------------------------- Hideyoshi
plate("takamatsu", "#hideyoshi", (0.26, 0.50, 1.26), (0.74, 0.50, 1.26), shift=0, gold=0, water=True, **CLOSED)
slip("備中　高松城", "备中高松城", "h_flood", 0.4)
atlas("h_return", (134.6, 34.9, 0.26, 50, -5), (134.9, 34.85, 0.22, 46, 5), spots=(
    spot("高松", "高松", 133.82, 34.69, 0.3, side=-1, size=34), spot("姫路", "姬路", 134.69, 34.84, 3.0, size=34),
    spot("山崎", "山崎", 135.68, 34.89, 6.4, size=34)),
    roads=(road([(133.82, 34.69), (134.15, 34.74), (134.42, 34.82), (134.69, 34.84), (135.0, 34.65), (135.18, 34.69), (135.42, 34.76), (135.68, 34.89)], 1.0, 5.4, GOLD),))
ink("h_return", GOLD, "播磨 備前 美作 但馬 因幡", -0.3, 0.6)
ink("h_return", RED, "美濃 尾張 伊勢 近江 山城 大和 河内 和泉 摂津 越前 若狭 丹波 丹後 加賀 能登 伊賀 志摩", -2, 0.5)
photo("yamazaki", "h_yamazaki", (0.40, 0.50, 1.04), (0.56, 0.50, 1.16), (0.02, 0, 0.04), shift=0.6, warm=0.05, gain=0.92)
scroll("hideyoshi3", "h_birth", (0.0, 0.72, 2.4, -16), (0.0, 0.62, 1.6, -2), silk=(0.34, 0.24, 0.07))
mark("name", "h_birth", -110, 70, 0.7, 6.6, ja="豊臣秀吉", years="一五三七〜一五九八", zh="丰臣秀吉")
plate("hideyoshi", "h_birth|1", (0.50, 0.46, 1.0), (0.46, 0.28, 1.40), gold=0.5)
plate("tokichiro", "h_sandals", (0.50, 0.50, 1.14), (0.36, 0.46, 1.45), gold=0)
plate("climber", "h_sandals", (0.50, 0.28, 1.0), (0.50, 0.62, 1.12), shift=4.2, gold=0)
seal("legend", "h_sandals", 1.6, hold=9, carry=True, until="h_sandals>")
plate("hideyoshi", "h_talk", (0.45, 0.28, 2.0), (0.48, 0.32, 1.35), gold=0.5)
plate("nagakute", "h_komaki", (0.50, 0.50, 1.0), (0.50, 0.46, 1.22), gold=0.2, sat=0.85)
slip("一五八四年　小牧・長久手", "小牧・长久手", "h_komaki", 0.4, size=36)
plate("osakazu", "h_komaki|1", (0.25, 0.50, 1.1), (0.55, 0.50, 1.3))
atlas("h_kampaku", (134.2, 34.4, 0.62, 58, -4), (133.4, 34.0, 0.56, 55, 2), spots=())
ink("h_kampaku", GOLD, "美濃 尾張 伊勢 近江 山城 大和 河内 和泉 摂津 越前 若狭 丹波 丹後 加賀 能登 伊賀 志摩 淡路 紀伊 越中 飛騨 長門 周防 安芸 備後 備中 石見 出雲 隠岐 伯耆 越後 佐渡", -0.4, 1.6)
ink("h_kampaku", GOLD, "阿波 讃岐 伊予 土佐", 1.0, 1.2)
ink("h_kampaku", GOLD, "豊前 筑前 豊後 筑後 肥前 肥後 日向 大隅 薩摩 壱岐 対馬", 1.9, 1.5)
atlas("h_kampaku|1", (138.4, 36.2, 0.62, 58, 2), (139.6, 37.6, 0.80, 58, 6), dissolve=0.8,
      spots=(spot("小田原", "小田原", 139.15, 35.25, 1.0, size=34),))
ink("h_kampaku|1", GOLD, "三河 遠江 駿河 甲斐 信濃", -0.2, 1.4)
ink("h_kampaku|1", GOLD, "伊豆 相模 武蔵 上野 下野 上総 下総 安房 常陸", 1.5, 1.8)
ink("h_kampaku|1", GOLD, "陸奥 出羽", 4.0, 2.2)
atlas("h_one", (138.6, 37.4, 0.92, 62, 4), (137.2, 36.6, 1.08, 66, -2), dissolve=0.8, spots=())
slip("一五九〇年　天下統一", "天下统一", "h_one", 0.4, size=46, small=30, hold=7)
photo("kenchi", "h_kenchi", (0.46, 0.50, 1.20), (0.58, 0.50, 1.50), (0.01, 0, 0.03), warm=0.03)
plate("osakazu", "h_katana", (0.80, 0.50, 1.5), (0.55, 0.50, 1.2))
plate("jurakudai", "h_katana|1", (0.35, 0.55, 1.05), (0.55, 0.45, 1.4))
atlas("h_korea", (130.4, 33.9, 0.50, 56, -4), (128.9, 34.9, 0.60, 60, -8), spots=(
    spot("名護屋", "名护屋", 129.87, 33.53, 2.6, size=34, color=GOLD), spot("釜山", "釜山", 129.04, 35.10, 5.6, side=-1, size=34),
    spot("漢城", "汉城（首尔）", 126.98, 37.57, 9.8, size=34, lift=0.35, color=BLUE)),
    roads=(road([(129.87, 33.53), (129.45, 34.25), (129.04, 35.10), (128.6, 35.87), (127.9, 36.97), (126.98, 37.57)], 4.6, 6.6, RED),))
slip("一五九二年　朝鮮侵略", "侵略朝鲜", "h_korea", 0.8, size=38)
plate("busan", "h_resist", (0.50, 0.72, 1.02), (0.50, 0.50, 1.10), gold=0)
plate("dongnae", "h_ruin", (0.50, 0.78, 1.05), (0.50, 0.42, 1.25), gold=0)
plate("ulsan", "h_ruin|1", (0.50, 0.30, 1.05), (0.50, 0.62, 1.25), gold=0.3, sat=0.8)
photo("mimizuka", "h_mimizuka", (0.53, 0.40, 1.75), (0.50, 0.50, 1.08), (0.01, 0, 0.04), sat=0.40, gain=0.80)
slip("耳塚　京都", "耳冢", "h_mimizuka|2", 0.2, size=40, small=30)
plate("hidetsugu", "h_hidetsugu", (0.50, 0.70, 1.02), (0.48, 0.36, 1.12), gold=0.4)
slip("豊臣秀次", "丰臣秀次", "h_hidetsugu", 1.0, size=46, small=30)
photo("zuisenji", "h_hidetsugu|1", (0.50, 0.52, 1.02), (0.50, 0.50, 1.18), (0.01, 0, 0.05), sat=0.35, gain=0.78)
plate("hideyori", "h_fushimi", (0.50, 0.62, 1.05), (0.48, 0.60, 1.40), gold=0.4)
slip("豊臣秀頼", "丰臣秀赖", "h_fushimi", 2.2, size=46, small=30)
shot("night", "h_dew", zoom=(1.0, 1.08), dawn=0.8, empty=True, moon=(0.27, 0.44))
mark("poem", "h_dew", 980, 70, 0.1, 0, ja="露と落ち\n露と消えにし\nわが身かな\nなにわのことも\n夢のまた夢", size=66,
     steps=(0, 0.8, 1.6, 2.4, 3.2), write=9.0, until="h_poem>")

# ---------------------------------------------------------------- Ieyasu
scroll("ieyasu", "#ieyasu", (0.0, 0.72, 2.5, 16), (0.0, 0.62, 1.6, 2), shift=0, silk=(0.05, 0.15, 0.11), **CLOSED)
mark("name", "i_trust|1", -110, 70, -0.3, 6, ja="徳川家康", years="一五四二〜一六一六", zh="德川家康")
plate("takechiyo", "i_birth", (0.50, 0.42, 1.06), (0.46, 0.30, 1.16), gold=0)
atlas("i_birth|1", (137.3, 35.1, 0.22, 48, -4), (137.6, 35.0, 0.24, 50, 4), spots=(
    spot("岡崎", "冈崎", 137.16, 34.96, 0.2, color=GREEN, size=34, lift=0.95), spot("尾張　織田", "织田", 136.86, 35.18, 2.6, side=-1),
    spot("駿府　今川", "今川", 138.38, 34.97, 4.2, color=BLUE)))
ink("i_birth|1", RED, "尾張 美濃 伊勢 近江", -0.6, 0.1)
ink("i_birth|1", GREEN, "三河", -0.6, 0.1)
ink("i_birth|1", BLUE, "駿河 遠江", -0.6, 0.1)
plate("ieyasu", "i_ally", (0.50, 0.52, 1.15), (0.50, 0.44, 1.60), gold=0.5)
plate("nagashino", "i_ally|1", (0.10, 0.50, 2.0), (0.30, 0.46, 1.7), gold=0)
plate("mikatagahara", "i_mikata", (0.30, 0.50, 1.05), (0.62, 0.50, 1.20), gold=0)
slip("三方ヶ原", "三方原", "i_mikata", 0.5, size=46, small=30)
plate("mikatagahara", "i_shikami", (0.75, 0.45, 1.8), (0.60, 0.45, 2.1), gold=0)
seal("legend", "i_shikami", 1.4)
plate("ieyasu", "i_shikami|1", (0.50, 0.50, 1.15), (0.47, 0.475, 1.75), gold=0.5)
seal("record", "i_shikami|1", 0.5)
atlas("i_edo", (138.2, 35.3, 0.34, 52, -4), (139.4, 35.7, 0.30, 50, 4), spots=(
    spot("江戸", "江户", 139.75, 35.69, 4.4, size=42, color=GREEN),),
    roads=(road([(137.16, 34.96), (137.73, 34.73), (138.38, 34.97), (138.86, 35.12), (139.15, 35.25), (139.55, 35.45), (139.75, 35.69)], 1.6, 3.4, GREEN),))
ink("i_edo", GOLD, "尾張 美濃 伊勢 近江 三河 遠江 駿河", -0.6, 0.1)
ink("i_edo", GREEN, "武蔵 相模 伊豆 上野 上総 下総 下野", 2.8, 2.4)
screen("edo", "i_edo|1", (-0.7, 0.5, 1.5, 22), (0.2, 0.5, 1.75, -4), panels=8)
photo("seki_field", "i_seki", (0.50, 0.46, 1.02), (0.50, 0.50, 1.12), (0.015, 0, 0.05), sat=0.85)
slip("一六〇〇年　関ヶ原", "关原", "i_seki", 0.6, size=42)
screen("sekigahara", "i_seki", (0.75, 0.5, 1.2, -22), (-0.15, 0.5, 1.45, 4), shift=3.6)
plate("kobayakawa", "i_kobayakawa", (0.50, 0.45, 1.05), (0.50, 0.40, 1.35), gold=0.4)
slip("小早川秀秋", "小早川秀秋", "i_kobayakawa", 2.6, size=44)
plate("sekigahara", "i_gun", (0.30, 0.40, 2.6), (0.44, 0.48, 2.2), weather=(0, 0, 0.35))
seal("legend", "i_gun", 2.6)
plate("edo_castle", "i_shogun", (0.50, 0.62, 1.05), (0.50, 0.42, 1.25))
slip("一六〇三年　江戸幕府", "江户幕府", "i_shogun", 1.8, size=40)
plate("hidetada", "i_shogun|1", (0.50, 0.46, 1.0), (0.54, 0.36, 1.30), gold=0.4)
slip("徳川秀忠", "德川秀忠", "i_shogun|1", 2.2, size=46, small=30)
plate("envoy", "i_envoy", (0.20, 0.48, 1.22), (0.66, 0.48, 1.22), gold=0)
slip("朝鮮からの使節", "朝鲜使节", "i_envoy|1", 0.4, size=40)
plate("hideyori", "i_bell", (0.48, 0.585, 1.75), (0.50, 0.61, 1.30), gold=0.4)
plate("bell", "i_bell|1", (0.50, 0.48, 1.0), (0.32, 0.42, 1.40), gold=0)
mark("title", "i_bell|1", -150, 84, 1.1, 5.8, ja="国家安康", size=150)
screen("osaka", "i_bell|2", (-0.1, 0.5, 1.35, 4), (-0.5, 0.5, 1.10, 18), silk=(0.20, 0.06, 0.06))
plate("osaka", "i_osaka", (0.20, 0.42, 2.9), (0.122, 0.325, 5.0), weather=(0, 1.0, 0))
slip("一六一五年　大坂夏の陣", "大坂夏之阵", "i_osaka", 0.4, size=38)
screen("osaka_left", "i_flee", (0.75, 0.5, 1.35, -20), (-0.25, 0.5, 1.10, 8), silk=(0.20, 0.06, 0.06))
plate("osaka_left", "i_flee|1", (0.76, 0.60, 1.75), (0.70, 0.66, 2.05), dissolve=0.6, gold=0.4)
plate("ieyasu", "i_death", (0.47, 0.47, 1.75), (0.50, 0.50, 1.10), gold=0.5)
photo("yomeimon", "i_peace", (0.50, 0.55, 1.02), (0.50, 0.48, 1.15), (0.01, 0.006, 0.05))
slip("日光東照宮", "日光东照宫", "i_peace", 0.5, size=40)

# ---------------------------------------------------------------- the rice cake, and the bird
plate("mochi", "#after", (0.50, 0.20, 1.0), (0.50, 0.52, 1.0), shift=0, gold=0, **CLOSED)
plate("mochi", "a_print|1", (0.50, 0.80, 1.0), (0.46, 0.72, 1.18), gold=0)
plate("mochi", "a_print|1", (0.28, 0.42, 1.55), (0.74, 0.27, 1.70), shift=2.7, gold=0)
scroll("mochi", "a_ban", (0.0, 0.66, 2.10, -14), (0.0, 0.66, 1.75, 6), silk=(0.10, 0.12, 0.20))
shot("night", "a_simple", zoom=(1.04, 1.0))
plate("katsuie", "a_nobu", (0.50, 0.32, 1.02), (0.44, 0.25, 1.22), gold=0)
slip("殺してしまえ", "则杀之", "a_nobu", -0.1, x=80, y=70, hold=9, size=64, small=36)
slip("柴田勝家", "柴田胜家", "a_nobu", 4.4, size=46, small=30)
photo("zuisenji", "a_hide", (0.50, 0.50, 1.18), (0.50, 0.52, 1.02), (0.01, 0, 0.05), sat=0.35, gain=0.78)
slip("鳴かせてみせよう", "则诱其啼", "a_hide", -0.1, x=80, y=70, hold=9, size=64, small=36)
plate("osaka", "a_ieyasu", (0.30, 0.50, 2.2), (0.16, 0.36, 3.7), weather=(0, 0.6, 0))
slip("鳴くまで待とう", "则待其啼", "a_ieyasu", -0.1, x=80, y=70, hold=9, size=64, small=36)
plate("kyoto_l", "a_people", (0.30, 0.62, 3.6), (0.46, 0.58, 3.0))
photo("osaka_wall", "a_people|1", (0.24, 0.42, 1.50), (0.20, 0.44, 1.72), (0.015, 0, 0.05), shift=1.5)
plate("dongnae", "a_people|2", (0.50, 0.50, 1.15), (0.50, 0.62, 1.05), gold=0)
plate("osaka_left", "a_names", (0.16, 0.66, 2.1), (0.22, 0.56, 1.6), gold=0.3, sat=0.7)
plate("moon", "a_bird", (0.50, 0.14, 1.02), (0.50, 0.39, 1.02), gold=0)
shot("night", "a_you", zoom=(1.0, 1.04), dawn=0.75, song=5.4, leave=9.2)
mark("flat", "a_credit", 1010, 270, -0.1, 7, ja="制作　Uio ＋ Claude", size=52, spacing=4)
mark("flat", "a_credit", 1010, 356, 0.5, 6.4, ja="図版の出典　CREDITS.md", size=27)
mark("flat", "a_credit", 1010, 402, 0.5, 6.4, ja="图像出处与授权　CREDITS.md", size=27, font="build/fonts/NotoSerifSC.ttf", color=(232, 200, 126))
