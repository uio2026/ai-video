"""The narration of The Seventeen.

"|" marks where one caption gives way to the next; English, Chinese and the
spoken form break together. `read` is what the voice says where the caption's
spelling would mislead it (group symbols, formulas, foreign names).
"""

LINES, CHAPTERS = [], []


def chapter(key, en, zh):
    CHAPTERS.append((len(LINES), key, en, zh))


def say(key, en, zh, gap=0.6, read=None):
    """gap: silence after the line, in seconds."""
    assert en.count("|") == zh.count("|"), key
    if read is not None:
        assert read.count("|") == en.count("|"), key
    LINES.append({"key": key, "en": en, "zh": zh, "gap": gap, "read": read or en})


# ================================================================== opening
chapter("open", "Opening", "开篇")
say("o_old",
    "Long before anyone wrote down a theorem,| people were repeating patterns.| On the painted ceilings of Egyptian tombs,| spirals and rosettes march on in rows.| Roman floors repeat borders of twisted bands,| set in small stones, again and again across a room.",
    "早在有人写下第一条定理之前，|人们就已经在重复图案。|在古埃及墓室彩绘的天花板上，|螺旋和花饰一排排地延伸开去。|罗马人的地面上，用小石子拼成的绞索纹饰带，|在整个房间里一遍遍重复。")
say("o_world",
    "In China, carpenters fitted wooden lattice windows| from a handful of repeating joints.| In Islamic lands, tile cutters built walls of interlocking stars| that seem to run on forever.| Weavers in Peru, Persia and Flanders did the same with thread.",
    "在中国，木匠用几种反复出现的榫卯，|拼出整扇的花格窗。|在伊斯兰世界，瓷砖匠用彼此咬合的星形铺满墙面，|仿佛可以无穷无尽地延续下去。|秘鲁、波斯和佛兰德斯的织工，也用丝线做着同样的事。")
say("o_jones",
    "In 1856, the architect Owen Jones| gathered such designs from across the world| into one great book, The Grammar of Ornament,| with a hundred plates printed in colour.| He saw that ornament has rules, like a language.",
    "1856年，建筑师欧文·琼斯|把世界各地的这类图案|收进一部巨著——《装饰的语法》，|书中有一百幅彩色图版。|他看出，装饰也有规则，就像语言一样。")
say("o_hidden",
    "What he could not yet know| is how few of those rules there really are.| Forget colour, style and subject.| Ask only how a pattern repeats:| in which ways can you move it so that it lands exactly on itself?",
    "他当时还不可能知道的是，|这些规则其实少得惊人。|撇开颜色、风格和题材，|只问一个图案是怎样重复的：|有哪些方式能移动它，让它与自己完全重合？")
say("o_seventeen",
    "Then every one of these repeating patterns,| from every culture and every century,| belongs to one of just seventeen kinds.| Not sixteen, not eighteen. Seventeen.",
    "那么，所有这些图案，|无论来自哪种文化、哪个世纪，|都只属于十七种类型之一。|不是十六种，也不是十八种，恰好十七种。", 0.8)
say("o_promise",
    "In this film we will meet all seventeen,| learn to tell which one a pattern belongs to,| and see why there can be no more.",
    "在这部影片里，我们将认识全部十七种，|学会判断一个图案属于哪一种，|并弄明白为什么不可能再多。", 1.0)
say("o_title",
    "The Seventeen.| The symmetry groups of the plane.",
    "十七种对称。|平面的对称群。", 1.6)

# ================================================================== I · moves
chapter("moves", "I · Moves that change nothing", "一 · 什么也不改变的移动")
say("m_move",
    "Start with a single tile floor that goes on in every direction.| Pick it up, move it, and put it down again.| If no one could tell that you had moved it,| that move is a symmetry of the pattern.",
    "从一片向四面八方无限延伸的瓷砖地面开始。|把它整个拿起来，移动一下，再放回去。|如果谁也看不出它被动过，|这个移动就是这个图案的一种对称。")
say("m_rigid",
    "We only allow rigid moves, ones that never stretch or bend:| every distance stays the same.| Mathematicians call them isometries.| On a flat plane there are exactly four kinds.",
    "我们只允许刚性的移动，不拉伸，也不弯折：|任何两点间的距离都保持不变。|数学家把它们叫作等距变换。|在平面上，这样的移动恰好有四种。")
say("m_translation",
    "A translation slides everything| the same distance in the same direction.",
    "平移：把一切|沿同一方向移动同样的距离。")
say("m_rotation",
    "A rotation turns everything about one fixed point, its centre.| If a quarter turn brings the pattern back,| we call that centre four-fold.",
    "旋转：绕一个固定的点，也就是旋转中心，把一切转过一个角度。|如果转四分之一圈图案就能复原，|这个中心就叫作四重旋转中心。")
say("m_reflection",
    "A reflection flips everything across a line, like a mirror.",
    "反射：沿一条直线把一切翻转过来，就像照镜子。")
say("m_glide",
    "And a glide reflection does two things at once:| it reflects across a line and slides along it.| Think of footprints in the sand:| left, right, left, right.",
    "滑移反射则同时做两件事：|沿一条直线反射，再沿这条线滑动。|想想沙滩上的脚印：|左、右、左、右。")
say("m_why",
    "Why only these four?| Once you know where a rigid move sends three points| that are not in a line,| the whole move is fixed.| And every such move can be built from at most three reflections.",
    "为什么只有这四种？|只要知道一个刚性移动把三个点送到哪里，|而且这三点不在一条直线上，|整个移动就完全确定了。|而每一个这样的移动，最多用三次反射就能拼出来。")
say("m_compose",
    "Two reflections in parallel mirrors make a translation.| Two reflections in crossing mirrors make a rotation.| Three make either a reflection or a glide.| There is nothing else to find.",
    "在两面平行的镜子里先后反射，得到平移；|在两面相交的镜子里先后反射，得到旋转；|三次反射，得到反射或滑移反射。|除此之外，再也没有别的了。", 0.8)
say("m_artisans",
    "Artisans used all four by eye for thousands of years.| Mathematics caught up only in the nineteenth century.",
    "几千年来，工匠们凭眼力运用这四种移动。|数学直到十九世纪才追上来。")
say("m_jordan",
    "In 1868, the French mathematician Camille Jordan| studied the motions of space as a group:| a collection of moves that you can combine and undo,| where combining any two always gives another.",
    "1868年，法国数学家卡米尔·若尔当|把空间中的运动当作一个“群”来研究：|一组可以组合、也可以撤销的移动，|其中任意两个组合起来，结果仍在这一组之中。",
    read="In 1868, the French mathematician Camille Zhor-dahn| studied the motions of space as a group:| a collection of moves that you can combine and undo,| where combining any two always gives another.")
say("m_klein",
    "Four years later, Felix Klein, starting his professorship at Erlangen,| turned this into a programme for all of geometry:| a geometry is the study of| whatever a group of transformations leaves unchanged.",
    "四年后，菲利克斯·克莱因在埃尔朗根就任教授时，|把这个想法变成了整个几何学的纲领：|一种几何，|研究的就是某个变换群保持不变的东西。")
say("m_combine",
    "Symmetries combine.| Do one, then another, and the result is a symmetry too.| Two quarter-turns make a half-turn.| Two glides along the same axis make a translation.| A mirror used twice is no move at all.",
    "对称可以组合。|先做一个，再做另一个，结果仍然是一种对称。|两次四分之一圈的旋转，合成半圈旋转；|沿同一条轴的两次滑移反射，合成一次平移；|同一面镜子反射两次，等于什么也没动。")
say("m_group",
    "So here is our key idea.| The symmetry group of a pattern| is the set of all moves that leave it unchanged.| Two patterns have the same group| when their symmetries match, move for move.| There are infinitely many patterns,| but only seventeen such groups.",
    "这就是我们的核心概念。|一个图案的对称群，|就是让它保持不变的全部移动构成的集合。|两个图案属于同一个群，|是指它们的对称一一对应。|图案有无穷多种，|这样的群却只有十七个。", 1.2)

# ================================================================== II · lattice
chapter("lattice", "II · The lattice", "二 · 晶格")
say("l_points",
    "Every wallpaper pattern repeats in two different directions.| Mark one point of the pattern,| then every copy of that point.| The marks form a lattice:| a grid of points that looks the same from each of them.",
    "每一种壁纸图案都沿两个不同的方向重复。|在图案上标出一个点，|再标出它所有的副本。|这些标记构成一个晶格：|一个从任何一点看去都一模一样的点阵。")
say("l_hauy",
    "The idea first came from crystals.| In the 1780s, the French priest René Just Haüy| noticed that a broken crystal of calcite| splits into smaller and smaller rhombs,| all of the same shape.",
    "这个想法最早来自晶体。|十八世纪八十年代，法国神父勒内·茹斯特·阿羽依|注意到，方解石晶体碎裂后|会裂成越来越小的菱面体，|形状全都一样。",
    read="The idea first came from crystals.| In the seventeen-eighties, the French priest René Just Ah-wee| noticed that a broken crystal of calcite| splits into smaller and smaller rhombs,| all of the same shape.")
say("l_bricks",
    "He proposed that a crystal is built from tiny identical blocks,| his integrant molecules,| stacked in rows like bricks.| By 1801, his treatise on mineralogy had made it a theory.",
    "他提出，晶体由微小而完全相同的单元堆成，|他称之为“整合分子”，|像砖块一样一排排码放。|到1801年，他的矿物学专著已把这个想法发展成一套理论。")
say("l_bravais",
    "In 1848, Auguste Bravais| asked how many different lattices there can be.| In space, he found fourteen.| In the plane, there are only five.",
    "1848年，奥古斯特·布拉维追问：|到底能有多少种不同的晶格？|在空间里，他找到了十四种。|在平面上，只有五种。",
    read="In 1848, Auguste Bra-vay| asked how many different lattices there can be.| In space, he found fourteen.| In the plane, there are only five.")
say("l_five",
    "The general one, built on any parallelogram, is called oblique.| Then come the rectangular lattice,| the centred rectangular lattice,| a rectangle with an extra point in the middle,| the square lattice,| and the hexagonal lattice, made of equilateral triangles.",
    "最一般的一种建立在任意平行四边形上，叫作斜晶格。|接着是矩形晶格，|有心矩形晶格，|也就是在矩形中央多一个点，|正方晶格，|以及由等边三角形构成的六角晶格。")
say("l_cell",
    "One tile of the lattice is a unit cell.| Whatever happens inside one cell happens in all of them.| So to know a pattern,| we only need one cell and the rules for filling it.| There are many ways to choose a cell,| but every smallest choice has the same area.",
    "晶格中的一块叫作晶胞。|一个晶胞里发生的事，在所有晶胞里都会发生。|所以，要了解一个图案，|只需要看一个晶胞，以及填满它的规则。|晶胞的选法有很多种，|但每一种最小的选法，面积都相同。", 1.2)

# ================================================================== III · five
chapter("five", "III · Why never five", "三 · 为什么没有五重")
say("f_kepler",
    "In 1619, Johannes Kepler,| the astronomer who found the laws of the planets,| published The Harmony of the World.| In its second book| he studied how regular shapes fit together to cover a plane.",
    "1619年，|发现行星运动定律的天文学家约翰内斯·开普勒|出版了《世界的和谐》。|在书的第二卷里，|他研究了正多边形怎样拼在一起铺满平面。")
say("f_pentagon",
    "Triangles, squares and hexagons work on their own.| Pentagons do not:| three of them leave a gap, and four overlap.| Kepler tried filling the gaps with stars and ten-sided shapes,| and found arrangements that work for a while,| but that he could not make repeat.",
    "三角形、正方形、六边形各自都能铺满平面。|五边形不行：|三个拼在一起留下缝隙，四个又会重叠。|开普勒试着用星形和十边形去填补空隙，|找到了一些能延续一阵的排法，|却始终没能让它们周期性地重复。")
say("f_rule",
    "He was close to a deep fact.| A repeating pattern can have| rotations of order two, three, four or six,| and no others.| Never five, and never more than six.| This is the crystallographic restriction.",
    "他已经很接近一个深刻的事实。|一个周期性图案的旋转对称，|只能是二重、三重、四重或六重，|不会有别的。|绝不会有五重，也绝不会超过六重。|这就是晶体学限制。", 0.8)
say("f_shortest",
    "Here is why, in a picture.| Take two rotation centres of the same kind, A and B,| as close together as any two can be.| Suppose they were five-fold.| Turn B around A by a fifth of a turn,| and you land on another such centre.| Turn A around B by a fifth of a turn the other way,| and you land on one more.",
    "先用一张图来说明。|取两个同类的旋转中心 A 和 B，|它们的距离是这类中心之间最短的。|假设它们是五重的。|把 B 绕 A 转五分之一圈，|就落在另一个同类中心上。|再把 A 绕 B 反方向转五分之一圈，|又落在一个同类中心上。")
say("f_contradiction",
    "But those two new centres are closer together than A and B,| and we chose A and B to be the closest.| That is a contradiction, so five-fold symmetry is impossible.| A similar trick rules out every order above six.",
    "可是，这两个新中心之间的距离比 A 和 B 还要近，|而 A 和 B 本该是最近的。|这就矛盾了，所以五重对称是不可能的。|用类似的办法，可以排除所有高于六重的旋转。")
say("f_trace",
    "Here is the same fact in one equation.| Written in the lattice's own coordinates,| a rotation that maps the lattice to itself| has only whole numbers in its matrix.| So its trace,| 2 cos(360°/n), must be a whole number too.",
    "同一个事实，也可以用一个等式说明。|在晶格自己的坐标里，|把晶格映射到自身的旋转，|其矩阵里只有整数。|所以它的迹，|2cos(360°/n)，也必须是整数。",
    read="Here is the same fact in one equation.| Written in the lattice's own coordinates,| a rotation that maps the lattice to itself| has only whole numbers in its matrix.| So its trace,| two times the cosine of three hundred and sixty degrees over n, must be a whole number too.")
say("f_values",
    "That number can only be minus two, minus one, zero, one or two.| Those give n equal to two, three, four, six,| and one, doing nothing at all.| Five would give about 0.618. Not allowed.",
    "这个数只能是负二、负一、零、一或二。|对应的 n 是二、三、四、六，|还有一：什么也不转。|五会给出约 0.618，不被允许。",
    0.8,
    read="That number can only be minus two, minus one, zero, one or two.| Those give n equal to two, three, four, six,| and one, doing nothing at all.| Five would give about zero point six one eight. Not allowed.")
say("f_penrose",
    "And yet five-fold order exists, if you give up repetition.| In 1974, the mathematician Roger Penrose found a small set of tiles| that cover the plane only in patterns that never repeat,| full of five-fold stars.",
    "然而，只要放弃周期性，五重的秩序依然存在。|1974年，数学家罗杰·彭罗斯找到了一小组瓷砖，|它们只能以永不重复的方式铺满平面，|处处是五重的星形。")
say("f_shechtman",
    "On the eighth of April 1982, the materials scientist Dan Shechtman| was studying a rapidly cooled alloy| of aluminium and manganese.| In its diffraction pattern he saw ten-fold spots.| The crystal rules said this could not be.| Many colleagues refused to believe him.",
    "1982年4月8日，材料科学家丹·谢赫特曼|正在研究一种快速冷却的合金，|由铝和锰制成。|他在它的衍射图样中，看到了十重对称的斑点。|按晶体学的规则，这是不可能的。|许多同行都不肯相信他。",
    read="On the eighth of April 1982, the materials scientist Dan Shekht-man| was studying a rapidly cooled alloy| of aluminium and manganese.| In its diffraction pattern he saw ten-fold spots.| The crystal rules said this could not be.| Many colleagues refused to believe him.")
say("f_nobel",
    "He had found a quasicrystal:| ordered, but never repeating, like Penrose's tiles.| In 1992 the definition of a crystal was rewritten to make room for it,| and in 2011 he received the Nobel Prize in Chemistry.",
    "他发现的是准晶：|有序，却从不重复，就像彭罗斯的瓷砖。|1992年，“晶体”的定义被改写，为它留出了位置；|2011年，他获得诺贝尔化学奖。", 0.8)
say("f_isfahan",
    "Artisans may have been there first.| The Darb-i Imam shrine in Isfahan, built in 1453,| is decorated with girih:| star-and-polygon patterns made from a few standard tiles.",
    "工匠们或许更早就到过那里。|伊斯法罕的达布伊玛目圣陵建于1453年，|装饰着“吉里赫”图案：|由几种标准瓷砖拼成的星形与多边形图案。",
    read="Artisans may have been there first.| The Darb-e Ee-mahm shrine in Isfahan, built in 1453,| is decorated with girih:| star-and-polygon patterns made from a few standard tiles.")
say("f_lu",
    "In 2007, the physicists Peter Lu and Paul Steinhardt| showed that one of its panels| can be read as a nearly perfect quasi-periodic pattern,| more than five hundred years before Penrose.| How much the makers understood is still debated.",
    "2007年，物理学家彼得·卢和保罗·斯坦哈特|指出，其中一块壁板|可以看作近乎完美的准周期图案，|比彭罗斯早了五百多年。|当年的工匠究竟理解多少，至今仍有争论。", 1.2)

# ================================================================== IV · seventeen
chapter("seventeen", "IV · The seventeen", "四 · 十七种")
say("s_intro",
    "Now, the seventeen themselves.| Each has two names.| The crystallographers' symbol, like p4g,| and the mathematician John Conway's orbifold symbol, like 4*2.",
    "现在，来看这十七种本身。|每一种都有两个名字：|晶体学家用的国际符号，比如 p4g，|以及数学家约翰·康威的轨形符号，比如 4*2。",
    read="Now, the seventeen themselves.| Each has two names.| The crystallographers' symbol, like pee four gee,| and the mathematician John Conway's orbifold symbol, like four star two.")
say("s_key",
    "On the patterns, a lens, triangle, square or hexagon| marks a centre of two, three, four or six-fold rotation.| Solid lines are mirrors, and dashed lines are glide axes.| We will go by the highest order of rotation:| one, two, four, three, then six.",
    "在图案上，梭形、三角形、正方形、六边形|分别标出二重、三重、四重、六重旋转中心。|实线是镜线，虚线是滑移反射轴。|我们按最高旋转阶来排：|一、二、四、三，然后是六。", 0.8)

# ---- no rotation
say("g_p1",
    "p1, or o, is the simplest: translations and nothing else.| Turn it, flip it, and it no longer fits;| only sliding works.| One motif, copied across a slanted grid, all facing the same way.| A medieval painted pattern of single sprigs, set in rows, is p1.",
    "p1，康威记作 o，是最简单的一种：只有平移，别无其他。|转一转、翻一翻，就对不上了；|只有滑动才行。|一个图形沿倾斜的网格复制，朝向全都一样。|中世纪彩绘图案里一枝枝小花排成行，就是 p1。", 0.8,
    read="pee one, or oh, is the simplest: translations and nothing else.| Turn it, flip it, and it no longer fits;| only sliding works.| One motif, copied across a slanted grid, all facing the same way.| A medieval painted pattern of single sprigs, set in rows, is pee one.")
say("g_pm",
    "pm, or **, adds mirrors, all parallel to each other.| Fold the pattern along any mirror line,| and the two halves meet exactly.| Every motif is reflected into a matching twin beside it.| Rows of five-pointed stars on an Egyptian ceiling are pm.",
    "pm，康威记作 **，加入了镜线，而且彼此平行。|沿任意一条镜线对折，|两边恰好完全重合。|每个图形都被反射出一个对称的孪生兄弟。|埃及墓室天花板上一排排的五角星，就是 pm。", 0.8,
    read="pee em, or star star, adds mirrors, all parallel to each other.| Fold the pattern along any mirror line,| and the two halves meet exactly.| Every motif is reflected into a matching twin beside it.| Rows of five-pointed stars on an Egyptian ceiling are pee em.")
say("g_pg",
    "pg, or ××, has glide reflections but no mirrors.| Fold it along a glide axis and nothing matches,| until you also slide it half a step.| It is the footprint pattern, repeated row after row.",
    "pg，康威记作 ××，有滑移反射，却没有镜线。|沿滑移反射轴对折，什么也对不上，|除非再滑动半步。|这就是脚印的规律，一行接一行地重复。", 0.8,
    read="pee gee, or cross cross, has glide reflections but no mirrors.| Fold it along a glide axis and nothing matches,| until you also slide it half a step.| It is the footprint pattern, repeated row after row.")
say("g_cm",
    "cm, or *×, has parallel mirrors and, between them, glides.| Each row is a mirror image of itself,| and each row sits half a step along from the next.| That stagger is the centred rectangular lattice.| The fleurs-de-lis scattered in offset rows| on old French fabrics are cm.",
    "cm，康威记作 *×，有平行的镜线，镜线之间还有滑移反射轴。|每一行都关于自身镜像对称，|而相邻两行彼此错开半步。|这种错开，正来自有心矩形晶格。|法国古织物上错行排列的鸢尾花纹，|就是 cm。", 0.8,
    read="see em, or star cross, has parallel mirrors and, between them, glides.| Each row is a mirror image of itself,| and each row sits half a step along from the next.| That stagger is the centred rectangular lattice.| The fleurs-de-lis scattered in offset rows| on old French fabrics are see em.")

# ---- two-fold
say("g_p2",
    "p2, or 2222, adds half-turns.| Spin the pattern half a turn about the right point,| and it lands on itself.| There are four different kinds of two-fold centre,| which is what the four twos record.| On another ceiling from the same tombs,| rows of rosettes and running spirals make p2.",
    "p2，康威记作 2222，加入了半圈旋转。|绕合适的点把图案转半圈，|它就与自身重合。|它有四类不同的二重旋转中心，|四个 2 记录的就是它们。|同一批墓室的另一片天花板上，|一排排花饰和连绵的螺旋，构成 p2。", 0.8,
    read="pee two, or two two two two, adds half-turns.| Spin the pattern half a turn about the right point,| and it lands on itself.| There are four different kinds of two-fold centre,| which is what the four twos record.| On another ceiling from the same tombs,| rows of rosettes and running spirals make pee two.")
say("g_pmm",
    "pmm, or *2222, has mirrors in two perpendicular directions.| It is the symmetry of a plain rectangle,| repeated across the plane.| Wherever two mirrors cross there is a half-turn.| A grid of rectangular tiles, like bricks in stack bond, is pmm.",
    "pmm，康威记作 *2222，有两个互相垂直方向的镜线。|这正是一个普通矩形的对称，|在整个平面上重复。|两条镜线相交之处，就有一个二重旋转中心。|矩形瓷砖排成的整齐网格，比如对缝砌的砖，就是 pmm。", 0.8,
    read="pee em em, or star two two two two, has mirrors in two perpendicular directions.| It is the symmetry of a plain rectangle,| repeated across the plane.| Wherever two mirrors cross there is a half-turn.| A grid of rectangular tiles, like bricks in stack bond, is pee em em.")
say("g_pmg",
    "pmg, or 22*, has mirrors in one direction| and glides in the other.| Each motif has a mirror twin beside it,| and an upside-down twin half a step along.| Its half-turn centres sit between the mirrors, never on them.| Egyptian painters made it from lotus flowers| pointing alternately up and down.",
    "pmg，康威记作 22*，一个方向上有镜线，|另一个方向上有滑移反射。|每个图形旁边有一个镜像孪生，|半步之外还有一个倒过来的孪生。|它的二重旋转中心位于镜线之间，从不落在镜线上。|埃及画师用莲花画出了它，|一朵朝上，一朵朝下，交替排列。", 0.8,
    read="pee em gee, or two two star, has mirrors in one direction| and glides in the other.| Each motif has a mirror twin beside it,| and an upside-down twin half a step along.| Its half-turn centres sit between the mirrors, never on them.| Egyptian painters made it from lotus flowers| pointing alternately up and down.")
say("g_pgg",
    "pgg, or 22×, has glides in two directions and half-turns,| but no mirrors at all.| Every brick is flipped and shifted into its neighbour,| yet no line divides the pattern into mirror halves.| It is the herringbone:| the parquet floors and brick paths| where blocks zigzag at right angles.",
    "pgg，康威记作 22×，两个方向都有滑移反射，还有二重旋转，|却没有一条镜线。|每块砖都经过翻转和错位，变成它的邻居，|却没有任何一条线能把图案分成镜像的两半。|它就是人字纹：|镶木地板和砖铺小路上，|砖块以直角来回交错。", 0.8,
    read="pee gee gee, or two two cross, has glides in two directions and half-turns,| but no mirrors at all.| Every brick is flipped and shifted into its neighbour,| yet no line divides the pattern into mirror halves.| It is the herringbone:| the parquet floors and brick paths| where blocks zigzag at right angles.")
say("g_cmm",
    "cmm, or 2*22, has perpendicular mirrors on the centred lattice,| with extra half-turns that lie off the mirrors.| It is pmm's staggered cousin,| just as cm is the staggered cousin of pm.| The diamond panes of a leaded window are cmm,| and so is the common brick wall, in running bond.",
    "cmm，康威记作 2*22，在有心晶格上有互相垂直的镜线，|另外还有不在镜线上的二重旋转中心。|它是 pmm 错开排列的表亲，|正如 cm 是 pm 错开排列的表亲。|铅条花窗上的菱形玻璃是 cmm，|最常见的错缝砌砖墙也是。", 0.8,
    read="see em em, or two star two two, has perpendicular mirrors on the centred lattice,| with extra half-turns that lie off the mirrors.| It is pee em em's staggered cousin,| just as see em is the staggered cousin of pee em.| The diamond panes of a leaded window are see em em,| and so is the common brick wall, in running bond.")

# ---- four-fold
say("g_p4",
    "p4, or 442, brings quarter-turns, on a square lattice.| No mirrors, so everything swirls one way.| Its quarter-turn centres come in two kinds,| with half-turn centres between them.| That is exactly what 442 says.| Spirals all turning one way round rosettes,| painted on yet another Egyptian ceiling, are p4.",
    "p4，康威记作 442，在正方晶格上加入了四分之一圈的旋转。|没有镜线，所以一切都朝一个方向旋转。|它的四重旋转中心分为两类，|两者之间还有二重旋转中心。|这正是 442 的含义。|又一片埃及天花板上，螺旋绕着花饰，|全都朝一个方向旋转，这就是 p4。", 0.8,
    read="pee four, or four four two, brings quarter-turns, on a square lattice.| No mirrors, so everything swirls one way.| Its quarter-turn centres come in two kinds,| with half-turn centres between them.| That is exactly what four four two says.| Spirals all turning one way round rosettes,| painted on yet another Egyptian ceiling, are pee four.")
say("g_p4m",
    "p4m, or *442, is the square with all its mirrors:| across the sides and along the diagonals,| with every rotation centre on a mirror.| A plain grid of square tiles already has all of it.| Many Islamic tile panels of eight-pointed stars are p4m.",
    "p4m，康威记作 *442，是带着全部镜线的正方形：|有平行于边的，也有沿对角线的，|每个旋转中心都在镜线上。|一片普通的正方形瓷砖网格，就已经具备了这一切。|许多由八角星组成的伊斯兰瓷砖壁板，就是 p4m。", 0.8,
    read="pee four em, or star four four two, is the square with all its mirrors:| across the sides and along the diagonals,| with every rotation centre on a mirror.| A plain grid of square tiles already has all of it.| Many Islamic tile panels of eight-pointed stars are pee four em.")
say("g_p4g",
    "p4g, or 4*2, has quarter-turns that lie off the mirrors,| so the pattern twists, yet still reflects,| with the mirrors forming a grid of squares| turned at forty-five degrees.| Basket-weave paving, pairs of bricks turning by a right angle, is p4g.",
    "p4g，康威记作 4*2，它的四重旋转中心不在镜线上，|因此图案既有旋转的扭动，又有镜像，|镜线围成一格格|转了四十五度的正方形。|编篮式铺砖，两两一组、互成直角，就是 p4g。", 0.8,
    read="pee four gee, or four star two, has quarter-turns that lie off the mirrors,| so the pattern twists, yet still reflects,| with the mirrors forming a grid of squares| turned at forty-five degrees.| Basket-weave paving, pairs of bricks turning by a right angle, is pee four gee.")

# ---- three-fold
say("g_p3",
    "p3, or 333, has three different kinds of three-fold centre| on the hexagonal lattice, and no mirrors.| Turn a third of a turn about any of them,| and the pattern returns.| Paving stones with curved edges,| all turning the same way, are p3.",
    "p3，康威记作 333，在六角晶格上有三类不同的三重旋转中心，|没有镜线。|绕其中任何一个转三分之一圈，|图案都能复原。|边缘弯曲的铺路石，|全都朝同一方向旋转，就是 p3。", 0.8,
    read="pee three, or three three three, has three different kinds of three-fold centre| on the hexagonal lattice, and no mirrors.| Turn a third of a turn about any of them,| and the pattern returns.| Paving stones with curved edges,| all turning the same way, are pee three.")
say("g_p3m1",
    "p3m1, or *333, adds mirrors in three directions,| cutting the plane into equilateral triangles,| and every three-fold centre lies on a mirror.| Wherever mirrors meet, they meet at sixty degrees.| Persian tiles of hexagons and triangles,| the triangles in two alternating colours, are p3m1.",
    "p3m1，康威记作 *333，加入了三个方向的镜线，|把平面分割成一个个等边三角形，|而且每个三重旋转中心都在镜线上。|镜线相交之处，夹角都是六十度。|由六边形和三角形组成的波斯瓷砖，|三角形两种颜色交替，就是 p3m1。", 0.8,
    read="pee three em one, or star three three three, adds mirrors in three directions,| cutting the plane into equilateral triangles,| and every three-fold centre lies on a mirror.| Wherever mirrors meet, they meet at sixty degrees.| Persian tiles of hexagons and triangles,| the triangles in two alternating colours, are pee three em one.")
say("g_p31m",
    "p31m, or 3*3, also has mirrors in three directions,| but one kind of three-fold centre lies off them.| The other kind sits where three mirrors cross.| This is the easiest pair to confuse.| In a Persian glazed tile that Owen Jones printed in 1856,| three-petalled flowers sit on the mirrors,| and pinwheels of green diamonds turn between them.",
    "p31m，康威记作 3*3，同样有三个方向的镜线，|但有一类三重旋转中心不在镜线上。|另一类则位于三条镜线的交点上。|这是最容易弄混的一对。|欧文·琼斯1856年收录的一块波斯釉面砖上，|三瓣花坐落在镜线上，|绿色菱形组成的风车在它们之间旋转。", 0.8,
    read="pee three one em, or three star three, also has mirrors in three directions,| but one kind of three-fold centre lies off them.| The other kind sits where three mirrors cross.| This is the easiest pair to confuse.| In a Persian glazed tile that Owen Jones printed in 1856,| three-petalled flowers sit on the mirrors,| and pinwheels of green diamonds turn between them.")

# ---- six-fold
say("g_p6",
    "p6, or 632, has six-fold, three-fold and two-fold centres,| like p3 and p2 combined,| and no mirrors.| Six, three, two: the Conway name simply lists its centres.| Moorish bands whirling round six-petalled rosettes,| all one way, are p6.",
    "p6，康威记作 632，有六重、三重和二重旋转中心，|好比 p3 和 p2 合在一起，|没有镜线。|六、三、二：康威的名字列出的正是这些中心。|摩尔式饰带绕着六瓣花饰回旋，|全都朝同一方向，就是 p6。", 0.8,
    read="pee six, or six three two, has six-fold, three-fold and two-fold centres,| like pee three and pee two combined,| and no mirrors.| Six, three, two: the Conway name simply lists its centres.| Moorish bands whirling round six-petalled rosettes,| all one way, are pee six.")
say("g_p6m",
    "And p6m, or *632, has the most symmetry of all:| every rotation and every mirror the hexagon allows.| Its mirrors cut the plane into triangles| with angles of thirty, sixty and ninety degrees.| A Chinese star lattice that Owen Jones printed is p6m,| and so is the bees' honeycomb.",
    "最后是 p6m，康威记作 *632，它的对称最多：|六边形所容许的每一种旋转、每一条镜线，它都有。|它的镜线把平面切成一个个三角形，|角度分别是三十度、六十度和九十度。|欧文·琼斯收录的一种中国星形格纹是 p6m，|蜜蜂的蜂巢也是。", 1.0,
    read="And pee six em, or star six three two, has the most symmetry of all:| every rotation and every mirror the hexagon allows.| Its mirrors cut the plane into triangles| with angles of thirty, sixty and ninety degrees.| A Chinese star lattice that Owen Jones printed is pee six em,| and so is the bees' honeycomb.")

say("s_fedorov",
    "That is the whole list.| The first complete proof that it is complete| came in 1891, from the Russian crystallographer Evgraf Fedorov.",
    "这就是全部名单。|第一个证明这份名单完整无缺的，|是1891年俄国晶体学家叶夫格拉夫·费多罗夫。",
    read="That is the whole list.| The first complete proof that it is complete| came in 1891, from the Russian crystallographer Yev-graf Fyodorov.")
say("s_230",
    "In the same year,| Fedorov and the German mathematician Arthur Schoenflies,| working separately and comparing notes,| completed the list for three dimensions:| 230 space groups.",
    "同一年，|费多罗夫和德国数学家阿图尔·熊夫利斯|各自独立工作，又互相核对，|完成了三维空间的名单：|二百三十个空间群。", 1.2,
    read="In the same year,| Fyodorov and the German mathematician Arthur Shern-fleece,| working separately and comparing notes,| completed the list for three dimensions:| two hundred and thirty space groups.")

# ================================================================== V · why 17
chapter("why17", "V · Why exactly seventeen", "五 · 为什么恰好十七种")
say("w_polya",
    "In 1924, the Hungarian mathematician George Pólya| published a paper on crystal symmetry in the plane.| With it came a plate of seventeen patterns, one for each group.| In the same journal that year, the Swiss crystallographer Paul Niggli| set out the plane groups too.",
    "1924年，匈牙利数学家乔治·波利亚|发表了一篇关于平面晶体对称的论文，|附了一幅图版，画着十七个图案，每个群一个。|同一年、同一份期刊上，瑞士晶体学家保罗·尼格利|也系统列出了这些平面群。",
    read="In 1924, the Hungarian mathematician George Pole-ya| published a paper on crystal symmetry in the plane.| With it came a plate of seventeen patterns, one for each group.| In the same journal that year, the Swiss crystallographer Paul Nig-lee| set out the plane groups too.")
say("w_escher",
    "A young Dutch artist, M. C. Escher,| had been drawn to the tiles of the Alhambra in 1922,| and went back in 1936 to copy them.| His half-brother, a geologist, sent him Pólya's paper.| Escher could not follow the mathematics,| but he copied the seventeen drawings by hand.",
    "荷兰青年艺术家埃舍尔，|1922年就被阿尔罕布拉宫的瓷砖吸引，|1936年又回去临摹。|他同父异母的哥哥是一位地质学家，给他寄来了波利亚的论文。|埃舍尔看不懂其中的数学，|却把那十七幅图一笔一笔地临摹了下来。",
    read="A young Dutch artist, M. C. Esher,| had been drawn to the tiles of the Alhambra in 1922,| and went back in 1936 to copy them.| His half-brother, a geologist, sent him Pole-ya's paper.| Esher could not follow the mathematics,| but he copied the seventeen drawings by hand.")
say("w_notebooks",
    "Then, in 1941 and 1942, in wartime,| he filled notebooks with his own system for dividing the plane,| worked out without the professionals' language.| Those notebooks became the foundation of his later tessellations.",
    "后来，在1941到1942年的战时，|他在笔记本里写满了一套自己划分平面的体系，|完全不借助专业术语。|这些笔记本，成了他后来那些镶嵌作品的基础。",
    0.8)
say("w_thurston",
    "A generation later,| mathematicians found a way to see all seventeen at once.| In the late 1970s, William Thurston developed the idea of an orbifold.",
    "一代人之后，|数学家们找到了一种一眼看全十七种的方法。|二十世纪七十年代末，威廉·瑟斯顿发展出了“轨形”的概念。",
    read="A generation later,| mathematicians found a way to see all seventeen at once.| In the late nineteen-seventies, William Thurston developed the idea of an orbifold.")
say("w_fold",
    "Take a pattern and fold it up,| so that every point is glued to all its copies.| What is left is a small surface:| mirrors become edges, rotation centres become cone points,| and glides can give it a twist, like a Möbius band.",
    "把一个图案折叠起来，|让每个点都和它所有的副本粘在一起。|剩下的是一小块曲面：|镜线变成了边缘，旋转中心变成了锥点，|滑移反射则可能让它扭转，就像莫比乌斯带。",
    read="Take a pattern and fold it up,| so that every point is glued to all its copies.| What is left is a small surface:| mirrors become edges, rotation centres become cone points,| and glides can give it a twist, like a Mobius band.")
say("w_conway",
    "John Conway wrote these features down as a short code.| A star marks mirrors.| Numbers before the star are rotation centres off any mirror,| numbers after it are corners where mirrors meet,| an o is a handle, and a cross is what Conway called a miracle.",
    "约翰·康威把这些特征写成了一串简短的符号。|星号表示镜线。|星号前的数字，是不在任何镜线上的旋转中心；|星号后的数字，是镜线相交的角点；|o 表示一个“环柄”，叉号则是康威所说的“奇迹”。",
    read="John Conway wrote these features down as a short code.| A star marks mirrors.| Numbers before the star are rotation centres off any mirror,| numbers after it are corners where mirrors meet,| an oh is a handle, and a cross is what Conway called a miracle.")
say("w_cost",
    "Then comes his magic theorem.| Give each feature a cost:| a handle costs 2, a star or a cross 1,| a rotation centre of order n costs (n−1)/n,| and a mirror corner of order n half as much.",
    "接下来是他的“魔法定理”。|给每个特征定一个代价：|环柄算 2，星号或叉号各算 1，|n 重旋转中心算 (n−1)/n，|n 重镜线角点只算它的一半。",
    read="Then comes his magic theorem.| Give each feature a cost:| a handle costs two, a star or a cross one,| a rotation centre of order n costs n minus one over n,| and a mirror corner of order n half as much.")
say("w_two",
    "For a pattern that repeats across the whole plane,| the costs always add up to exactly two.| Not a little more, not a little less.",
    "对于一个在整个平面上重复的图案，|这些代价加起来总是恰好等于 2。|不多一点，也不少一点。", 0.8)
say("w_example",
    "Try 632: five-sixths, plus two-thirds, plus one-half. Two.| Try *632: one for the star,| then five-twelfths, one-third and one-quarter. Two again.",
    "试试 632：六分之五，加三分之二，加二分之一，等于 2。|再试 *632：星号算 1，|再加十二分之五、三分之一和四分之一，又是 2。",
    read="Try six three two: five-sixths, plus two-thirds, plus one-half. Two.| Try star six three two: one for the star,| then five-twelfths, one-third and one-quarter. Two again.")
say("w_count",
    "So the question 'how many wallpaper groups?'| becomes a small puzzle:| in how many ways can these costs make exactly two?| Every feature costs at least a quarter, so only a few can fit.| Go through every possibility, and you find seventeen solutions.| Each one is a wallpaper group, and each group is one solution.",
    "于是，“壁纸群有多少个？”|就变成了一道小小的谜题：|这些代价有多少种方式恰好凑成 2？|每个特征的代价至少是四分之一，能放进去的没有几个。|把所有可能逐一试过，你会得到十七个解。|每个解都是一个壁纸群，每个群也恰好对应一个解。")
say("w_restriction",
    "The crystallographic restriction even falls out for free.| No five-fold centre ever completes a sum of exactly two.| Seventeen is not a convention. It is arithmetic.",
    "晶体学限制也顺带出现了：|五重旋转中心永远凑不出恰好等于 2 的和。|十七，不是人为的约定，而是算术的结果。", 1.2)

# ================================================================== VI · spot
chapter("spot", "VI · Spot the group", "六 · 认出它的群")
say("p_doris",
    "How do you name the group of a pattern you meet in the street?| In 1978, the mathematician Doris Schattschneider| published a guide that is still in use,| a short chain of questions.",
    "在街上遇到一个图案，怎样说出它属于哪个群？|1978年，数学家多丽丝·沙特施奈德|发表了一份至今仍在使用的指南，|一串简短的问题。",
    read="How do you name the group of a pattern you meet in the street?| In 1978, the mathematician Doris Shat-shny-der| published a guide that is still in use,| a short chain of questions.")
say("p_steps",
    "First: what is the smallest turn that brings the pattern back?| Second: are there mirrors?| Third: are there glides that are not on mirrors?| And last: do the rotation centres lie on the mirrors, or between them?| A few answers lead to exactly one of the seventeen.",
    "第一：最少转多少，图案就能复原？|第二：有没有镜线？|第三：有没有不在镜线上的滑移反射轴？|最后：旋转中心是在镜线上，还是在镜线之间？|几个回答，就能锁定十七种中的唯一一种。", 0.8)
say("q1_ask",
    "Try it. A brick wall, laid in running bond.",
    "来试试。一面错缝砌筑的砖墙。", 3.0)
say("q1_ans",
    "Half-turns, mirrors both ways, and some centres off the mirrors: cmm.",
    "有二重旋转，两个方向都有镜线，还有不在镜线上的中心：cmm。", 0.8,
    read="Half-turns, mirrors both ways, and some centres off the mirrors: see em em.")
say("q2_ask",
    "A honeycomb.",
    "蜂巢。", 3.0)
say("q2_ans",
    "Six-fold turns and mirrors through every centre: p6m.",
    "六重旋转，每个中心都有镜线穿过：p6m。", 0.8,
    read="Six-fold turns and mirrors through every centre: pee six em.")
say("q3_ask",
    "A floor of octagons and small squares.",
    "由八边形和小正方形铺成的地面。", 3.0)
say("q3_ans",
    "Quarter-turns, and every centre on a mirror: p4m.",
    "四重旋转，每个中心都在镜线上：p4m。", 0.8,
    read="Quarter-turns, and every centre on a mirror: pee four em.")
say("q4_ask",
    "Two sizes of square tile, in the pattern sometimes called hopscotch.",
    "两种大小的正方形瓷砖，铺成有时被称为“跳房子”的图案。", 3.0)
say("q4_ans",
    "Quarter-turns, but no mirrors at all: p4.",
    "有四重旋转，却完全没有镜线：p4。", 0.8,
    read="Quarter-turns, but no mirrors at all: pee four.")
say("q5_ask",
    "And a parquet floor, laid in herringbone.",
    "最后，一片人字纹拼花地板。", 3.0)
say("q5_ans",
    "Half-turns and glides in two directions, but no mirrors: pgg.",
    "有二重旋转，两个方向都有滑移反射，却没有镜线：pgg。", 0.8,
    read="Half-turns and glides in two directions, but no mirrors: pee gee gee.")
say("p_alhambra",
    "Now a famous question.| Does the Alhambra, the Moorish palace in Granada,| contain all seventeen groups?| It is often said that it does.",
    "现在来看一个著名的问题。|格拉纳达的摩尔式宫殿阿尔罕布拉宫，|是否包含全部十七种对称群？|常有人说，是的。")
say("p_dispute",
    "Some researchers have claimed to find every one.| Others, including the geometer Branko Grünbaum in 2006,| looked again and could not.| Much depends on what you count:| whether colours matter, and how strictly you read each design.| It is a real disagreement, and it is still open.",
    "有些研究者声称找到了全部十七种。|另一些人，包括几何学家布兰科·格伦鲍姆在2006年，|重新查看之后却没能找全。|这在很大程度上取决于怎么数：|颜色算不算，对每个图案又该读得多严格。|这是一个真实存在的分歧，至今没有定论。", 1.2,
    read="Some researchers have claimed to find every one.| Others, including the geometer Branko Groon-bowm in 2006,| looked again and could not.| Much depends on what you count:| whether colours matter, and how strictly you read each design.| It is a real disagreement, and it is still open.")

# ================================================================== closing
chapter("close", "Closing", "尾声")
say("c_laue",
    "In 1912, Max von Laue had an idea:| if crystals are lattices, X-rays passing through them| should scatter into a pattern of spots.| Walter Friedrich and Paul Knipping tried it, and the spots appeared.",
    "1912年，马克斯·冯·劳厄提出一个设想：|如果晶体是晶格，X射线穿过它们时，|就应当散射出一组斑点。|瓦尔特·弗里德里希和保罗·克尼平做了实验，斑点果然出现了。",
    read="In 1912, Max von Lowe-uh had an idea:| if crystals are lattices, X-rays passing through them| should scatter into a pattern of spots.| Walter Freed-rick and Paul Knipping tried it, and the spots appeared.")
say("c_inside",
    "For the first time,| people could see the repeating order inside matter.| The lattices Haüy had imagined were real.",
    "人们第一次|看见了物质内部重复的秩序。|阿羽依当年想象的晶格，是真实存在的。",
    read="For the first time,| people could see the repeating order inside matter.| The lattices Ah-wee had imagined were real.")
say("c_space",
    "Today, every crystal structure that chemists solve| is filed under one of the 230 space groups,| the three-dimensional cousins of our seventeen.",
    "今天，化学家解出的每一种晶体结构，|都归入二百三十个空间群中的某一个，|它们是这十七种的三维亲戚。",
    read="Today, every crystal structure that chemists solve| is filed under one of the two hundred and thirty space groups,| the three-dimensional cousins of our seventeen.")
say("c_walls",
    "The tile cutters of Isfahan,| the carpenters of Suzhou and the weavers of Lyon| never needed the proof.| They found the possibilities by hand, by eye, and by patience.| Mathematics came later, to tell them how many there were to find.",
    "伊斯法罕的瓷砖匠、|苏州的木匠、里昂的织工，|从来不需要这个证明。|他们靠双手、靠眼力、靠耐心，找到了这些可能。|数学后来才赶到，告诉他们：可能性一共有多少种。", 1.0)
say("c_look",
    "So the next time you stand on a tiled floor,| look down and ask:| how does it repeat?| It is one of only seventeen.",
    "所以，下次你站在一片瓷砖地面上，|不妨低头问一问：|它是怎样重复的？|它一定是这十七种之一。", 1.6)
say("c_credit",
    "This video was created by Uio and Claude. Thanks for watching!",
    "本视频由 Uio 与 Claude 制作。感谢观看！", 2.0)

KEYS = {line["key"]: i for i, line in enumerate(LINES)}
