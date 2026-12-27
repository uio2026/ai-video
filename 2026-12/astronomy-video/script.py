"""The narration. "|" marks where one caption gives way to the next; English and Chinese break together."""

LINES, CHAPTERS = [], []


def chapter(key, en, zh):
    CHAPTERS.append((len(LINES), key, en, zh))


def say(key, en, zh, gap=0.6, read=None):
    """gap: silence after the line. read: wording for the voice where spelling misleads it."""
    assert en.count("|") == zh.count("|"), key
    LINES.append({"key": key, "en": en, "zh": zh, "gap": gap, "read": read or en})


# ------------------------------------------------------------------ cold open
chapter("open", "", "")
say("o_dark",
    "Go somewhere dark on a clear night, and wait.| After twenty minutes your eyes adapt,| and the sky fills with thousands of stars.",
    "在晴朗的夜里，找一个黑暗的地方，静静等待。|二十分钟后，你的眼睛适应了黑暗，|天空中会浮现出成千上万颗星星。", 0.9)
say("o_ask",
    "For as long as there have been people, we have looked up and asked what they are.| Astronomy is the oldest science,| and the answers it has found are stranger and grander than anyone guessed.",
    "自从有了人类，我们就一直仰望星空，追问它们是什么。|天文学是最古老的科学，|而它找到的答案，比任何人的猜想都更奇异、更壮丽。", 1.2)

# ------------------------------------------------------------------ title
chapter("title", "", "")
say("t_name",
    "Looking up.| An introduction to astronomy.",
    "仰望星空。|天文学入门。", 1.0)
say("t_plan",
    "We'll begin with the sky you can see tonight,| then follow the light outward:| to the planets, the stars, the galaxies,| and the universe itself.",
    "我们从今晚就能看到的天空说起，|然后顺着光一路向外：|行星、恒星、星系，|直到整个宇宙。", 1.0)

# ------------------------------------------------------------------ 1 the turning sky
chapter("sky", "The turning sky", "转动的天空")
say("s_turn",
    "Watch the sky for an hour, and the stars wheel slowly across it,| rising in the east and setting in the west, just like the Sun.",
    "看上一个小时，你会发现星星在缓缓转动，|和太阳一样，东升西落。")
say("s_earth",
    "The stars are not moving. We are.| The Earth spins once a day,| so the whole sky seems to turn around a point above the North Pole.",
    "其实动的不是星星，而是我们。|地球每天自转一周，|于是整片天空仿佛都在绕着北极上方的一点旋转。")
say("s_polaris",
    "Close to that point sits Polaris, the North Star.| In a long exposure, every other star draws a circle around it.",
    "离那一点很近的，是北极星。|在长时间曝光下，其他每颗星都在绕着它画圆。", 0.8)
say("s_sphere",
    "Astronomers still map the sky as if the stars were fixed to a great sphere around us.| Every star has an address on it,| much like latitude and longitude on the Earth.",
    "天文学家至今仍把星空当作环绕我们的一个巨大球面来绘制。|每颗星在这个球面上都有一个“地址”，|就像地球上的经度和纬度。")
say("s_const",
    "People joined the brightest stars into pictures.| Today the sky is divided into eighty-eight constellations.| Orion, the hunter, is one of the easiest to find.",
    "人们把最亮的星星连成了图案。|如今，全天被划分为八十八个星座。|猎户座是最容易找到的星座之一。")
say("s_depth",
    "But the stars of a constellation are rarely neighbours.| Betelgeuse, Orion's shoulder, is about five hundred and fifty light-years away;| Rigel, his foot, about eight hundred and sixty.| They only line up from where we stand.",
    "但同一个星座里的星星，很少真是邻居。|猎户座的“肩膀”参宿四，离我们大约550光年；|他的“脚”参宿七，大约860光年。|它们只是从我们这里看过去，才排在了一起。", 0.8)
say("s_year",
    "As the Earth circles the Sun, our night side faces different stars,| so the constellations change with the seasons.| Against them, the Sun seems to travel a yearly path called the ecliptic.",
    "地球绕太阳公转，夜晚的一面会朝向不同的星星，|所以星座随季节而变。|而太阳看上去在群星之间走着一条一年一圈的路，叫作“黄道”。")
say("s_wander",
    "A few bright lights don't keep their places.| The Greeks called them planētai, wanderers.| Mars, for instance, sometimes stops, loops backwards, then carries on.",
    "有几个亮点并不待在原位。|古希腊人称它们为“漫游者”，即“行星”。|比如火星，有时会停下来，往回绕一个圈，然后继续前进。",
    read="A few bright lights don't keep their places.| The Greeks called them plah-neh-TIE, wanderers.| Mars, for instance, sometimes stops, loops backwards, then carries on.")
say("s_moon",
    "And the Moon changes shape from night to night.| It makes no light of its own.| We see the half lit by the Sun, from a changing angle as it orbits us,| and the cycle repeats every twenty-nine and a half days.",
    "月亮的样子也每晚都在变化。|它自己并不发光。|我们看到的是被太阳照亮的那一半，随着它绕地球运行，观看的角度不断变化，|这个循环每二十九天半重复一次。", 1.0)

# ------------------------------------------------------------------ 2 finding our place
chapter("place", "Finding our place", "找到我们的位置")
say("p_ptolemy",
    "For centuries, most thinkers put the Earth at the centre.| To explain the looping planets, Ptolemy gave each one circles riding on circles.",
    "许多个世纪里，大多数学者都把地球放在宇宙的中心。|为了解释行星的绕圈，托勒密让每颗行星沿着“圆上套圆”运动。")
say("p_copernicus",
    "In 1543, Nicolaus Copernicus put the Sun at the centre instead.| The loops became simple:| the Earth, on a faster inner track, overtakes Mars,| and Mars appears to slip backwards.",
    "1543年，哥白尼改为把太阳放在中心。|行星的绕圈一下子变得简单了：|地球在内圈跑得更快，追上并超过火星时，|火星看起来就像在往后退。")
say("p_kepler",
    "Johannes Kepler found that the orbits are not circles but ellipses,| and that a planet speeds up near the Sun and slows down far from it,| sweeping out equal areas in equal times.",
    "开普勒发现，轨道不是圆，而是椭圆；|行星离太阳近时跑得快，离得远时跑得慢，|在相等的时间里扫过相等的面积。")
say("p_galileo",
    "In 1609 and 1610, Galileo turned a telescope on the sky.| He saw mountains on the Moon, countless stars in the Milky Way,| and four moons circling Jupiter:| proof that not everything goes around the Earth.",
    "1609年到1610年，伽利略把望远镜对准了天空。|他看到了月球上的山脉、银河里数不清的星星，|还有绕着木星转动的四颗卫星——|这证明了，并不是万物都绕着地球转。")
say("p_newton",
    "Then Isaac Newton showed why.| The force that pulls an apple to the ground also holds the Moon in its orbit:| one law of gravity, for the Earth and the heavens alike.",
    "接着，牛顿解释了其中的道理。|让苹果落地的力，也让月球保持在轨道上：|同一条引力定律，既管地上，也管天上。")
say("p_orbit",
    "Throw something fast enough, and the ground curves away beneath it as quickly as it falls.| It keeps falling, and never lands.| That is an orbit.",
    "把一样东西扔得足够快，它往下落，地面也以同样的快慢向下弯去。|它一直在下落，却永远落不了地。|这就是轨道。", 1.0)

# ------------------------------------------------------------------ 3 messages in light
chapter("light", "Messages in light", "光里的信息")
say("l_light",
    "We cannot visit the stars.| Almost everything we know about them comes from their light,| and astronomers have learned to read it very closely.",
    "我们去不了恒星那里。|我们对它们的几乎所有了解，都来自它们的光，|而天文学家已经学会了极其细致地解读这些光。")
say("l_bucket",
    "A telescope is a bucket for light.| The bigger its mirror, the fainter the things it can see, and the finer the detail.| The mirror of the James Webb Space Telescope is six and a half metres across.",
    "望远镜就是一个收集光的桶。|镜面越大，能看到的天体就越暗，细节也越清晰。|詹姆斯·韦布空间望远镜的主镜，直径达6.5米。")
say("l_prism",
    "Spread starlight through a prism, and you get a rainbow crossed by dark lines.| Each chemical element absorbs its own set of colours,| so the lines are a fingerprint.",
    "让星光穿过棱镜，你会得到一道布满暗线的彩虹。|每种化学元素都吸收各自特定的一组颜色，|所以这些暗线就像指纹。")
say("l_payne",
    "In 1925, reading such lines, Cecilia Payne showed that the stars are made mostly of hydrogen and helium,| the two lightest elements in the universe.",
    "1925年，塞西莉亚·佩恩通过解读这些谱线，证明了恒星主要由氢和氦构成，|它们是宇宙中最轻的两种元素。")
say("l_shift",
    "The lines also reveal motion.| Light from something moving away is stretched towards the red;| from something approaching, it is squeezed towards the blue.",
    "谱线还能揭示运动。|远离我们的天体，它的光会被拉长，偏向红色；|靠近我们的天体，它的光会被压缩，偏向蓝色。")
say("l_bands",
    "Visible light is only a sliver of what the sky sends us.| Radio, infrared and X-ray telescopes each see a different universe.| In infrared, Webb looks straight through the dust of the Pillars of Creation,| to the stars hidden inside.",
    "可见光只是天空传来的信息中很窄的一段。|射电、红外和X射线望远镜，各自看到一个不同的宇宙。|在红外波段，韦布望远镜能直接穿透“创生之柱”的尘埃，|看见藏在里面的恒星。")
say("l_far",
    "Light is fast, but space is vast.| Sunlight takes eight minutes to reach us.| Light from the nearest star beyond the Sun takes more than four years,| so astronomers measure distance in light-years.",
    "光很快，但宇宙更加辽阔。|阳光要走8分钟才能到达地球。|而离太阳最近的那颗恒星，它的光要走四年多，|所以天文学家用“光年”来衡量距离。")
say("l_past",
    "So every look outward is a look back in time.| You see the Andromeda Galaxy as it was two and a half million years ago.",
    "所以，每一次向远处看，都是在回望过去。|你看到的仙女座星系，是它250万年前的样子。", 1.0)

# ------------------------------------------------------------------ 4 the sun's family
chapter("family", "The Sun's family", "太阳的家族")
say("f_sun",
    "Start at home.| The Sun is an ordinary star:| a ball of hot gas a hundred and nine times as wide as the Earth,| fusing hydrogen into helium in a core at fifteen million degrees.",
    "先从家门口说起。|太阳是一颗普通的恒星：|一个直径约为地球109倍的炽热气体球，|在1500万度的核心里，把氢聚变成氦。")
say("f_rocky",
    "Four small, rocky planets circle close in.| Mercury, scorched and cratered.| Venus, hotter than an oven under clouds of sulphuric acid.| The Earth, the only world we know with life.| And Mars, a cold red desert that once had rivers.",
    "四颗较小的岩质行星在内圈运行。|水星，布满陨坑，饱受烈日炙烤。|金星，笼罩在硫酸云下，比烤箱还要热。|地球，我们所知唯一有生命的世界。|还有火星，一片寒冷的红色荒漠，那里曾经有过河流。")
say("f_belt",
    "Beyond Mars lies the asteroid belt, rubble left over from the birth of the planets.",
    "火星之外是小行星带，那是行星诞生时剩下的碎石。")
say("f_giants",
    "Then come the giants.| Jupiter, heavier than all the other planets together, with a storm wider than the Earth.| Saturn, whose rings are two hundred and seventy thousand kilometres across,| yet in most places only tens of metres thick.",
    "接下来是巨行星。|木星，比其他所有行星加起来还要重，上面的一场风暴比地球还宽。|土星，它的光环直径约27万公里，|大部分地方却只有几十米厚。")
say("f_ice",
    "Uranus and Neptune, blue ice giants in the cold and dark.| And past them, Pluto and a belt of frozen worlds,| with a vast cloud of comets beyond.",
    "天王星和海王星，是寒冷黑暗中的蓝色冰巨星。|再往外，是冥王星和一圈冰冻的小世界，|更远处，还有一片庞大的彗星云。")
say("f_scale",
    "The distances are hard to picture.| If the Sun were a beach ball,| the Earth would be a peppercorn thirty metres away,| Neptune a marble a kilometre off,| and the nearest other stars more than eight thousand kilometres away.",
    "这些距离很难想象。|如果太阳是一个沙滩球，|地球就是30米外的一粒胡椒，|海王星是1公里外的一颗弹珠，|而离我们最近的其他恒星，远在8000多公里之外。")
say("f_dot",
    "In 1990, from beyond the planets, Voyager 1 looked back.| The Earth was a pale blue dot, smaller than a single pixel.",
    "1990年，旅行者1号在行星的外围回望。|地球只是一个暗淡的蓝点，比一个像素还小。", 1.2)

# ------------------------------------------------------------------ 5 the lives of stars
chapter("stars", "The lives of stars", "恒星的一生")
say("st_cloud",
    "Stars are born in cold clouds of gas and dust.| Gravity pulls the clumps together,| until their centres grow hot enough for fusion to begin.",
    "恒星诞生于寒冷的气体和尘埃云中。|引力把一团团物质拉到一起，|直到它们的中心热到足以点燃核聚变。")
say("st_nursery",
    "Here, in the Carina Nebula, young stars are blasting the cloud that made them,| carving cliffs of gas several light-years high.",
    "在船底座星云里，年轻的恒星正在冲刷孕育它们的气体云，|雕刻出高达数光年的气体悬崖。")
say("st_colour",
    "Stars come in many colours.| Blue stars are the hottest, red ones the coolest.| Plot colour against true brightness, and most stars fall along one band, the main sequence:| stars like the Sun, steadily burning hydrogen.",
    "恒星有着各种各样的颜色。|蓝色的最热，红色的最冷。|把颜色和真实亮度画在一张图上，大多数恒星会落在一条带上，叫作“主序”：|它们和太阳一样，稳定地燃烧着氢。")
say("st_mass",
    "What decides a star's life is its mass.| A small red dwarf sips its fuel for trillions of years.| A giant star burns through it in a few million.",
    "决定恒星一生的，是它的质量。|小小的红矮星省着用燃料，能烧上几万亿年。|而一颗巨大的恒星，几百万年就把燃料烧光了。")
say("st_sun",
    "In about five billion years, the Sun will swell into a red giant.| Then it will shed its outer layers as a glowing shell,| leaving a white dwarf about the size of the Earth.",
    "大约50亿年后，太阳会膨胀成一颗红巨星。|然后，它会把外层抛出，形成一个发光的气壳，|只留下一颗和地球差不多大的白矮星。")
say("st_boom",
    "A star of more than about eight Suns ends far more violently.| Its core collapses in less than a second,| and the star explodes as a supernova, for weeks outshining a whole galaxy.",
    "质量超过太阳大约8倍的恒星，结局要猛烈得多。|它的核心在不到一秒内坍缩，|整颗恒星爆发成超新星，在几个星期里比整个星系还要亮。")
say("st_crab",
    "Chinese astronomers recorded one in 1054:| a guest star, bright enough to see in daylight for twenty-three days.| Its wreckage is the Crab Nebula.",
    "1054年，中国的天文学家记录下了这样一次爆发：|一颗“客星”，连续二十三天在白天都能看见。|它留下的残骸，就是蟹状星云。")
say("st_core",
    "The collapsed core becomes a neutron star, the size of a city, spinning many times a second,| or, if it is heavy enough, a black hole,| whose gravity lets nothing escape, not even light.",
    "坍缩的核心会变成一颗中子星，只有一座城市那么大，每秒旋转许多圈；|如果质量足够大，就会变成黑洞，|它的引力让任何东西都逃不出去，连光也不例外。")
say("st_eht",
    "In 2019, the Event Horizon Telescope showed us the shadow of a black hole for the first time,| six and a half billion times the mass of the Sun.",
    "2019年，事件视界望远镜第一次让我们看到了黑洞的阴影，|它的质量是太阳的65亿倍。")
say("st_dust",
    "Dying stars scatter the elements they made: carbon, oxygen, iron.| The calcium in your bones and the iron in your blood were forged in stars.| We are, quite literally, made of stardust.",
    "垂死的恒星把它们制造的元素撒向太空：碳、氧、铁。|你骨骼里的钙，血液里的铁，都是在恒星中锻造出来的。|我们的确是由星尘构成的。", 1.2)

# ------------------------------------------------------------------ 6 island universes
chapter("galaxies", "Island universes", "宇宙岛")
say("g_band",
    "On a dark night, the Milky Way crosses the sky like a river of light.| It is our galaxy, seen from inside.",
    "在黑暗的夜晚，银河像一条光的河流横跨天空。|那是我们所在的星系，我们正从内部看着它。")
say("g_shape",
    "It is a spiral disc about a hundred thousand light-years across,| with a few hundred billion stars.| The Sun lies some twenty-six thousand light-years from the centre,| and takes about two hundred and thirty million years to go round once.",
    "它是一个直径约10万光年的旋涡状圆盘，|拥有几千亿颗恒星。|太阳离银河系中心大约2.6万光年，|绕中心转一圈，大约需要2.3亿年。")
say("g_centre",
    "At the very centre sits a black hole of four million suns.",
    "在银河系的正中心，是一个质量相当于400万个太阳的黑洞。")
say("g_leavitt",
    "A century ago, no one knew whether anything lay beyond the Milky Way.| Henrietta Leavitt found that certain pulsing stars, the Cepheids,| reveal their true brightness by how slowly they pulse,| which makes them yardsticks for distance.",
    "一百年前，没有人知道银河系之外是否还有别的东西。|亨丽埃塔·勒维特发现，一类会脉动的恒星——造父变星，|它们脉动得越慢，真实亮度就越高，|于是它们成了测量距离的标尺。")
say("g_hubble",
    "In 1923, Edwin Hubble found a Cepheid in the Andromeda nebula and worked out its distance.| It lay far outside our galaxy.| Andromeda was a galaxy of its own, and the universe suddenly grew enormous.",
    "1923年，埃德温·哈勃在仙女座星云里找到了一颗造父变星，并算出了它的距离。|它远在我们的星系之外。|仙女座原来是另一个星系，宇宙一下子变得无比辽阔。")
say("g_deep",
    "This Webb image covers a patch of sky the size of a grain of sand held at arm's length.| Almost every point of light in it is a galaxy.| The observable universe holds hundreds of billions of them, perhaps trillions.",
    "这张韦布望远镜的照片，覆盖的天区只有一粒沙子放在一臂之外那么大。|照片里几乎每一个光点，都是一个星系。|可观测宇宙中的星系有几千亿个，甚至可能有几万亿个。")
say("g_expand",
    "And they are moving apart.| Georges Lemaître and Edwin Hubble found that the farther away a galaxy is,| the faster it recedes.| Space itself is expanding.",
    "而且，它们正在彼此远离。|勒梅特和哈勃发现，星系离我们越远，|远离的速度就越快。|是空间本身在膨胀。", 1.2)

# ------------------------------------------------------------------ 7 the universe
chapter("universe", "The whole universe", "整个宇宙")
say("u_bang",
    "Run the expansion backwards, and everything was once hotter and denser.| About thirteen point eight billion years ago, the universe began in a hot, dense state we call the Big Bang:| not an explosion in space, but the expansion of space itself.",
    "把膨胀倒放回去，一切都曾经更热、更密。|大约138亿年前，宇宙从一个炽热而致密的状态开始，我们称之为“大爆炸”：|它不是空间中的一次爆炸，而是空间本身的膨胀。")
say("u_cmb",
    "Its afterglow still fills the sky, stretched into faint microwaves.| The Planck satellite mapped it in fine detail.| Its tiny ripples are the seeds of every galaxy.",
    "它的余晖至今仍充满天空，被拉长成了微弱的微波。|普朗克卫星把它描绘得十分精细。|其中微小的起伏，就是所有星系的种子。")
say("u_dark",
    "But most of the universe is something we cannot see.| In the 1970s, Vera Rubin found that the outer parts of galaxies spin too fast| for their visible matter to hold them together.| Some unseen dark matter supplies the extra gravity.",
    "但宇宙的大部分，是我们看不见的东西。|20世纪70年代，薇拉·鲁宾发现，星系外围转得太快了，|仅靠看得见的物质，根本拉不住它们。|必须有某种看不见的“暗物质”，提供额外的引力。")
say("u_energy",
    "And since 1998, we have known that the expansion is speeding up, driven by what we call dark energy.| Ordinary matter, everything in stars, planets and people,| is only about five percent of the whole.",
    "1998年以来，我们还知道，宇宙的膨胀正在加速，推动它的是所谓的“暗能量”。|普通物质——恒星、行星和人类的全部——|只占整个宇宙的大约百分之五。")
say("u_worlds",
    "Meanwhile, we have found other worlds.| Since the 1990s, astronomers have confirmed more than six thousand planets around other stars,| most of them by the tiny dip in starlight as a planet passes in front of its star.",
    "与此同时，我们找到了其他的世界。|从20世纪90年代至今，天文学家已经确认了6000多颗围绕其他恒星运行的行星，|大多数是靠行星从恒星前面经过时，星光那一点微小的变暗发现的。")
say("u_open",
    "The great questions are still open.| What are dark matter and dark energy?| How did the first stars and galaxies form?| Is there life anywhere else?",
    "那些重大的问题仍然没有答案。|暗物质和暗能量究竟是什么？|最早的恒星和星系是如何形成的？|别的地方还有生命吗？", 1.2)

# ------------------------------------------------------------------ 8 your turn
chapter("tonight", "Your turn", "轮到你了")
say("y_go",
    "You can start tonight.| Find a spot away from streetlights, and give your eyes twenty minutes.| A star chart or a free app will help you find the constellations.",
    "今晚就可以开始。|找一个远离路灯的地方，给你的眼睛二十分钟。|一张星图或一个免费的应用，能帮你找到星座。")
say("y_bino",
    "An ordinary pair of binoculars will show you the craters of the Moon,| the moons of Jupiter,| and clusters of stars that the eye alone can barely see.",
    "一副普通的双筒望远镜，就能让你看到月球上的环形山、|木星的卫星，|还有肉眼几乎看不清的星团。")
say("y_end",
    "Every bit of starlight that reaches your eye has crossed space to get there,| some of it for thousands of years.| All you have to do is look up.",
    "每一缕到达你眼中的星光，都穿越了太空才来到这里，|有的已经走了几千年。|你要做的，只是抬起头来。", 1.6)
say("y_credit",
    "This video was created by Uio and Claude.| Thanks for watching!",
    "本视频由 Uio 和 Claude 制作。|感谢观看！", 3.0)

KEYS = {x["key"]: i for i, x in enumerate(LINES)}
assert len(KEYS) == len(LINES)
