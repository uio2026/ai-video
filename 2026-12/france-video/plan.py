"""The film in running order: every shot, sign and spoken line.

shot()  a picture that starts just before the next spoken line (shift moves it, in seconds)
sign()  an enamel plaque that appears with the next spoken line
say()   one caption in English and Chinese, then a pause
"""

SHOTS, SIGNS, LINES, CHAPTERS = [], [], [], []


def chapter(name, hush=False):
    """hush gives the picture one bar of music before the voice returns."""
    CHAPTERS.append((len(LINES), name, hush))


def shot(kind, src="", shift=-0.25, **view):
    SHOTS.append({"line": len(LINES), "kind": kind, "src": src, "shift": shift, **view})


def sign(top, main, zh, shift=0.15, hold=4.2, **look):
    SIGNS.append(
        {"line": len(LINES), "top": top, "main": main, "zh": zh, "shift": shift, "hold": hold, **look}
    )


def say(en, zh, gap=0.42):
    LINES.append((en, zh, gap))


def photo(src, a, b, push=(0.0, 0.0, 0.0), shift=-0.25, **kw):
    """a and b are (centre x, centre y, zoom). push moves the camera through the depth map."""
    shot("photo", src, shift, a=a, b=b, push=push, **kw)


def clip(src, at, shift=-0.25, **kw):
    shot("clip", src, shift, at=at, **kw)


def route(shift=-0.25, **kw):
    shot("map", "", shift, **kw)


WARM = dict(warm=0.055, sat=1.32, gain=1.03)

# ------------------------------------------------------------------ opening
chapter("open")
photo("maisonrose", (0.50, 0.50, 1.04), (0.50, 0.52, 1.14), (0.010, 0, 0.05), shift=-1.6)
say("Breakfast in Paris.", "在巴黎吃早餐，", 0.75)
clip("v_menton", 3.0, gain=1.22, warm=0.03)
say("A late lunch by the Mediterranean.", "到地中海边吃一顿晚些的午餐。", 0.7)
photo("viaduct", (0.46, 0.52, 1.03), (0.54, 0.50, 1.15), (0.020, 0, 0.05))
say("In France, that's a single train ride.", "在法国，这只是一趟火车的距离。", 0.8)
clip("v_seine", 7.0, **WARM)
say("So here's a first trip built around the railway:", "所以，这条初游路线就沿着铁路展开：", 0.3)
say("twelve days, five stops, and no car to park.", "十二天，五站，不必操心停车。", 5.0)

sign("PARIS – NICE BY TRAIN", "TWELVE DAYS IN FRANCE", "法国十二日", title=True, shift=-4.75, hold=4.3)
# ------------------------------------------------------------------ the route
chapter("route")
route(view="overview", a=0.0, b=1.0, labels=True)
say("Start in Paris, then ride east to Strasbourg.", "从巴黎出发，先向东到斯特拉斯堡。", 0.35)
say("Turn south for Lyon, and follow the Rhône to Avignon.", "再南下里昂，沿罗讷河前往阿维尼翁。", 0.35)
say("Then finish by the sea, in Nice.", "最后在海边的尼斯收尾。", 1.1)

chapter("prepare")
photo("senanque", (0.50, 0.44, 1.04), (0.50, 0.43, 1.14), (0.0, 0.012, 0.07))
sign("WHEN TO GO", "MAY · JUNE · SEPTEMBER", "五月 · 六月 · 九月", side="right")
say("Go in May, June or September, if you can.", "如果可以，选五月、六月或九月。", 0.35)
say("The days are long, and the August crowds aren't there.", "白天很长，又避开了八月的人潮。", 0.6)
clip("v_tgv", 6.1, sound=0.5)
sign("TGV TICKETS", "BOOK EARLY", "高铁票尽早预订", side="right")
say("Book your fast trains early.", "高速列车要早订。", 0.35)
say("Seats open up to six months ahead, and cheap ones go first.", "车票最早提前六个月开售，低价票最先卖完。", 0.6)
clip("v_menton2", 2.0, gain=1.08)
sign("AT THE BORDER", "PHOTO + FINGERPRINTS", "拍照并采集指纹")
say("And check the entry rules for your passport.", "另外，查清自己护照适用的入境规定。", 0.35)
say("Most non-EU visitors now give a photo and fingerprints on arrival.", "如今多数非欧盟游客入境时要拍照并录指纹。", 1.3)

# ------------------------------------------------------------------ Paris
chapter("paris", hush=True)
clip("v_eiffel", 6.32, warm=0.05, sat=1.28, gain=1.04)
sign("DAYS 1 – 4", "PARIS", "巴黎", city=True, shift=-1.2, hold=5.2)
say("Give Paris four days.", "给巴黎留四天。", 0.9)
photo("notredame", (0.44, 0.38, 1.01), (0.52, 0.38, 1.07), (0.022, 0, 0.04), shift=-0.8)
say("Spend the first one outdoors. Start at Notre-Dame,", "第一天待在户外，从巴黎圣母院出发，", 0.3)
clip("v_boats", 3.6, **WARM)
say("follow the Seine west,", "沿塞纳河向西走，", 0.35)
photo("seine_night", (0.54, 0.50, 1.18), (0.44, 0.46, 1.05), (-0.018, 0, 0.03))
say("and reach the Eiffel Tower as the lights come on.", "在华灯初上时走到埃菲尔铁塔。", 0.9)
clip("v_louvre", 9.0, **WARM)
sign("LOUVRE", "CLOSED TUESDAYS", "卢浮宫周二闭馆")
say("The Louvre closes on Tuesdays.", "卢浮宫周二闭馆。", 0.35)
photo("orsay", (0.50, 0.42, 1.28), (0.50, 0.50, 1.04), (0, 0, -0.07))
sign("ORSAY", "CLOSED MONDAYS", "奥赛博物馆周一闭馆")
say("The Musée d'Orsay closes on Mondays.", "奥赛博物馆周一闭馆。", 0.35)
photo("louvre", (0.50, 0.52, 1.04), (0.50, 0.56, 1.16), (0.012, 0, 0.05))
say("Book a time slot for both.", "两处都要预约时段。", 0.7)
photo("clock", (0.50, 0.46, 1.30), (0.50, 0.48, 1.06), (0.012, 0, -0.04))
say("Orsay was built as a railway station, so it suits this trip.", "奥赛原本就是一座火车站，和这趟旅程很相配。", 0.8)
photo("metro", (0.46, 0.46, 1.04), (0.52, 0.42, 1.15), (0.003, 0, 0.008))
sign("MÉTRO", "NAVIGO EASY", "可充值交通卡", side="right")
say("For the metro, load tickets onto a Navigo Easy card.", "坐地铁，可以把车票充进 Navigo Easy 卡。", 0.35)
say("One ticket takes you right across the city.", "一张票就能横穿全城。", 0.8)
clip("v_gardens", 2.2, warm=0.03, sat=1.22, gain=0.97)
sign("DAY TRIP", "VERSAILLES", "凡尔赛一日游", carry=True)
say("Keep one day for Versailles.", "留一天给凡尔赛。", 0.35)
photo("versailles", (0.54, 0.52, 1.05), (0.50, 0.50, 1.22), (0, 0, 0.09))
say("Go on a weekday, and don't skip the gardens.", "挑工作日去，别错过花园。", 0.8)
photo("cafe", (0.46, 0.56, 1.06), (0.53, 0.52, 1.14), (0.018, 0, 0.04))
say("Then spend your last evening up in Montmartre,", "最后一晚，上蒙马特高地，", 0.3)
clip("v_sacre", 2.0, **WARM)
say("where the whole city is laid out below you.", "整座城市就铺展在脚下。", 1.2)

# ------------------------------------------------------------------ Strasbourg
chapter("leg1")
route(view="leg", a=0, b=1)
sign("PARIS – STRASBOURG", "1 H 46 BY TGV", "1小时46分", shift=0.35, hold=3.6)
say("An hour and forty-six minutes east,", "向东一小时四十六分钟，", 0.3)
say("you're almost in Germany.", "就快到德国了。", 1.3)

chapter("strasbourg", hush=True)
photo("ponts", (0.42, 0.46, 1.05), (0.56, 0.48, 1.15), (0.022, 0, 0.04))
sign("DAYS 5 – 6", "STRASBOURG", "斯特拉斯堡", city=True, shift=-1.2, hold=5.2)
say("Since 1870, Strasbourg has changed hands four times.", "1870年以来，斯特拉斯堡四度易主。", 0.4)
photo("tanneurs", (0.40, 0.52, 1.06), (0.56, 0.50, 1.14), (0.024, 0, 0.03))
say("You see both countries in the timbered houses,", "半木结构的老屋里，看得见两国的影子，", 0.3)
photo("flammekueche", (0.50, 0.52, 1.05), (0.50, 0.56, 1.22), (0, 0.016, 0.06))
sign("ORDER THIS", "TARTE FLAMBÉE", "火焰薄饼")
say("and taste them in a tarte flambée:", "在火焰薄饼里，也尝得出来：", 0.3)
say("thin dough, cream, onions and bacon.", "薄面饼、奶油、洋葱和培根。", 0.7)
clip("v_strasbourg", 1.0, sat=1.08, zoom=(1.0, 1.10))
say("The cathedral was the world's tallest building for over two centuries.", "大教堂曾在两百多年里是世界最高建筑。", 0.9)
photo("colmar_dawn", (0.42, 0.50, 1.05), (0.54, 0.52, 1.16), (0.026, 0, 0.05))
sign("HALF AN HOUR BY TRAIN", "COLMAR", "科尔马 · 火车半小时", side="right")
say("The next day, ride half an hour to Colmar.", "第二天，坐半小时火车去科尔马。", 0.35)
photo("colmar", (0.56, 0.50, 1.14), (0.44, 0.50, 1.05), (-0.024, 0, 0))
say("Go early, and the canal is yours.", "去得早，运河边就只有你。", 0.5)
photo("riquewihr", (0.44, 0.50, 1.05), (0.54, 0.50, 1.13), (0.016, 0, 0.05))
say("Beyond the town, the vineyards begin.", "出了城，便是葡萄园。", 0.5)
photo("colmar_xmas", (0.50, 0.58, 1.18), (0.50, 0.52, 1.05), (0.012, 0, -0.04))
say("And in December, both towns fill with Christmas markets.", "到了十二月，两座城都摆满圣诞集市。", 1.2)

# ------------------------------------------------------------------ Lyon
chapter("leg2")
route(view="leg", a=1, b=2)
sign("STRASBOURG – LYON", "UNDER 4 HOURS", "不到4小时", shift=0.35, hold=3.6)
say("Next, just under four hours south, to Lyon.", "接着南下，不到四小时就到里昂。", 1.3)

chapter("lyon", hush=True)
photo("lyon", (0.46, 0.46, 1.10), (0.52, 0.54, 1.24), (0.016, 0.0, 0.06), warm=0.02, sat=1.14)
sign("DAYS 7 – 8", "LYON", "里昂", city=True, shift=-1.2, hold=5.2)
say("Come to Lyon hungry.", "来里昂，记得空着肚子。", 0.8)
photo("bouchon", (0.46, 0.50, 1.05), (0.54, 0.46, 1.18), (0.020, 0, 0.06))
sign("WHERE TO EAT", "BOUCHON", "里昂传统小馆", side="right")
say("Book a table at a bouchon, the city's traditional small restaurant.", "订一家里昂传统小馆，当地人叫它“布雄”。", 0.5)
photo("quenelle", (0.46, 0.50, 1.22), (0.42, 0.54, 1.05), (0.012, 0, -0.05))
say("Try the quenelle, a light pike dumpling in a rich sauce.", "尝尝梭鱼丸：口感轻盈，酱汁浓郁。", 0.7)
photo("table", (0.50, 0.50, 1.05), (0.52, 0.60, 1.18), (0.014, 0, 0.06))
sign("UNE CARAFE D'EAU", "FREE TAP WATER", "免费自来水")
say("Ask for a carafe d'eau, and tap water is free.", "说一声“carafe d'eau”，自来水免费。", 0.4)
say("Service is already in the price. A tip is just a thank-you.", "服务费已含在价格里，小费只是表示感谢。", 0.8)
photo("traboule", (0.46, 0.50, 1.04), (0.50, 0.52, 1.36), (0, 0, 0.13), warm=0.02)
sign("OLD TOWN", "TRABOULES", "穿楼暗巷")
say("Walk it off in the traboules, passages that cut through the old buildings.", "饭后去走穿楼暗巷，它们在老房子之间穿行。", 0.7)
photo("lyon_night", (0.44, 0.52, 1.05), (0.54, 0.46, 1.16), (0.018, 0, 0.03))
say("Then stay out for the river at night.", "然后别急着回去，看看夜里的河。", 1.2)

# ------------------------------------------------------------------ Avignon
chapter("leg3")
route(view="leg", a=2, b=3)
sign("LYON – AVIGNON", "ABOUT 1 H 10", "约1小时10分", shift=0.35, hold=3.6)
say("About an hour further south, the light changes.", "再往南约一小时，光线就变了。", 1.3)

chapter("avignon", hush=True)
photo("avignon", (0.44, 0.48, 1.05), (0.56, 0.46, 1.16), (0.018, 0, 0.04))
sign("DAYS 9 – 10", "AVIGNON", "阿维尼翁", city=True, shift=-1.2, hold=5.2)
say("This is Avignon, in Provence.", "这里是普罗旺斯的阿维尼翁。", 0.6)
photo("palace", (0.36, 0.46, 1.08), (0.62, 0.48, 1.08), (0.020, 0, 0))
say("In the fourteenth century, the popes lived here instead of Rome.", "十四世纪，教皇住在这里，而不是罗马。", 0.6)
photo("bridge", (0.62, 0.46, 1.08), (0.44, 0.44, 1.15), (-0.022, 0, 0.03))
say("And yes, this is the bridge from the song. It stops halfway across.", "没错，这就是儿歌里的那座桥，只剩半截。", 0.8)
photo("pontdugard", (0.36, 0.42, 1.10), (0.56, 0.48, 1.16), (0.022, 0, 0.04))
sign("BY BUS FROM AVIGNON", "PONT DU GARD", "加尔桥 · 可乘巴士", side="right")
say("Take a bus to the Pont du Gard,", "坐巴士去加尔桥，", 0.3)
say("a Roman aqueduct nearly two thousand years old.", "一座近两千年的古罗马水道桥。", 0.7)
photo("gordes", (0.48, 0.60, 1.18), (0.50, 0.42, 1.04), (0.010, -0.014, 0.03))
sign("WITHOUT A CAR", "SMALL-GROUP TOUR", "不开车可参加小团游", side="right")
say("For the hilltop villages, join a small tour.", "想看山顶村庄，就报个小团。", 0.4)
photo("gordes_lane", (0.44, 0.50, 1.05), (0.48, 0.52, 1.22), (0, 0, 0.09))
say("They're hard to reach by train.", "那里坐火车不方便。", 0.6)
photo("lavender", (0.46, 0.60, 1.05), (0.50, 0.52, 1.18), (0.010, 0.012, 0.09))
sign("LAVENDER", "MID-JUNE – MID-JULY", "薰衣草：六月中至七月中", hold=5.4)
say("Lavender is at its best from mid-June to mid-July.", "六月中到七月中，薰衣草开得最好。", 0.4)
say("Stay on the paths. These fields are somebody's harvest.", "请走小路，这片花田是别人的收成。", 1.2)

# ------------------------------------------------------------------ Nice
chapter("leg4")
route(view="leg", a=3, b=4)
sign("AVIGNON – NICE", "ABOUT 3 H 30", "约3小时30分", shift=0.35, hold=3.6)
say("For the last ride, try to sit on the right.", "最后一程，尽量坐在右侧。", 0.4)
photo("antheor", (0.42, 0.42, 1.30), (0.60, 0.40, 1.18), (0.020, 0, 0.02))
say("After Saint-Raphaël, the line runs along the sea,", "过了圣拉斐尔，铁路便贴着海走，", 0.3)
photo("esterel", (0.40, 0.48, 1.05), (0.56, 0.50, 1.15), (0.024, 0, 0.04))
say("past red rock and small coves.", "一路是红色岩石和小海湾。", 1.2)

chapter("nice", hush=True)
photo("nice", (0.30, 0.42, 1.06), (0.46, 0.50, 1.18), (0.020, 0, 0.05))
sign("DAYS 11 – 12", "NICE", "尼斯", city=True, side="right", shift=-1.2, hold=5.2)
say("Nice curves around the Bay of Angels.", "尼斯环抱着天使湾。", 0.4)
say("This view is from Castle Hill. Climb it in the morning.", "这是城堡山上的景色，适合早晨登高。", 0.7)
photo("saleya", (0.46, 0.60, 1.04), (0.54, 0.62, 1.15), (0.022, 0, 0.05), sat=0.94)
say("Come down into the old town for lunch,", "下山到老城吃午饭，", 0.3)
photo("socca", (0.48, 0.54, 1.24), (0.50, 0.50, 1.05), (0.012, 0, -0.05))
sign("EAT IT HOT", "SOCCA", "鹰嘴豆薄饼")
say("and order socca, a chickpea pancake, straight from the oven.", "点一份刚出炉的鹰嘴豆薄饼。", 0.8)
photo("villefranche", (0.40, 0.46, 1.05), (0.54, 0.48, 1.16), (0.022, 0, 0.04))
sign("REGIONAL TRAIN", "VILLEFRANCHE", "滨海自由城", hold=2.4)
say("On your last day, take the regional train along the coast.", "最后一天，坐区间火车沿海岸走。", 0.4)
clip("v_monaco", 2.0, warm=0.03, sat=1.12, gain=1.08)
sign("REGIONAL TRAIN", "MONACO", "摩纳哥", hold=2.0)
say("Villefranche, Monaco and Menton are all on the same line.", "滨海自由城、摩纳哥和芒通都在同一条线上。", 0.5)
photo("menton", (0.44, 0.50, 1.04), (0.54, 0.50, 1.14), (0.018, 0, 0))
sign("REGIONAL TRAIN", "MENTON", "芒通", hold=2.6)
say("Get off wherever the water looks best.", "哪里的海最好看，就在哪里下车。", 1.3)

# ------------------------------------------------------------------ swaps
chapter("more")
photo("montsaintmichel", (0.52, 0.42, 1.16), (0.50, 0.42, 1.04), (0.010, 0, -0.03))
sign("NORMANDY", "MONT-SAINT-MICHEL", "圣米歇尔山", hold=3.4)
say("Have longer? Add Mont-Saint-Michel,", "时间更多？可以加上圣米歇尔山、", 0.35)
photo("chenonceau", (0.42, 0.50, 1.06), (0.56, 0.48, 1.15), (0.022, 0, 0.03), warm=0.035, sat=1.2)
sign("LOIRE VALLEY", "CHENONCEAU", "舍农索城堡", hold=2.4)
say("the castles of the Loire,", "卢瓦尔河谷的城堡、", 0.85)
photo("montblanc", (0.30, 0.50, 1.04), (0.46, 0.46, 1.16), (0.018, 0, 0.04))
sign("THE ALPS", "CHAMONIX", "霞慕尼", hold=3.0)
say("or the high Alps above Chamonix.", "或是霞慕尼上方的阿尔卑斯高山。", 1.2)

# ------------------------------------------------------------------ closing
chapter("close")
photo("boulangerie", (0.50, 0.56, 1.05), (0.54, 0.58, 1.22), (0.004, 0, 0.03))
say("One last tip. In any shop, say bonjour before anything else.", "最后一个提醒：进任何店，先说一声 bonjour。", 0.4)
say("It's ordinary politeness here, and people notice.", "在这里这是基本礼貌，人家会留意的。", 1.1)
route(view="finale", a=4.0, b=4.0, labels=True)
say("Twelve days, five stops, one line on the map.", "十二天，五站，地图上的一条线。", 0.5)
sign("END OF THE LINE", "BON VOYAGE", "一路顺风", shift=0.0, hold=2.0)
say("Bon voyage.", "一路顺风。", 1.2)
clip("v_menton", 13.0)
say("This video was created by Uio and Claude. Thanks for watching!", "本片由 Uio 与 Claude 制作，感谢观看！", 3.6)
