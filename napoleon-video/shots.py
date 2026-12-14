"""The film in running order: every shot, and the writing over it.

Times are given as a spoken line: "key" (its start), "key|1" (its second caption), "key>" (its end) or "#chapter" (the
turn of the picture before a chapter). shift moves them, in seconds. Sheets of paper are 2880 x 1800.
"""

from letters import CREAM, GREY, MADDER, SEPIA

SHOTS, MARKS, DIPS, FLASHES = [], [], [], []


def shot(kind, at, src="", shift=-0.3, **view):
    SHOTS.append({"kind": kind, "at": at, "src": src, "shift": shift, **view})


def plate(src, at, a, b, shift=-0.3, **k):
    """a and b are (centre x, centre y, zoom) in the picture; zoom 1 just covers the frame."""
    shot("plate", at, src, shift, a=a, b=b, **k)


def wall(at, hang, a=(0, 0, 1.0), b=(0, 0, 1.06), shift=-0.3, **k):
    """Paintings on the green wall: hang is a list of (picture, x, y, height, extras)."""
    shot("wall", at, "", shift, a=a, b=b, hang=[dict(src=h[0], x=h[1], y=h[2], h=h[3], **(h[4] if len(h) > 4 else {})) for h in hang], **k)


def table(at, scene, shift=-0.3, **k):
    shot("table", at, scene, shift, **k)


def clip(at, src, shift=-0.3, **k):
    shot("clip", at, src, shift, **k)


def ink(text, x, y, size, at, dur=1.5, font="hand", **k):
    return dict(text=text, x=x, y=y, size=size, at=at, dur=dur, font=font, **k)


def paper(at, lines, a=(1440, 900, 1.0), b=(1440, 900, 1.06), shift=-0.3, **k):
    k.setdefault("air", (0, 0, 0.3, 0))
    shot("paper", at, "", shift, a=a, b=b, ink=lines, **k)


def mark(kind, at, x, y, shift=0.0, hold=4.5, **k):
    """x from the left; negative from the right; 0 centres."""
    MARKS.append({"kind": kind, "at": at, "x": x, "y": y, "shift": shift, "hold": hold, **k})


def name(at, text, line="", zh="", shift=0.3, hold=5.0, x=70, y=56, **k):
    mark("name", at, x, y, shift, hold, text=text, line=line, zh=zh, align="r" if x < 0 else "l", **k)


def fact(at, text, line="", zh="", shift=0.1, hold=5.0, x=0, y=250, **k):
    mark("fact", at, x, y, shift, hold, text=text, line=line, zh=zh, **k)


def quill(at, text, x, y, size, shift=0.2, hold=5.0, **k):
    """Handwriting over a picture."""
    mark("ink", at, x, y, shift, hold, text=text, size=size, font=k.pop("font", "hand"), **k)


def chapter(key, sign, years, text, zh, size=330, extra=(), **k):
    DIPS.append(("#" + key, -0.1))
    paper("#" + key, [ink(sign, 1440, 760, size, 1.1, 2.3, **k.pop("pen", {})), *extra], (1440, 880, 0.98), (1440, 880, 1.07), shift=0.0, dissolve=0, **k)
    mark("title", "#" + key, 0, 735, 3.0, 4.0, text=years, line=text, zh=zh, small=32, size=44)


# ---------------------------------------------------------------- la page
plate("eroica", "p1", (0.16, 0.25, 4.2), (0.40, 0.28, 3.3), shift=-5.2, candle=0.9, spot=(0.42, 0.5), dissolve=0)
plate("eroica", "p1|1", (0.46, 0.47, 2.5), (0.72, 0.49, 2.15), candle=0.75, spot=(0.6, 0.5), dissolve=0.9)
plate("eroica", "p2", (0.42, 0.33, 1.9), (0.42, 0.33, 1.65), candle=0.6)
paper("p2|1", [ink("Sinfonia grande", 1440, 560, 190, -9, 0.1), ink("intitolata Bonaparte", 1440, 900, 235, 1.55, 2.1, seed=4.2, gape=0.0)],
      (1440, 800, 0.92), (1440, 830, 1.02), sheet="staves", spot=(0.5, 0.5))
paper("p3", [ink("Sinfonia grande", 1440, 560, 190, -9, 0.1), ink("intitolata Bonaparte", 1440, 900, 235, -9, 0.1, scrape=0.9, scrape_dur=1.9, hole=2.45, seed=4.2, gape=0.78)],
      (1440, 830, 1.02), (1560, 880, 1.42), shift=-0.1, sheet="staves", spot=(0.5, 0.5), dissolve=0)
plate("beethoven", "p4", (0.52, 0.30, 1.0), (0.52, 0.27, 1.22), candle=0.45)
name("p4", "Ludwig van Beethoven", "Vienne, 1804", "贝多芬，维也纳")
plate("rouget", "p4|1", (0.50, 0.48, 1.05), (0.44, 0.46, 1.5), sat=0.95)
plate("ries", "p4|2", (0.5, 0.40, 1.05), (0.5, 0.36, 1.25), warm=0.5)
name("p4|2", "Ferdinand Ries", "élève de Beethoven", "贝多芬的学生")
plate("beethoven", "p5", (0.56, 0.22, 2.0), (0.55, 0.205, 2.45), candle=0.5)
plate("eroica", "p6", (0.50, 0.56, 1.75), (0.56, 0.82, 1.75), candle=0.7, spot=(0.5, 0.55))
paper("p6b", [ink("Geschrieben auf Bonaparte", 1440, 900, 215, 0.2, 1.7, ink=GREY, alpha=0.72)], (1440, 880, 0.98), (1440, 880, 1.03), sheet="staves")
plate("beethoven", "p6c", (0.34, 0.66, 1.75), (0.46, 0.60, 1.5), candle=0.5)
plate("eroica", "p7", (0.70, 0.49, 2.2), (0.755, 0.50, 5.2), candle=0.75, spot=(0.5, 0.5), dissolve=0.8)
plate("mauzaisse", "p8", (0.46, 0.50, 1.15), (0.42, 0.40, 1.45))
plate("belley", "p8|2", (0.58, 0.20, 1.5), (0.58, 0.17, 1.8))
plate("gericault", "p8|3", (0.50, 0.36, 1.05), (0.52, 0.30, 1.25))
plate("eylau", "p8|4", (0.42, 0.92, 2.2), (0.30, 0.93, 2.5), air=(0.45, 0, 0, 0))
plate("david_alps", "p9", (0.58, 0.27, 1.5), (0.57, 0.22, 1.9))
plate("ingres", "p9|1", (0.5, 0.235, 1.5), (0.5, 0.20, 1.95))
paper("p9|2", [ink("Buonaparte", 1440, 860, 330, -9, 0.1, scrape=0.2, scrape_dur=1.9, hole=1.9, seed=9.1, gape=0.8)], (1440, 880, 1.15), (1500, 880, 1.35))
plate("tombe", "p9|3", (0.50, 0.60, 1.3), (0.50, 0.62, 1.6), sat=0.6, gain=0.8)
shot("black", "p9>", shift=0.55, dissolve=0.9, air=(0, 0, 1.0, 0))
MARKS.append(dict(kind="ink", at="p9>", x=960, y=430, shift=1.2, hold=4.6, text="Le Nom effacé", size=250, font="hand", dur=1.7, scrape=2.5, scrape_dur=1.5, seed=6.4, scrape_to=0.50))
mark("title", "p9>", 0, 600, 2.4, 3.4, text="NAPOLÉON", line="une vie et ses traces", zh="拿破仑：被抹去的名字", size=52, small=34, ink=CREAM)

# ---------------------------------------------------------------- Buonaparte
chapter("buonaparte", "Buonaparte", "1769 – 1796", "L'île", "岛")
paper("b1", [ink("Napoleone Buonaparte", 1440, 860, 270, 0.2, 2.4), ink("u", 1547, 1130, 150, 3.2, 0.4, ink=MADDER)], (1440, 900, 0.98), (1480, 900, 1.08))
plate("carte", "b2", (0.386, 0.755, 5.2), (0.374, 0.765, 4.2), candle=0.5, push=(0, 0, 0))
plate("paoli", "b2|1", (0.50, 0.30, 1.0), (0.50, 0.26, 1.22))
name("b2|2", "Pascal Paoli", "chef de la Corse indépendante, 1755 – 1769", "保利，独立科西嘉的领袖")
plate("pontenovu", "b3", (0.50, 0.5, 1.0), (0.56, 0.54, 1.3), warm=0.4, air=(0, 0, 0, 0.5))
plate("ajaccio", "b3|2", (0.42, 0.50, 1.02), (0.55, 0.50, 1.12), warm=0.3)
fact("b3|2", "15 août 1769", "Ajaccio", "1769年8月15日，阿雅克肖", size=76, y=180)
clip("b4", "falaise", gain=0.62, warm=0.7)
plate("carlo", "b5", (0.52, 0.33, 1.0), (0.52, 0.28, 1.2))
name("b5|1", "Charles Bonaparte", "1746 – 1785", "夏尔·波拿巴，拿破仑之父")
plate("casa", "b5|3", (0.55, 0.42, 1.0), (0.55, 0.30, 1.0), warm=0.3)
plate("letizia", "b6", (0.45, 0.42, 1.0), (0.38, 0.42, 1.35))
name("b6", "Letizia Ramolino", "1750 – 1836", "莱蒂齐娅，拿破仑之母")
plate("jeune", "b7", (0.50, 0.42, 1.0), (0.50, 0.37, 1.10))
clip("b7|1", "livre", gain=0.6, warm=0.9)
plate("toulon2", "b7|2", (0.50, 0.28, 1.2), (0.50, 0.23, 1.45))
fact("b7|3", "42e sur 58", "examen de sortie, septembre 1785", "58人中第42名", size=92, y=200, hold=8)
plate("jeune", "b8", (0.50, 0.35, 1.22), (0.50, 0.33, 1.42))
clip("b9", "bougie", gain=0.7, warm=0.5)
paper("b9|2", [ink("En Afrique, Cabo Corso en Guinée, château assez fort ;", 1440, 560, 104, 0.1, 2.6), ink("à côté est le Fort royal, défendu par 16 pièces de canon.", 1440, 730, 104, 2.3, 2.6),
               ink("Sainte-Hélène, petite île.", 760, 960, 170, 5.35, 1.7, anchor="l")], (1440, 800, 0.95), (1440, 930, 1.12), sheet="ledger", spot=(0.45, 0.5))
plate("bastille", "b11", (0.50, 0.50, 1.02), (0.46, 0.45, 1.3), air=(0, 0, 0, 0.6))
plate("tuileries", "b11|2", (0.50, 0.52, 1.02), (0.56, 0.55, 1.4), air=(0, 0.4, 0, 0.6))
plate("ajaccio", "b12", (0.30, 0.50, 1.5), (0.48, 0.50, 1.35), warm=0.4)
plate("paoli", "b12|2", (0.50, 0.24, 1.35), (0.50, 0.22, 1.6))
clip("b12|3", "flammes", gain=0.8, warm=0.3)
clip("b13", "vagues", gain=0.6, warm=0.2)
plate("toulon_plan", "b14", (0.50, 0.50, 1.0), (0.55, 0.52, 1.3), warm=0.5)
fact("b14", "Toulon, 1793", "", "土伦，1793年", size=76, y=150, hold=4.0)
plate("toulon2", "b14|2", (0.50, 0.42, 1.0), (0.50, 0.30, 1.2))
plate("toulon_plan", "b15", (0.58, 0.60, 2.0), (0.52, 0.70, 2.6), warm=0.5)
plate("toulon", "b16", (0.50, 0.55, 1.05), (0.50, 0.48, 1.35), air=(0, 0.3, 0, 0.7), rain=0.7, sat=0.8, gain=0.8)
plate("toulon2", "b16|2", (0.50, 0.28, 1.5), (0.50, 0.24, 1.9))
plate("toulon_plan", "b17", (0.62, 0.45, 1.9), (0.72, 0.48, 2.3), sat=0.5, gain=0.65, air=(0, 0.6, 0, 0.8))
plate("robespierre", "b18", (0.50, 0.46, 1.0), (0.50, 0.42, 1.2))
plate("averse", "b18|2", (0.40, 0.50, 1.05), (0.60, 0.52, 1.2), rain=0.6)
plate("vendemiaire2", "b19", (0.50, 0.50, 1.02), (0.45, 0.52, 1.25), warm=0.4)
fact("b19", "13 vendémiaire an IV", "5 octobre 1795", "1795年10月5日", size=68, y=130, hold=4.6)
plate("vendemiaire", "b20", (0.55, 0.58, 1.1), (0.45, 0.60, 1.6), air=(0, 0, 0, 0.9), warm=0.4, dissolve=0.15)
FLASHES.append(("b20", 0.0, 0.55))
plate("josephine", "b21", (0.50, 0.30, 1.0), (0.50, 0.26, 1.25))
plate("josephine2", "b21|2", (0.45, 0.56, 1.0), (0.47, 0.53, 1.3))
quill("b21|2", "Rose", 520, 300, 190, 0.3, 4.2, dur=0.8, scrape=1.2, scrape_dur=0.9, seed=2.0)
quill("b21|2", "Joséphine", 560, 520, 230, 2.1, 2.8, dur=1.4)
clip("b22", "galop", gain=0.6, warm=0.7)
paper("b22|2", [ink("11 mars 1796", 1440, 560, 46, 0.1, 0.1, font="italic", soft=True), ink("Buonaparte", 1440, 720, 260, 0.6, 1.9),
                ink("24 mars 1796", 1440, 940, 46, 3.7, 0.1, font="italic", soft=True), ink("Bonaparte", 1440, 1110, 260, 4.2, 1.6)], (1440, 840, 0.94), (1440, 860, 1.04))

# ---------------------------------------------------------------- Bonaparte
chapter("bonaparte", "Bonaparte", "1796 – 1799", "La victoire racontée", "被讲述的胜利")
table("i1", "italie", shift=-0.6)
plate("arcole", "i5", (0.48, 0.36, 1.0), (0.48, 0.34, 1.25))
plate("arcole2", "i6", (0.50, 0.52, 1.02), (0.50, 0.50, 1.25), warm=0.4, air=(0, 0, 0, 0.5))
plate("arcole3", "i6|1", (0.48, 0.45, 1.1), (0.52, 0.50, 1.4), air=(0, 0, 0, 0.5))
plate("arcole2", "i6|2", (0.42, 0.68, 2.0), (0.44, 0.72, 2.6), warm=0.4, gain=0.8)
shot("black", "i7", shift=-0.35, dissolve=0.6, air=(0, 0, 1.0, 0))
quill("i7", "Muiron", 960, 500, 330, 0.3, 3.4, dur=1.3)
plate("lodi2", "i8", (0.50, 0.42, 1.05), (0.50, 0.36, 1.35))
plate("lodi", "i8|1", (0.50, 0.50, 1.02), (0.45, 0.58, 1.35), air=(0, 0, 0, 0.4))
clip("i9", "nuages", gain=0.55, warm=0.0, dissolve=0.2, speed=1.5)
FLASHES += [("i9|0", 0.7, 0.45), ("i9|0", 0.9, 0.8), ("i9|0", 2.5, 0.4)]
plate("appiani", "i9|1", (0.50, 0.42, 1.25), (0.50, 0.40, 1.5))
plate("venise", "i10", (0.50, 0.55, 1.02), (0.50, 0.50, 1.2), warm=0.4)
plate("venise", "i10|1", (0.40, 0.55, 1.7), (0.60, 0.55, 1.7), warm=0.4)
plate("laocoon", "i10|2", (0.48, 0.28, 1.0), (0.52, 0.42, 1.15), sat=0.6)
plate("chevaux", "i10|2", (0.40, 0.45, 1.05), (0.55, 0.45, 1.2), shift=2.0)
plate("canaletto", "i11", (0.50, 0.52, 1.02), (0.46, 0.48, 1.25))
plate("canaletto", "i11|2", (0.66, 0.60, 2.6), (0.60, 0.58, 2.2), sat=0.55)
plate("lodi2", "e1", (0.48, 0.40, 1.4), (0.54, 0.40, 1.4))
plate("sphinx", "e1|2", (0.50, 0.50, 1.02), (0.36, 0.52, 1.35))
plate("pyramides", "e2", (0.30, 0.55, 1.15), (0.52, 0.55, 1.15), air=(0, 0, 0, 0.35))
plate("conquete", "e2|1", (0.50, 0.50, 1.05), (0.50, 0.42, 1.3))
plate("pyramides", "e3", (0.62, 0.62, 1.8), (0.46, 0.60, 1.8), air=(0, 0, 0, 0.6))
plate("pyramides", "e4", (0.74, 0.33, 2.6), (0.76, 0.31, 3.6), air=(0, 0, 0, 0.3))
plate("sphinx", "e5", (0.28, 0.58, 1.9), (0.30, 0.56, 2.3), dissolve=0.7)
plate("orient", "e6", (0.55, 0.50, 1.05), (0.50, 0.45, 1.4), air=(0, 0.9, 0, 0.6), dissolve=0.2)
FLASHES.append(("e6", -0.1, 0.8))
plate("sphinx", "e7", (0.60, 0.48, 1.4), (0.50, 0.50, 1.2))
plate("caire", "e7|1", (0.55, 0.50, 1.02), (0.45, 0.45, 1.35), air=(0, 0.3, 0, 0.5))
plate("caire", "e7|2", (0.60, 0.35, 2.0), (0.52, 0.42, 2.4), air=(0, 0.5, 0, 0.8))
plate("jaffa_vue", "e8", (0.50, 0.52, 1.02), (0.46, 0.56, 1.25))
clip("e8|2", "plage", gain=0.5, warm=0.5)
plate("jaffa", "e9", (0.50, 0.50, 1.02), (0.50, 0.50, 1.12))
plate("jaffa", "e9|1", (0.50, 0.57, 2.1), (0.52, 0.56, 2.8))
plate("jaffa", "e9|2", (0.30, 0.78, 1.9), (0.62, 0.80, 1.9), shift=0.6)
clip("e10", "horizon", gain=0.6, warm=0.6)
plate("rosette", "e11", (0.50, 0.24, 1.0), (0.50, 0.44, 1.0), sat=0.5, gain=0.8, spot=(0.45, 0.4), candle=0.9)
plate("sieyes", "r1", (0.50, 0.32, 1.0), (0.50, 0.27, 1.25))
name("r1|1", "Emmanuel-Joseph Sieyès", "directeur", "西哀士，督政官")
plate("appiani", "r1|2", (0.50, 0.55, 1.15), (0.50, 0.46, 1.3))
plate("bouchot", "r2", (0.50, 0.55, 1.0), (0.50, 0.50, 1.15))
fact("r2", "19 brumaire an VIII", "Saint-Cloud, 10 novembre 1799", "雾月19日，圣克卢", size=66, y=120, hold=4.2)
plate("bouchot", "r2|1", (0.50, 0.56, 1.7), (0.52, 0.52, 2.2))
quill("r2|2", "Hors la loi !", 960, 330, 210, 0.0, 2.6, dur=0.8)
plate("bouchot", "r2|3", (0.47, 0.585, 2.5), (0.47, 0.585, 3.2))
plate("lucien", "r3", (0.50, 0.32, 1.0), (0.50, 0.26, 1.25))
name("r3", "Lucien Bonaparte", "président des Cinq-Cents, 24 ans", "吕西安·波拿巴，五百人院主席")
plate("bouchot", "r3|3", (0.70, 0.50, 1.6), (0.35, 0.52, 1.6))
plate("consuls", "r4", (0.50, 0.47, 1.14), (0.50, 0.42, 1.28), warm=0.5)
paper("r6", [ink("Oui", 900, 640, 76, 1.5, 0.2, font="italic", soft=True), ink("3 011 007", 1500, 640, 190, 1.8, 1.3, font="didot", seed=5.0, scrape=8.9, scrape_dur=1.4, hole=99),
             ink("Non", 900, 1090, 76, 3.2, 0.2, font="italic", soft=True), ink("1 562", 1500, 1090, 190, 3.5, 1.0, font="didot"),
             ink("environ 1 550 000", 1440, 850, 170, 11.7, 1.6, ink=MADDER)], (1440, 870, 0.92), (1440, 850, 1.08), sheet="ledger")
plate("lucien", "r7|2", (0.50, 0.24, 1.5), (0.50, 0.22, 1.9))

# ---------------------------------------------------------------- Premier consul
chapter("consul", "Bonaparte, P. C.", "1799 – 1804", "Les masses de granit", "花岗岩的基石", size=290)
plate("consuls", "c1", (0.50, 0.40, 1.4), (0.50, 0.34, 1.7), warm=0.5)
clip("c1|2", "alpes", gain=0.8, warm=0.2)
plate("david_alps", "c2", (0.52, 0.40, 1.0), (0.54, 0.30, 1.15))
plate("mulet", "c2|1", (0.48, 0.33, 1.0), (0.47, 0.25, 1.2), air=(0.4, 0, 0, 0))
plate("david_alps", "c3", (0.22, 0.90, 1.8), (0.17, 0.93, 2.9), spot=(0.45, 0.5))
name("c3|1", "BONAPARTE", "HANNIBAL · KAROLVS MAGNVS", "波拿巴 · 汉尼拔 · 查理大帝", shift=0.2, hold=5.5, x=-110, y=90)
plate("marengo", "c4", (0.50, 0.55, 1.02), (0.55, 0.60, 1.3), air=(0, 0, 0, 0.5))
plate("desaix", "c4|1", (0.50, 0.50, 1.02), (0.46, 0.48, 1.35))
plate("marengo", "c4|2", (0.62, 0.62, 1.9), (0.40, 0.62, 1.9), air=(0, 0, 0, 0.5))
plate("gillray", "m1", (0.50, 0.50, 1.02), (0.66, 0.46, 1.5))
plate("cabinet", "m1|2", (0.50, 0.30, 1.0), (0.50, 0.24, 1.2))
fact("m1|2", "1,68 m", "5 pieds 2 pouces du roi", "法制5尺2寸，合1.68米", shift=1.4, x=1440, y=150, size=104, hold=5.5)
plate("cabinet", "m2", (0.52, 0.20, 2.0), (0.52, 0.17, 2.5))
plate("cabinet", "m2|1", (0.26, 0.40, 2.0), (0.24, 0.42, 2.6), candle=0.5)
plate("amiens", "c5", (0.50, 0.50, 1.02), (0.50, 0.46, 1.3))
clip("c5|1", "cimes", gain=0.8, warm=0.2)
plate("conseil", "c6", (0.50, 0.50, 1.02), (0.50, 0.50, 1.2), warm=0.4)
plate("franc", "c6|2", (0.27, 0.50, 1.15), (0.30, 0.50, 1.4), sat=0.15, warm=0.5, candle=0.7, spot=(0.5, 0.5))
plate("code", "c6|3", (0.50, 0.36, 1.0), (0.50, 0.50, 1.1), warm=0.2)
plate("lycee", "c6|4", (0.45, 0.50, 1.25), (0.50, 0.46, 1.05), warm=0.2)
plate("concordat", "c7", (0.50, 0.45, 1.0), (0.50, 0.38, 1.25))
plate("mauzaisse", "c8", (0.50, 0.50, 1.02), (0.44, 0.42, 1.35))
plate("code", "c9", (0.50, 0.28, 1.1), (0.50, 0.52, 1.25), warm=0.2, spot=(0.5, 0.5))
plate("code213", "c10", (0.50, 0.30, 1.0), (0.50, 0.45, 1.0), warm=0.1)
paper("c11", [ink("Art. 213", 1440, 590, 70, -9, 0.1, font="didot"), ink("Le mari doit protection à sa femme,", 1440, 790, 98, 0.15, 1.6, font="didot"),
              ink("la femme obéissance à son mari.", 1440, 960, 98, 2.05, 1.5, font="didot")], (1440, 820, 1.0), (1440, 840, 1.08), shift=-0.1)
plate("averse", "c12", (0.36, 0.45, 2.3), (0.42, 0.44, 2.6))
plate("code213", "c12|2", (0.50, 0.60, 1.4), (0.50, 0.42, 1.5), warm=0.1)
fact("c12|2", "1965", "", "", size=150, y=220, x=-160, shift=0.4, hold=4.5)
shot("black", "s1", shift=-0.4, dissolve=0.8, air=(0, 0, 0.6, 0))
plate("belley", "s2", (0.55, 0.30, 1.0), (0.57, 0.22, 1.2))
name("s2|1", "Jean-Baptiste Belley", "député de Saint-Domingue à la Convention", "贝莱，圣多明各驻国民公会议员")
plate("toussaint", "s2|2", (0.46, 0.42, 1.0), (0.44, 0.28, 1.4))
name("s2|2", "Toussaint Louverture", "1743 – 1803", "杜桑·卢维杜尔")
plate("cap", "s3", (0.50, 0.55, 1.02), (0.55, 0.50, 1.3), warm=0.4, air=(0, 0, 0, 0.5))
plate("crete", "s3|1", (0.50, 0.50, 1.02), (0.50, 0.50, 1.3), warm=0.3, air=(0, 0, 0, 0.5))
paper("s3|2", [ink("Loi du 30 floréal an X", 1440, 560, 76, 0.2, 0.1, font="didot", soft=True), ink("L'esclavage sera maintenu", 1440, 800, 130, 1.0, 1.7, font="didot"),
               ink("conformément aux lois et règlements antérieurs à 1789.", 1440, 960, 66, 2.6, 1.8, font="didot")], (1440, 800, 1.0), (1440, 820, 1.09))
paper("s4", [ink("Arrêté du 27 messidor an X", 1440, 480, 96, 0.2, 1.3), ink("La colonie de la Guadeloupe et dépendances sera régie,", 1440, 690, 100, 1.5, 1.7),
             ink("à l'instar de la Martinique, de Sainte-Lucie, de Tabago", 1440, 830, 100, 3.1, 1.6), ink("et des colonies orientales, par les mêmes lois", 1440, 970, 100, 4.6, 1.4),
             ink("qui y étaient en vigueur en 1789.", 1440, 1110, 100, 5.9, 1.2)], (1440, 780, 0.96), (1440, 840, 1.12))
plate("matouba", "s5", (0.50, 0.50, 1.02), (0.50, 0.46, 1.25), warm=0.5)
name("s5", "Louis Delgrès", "Basse-Terre, mai 1802", "路易·德尔格雷斯，1802年5月")
clip("s5|2", "flammes", shift=-0.2, gain=0.8, warm=0.2, **{"from": 9})
FLASHES.append(("s5|2", 3.2, 1.0))
shot("black", "s6", shift=-0.2, dissolve=0.5, air=(0, 1.0, 0, 0.3))
plate("joux", "s7", (0.50, 0.50, 1.02), (0.46, 0.45, 1.3), sat=0.5, gain=0.8, air=(0.5, 0, 0, 0))
plate("cellule", "s7|1", (0.50, 0.38, 1.0), (0.50, 0.34, 1.15), sat=0.6, gain=0.75, shift=0.4)
plate("palmiers", "s8", (0.50, 0.50, 1.02), (0.48, 0.48, 1.35), air=(0, 0, 0, 0.5))
paper("s8|1", [ink("Saint-Domingue", 1440, 700, 190, -9, 0.1, scrape=0.5, scrape_dur=1.4, seed=8.0), ink("Haïti", 1440, 960, 330, 3.3, 1.1)], (1440, 830, 0.98), (1440, 850, 1.07))
plate("biard", "s9", (0.50, 0.50, 1.02), (0.56, 0.50, 1.3))
plate("nicaise", "d1", (0.50, 0.50, 1.02), (0.50, 0.50, 1.25), warm=0.3, air=(0, 0.5, 0, 0.7))
FLASHES.append(("d1|1", 1.2, 0.7))
plate("appiani", "d1|2", (0.50, 0.40, 1.5), (0.50, 0.39, 1.8), gain=0.75)
plate("enghien", "d2", (0.50, 0.45, 1.0), (0.50, 0.42, 1.2))
name("d2", "Louis-Antoine, duc d'Enghien", "1772 – 1804", "昂吉安公爵")
plate("execution", "d2|1", (0.50, 0.32, 1.0), (0.46, 0.30, 1.2), warm=0.3, gain=0.75)
plate("vincennes", "d2|2", (0.50, 0.52, 1.14), (0.62, 0.55, 1.5), warm=0.3, gain=0.7)
paper("d3", [ink("21 mars 1804", 1440, 460, 130, 0.2, 1.2, font="didot"), ink("Le Code civil", 960, 760, 88, 2.6, 1.0, font="didot"), ink("Le fossé de Vincennes", 1900, 760, 88, 6.6, 1.3, font="didot"),
             ink("Bonaparte", 1440, 1060, 260, 9.6, 1.5)], (1440, 780, 0.84), (1440, 800, 0.92))
plate("rouget", "x1", (0.50, 0.50, 1.02), (0.46, 0.48, 1.4))

# ---------------------------------------------------------------- Napoléon
chapter("napoleon", "Napoléon", "1804 – 1807", "Le sommet", "巅峰")
plate("beethoven", "x2", (0.54, 0.24, 1.6), (0.55, 0.21, 2.1), candle=0.5)
plate("sacre", "x3", (0.50, 0.52, 1.0), (0.56, 0.62, 1.5))
plate("sacre", "x3|2", (0.60, 0.66, 2.2), (0.57, 0.62, 3.0))
plate("sacre", "x4", (0.55, 0.60, 2.6), (0.50, 0.50, 1.05))
plate("sacre", "x4|1", (0.50, 0.40, 2.4), (0.455, 0.552, 6.0))
plate("sacre", "x4|3", (0.455, 0.552, 6.0), (0.50, 0.50, 1.6), shift=0.4)
wall("m3", [("murat", -900, 26, 600, {"crop": (0.10, 0.02, 0.90, 0.62)}), ("ney", -300, 26, 600), ("massena", 300, 26, 600), ("bernadotte", 900, 26, 600, {"crop": (0.12, 0.02, 0.88, 0.58)})], (-620, 0, 1.12), (420, 0, 1.02), spot=(0.5, 0.42))
name("m3", "Murat · Ney · Masséna · Bernadotte", "quatre des dix-huit maréchaux de 1804", "1804年十八位元帅中的四位", hold=16, x=0, y=16, size=40)
plate("boulogne", "n1", (0.50, 0.50, 1.02), (0.40, 0.50, 1.3))
plate("trafalgar", "n1|2", (0.50, 0.52, 1.02), (0.45, 0.50, 1.25), air=(0, 0, 0, 0.5))
plate("turner", "n1|3", (0.50, 0.50, 1.1), (0.46, 0.62, 1.5), air=(0, 0.3, 0, 0.6))
plate("boulogne", "n2", (0.40, 0.50, 1.4), (0.62, 0.52, 1.4))
clip("n2|1", "galop", gain=0.6, warm=0.6, **{"from": 3})
plate("ulm", "n2|2", (0.50, 0.50, 1.02), (0.62, 0.52, 1.3))
table("a1", "austerlitz", shift=-0.6, dissolve=0.9)
plate("austerlitz", "a7|1", (0.60, 0.52, 1.02), (0.46, 0.50, 1.35), air=(0, 0, 0, 0.5))
paper("a8", [ink("30e Bulletin de la Grande Armée", 1440, 580, 84, -9, 0.1, font="didot"), ink("20 000 noyés", 1440, 860, 210, 2.5, 1.2, font="didot", scrape=5.0, scrape_dur=1.3, seed=3.3)],
      (1440, 780, 1.0), (1440, 810, 1.07), dissolve=0.4)
table("a8|2", "austerlitz", shift=0.2, dissolve=0.6)
plate("iena", "k1", (0.50, 0.50, 1.02), (0.45, 0.42, 1.3), air=(0, 0, 0, 0.4))
plate("iena", "k1|3", (0.40, 0.36, 1.8), (0.44, 0.34, 2.2))
plate("hegel", "k2", (0.50, 0.48, 1.0), (0.50, 0.46, 1.15))
name("k3", "G. W. F. Hegel", "lettre du 13 octobre 1806", "黑格尔，1806年10月13日的信", shift=-0.2, hold=2.0)
plate("berlin", "k4", (0.50, 0.50, 1.02), (0.42, 0.55, 1.35))
table("k4|1", "empire", shift=-0.4, dissolve=0.7)
plate("eylau", "k5", (0.50, 0.55, 1.02), (0.60, 0.45, 1.3), air=(0.8, 0, 0, 0))
plate("eylau", "k5|2", (0.75, 0.35, 2.4), (0.35, 0.32, 2.4), air=(1.0, 0, 0, 0.3))
plate("eylau", "k6", (0.25, 0.80, 1.9), (0.48, 0.84, 1.9), air=(0.8, 0, 0, 0))
plate("ney", "k6|2", (0.50, 0.30, 1.0), (0.50, 0.25, 1.2), air=(0.5, 0, 0, 0))
plate("eylau", "k7", (0.50, 0.52, 2.0), (0.50, 0.50, 2.6), air=(0.6, 0, 0, 0))
plate("eylau", "k7|1", (0.50, 0.80, 2.0), (0.46, 0.92, 2.7), air=(0.6, 0, 0, 0))
plate("friedland", "k8", (0.56, 0.50, 1.02), (0.48, 0.45, 1.3))
plate("tilsit", "k8|1", (0.50, 0.50, 1.02), (0.50, 0.48, 1.5), warm=0.3)
table("k9", "empire", dissolve=0.7)
plate("culte", "k12", (0.50, 0.55, 1.1), (0.50, 0.58, 1.6), warm=0.6, gain=0.75)
paper("k12|2", [ink("Décret du 17 mars 1808", 1440, 720, 100, 0.2, 1.3, font="didot"), ink("le décret infâme", 1440, 980, 210, 3.4, 1.7, ink=MADDER)], (1440, 840, 1.0), (1440, 850, 1.07))

# ---------------------------------------------------------------- Napol.
chapter("napol", "Napol.", "1808 – 1812", "L'usure", "耗损")
paper("o1", [ink("Napoléon", 1440, 480, 250, 2.6, 1.4), ink("Napol.", 1440, 760, 230, 4.35, 0.9), ink("Nap.", 1440, 1020, 210, 5.4, 0.7), ink("Np", 1440, 1270, 190, 6.3, 0.5)],
      (1440, 840, 0.84), (1440, 880, 0.90))
plate("cabinet", "o1|2", (0.24, 0.41, 2.2), (0.23, 0.42, 2.6))
fact("o1|2", "40 497", "lettres publiées par la Fondation Napoléon, 2004 – 2018", "已出版的书信", size=110, x=110, y=200, shift=0.9, hold=5.4)
plate("vendome", "m5", (0.50, 0.62, 1.1), (0.50, 0.40, 1.2), warm=0.3)
plate("arc", "m5|2", (0.50, 0.52, 1.02), (0.50, 0.46, 1.25), warm=0.3)
wall("o2", [("saint", 0, -20, 760)], (0, 120, 1.0), (0, -60, 1.18))
paper("o2|3", [ink("Catéchisme de l'Empire, 1806", 1440, 500, 70, -9, 0.1, font="didot"), ink("l'amour", 1440, 720, 130, 1.8, 0.7), ink("l'obéissance", 1440, 880, 130, 2.7, 0.8), ink("l'impôt", 1440, 1040, 130, 3.8, 0.6),
               ink("le service militaire", 1440, 1200, 130, 4.7, 1.0)], (1440, 850, 0.92), (1440, 870, 0.99))
plate("moniteur", "o3", (0.50, 0.20, 1.0), (0.50, 0.42, 1.15), warm=0.3)
plate("moniteur", "o3|2", (0.50, 0.60, 1.8), (0.50, 0.75, 2.0), warm=0.3, gain=0.7)
plate("stael", "o3|3", (0.50, 0.32, 1.0), (0.50, 0.26, 1.25))
name("o3|3", "Germaine de Staël", "« De l'Allemagne », 1810", "斯塔尔夫人，《论德意志》")
clip("o3|4", "livre_feu", gain=0.9, warm=0.2)
plate("carte", "sp1", (0.12, 0.86, 3.4), (0.16, 0.80, 2.6), push=(0, 0, 0), candle=0.5)
plate("joseph", "sp1|1", (0.50, 0.33, 1.15), (0.50, 0.29, 1.45))
name("sp1|2", "Joseph Bonaparte", "roi d'Espagne, 1808 – 1813", "约瑟夫·波拿巴，西班牙国王")
plate("dos", "sp2", (0.50, 0.50, 1.02), (0.45, 0.45, 1.5))
plate("tres", "sp2|1", (0.50, 0.52, 1.02), (0.46, 0.56, 1.25), candle=0.2)
plate("tres", "sp2|2", (0.30, 0.50, 2.6), (0.298, 0.47, 3.6), candle=0.2)
plate("tres", "sp2|3", (0.66, 0.56, 2.2), (0.78, 0.54, 2.4), candle=0.2)
plate("saragosse", "sp3", (0.50, 0.50, 1.0), (0.50, 0.42, 1.25), air=(0, 0.3, 0, 0.7))
plate("saragosse", "sp3|2", (0.50, 0.70, 1.5), (0.42, 0.60, 1.8), air=(0, 0.3, 0, 0.8))
plate("razon", "sp4", (0.50, 0.50, 1.05), (0.44, 0.50, 1.4), warm=0.3)
plate("estragos", "sp4|1", (0.49, 0.44, 1.75), (0.49, 0.50, 2.1), warm=0.3)
plate("yolovi", "sp5", (0.50, 0.50, 1.02), (0.46, 0.52, 1.35), warm=0.3)
plate("yolovi", "sp6|1", (0.30, 0.36, 2.0), (0.26, 0.33, 2.8), warm=0.3)
plate("wagram", "w1", (0.50, 0.50, 1.02), (0.50, 0.40, 1.3), air=(0, 0, 0, 0.5))
plate("wagram", "w1|2", (0.47, 0.27, 2.0), (0.47, 0.25, 2.7), air=(0, 0, 0, 0.7))
plate("pie", "w2", (0.50, 0.44, 1.0), (0.50, 0.42, 1.25), gain=0.85)
name("w2|1", "Pie VII", "enlevé dans la nuit du 5 au 6 juillet 1809", "庇护七世，1809年7月5日夜被劫走", shift=-1.0)
plate("divorce", "w3", (0.50, 0.50, 1.02), (0.46, 0.46, 1.35))
plate("marie_louise", "w3|1", (0.50, 0.30, 1.0), (0.50, 0.26, 1.2))
plate("roi", "w3|2", (0.50, 0.45, 1.0), (0.50, 0.38, 1.25))
quill("w3|3", "roi de Rome", 960, 760, 190, 2.6, 3.4, dur=1.3)
plate("conscrits", "m4", (0.50, 0.50, 1.02), (0.36, 0.60, 1.35))
plate("conscrits", "m4|2", (0.62, 0.66, 2.1), (0.36, 0.68, 2.1))
plate("niemen", "ru1", (0.50, 0.50, 1.05), (0.50, 0.50, 1.25), warm=0.5, gain=0.8)
plate("niemen", "ru1|2", (0.36, 0.62, 2.0), (0.64, 0.62, 2.0), warm=0.5, gain=0.8)
plate("minard", "ru2", (0.28, 0.45, 1.5), (0.62, 0.40, 1.3), candle=0.7, warm=0.6, gain=0.82)
table("ru3", "russie", dissolve=0.7)
plate("borodino", "ru6", (0.50, 0.52, 1.02), (0.45, 0.60, 1.4), air=(0, 0, 0, 0.6))
plate("borodino", "ru6|2", (0.35, 0.70, 2.1), (0.62, 0.72, 2.1), air=(0, 0.2, 0, 0.7))
table("ru7", "russie", dissolve=0.5)
plate("moscou2", "ru7|1", (0.50, 0.50, 1.02), (0.46, 0.46, 1.3), air=(0, 1.0, 0, 0.6), shift=0.6)
plate("moscou", "ru7|2", (0.50, 0.50, 1.65), (0.54, 0.47, 2.0), air=(0, 0.9, 0, 0.6), warm=0.5)
table("ru8", "russie", dissolve=0.6, air=(0.9, 0, 0, 0), air_from=3.2)
plate("berezina2", "ru9", (0.50, 0.50, 1.02), (0.48, 0.58, 1.4), air=(0.8, 0, 0, 0.2))
plate("berezina2", "ru9|1", (0.62, 0.72, 2.2), (0.30, 0.72, 2.2), air=(0.8, 0, 0, 0))
table("ru9|2", "russie", shift=-0.4, dissolve=0.6, air=(0.9, 0, 0, 0))
shot("black", "ru9>", shift=-0.05, dissolve=0.5, air=(1.0, 0, 0, 0))
table("ru10", "russie", shift=0.15, dissolve=0.7, air=(0.9, 0, 0, 0))
plate("asmiany", "ru11", (0.50, 0.50, 1.05), (0.50, 0.50, 1.3), air=(0.8, 0, 0, 0), dissolve=0.8)
paper("ru12", [ink("29e Bulletin, 3 décembre 1812", 1440, 600, 66, -9, 0.1, font="didot"), ink("La santé de Sa Majesté", 1440, 830, 140, 0.1, 1.2, font="didot"),
               ink("n'a jamais été meilleure.", 1440, 1010, 140, 1.4, 1.2, font="didot")], (1440, 830, 0.98), (1440, 840, 1.06), shift=-0.15)
plate("northen", "ru13", (0.50, 0.50, 1.05), (0.50, 0.62, 1.3), air=(0.8, 0, 0, 0), gain=0.8)
plate("bivouac", "ru13|2", (0.50, 0.55, 1.05), (0.46, 0.60, 1.4), air=(0.8, 0, 0, 0), gain=0.9)
shot("black", "ru13|3", shift=-0.2, dissolve=1.0, air=(0.7, 0, 0, 0))

# ---------------------------------------------------------------- Np
chapter("n", "Np", "1813 – 1815", "La chute", "坠落", size=360)
plate("conscrits", "l1", (0.40, 0.62, 2.6), (0.52, 0.62, 2.6))
plate("leipzig", "l2", (0.50, 0.50, 1.02), (0.42, 0.55, 1.35), air=(0, 0, 0, 0.6))
plate("leipzig", "l2|2", (0.70, 0.62, 2.1), (0.42, 0.62, 2.1), air=(0, 0.2, 0, 0.7))
clip("l3", "galop", gain=0.5, warm=0.3)
plate("campagne", "l3|2", (0.56, 0.50, 1.02), (0.45, 0.48, 1.4), air=(0.35, 0, 0, 0))
plate("clichy", "l3|3", (0.50, 0.50, 1.02), (0.50, 0.52, 1.25), air=(0, 0, 0, 0.5))
plate("fontainebleau", "l4", (0.50, 0.42, 1.0), (0.50, 0.28, 1.2))
plate("fontainebleau", "l4|1", (0.50, 0.30, 1.6), (0.50, 0.28, 2.1), gain=0.75)
plate("adieux", "l5", (0.50, 0.52, 1.02), (0.46, 0.50, 1.5))
plate("elbe", "l6", (0.35, 0.50, 1.05), (0.65, 0.50, 1.05), warm=0.2)
plate("elbe2", "l6|2", (0.50, 0.50, 1.02), (0.50, 0.48, 1.2), warm=0.2)
table("l7", "retour", dissolve=0.7)
plate("laffrey", "l8", (0.50, 0.50, 1.02), (0.50, 0.50, 1.35), warm=0.3)
plate("laffrey", "l9", (0.52, 0.46, 1.9), (0.52, 0.44, 2.5), warm=0.3)
table("l10", "retour", dissolve=0.5)
paper("l11", [ink("L'anthropophage est sorti de son repaire.", 1440, 520, 84, 1.5, 1.6, font="didot", scrape=11.5, scrape_dur=1.5, seed=1.0),
              ink("Le tyran a traversé Lyon.", 1440, 760, 84, 4.6, 1.3, font="didot", scrape=11.9, scrape_dur=1.4, seed=2.0),
              ink("Sa Majesté a fait son entrée aux Tuileries.", 1440, 1000, 84, 7.2, 1.7, font="didot", scrape=12.3, scrape_dur=1.5, seed=3.0)], (1440, 770, 0.94), (1440, 780, 1.04))
plate("vienne", "l12", (0.50, 0.55, 1.02), (0.50, 0.50, 1.3), warm=0.3)
quill("l12|1", "Hors la loi !", 960, 330, 210, 0.1, 3.0, dur=0.9)
table("wa1", "waterloo", shift=-0.5, dissolve=0.9)
clip("wa2", "pluie", gain=0.8, warm=0.1, dissolve=0.6)
table("wa2|1", "waterloo", shift=-0.3, dissolve=0.6)
plate("scotland", "wa3|3", (0.50, 0.50, 1.02), (0.45, 0.48, 1.3), air=(0, 0, 0, 0.4), shift=0.5)
table("wa4", "waterloo", dissolve=0.5)
plate("carres", "wa4|3", (0.50, 0.52, 1.02), (0.46, 0.55, 1.35), air=(0, 0, 0, 0.5), shift=-0.4)
table("wa5", "waterloo", dissolve=0.5)
plate("andrieux", "wa6", (0.50, 0.50, 1.02), (0.44, 0.52, 1.35), air=(0, 0.3, 0, 0.7))
plate("cambronne", "wa6|1", (0.50, 0.36, 1.0), (0.50, 0.32, 1.2), warm=0.4)
plate("turner_waterloo", "wa7", (0.50, 0.55, 1.02), (0.45, 0.68, 1.4), air=(0, 0.2, 0, 0.4))
plate("lion", "wa7|2", (0.50, 0.55, 1.02), (0.50, 0.50, 1.2), sat=0.7, gain=0.85)
plate("turner_waterloo", "wa8", (0.40, 0.82, 2.0), (0.62, 0.82, 2.0), gain=0.8)
clip("wa8|2", "sucre", gain=0.7, warm=0.3)
plate("cuirasse", "wa9", (0.50, 0.50, 1.0), (0.50, 0.44, 1.15), dissolve=0.9)
plate("cuirasse", "wa9|1", (0.50, 0.46, 1.4), (0.42, 0.42, 3.0))
name("wa9|2", "Antoine Fauveau", "2e régiment de carabiniers, 23 ans", "安托万·福沃，卡宾枪骑兵第二团，23岁", shift=0.1, hold=5.6)

# ---------------------------------------------------------------- General Buonaparte
chapter("general", "General Buonaparte", "1815 – 1821", "Petite île", "小岛", size=250)
plate("orchardson", "h1", (0.50, 0.50, 1.02), (0.38, 0.50, 1.35))
clip("h1|2", "vagues", gain=0.6, warm=0.3, **{"from": 12})
paper("h2", [ink("Sainte-Hélène, petite île.", 760, 960, 170, -9, 0.1, anchor="l")], (1440, 930, 1.12), (1440, 950, 1.20), sheet="ledger", spot=(0.45, 0.5))
plate("sandy", "h3", (0.50, 0.52, 1.02), (0.50, 0.48, 1.2), sat=0.6, gain=0.8)
plate("bellerophon", "h3|1", (0.50, 0.50, 1.02), (0.50, 0.46, 1.3), warm=0.3)
plate("barn", "h4", (0.32, 0.50, 1.05), (0.62, 0.50, 1.05), sat=0.5, gain=0.75)
quill("h4|1", "le colonel Muiron", 960, 380, 230, 0.8, 4.6, dur=1.5)
plate("longwood", "h5", (0.50, 0.50, 1.02), (0.50, 0.50, 1.2), sat=0.6, gain=0.8, rain=0.5)
plate("lowe", "h5|1", (0.50, 0.40, 1.0), (0.50, 0.36, 1.2), warm=0.4)
name("h5|1", "Sir Hudson Lowe", "gouverneur de Sainte-Hélène", "赫德森·洛，圣赫勒拿总督")
clip("h5|2", "bougie", gain=0.7, warm=0.5, **{"from": 4})
plate("cabinet", "h6", (0.56, 0.22, 1.5), (0.54, 0.18, 1.8), sat=0.7, gain=0.8)
clip("h6|2", "livre", gain=0.65, warm=0.9, speed=0.85, **{"from": 2})
plate("mort", "h7", (0.50, 0.52, 1.02), (0.46, 0.55, 1.4), warm=0.4, candle=0.5)
plate("mort", "h7|2", (0.46, 0.55, 1.9), (0.44, 0.54, 2.6), warm=0.4, candle=0.6)
plate("masque", "h8", (0.50, 0.50, 1.02), (0.46, 0.46, 1.3), sat=0.5, candle=0.8, spot=(0.45, 0.45))
plate("carlo", "h8|3", (0.52, 0.30, 1.0), (0.52, 0.27, 1.15), gain=0.7)
plate("tombe", "h9", (0.50, 0.50, 1.02), (0.50, 0.55, 1.2), sat=0.75, gain=0.85)
paper("h9|1", [ink("Napoléon", 1440, 780, 260, 3.2, 1.4, font="didot"), ink("Napoleon Bonaparte", 1440, 1030, 150, 6.4, 1.5, font="didot")], (1440, 880, 1.0), (1440, 890, 1.05), sheet="stone", cold=0.6, shift=-0.1)
paper("h10", [], (1440, 890, 1.05), (1440, 900, 1.12), sheet="stone", cold=0.6, shift=0.0, dissolve=1.8)

# ---------------------------------------------------------------- le nom seul
chapter("nom", "Napoléon", "1821 – 2021", "Le nom seul", "只剩名字", pen=dict(alpha=0.45, ink=GREY))
plate("masque", "g1", (0.50, 0.46, 1.4), (0.52, 0.44, 1.7), sat=0.4, candle=0.8)
plate("chateaubriand", "g2", (0.50, 0.32, 1.0), (0.50, 0.26, 1.2))
wall("g2|1", [("epinal", 0, -20, 720)], (-160, 0, 1.0), (180, 0, 1.12), dissolve=0.6)
plate("epinal", "g2|2", (0.50, 0.50, 1.05), (0.50, 0.45, 1.4))
plate("cendres", "g3", (0.50, 0.50, 1.02), (0.50, 0.50, 1.25), air=(0.5, 0, 0, 0), warm=0.3)
plate("invalides", "g3|2", (0.50, 0.55, 1.02), (0.50, 0.50, 1.25), candle=0.4)
plate("neveu", "g4", (0.50, 0.30, 1.0), (0.50, 0.24, 1.2))
name("g4|2", "Louis-Napoléon Bonaparte", "élu président le 10 décembre 1848", "路易-拿破仑，1848年12月10日当选总统")
plate("epinal", "g4|3", (0.45, 0.40, 1.6), (0.52, 0.42, 2.1))
plate("carte", "g5", (0.42, 0.50, 1.7), (0.46, 0.46, 2.3), push=(0, 0, 0), candle=0.5)
plate("carte", "g5|2", (0.44, 0.62, 2.6), (0.47, 0.72, 2.6), push=(0, 0, 0), candle=0.5)
plate("cabildo", "g6", (0.50, 0.50, 1.02), (0.50, 0.44, 1.2), warm=0.2)
plate("traite", "g6|2", (0.50, 0.45, 1.0), (0.50, 0.38, 1.2), warm=0.2)
plate("code", "g7", (0.50, 0.30, 1.3), (0.50, 0.40, 1.5), warm=0.3)
plate("mauzaisse", "g7|2", (0.40, 0.34, 2.0), (0.42, 0.32, 2.5))
plate("plaque", "g8", (0.50, 0.50, 1.02), (0.50, 0.46, 1.2))
plate("betteraves", "g8|2", (0.50, 0.50, 1.02), (0.50, 0.52, 1.2), warm=0.2)
plate("lycee", "g8|3", (0.50, 0.50, 1.02), (0.50, 0.46, 1.2), warm=0.2)
table("g9", "trois_mille", shift=-0.4, dissolve=0.9)
plate("sacre", "g13", (0.56, 0.60, 1.5), (0.54, 0.58, 1.9), dissolve=0.9)
plate("ingres", "g13|2", (0.5, 0.30, 1.0), (0.5, 0.24, 1.25))
plate("belley", "g13|3", (0.56, 0.22, 1.2), (0.57, 0.18, 1.5))
plate("invalides", "g14", (0.50, 0.55, 1.3), (0.50, 0.50, 1.0), candle=0.4)
plate("cellule", "g14|2", (0.50, 0.38, 1.05), (0.50, 0.35, 1.2), sat=0.6, gain=0.75)

# ---------------------------------------------------------------- la page, de nouveau
DIPS.append(("#fin", 0.2))
plate("eroica", "#fin", (0.60, 0.47, 1.25), (0.62, 0.47, 1.5), shift=0.2, candle=0.8, spot=(0.55, 0.5), dissolve=0)
paper("z2", [ink("Sinfonia Eroica", 1440, 620, 210, 2.2, 1.6, font="didot"), ink("composta per festeggiare", 1440, 860, 104, 8.0, 1.2, font="italic"),
             ink("il sovvenire di un grand'uomo", 1440, 1010, 104, 9.4, 1.6, font="italic")], (1440, 800, 0.96), (1440, 820, 1.06))
plate("berlin", "z4|2", (0.45, 0.55, 1.5), (0.42, 0.50, 1.8), shift=-0.4)
plate("eroica", "z5", (0.70, 0.49, 1.9), (0.74, 0.49, 2.2), candle=0.75, spot=(0.55, 0.5))
plate("tombe", "z5", (0.50, 0.64, 2.0), (0.50, 0.66, 2.4), shift=2.6, sat=0.5, gain=0.8, dissolve=0.8)
plate("eroica", "z6", (0.74, 0.49, 2.2), (0.765, 0.50, 4.6), candle=0.75, spot=(0.5, 0.5), dissolve=0.8)
plate("cuirasse", "z7", (0.42, 0.42, 2.6), (0.41, 0.42, 3.6), dissolve=1.2, shift=-0.2)
plate("eroica", "z7|1", (0.765, 0.50, 4.4), (0.50, 0.50, 1.0), candle=0.7, spot=(0.5, 0.5), dissolve=1.2)
shot("black", "end", shift=-0.9, dissolve=1.2, air=(0, 0, 0.8, 0))
quill("end", "Uio & Claude", 960, 470, 230, 0.2, 17, dur=1.8)


def arrange():
    from timeline import FPS, TOTAL, when

    shots = []
    for s in SHOTS:
        t = when(s["at"].replace("|0", ""), s["shift"])
        shots.append({**s, "t0": round(max(0, t) * FPS) / FPS})
    shots[0]["t0"] = 0.0
    for s, after in zip(shots, shots[1:] + [{"t0": TOTAL}]):
        s["t1"] = after["t0"]
        assert s["t1"] - s["t0"] > 1.1, (s["at"], s["src"], round(s["t1"] - s["t0"], 2))
    marks = []
    for m in MARKS:
        a = when(m["at"], m["shift"])
        b = min(TOTAL, a + m["hold"], next((s["t1"] for s in shots if s["t1"] > a + 0.9), TOTAL) + 0.1)
        marks.append({**m, "t0": a, "t1": b})
    return shots, marks, [when(*d) for d in DIPS], [(when(f[0].replace("|0", ""), f[1]), f[2]) for f in FLASHES]


SHOT_LIST, MARK_LIST, DIP_LIST, FLASH_LIST = arrange()

if __name__ == "__main__":
    for s in SHOT_LIST:
        print(f"{s['t0']:8.2f} {s['t1'] - s['t0']:5.1f}  {s['kind']:6} {s['src'] or ''}")
