"""The narration. "|" marks where one caption gives way to the next; English and Chinese break together."""

LINES, CHAPTERS = [], []


def chapter(key, en, zh):
    CHAPTERS.append((len(LINES), key, en, zh))


def say(key, en, zh, gap=0.55, read=None):
    """gap: silence after the line. read: wording for the voice where spelling misleads it."""
    LINES.append({"key": key, "en": en, "zh": zh, "gap": gap, "read": read or en})


# ------------------------------------------------------------------ cold open
chapter("open", "", "")
say("o_three",
    "Switch on a current, and a compass needle beside the wire swings round.| Rub a balloon on your hair, and the hair rises to meet it.| Light a candle, and its light crosses the room to your eye.",
    "接通电流，导线旁的指南针会转过来。|气球在头发上蹭几下，头发就会飘起来贴向它。|点一支蜡烛，它的光会穿过房间来到你眼里。", 0.8)
say("o_one",
    "For most of history these looked like three different things.| In the 1860s, one man showed that they are one.",
    "在人类历史的大部分时间里，这像是三件毫不相干的事。|19世纪60年代，有一个人证明了它们本是一回事。", 0.7)
say("o_maxwell",
    "James Clerk Maxwell wrote the laws of electricity and magnetism as a handful of equations.| Out of them came a wave,| and the wave travelled at the speed of light.",
    "詹姆斯·克拉克·麦克斯韦把电和磁的规律写成了几个方程。|从这些方程里推出了一种波，|而这种波的速度，正是光速。", 1.0)

# ------------------------------------------------------------------ title
chapter("title", "", "")
say("t_name",
    "Maxwell's equations.| Four short lines| behind every radio, every electric motor and every ray of light.",
    "麦克斯韦方程组。|短短四行，|背后是每一台收音机、每一台电动机和每一束光。", 0.7)
say("t_plan",
    "Let's read them one at a time,| see what each one says in plain words,| and then watch them make light.",
    "我们一行一行地读，|看看每一行用大白话说的是什么，|再看它们怎样造出光来。", 1.0)

# ------------------------------------------------------------------ 1 fields
chapter("fields", "Lines of force", "力线")
say("f_amber",
    "Start with charge.| Rub amber with fur, and it picks up bits of straw.| The Greek word for amber, elektron, gave electricity its name.",
    "从电荷说起。|用毛皮摩擦琥珀，它就能吸起碎草屑。|希腊语里的“琥珀”一词 elektron，就是“电”这个词的来源。",
    read="Start with charge.| Rub amber with fur, and it picks up bits of straw.| The Greek word for amber, ay-LEK-tron, gave electricity its name.")
say("f_two",
    "There are two kinds of charge, positive and negative.| Like charges push each other away, and opposite charges pull together.| In 1785 Charles-Augustin de Coulomb measured the force with a twisting thread:| it falls off with the square of the distance.",
    "电荷有两种：正电荷和负电荷。|同种电荷相互排斥，异种电荷相互吸引。|1785年，库仑用一根会扭转的细丝测出了这个力：|它与距离的平方成反比。")
say("f_how",
    "But how does one charge know that the other is there?| Michael Faraday, a bookbinder's apprentice who became the finest experimenter of his age,| answered with a picture.",
    "可是，一个电荷怎么“知道”另一个电荷在那里？|法拉第原本是装订书籍的学徒，后来成了那个时代最杰出的实验家。|他用一幅图回答了这个问题。", 0.7)
say("f_filings",
    "Scatter iron filings around a magnet, and they line up along curves.| Faraday called them lines of force.| He believed they were real,| something filling the space between the magnet and whatever it pulls.",
    "在磁铁周围撒上铁屑，它们会沿着一条条曲线排列。|法拉第把这些曲线叫作“力线”。|他相信它们真实存在，|充满了磁铁与它所吸引的东西之间的空间。")
say("f_field",
    "Today we call this a field.| At every point in space the electric field is an arrow,| showing the push that a small positive charge would feel there.",
    "今天我们把它叫作“场”。|在空间的每一点，电场都是一个箭头，|表示一个小正电荷在那里会受到的推力。")
say("f_key",
    "In this film electric fields are drawn in gold, and magnetic fields in blue.| The grain runs the way the arrows point,| and glows brighter where the field is stronger.",
    "在这部影片里，电场画成金色，磁场画成蓝色。|纹理顺着箭头的方向流动，|场越强的地方，纹理越亮。", 0.7)
say("f_maxwell",
    "Faraday knew almost no mathematics.| Maxwell, forty years younger, set out to turn his pictures into equations.| The four that came out of it are the subject of this film.",
    "法拉第几乎不懂数学。|比他小四十岁的麦克斯韦，决心把他的图景变成方程。|由此得到的四个方程，就是这部影片要讲的内容。", 1.0)

# ------------------------------------------------------------------ 2 gauss
chapter("gauss", "Where field lines begin", "场线从哪里开始")
say("g_first",
    "The first equation is about where electric field lines start and where they stop.",
    "第一个方程讲的是：电场线从哪里开始，又在哪里结束。", 0.6)
say("g_bubble",
    "Draw a closed surface, a bubble around some part of space.| Add up the field passing outward through it,| and subtract the field passing inward.| The total is called the flux.",
    "画一个封闭的曲面，就像把一块空间罩住的气泡。|把穿出曲面的场加起来，|再减去穿进来的场，|得到的总量叫作“通量”。")
say("g_law",
    "Gauss's law says that the flux out of any closed surface| equals the charge inside it,| divided by a constant of nature called epsilon nought.",
    "高斯定律说：穿出任何封闭曲面的电通量，|等于曲面内部的电荷，|再除以一个叫作 ε₀ 的自然常数。")
say("g_cases",
    "Put the bubble around a positive charge, and field streams out.| Around a negative charge, it streams in.| Around an equal pair of opposite charges, all that leaves comes back, and the total is zero.",
    "把气泡罩在正电荷外面，场向外涌出。|罩在负电荷外面，场向内涌入。|罩住一对等量异号的电荷，出去多少就回来多少，总量为零。")
say("g_empty",
    "Move the bubble somewhere with no charge inside.| Field lines pass through it, in on one side and out the other,| and the flux is zero again.",
    "把气泡移到里面没有电荷的地方。|场线从一边进、另一边出，|通量又是零。")
say("g_point",
    "Now shrink the bubble down to a single point.| The same rule becomes a local one.| The divergence, written nabla dot E,| measures how much field spreads out from each point.",
    "现在把气泡缩小到一个点。|同样的规律就变成了“局部”的规律。|散度，写作“∇·E”，|衡量的是场从每一点向外发散了多少。",
    read="Now shrink the bubble down to a single point.| The same rule becomes a local one.| The divergence, written nahbla dot E,| measures how much field spreads out from each point.")
say("g_meaning",
    "So the first line says: electric field lines begin on positive charge,| end on negative charge,| and nowhere else.",
    "所以第一行说的是：电场线从正电荷出发，|终止于负电荷，|除此之外，没有别的起点和终点。", 0.7)
say("g_coulomb",
    "Coulomb's law is hiding inside it.| The flux from one charge spreads over a sphere,| whose area grows with the square of the radius.| So the field must fall with the square of the distance.",
    "库仑定律就藏在其中。|一个电荷发出的通量分布在一个球面上，|而球面的面积随半径的平方增大。|所以电场必然随距离的平方减弱。", 1.0)

# ------------------------------------------------------------------ 3 no monopoles
chapter("monopole", "No loose ends", "没有孤立的磁极")
say("b_second",
    "The second equation looks almost the same.| It is about the magnetic field, B,| and on the right-hand side there is a zero.",
    "第二个方程看上去几乎一样。|它讲的是磁场 B，|而等号右边是零。", 0.6)
say("b_cut",
    "A magnet has a north pole and a south pole.| Cut it in half, and you do not get a north on its own.| You get two smaller magnets, each with both poles.",
    "磁铁有北极，也有南极。|把它切成两半，你得不到一个单独的北极，|而是得到两块小磁铁，各自都有两极。")
say("b_search",
    "No one has ever found a magnetic charge, a so-called monopole,| though physicists have been looking for one for nearly a century.",
    "从来没有人找到过“磁荷”，也就是所谓的磁单极子，|尽管物理学家已经找了将近一百年。")
say("b_closed",
    "So the flux of B out of any closed surface is always zero.| Magnetic field lines have no beginning and no end.| They run through the magnet and back around the outside,| and close on themselves.",
    "所以穿出任何封闭曲面的磁通量永远是零。|磁感线没有起点，也没有终点。|它们穿过磁铁内部，再从外面绕回来，|自己首尾相接。", 1.0)

# ------------------------------------------------------------------ 4 faraday
chapter("faraday", "Change makes a whirlpool", "变化生成旋涡")
say("d_ring",
    "Now the fields begin to move.| On the twenty-ninth of August, 1831,| Faraday wound two coils of wire on opposite sides of an iron ring.",
    "现在，场开始动起来了。|1831年8月29日，|法拉第在一个铁环的两侧各绕了一组线圈。")
say("d_twitch",
    "When he connected a battery to one coil,| a needle on the other coil twitched, and then fell still.| When he disconnected it, the needle twitched the other way.",
    "他把电池接到一组线圈上时，|另一组线圈上的指针抖了一下，随即回到原位。|断开电池时，指针又朝另一边抖了一下。")
say("d_change",
    "A steady magnetic field did nothing.| Only a changing one made a current flow.| Push a magnet into a coil and the meter swings.| Hold the magnet still, and it falls back to zero.",
    "稳定的磁场什么也不做，|只有变化的磁场才能让电流流动。|把磁铁推进线圈，电表的指针就会摆动；|让磁铁停住，指针又回到零。")
say("d_law",
    "The third equation says what is going on.| A changing magnetic field creates an electric field| that curls around it, like a whirlpool.",
    "第三个方程说明了其中的道理：|变化的磁场会产生电场，|这个电场绕着它打转，就像一个旋涡。")
say("d_curl",
    "Curl, written nabla cross E,| measures how strongly a field circulates around each point.| Drop a tiny paddle wheel into the field.| The curl is how fast it would spin.",
    "旋度，写作“∇×E”，|衡量场绕着每一点旋转得有多强。|想象把一个小小的桨轮放进场里，|旋度就是它会转得多快。",
    read="Curl, written nahbla cross E,| measures how strongly a field circulates around each point.| Drop a tiny paddle wheel into the field.| The curl is how fast it would spin.")
say("d_minus",
    "The minus sign gives the direction.| The current that is induced pushes back against the change that made it,| a rule found by Emil Lenz in 1834.",
    "负号给出了方向：|感应出来的电流，总是反抗引起它的那个变化。|这条规律是楞次在1834年发现的。")
say("d_power",
    "Almost all the world's electricity is made this way.| In a power station a turbine spins a magnet inside coils of wire,| and the field through the coils reverses fifty or sixty times a second.",
    "世界上几乎所有的电都是这样发出来的。|在发电站里，涡轮带动磁体在线圈中旋转，|穿过线圈的磁场每秒反转五十次或六十次。")
say("d_more",
    "Transformers, induction hobs and wireless chargers| all run on this one line.",
    "变压器、电磁炉、无线充电器，|靠的都是这一行。", 1.0)

# ------------------------------------------------------------------ 5 ampere-maxwell
chapter("ampere", "The missing term", "缺失的那一项")
say("a_oersted",
    "The fourth equation began with a compass.| In 1820 Hans Christian Ørsted showed that an electric current| turns a compass needle placed nearby.",
    "第四个方程始于一个指南针。|1820年，奥斯特证明了电流|能让旁边的指南针转动。",
    read="The fourth equation began with a compass.| In 1820 Hans Christian Ursted showed that an electric current| turns a compass needle placed nearby.")
say("a_ampere",
    "A current is wrapped in a magnetic field that circles the wire.| Within weeks André-Marie Ampère had begun to turn this into a law:| the curl of B is set by the current passing through.",
    "电流周围环绕着一圈圈磁场。|几周之内，安培就开始把它总结成定律：|B 的旋度由穿过的电流决定。")
say("a_problem",
    "Maxwell found a hole in it.| Charge a capacitor, two metal plates with a gap between them.| Current flows along the wire,| but across the gap, no charge flows at all.",
    "麦克斯韦发现这条定律有个漏洞。|给电容器充电，它是两块中间隔着空隙的金属板。|电流沿着导线流动，|可是在空隙里，根本没有电荷流过。")
say("a_loop",
    "Draw a loop around the wire and stretch a surface across it.| If the surface cuts through the wire, a current passes through it.| Balloon the same surface out between the plates, and none does.| The same loop gives two different answers.",
    "在导线周围画一个圈，再在圈上绷一个曲面。|如果曲面切过导线，就有电流穿过它；|把同一个曲面鼓成气球，从两板之间穿过，就没有电流穿过。|同一个圈，得出了两个不同的答案。")
say("a_fix",
    "Maxwell's answer was to add one term.| Between the plates the electric field is growing.| A changing electric field, he said, also makes a magnetic field,| just as if a current were flowing.",
    "麦克斯韦的办法是加上一项。|在两板之间，电场正在增强。|他说：变化的电场也会产生磁场，|就好像那里有电流在流动一样。")
say("a_displace",
    "He called it the displacement current.| With it, the field around the gap matches the field around the wire,| and the law gives the same answer for every surface.",
    "他把这一项叫作“位移电流”。|有了它，空隙周围的磁场和导线周围的磁场完全衔接，|无论选哪个曲面，定律给出的答案都一样。")
say("a_mirror",
    "Now the last two lines mirror each other.| A changing magnetic field makes an electric field.| A changing electric field makes a magnetic field.",
    "现在，最后两行互为镜像：|变化的磁场产生电场，|变化的电场产生磁场。", 1.0)

# ------------------------------------------------------------------ 6 light
chapter("light", "Light", "光")
say("l_shake",
    "That mirror has a consequence.| Shake a charge up and down, and its electric field changes.| The change makes a magnetic field,| and the change in that makes an electric field again.",
    "这种镜像关系带来了一个后果。|让一个电荷上下振动，它的电场就会变化。|变化的电场产生磁场，|磁场的变化又产生电场。")
say("l_free",
    "The disturbance breaks away from the charge and travels on by itself,| each field keeping the other alive.| Gold and blue, at right angles to each other| and to the direction they move.",
    "这个扰动脱离电荷，独自向前传播，|两种场彼此维持着对方。|金色与蓝色，彼此垂直，|也都垂直于前进的方向。")
say("l_speed",
    "Maxwell could work out how fast it goes.| In empty space his equations combine into a wave equation,| and the speed of the wave is one over the square root of mu nought times epsilon nought.",
    "麦克斯韦能算出它跑得多快。|在真空中，他的方程可以合并成一个波动方程，|波速等于 μ₀ 乘以 ε₀ 的平方根的倒数。",
    read="Maxwell could work out how fast it goes.| In empty space his equations combine into a wave equation,| and the speed of the wave is one over the square root of mew nought times epsilon nought.")
say("l_bench",
    "Those two constants come from experiments on a laboratory bench,| with charged plates and coils of wire.| Nothing in them has anything to do with light.",
    "这两个常数来自实验台上的实验，|用的是带电的金属板和线圈。|它们和光毫无关系。")
say("l_number",
    "With the values measured in his day,| the formula gave about three hundred and ten thousand kilometres a second.| Hippolyte Fizeau had timed light itself at about three hundred and fifteen thousand.",
    "用当时测得的数值代入，|算出来大约是每秒三十一万公里。|而菲佐实测的光速，大约是每秒三十一万五千公里。")
say("l_light",
    "The match was too close to be chance.| Maxwell concluded that light itself is an electromagnetic wave.| Today's values give two hundred and ninety-nine thousand, seven hundred and ninety-two kilometres a second,| the speed of light.",
    "如此接近，不可能是巧合。|麦克斯韦得出结论：光本身就是一种电磁波。|用今天的数值来算，结果是每秒二十九万九千七百九十二公里，|正是光速。", 0.8)
say("l_hertz",
    "Maxwell died in 1879, at forty-eight, before anyone had made such a wave on purpose.| In 1887 Heinrich Hertz made a spark jump across a gap,| and a few metres away, in a loop of wire connected to nothing,| a second tiny spark appeared.",
    "麦克斯韦于1879年去世，年仅四十八岁，那时还没有人有意造出过这种波。|1887年，赫兹让一个火花跳过间隙，|几米之外，一个不与任何东西相连的金属线圈上，|也闪出了一个微小的火花。")
say("l_proof",
    "He measured the waves' length,| showed that they reflect, bend and polarize just like light,| and found them moving at the speed Maxwell had predicted.",
    "他测量了这种波的波长，|证明它们像光一样能反射、折射和偏振，|并发现它们的速度正是麦克斯韦预言的速度。")
say("l_radio",
    "Hertz saw no practical use for them.| Within a decade, Guglielmo Marconi was sending messages with them.",
    "赫兹觉得这些波没有什么实际用途。|不到十年，马可尼就用它们传送起了电报。", 0.7)
say("l_spectrum",
    "Radio, microwaves, infrared, visible light, ultraviolet, X-rays and gamma rays| are all the same wave, with different wavelengths.| The colours your eyes can see| span less than a single octave of it.",
    "无线电波、微波、红外线、可见光、紫外线、X射线和伽马射线，|都是同一种波，只是波长不同。|你的眼睛能看到的颜色，|在其中只占不到一个八度。", 1.0)

# ------------------------------------------------------------------ 7 four lines
chapter("four", "Four lines", "四行")
say("e_twenty",
    "Maxwell himself never wrote these four lines.| His paper of 1865 used twenty equations in twenty unknowns.",
    "麦克斯韦本人从没写过这四行。|他1865年的论文里，用的是含有二十个未知量的二十个方程。")
say("e_heaviside",
    "In the 1880s Oliver Heaviside, a self-taught telegraph engineer,| rewrote them in the language of vectors,| and they took the shape that we use today.",
    "19世纪80年代，自学成才的电报工程师亥维赛|用矢量的语言改写了它们，|才有了我们今天使用的形式。")
say("e_read",
    "Two of them say where fields come from.| Two say how a change in one field makes the other.| Together with the force that fields exert on charges,| they contain all of classical electricity, magnetism and light.",
    "其中两行说的是场从哪里来，|另外两行说的是一种场的变化如何产生另一种场。|再加上场对电荷的作用力，|它们涵盖了全部经典的电、磁和光。")
say("e_einstein",
    "They held one more surprise.| In them the speed of light is simply a constant,| with no mention of who is moving or how fast.| Taking that seriously led Albert Einstein to relativity in 1905.",
    "它们还藏着一个惊喜。|在这些方程里，光速只是一个常数，|根本不管谁在运动、运动得多快。|认真对待这一点，让爱因斯坦在1905年走向了相对论。")
say("e_feynman",
    "Einstein kept pictures of Faraday and Maxwell on the wall of his study.| Richard Feynman guessed that, seen from ten thousand years in the future,| Maxwell's discovery would stand as the most important event of the nineteenth century.",
    "爱因斯坦在书房的墙上挂着法拉第和麦克斯韦的画像。|费曼猜想，从一万年后回头看，|麦克斯韦的发现将是十九世纪最重要的事件。", 0.9)
say("e_close",
    "Every time your phone finds a signal,| a motor turns,| or sunlight warms your face,| these four lines are at work.",
    "每当你的手机找到信号，|每当一台电动机转动，|每当阳光晒暖你的脸，|这四行都在起作用。", 1.6)
say("e_credit",
    "This video was created by Uio and Claude Code. Thanks for watching!",
    "本视频由 Uio 与 Claude Code 制作。感谢观看！", 2.5)

KEYS = {x["key"]: i for i, x in enumerate(LINES)}
assert len(KEYS) == len(LINES)
for x in LINES:
    assert x["en"].count("|") == x["zh"].count("|") == x["read"].count("|"), x["key"]
