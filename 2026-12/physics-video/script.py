"""The narration. "|" marks where one caption gives way to the next; English and Chinese break together."""

LINES, CHAPTERS = [], []


def chapter(key, en, zh):
    CHAPTERS.append((len(LINES), key, en, zh))


def say(key, en, zh, gap=0.6, read=None):
    """gap: silence after the line. read: wording for the voice where spelling misleads it."""
    assert en.count("|") == zh.count("|"), key
    if read:
        assert read.count("|") == en.count("|"), key
    LINES.append({"key": key, "en": en, "zh": zh, "gap": gap, "read": read or en})


# ------------------------------------------------------------------ cold open
chapter("open", "", "")
say("o_drop",
    "Let go of a drop of water, and it falls.| It strikes the surface, and rings spread out,| crossing and passing through one another.",
    "松开一滴水，它就会落下。|它撞上水面，一圈圈涟漪向外扩散，|彼此交错，又彼此穿过。", 0.9)
say("o_ask",
    "Why does it fall? Why do the rings move as they do?| Physics is the search for the rules beneath everything that happens,| from a falling drop to a shining star,| written in the language of mathematics.",
    "它为什么会落下？涟漪为什么这样运动？|物理学，就是去寻找万事万物背后的规则：|从一滴落下的水，到一颗闪耀的恒星，|并用数学的语言把它们写下来。", 0.8)
say("o_works",
    "The astonishing thing is that it works.| A handful of laws, found by curious people over four centuries,| describe almost everything we see.",
    "令人惊叹的是，这条路走通了。|好奇的人们用四个世纪找到的寥寥几条定律，|几乎能描述我们看到的一切。", 1.2)

# ------------------------------------------------------------------ title
chapter("title", "", "")
say("t_name",
    "How the world works.| An introduction to physics.",
    "万物之理。|物理学入门。", 1.0)
say("t_plan",
    "We'll begin with motion and gravity, energy and heat,| then follow the trail through electricity and light,| to relativity, the quantum,| and the smallest pieces of matter.",
    "我们从运动与引力、能量与热说起，|再沿着这条路走过电、磁与光，|走向相对论和量子世界，|直到物质最小的组成。", 1.0)

# ------------------------------------------------------------------ 1 motion
chapter("motion", "Motion", "运动")
say("m_aristotle",
    "For two thousand years, people followed Aristotle.| Heavy things, he taught, fall faster than light ones,| and anything that moves will stop unless something keeps pushing it.",
    "两千年来，人们一直遵循亚里士多德的说法：|重的东西比轻的东西下落得快，|而运动的物体，如果没有东西一直推着，就会停下来。")
say("m_galileo",
    "Around 1600, Galileo Galilei tested these ideas.| He rolled balls down gentle ramps and timed them.| In equal times, the distances grew as one, four, nine, sixteen:| the square of the time.",
    "大约在1600年，伽利略开始检验这些说法。|他让小球沿着平缓的斜面滚下，并测量时间。|在相等的时间里，走过的距离按一、四、九、十六增长——|与时间的平方成正比。", 0.8)
say("m_feather",
    "Without air in the way, everything falls at the same rate.| In 1971, on the Moon, the astronaut David Scott dropped a hammer and a feather,| and they landed together.",
    "如果没有空气阻挡，所有物体下落得一样快。|1971年，宇航员大卫·斯科特在月球上同时松开一把锤子和一根羽毛，|它们一起落了地。", 0.8)
say("m_inertia",
    "Galileo saw something deeper, too.| Motion needs no cause.| A ball rolling on a perfectly smooth floor would roll forever.| Things slow down only because friction and air push back.",
    "伽利略还看到了更深的一层：|运动本身并不需要原因。|一个在绝对光滑的地面上滚动的球，会永远滚下去。|物体之所以会慢下来，只是因为摩擦和空气在阻碍它。")
say("m_newton",
    "Isaac Newton built these insights into three laws.| First, an object keeps its motion unless a force acts on it.| Second, force equals mass times acceleration.| Third, every push comes with an equal push back.",
    "艾萨克·牛顿把这些洞见归纳为三条定律。|第一，除非受到力的作用，物体会保持原来的运动状态。|第二，力等于质量乘以加速度。|第三，每一个推力，都伴随着一个大小相等、方向相反的反推力。")
say("m_rocket",
    "The third law is how a rocket flies.| It throws hot gas down,| and the gas pushes the rocket up.",
    "火箭飞行靠的就是第三定律。|它把炽热的气体向下喷出，|气体则把火箭向上推。", 1.0)

# ------------------------------------------------------------------ 2 gravity
chapter("gravity", "Gravity", "引力")
say("g_apple",
    "Newton then asked a bold question.| Is the force that pulls an apple to the ground| the same force that holds the Moon in its orbit?",
    "接着，牛顿提出了一个大胆的问题：|把苹果拉向地面的力，|和让月球留在轨道上的力，会不会是同一种力？")
say("g_cannon",
    "Imagine firing a cannon from a high mountain.| The faster the ball, the farther it lands.| Fire it fast enough, and the Earth curves away beneath it as fast as it falls.| It never lands. It is in orbit.",
    "想象在一座高山上发射一门大炮。|炮弹越快，落得越远。|只要足够快，地面弯曲远去的速度就和炮弹下落的速度一样快。|它永远不会落地。它进入了轨道。", 0.8)
say("g_law",
    "So the Moon is falling too, all the time.| Newton found that gravity weakens with the square of the distance.| One law explained the apple, the Moon, the tides and the planets.",
    "所以月球其实也在一直下落。|牛顿发现，引力随距离的平方而减弱。|一条定律，就解释了苹果、月球、潮汐和行星。")
say("g_neptune",
    "It was so exact that in 1846, astronomers used it to find a planet no one had seen.| Uranus was straying from its predicted path.| They worked out where an unseen planet must be pulling it from,| pointed a telescope there, and found Neptune.",
    "它精确到了这种程度：1846年，天文学家用它找到了一颗从未有人见过的行星。|天王星总是偏离预测的轨道。|他们算出一颗看不见的行星应该在哪里拉扯它，|把望远镜对准那里，发现了海王星。", 1.0)

# ------------------------------------------------------------------ 3 energy
chapter("energy", "Energy", "能量")
say("e_swing",
    "Watch a pendulum swing.| At the top it pauses; at the bottom it races.| Something is being traded back and forth.",
    "看一个摆来回摆动。|在最高点，它停顿一下；在最低点，它飞驰而过。|有某种东西在来回交换。")
say("e_energy",
    "We call it energy.| Energy of motion, and energy stored by height.| One grows as the other shrinks, and the total stays the same.",
    "我们把它叫作能量。|运动的能量，和由高度储存的能量。|一个增加，另一个就减少，而总量始终不变。")
say("e_forms",
    "Energy takes many forms: chemical, electrical, nuclear, the energy of light.| It can change from one form to another,| but it is never created and never destroyed.",
    "能量有许多形式：化学能、电能、核能、光能。|它可以从一种形式转化为另一种，|但它既不会凭空产生，也不会凭空消失。")
say("e_cradle",
    "Momentum, mass times velocity, is conserved as well.| That is why a Newton's cradle passes one ball's swing| cleanly through the others.",
    "动量，也就是质量乘以速度，同样守恒。|所以牛顿摆能把一个球的摆动，|干净利落地传过其他的球。")
say("e_noether",
    "In 1918, the mathematician Emmy Noether showed why.| Every conservation law comes from a symmetry.| Because the laws of physics are the same today as tomorrow, energy is conserved.| Because they are the same here as there, so is momentum.",
    "1918年，数学家埃米·诺特揭示了其中的原因：|每一条守恒定律，都来自一种对称性。|因为物理定律今天和明天都一样，所以能量守恒；|因为它们在这里和在那里都一样，所以动量守恒。", 1.0)

# ------------------------------------------------------------------ 4 heat
chapter("heat", "Heat", "热")
say("h_where",
    "When a pendulum finally stops, where has its energy gone?| Into heat. And heat is motion:| the jiggling of countless atoms, far too small to see.",
    "摆最终停下时，它的能量去了哪里？|变成了热。而热就是运动：|是无数小得看不见的原子在不停地抖动。")
say("h_brown",
    "In 1827, Robert Brown watched tiny particles from pollen jittering in water.| In 1905, Albert Einstein explained it:| they are being kicked, from every side, by molecules of water.| Experiments soon confirmed it. Atoms are real.",
    "1827年，罗伯特·布朗看到花粉中的微小颗粒在水里不停地乱颤。|1905年，阿尔伯特·爱因斯坦解释了原因：|它们正从四面八方受到水分子的撞击。|实验很快证实了这一点：原子是真实存在的。", 0.8)
say("h_gas",
    "Temperature measures how fast the atoms move.| Heat a gas, and its atoms strike the walls harder and more often.| That push is pressure.",
    "温度衡量的是原子运动得有多快。|给气体加热，它的原子就会更猛、更频繁地撞击器壁。|这种推力，就是压强。")
say("h_entropy",
    "Heat flows from hot to cold, never the other way.| Mix two gases, and they never unmix on their own.| This is the second law of thermodynamics:| entropy, a measure of disorder, tends to grow.",
    "热量总是从热处流向冷处，从不反过来。|两种气体混合之后，再也不会自己分开。|这就是热力学第二定律：|熵，一种衡量无序程度的量，总是趋于增加。")
say("h_arrow",
    "It may be the reason time has a direction at all.",
    "这也许正是时间有方向的原因。", 1.0)

# ------------------------------------------------------------------ 5 electricity and magnetism
chapter("fields", "Electricity and magnetism", "电与磁")
say("f_charge",
    "Matter carries electric charge, positive and negative.| Like charges repel, opposite charges attract,| and these forces hold every atom and every living cell together.",
    "物质带有电荷，有正有负。|同种电荷相互排斥，异种电荷相互吸引，|正是这些力，把每一个原子、每一个活细胞结合在一起。")
say("f_field",
    "Michael Faraday pictured the space around a charge or a magnet| filled with lines of force.| We call it a field.| Iron filings scattered near a magnet trace its lines.",
    "迈克尔·法拉第设想，电荷或磁铁周围的空间里，|充满了一条条力线。|我们把它叫作“场”。|撒在磁铁旁的铁屑，会勾勒出它的力线。")
say("f_induction",
    "In 1831 he found that a moving magnet makes a current flow in a coil of wire.| Electricity and magnetism are two sides of one thing.| Almost every power station on Earth still works this way.",
    "1831年，他发现移动的磁铁能让线圈里产生电流。|电和磁，原来是同一事物的两面。|直到今天，地球上几乎所有的发电站仍然靠这个原理工作。")
say("f_maxwell",
    "James Clerk Maxwell gathered all of it into four equations.| They predicted waves of electric and magnetic fields,| each one renewing the other,| racing through space at a speed he could calculate.| It was the speed of light.",
    "詹姆斯·克拉克·麦克斯韦把这一切归结为四个方程。|它们预言了一种由电场和磁场组成的波，|二者相互激发，|以一个可以计算出来的速度在空间中飞驰。|这个速度，正是光速。", 0.8)
say("f_spectrum",
    "Light is an electromagnetic wave.| So are radio, microwaves, infrared, ultraviolet, X-rays and gamma rays.| They differ only in wavelength,| and our eyes see just a sliver of the range.",
    "光是一种电磁波。|无线电波、微波、红外线、紫外线、X射线和伽马射线，也都是。|它们的区别只在于波长，|而我们的眼睛只能看到其中窄窄的一段。", 1.0)

# ------------------------------------------------------------------ 6 waves and light
chapter("light", "Waves and light", "波与光")
say("l_waves",
    "All waves share a strange talent: they add.| Where crest meets crest, they build.| Where crest meets trough, they cancel.",
    "所有的波都有一种奇特的本领：它们会叠加。|波峰遇上波峰，就会加强；|波峰遇上波谷，就会抵消。")
say("l_young",
    "In 1801, Thomas Young let light pass through two narrow slits.| On the screen beyond, he saw bright and dark bands:| light from the two slits adding and cancelling.| Light is a wave.",
    "1801年，托马斯·杨让光穿过两条窄缝。|在后方的屏幕上，他看到了明暗相间的条纹：|那是来自两条缝的光在叠加和抵消。|光是一种波。")
say("l_speed",
    "And it is fast.| Light travels nearly three hundred thousand kilometres every second.| In one second, it could circle the Earth seven and a half times.",
    "而且它快得惊人。|光每秒传播将近三十万公里。|一秒钟，它就能绕地球七圈半。", 1.0)

# ------------------------------------------------------------------ 7 relativity
chapter("relativity", "Relativity", "相对论")
say("r_puzzle",
    "But Maxwell's equations held a puzzle.| They give light one speed,| however fast you are moving when you measure it.",
    "但麦克斯韦方程组里藏着一个谜题：|它们只给了光一个速度，|无论你在测量时运动得多快。")
say("r_einstein",
    "In 1905, Albert Einstein took this at its word.| If the speed of light is the same for everyone,| then time and space themselves must stretch.",
    "1905年，爱因斯坦认真对待了这一点。|如果光速对每个人都一样，|那么时间和空间本身就必须伸缩。")
say("r_clock",
    "Picture a clock made of light, bouncing between two mirrors.| When the clock moves past you, its light follows a longer, slanted path.| Each tick takes longer.| Moving clocks run slow.",
    "想象一只用光做成的钟，光在两面镜子之间来回反射。|当这只钟从你面前经过时，它的光走的是一条更长的斜线。|每一次“滴答”都变得更久。|运动的钟会变慢。", 0.8)
say("r_emc2",
    "Mass and energy turned out to be two forms of the same thing.| E equals m c squared.| Because c is so large, a little mass holds enormous energy.| In the Sun's core, a tiny fraction of the mass of fusing hydrogen becomes sunlight.",
    "质量和能量，原来是同一事物的两种形式。|E等于mc²。|因为c非常大，一点点质量就蕴藏着巨大的能量。|在太阳的核心，聚变的氢有一小部分质量变成了阳光。")
say("r_general",
    "Ten years later, Einstein went further.| Gravity, he said, is not a force at all,| but the curving of space and time by mass and energy.| The planets follow the straightest paths they can through curved spacetime.",
    "十年后，爱因斯坦走得更远。|他说，引力根本不是一种力，|而是质量和能量让时间与空间发生了弯曲。|行星只是在弯曲的时空里，沿着尽可能直的路径前进。")
say("r_gps",
    "This is not just theory.| Clocks on GPS satellites run faster than clocks on the ground, by about thirty-eight microseconds a day.| Without relativity, the map on your phone would drift by around ten kilometres every day.",
    "这不只是理论。|GPS卫星上的钟比地面上的钟走得快，每天快大约38微秒。|如果不考虑相对论，你手机上的地图每天会偏差十公里左右。")
say("r_ligo",
    "And in 2015, the LIGO detectors felt spacetime itself ripple,| from two black holes that collided more than a billion years ago.",
    "2015年，LIGO探测器感受到了时空本身的涟漪，|它来自十多亿年前两个相撞的黑洞。", 1.0)

# ------------------------------------------------------------------ 8 quantum
chapter("quantum", "The quantum", "量子")
say("q_planck",
    "At the same time, a second revolution was under way.| In 1900, Max Planck could explain the glow of hot objects| only if energy came in tiny packets, called quanta.| Einstein showed that light itself comes in such packets: photons.",
    "与此同时，另一场革命也已开始。|1900年，马克斯·普朗克发现，要解释炽热物体的发光，|只能假设能量是一份一份的，称为“量子”。|爱因斯坦则证明，光本身也是一份一份的：光子。")
say("q_atom",
    "Atoms are quantum too.| Their electrons can have only certain energies,| so each element gives off its own set of colours, like a fingerprint.",
    "原子也是量子的。|原子里的电子只能具有某些特定的能量，|所以每种元素都会发出自己独有的一组颜色，就像指纹一样。")
say("q_slit",
    "Now send electrons through two slits, one at a time.| Each one arrives as a single dot.| But as thousands build up, the bands of interference appear.| Each electron travels like a wave, through both slits at once.",
    "现在，让电子一个一个地穿过两条缝。|每个电子到达时，都只是一个点。|但当成千上万个点积累起来，干涉条纹就出现了。|每个电子都像波一样，同时穿过了两条缝。", 0.8)
say("q_chance",
    "Quantum mechanics can't say where one electron will land,| only the chance of each place.| And some pairs of quantities, like position and momentum,| can never both be known exactly.",
    "量子力学无法预言某一个电子会落在哪里，|只能给出它落在每个位置的概率。|而且有些成对的量，比如位置和动量，|永远无法同时被精确知道。")
say("q_tech",
    "Strange as it is, it is the most precisely tested theory we have.| It gave us the transistor and the computer chip,| the laser, the LED and the MRI scanner.",
    "尽管它如此奇特，它却是我们经过最精确检验的理论。|它带给了我们晶体管和计算机芯片，|还有激光、LED和核磁共振成像。", 1.0)

# ------------------------------------------------------------------ 9 matter
chapter("matter", "Inside matter", "物质深处")
say("a_rutherford",
    "In 1911, Ernest Rutherford's team fired alpha particles at a thin gold foil.| Most went straight through, but a few bounced back.| Every atom has a tiny, dense nucleus, with electrons far around it.",
    "1911年，欧内斯特·卢瑟福的团队用α粒子轰击一片薄薄的金箔。|大多数粒子径直穿过，但有少数被弹了回来。|原来，每个原子都有一个极小而致密的原子核，电子在远处环绕着它。")
say("a_scale",
    "If an atom were the size of a stadium,| its nucleus would be a small bead at the centre.| Almost all of an atom is empty space.",
    "如果一个原子有体育场那么大，|它的原子核就只是场地中央的一颗小珠子。|原子的绝大部分，都是空的。")
say("a_quarks",
    "The nucleus is made of protons and neutrons,| and each of those is made of three quarks.| As far as we know, quarks and electrons have no smaller parts.",
    "原子核由质子和中子组成，|而每个质子和中子又由三个夸克组成。|就我们目前所知，夸克和电子不再有更小的组成部分。")
say("a_forces",
    "Only four forces act among them:| gravity; electromagnetism;| the strong force, which binds the nucleus;| and the weak force, behind some kinds of radioactivity.",
    "它们之间只有四种力：|引力；电磁力；|把原子核束缚在一起的强力；|以及造成某些放射性衰变的弱力。")
say("a_model",
    "The particles, and every force but gravity, fit together in the Standard Model.| Its last predicted piece, the Higgs boson,| was found at CERN in 2012.",
    "这些粒子，以及除引力之外的所有力，共同组成了“标准模型”。|它所预言的最后一块拼图——希格斯玻色子，|于2012年在欧洲核子研究中心被发现。", 1.0)

# ------------------------------------------------------------------ 10 unknown
chapter("unknown", "What we don't know", "未解之谜")
say("x_dark",
    "Physics is far from finished.| Most of the matter in the universe is dark:| we see its pull on galaxies, but not what it is.| And gravity and the quantum have yet to be joined in one theory.",
    "物理学远没有完结。|宇宙中的大部分物质是“暗”的：|我们能看到它对星系的拉扯，却不知道它是什么。|而引力和量子理论，至今还没有统一成一个理论。")
say("x_end",
    "Every law in this film began with someone noticing something small| and asking why.| The world is still full of such questions.| Look closely, and ask.",
    "这部影片里的每一条定律，都始于有人注意到一件小事，|并问了一句：为什么？|这个世界依然充满了这样的问题。|仔细看，然后发问。", 1.6)
say("x_credit",
    "This video was created by Uio and Claude.| Thanks for watching!",
    "本视频由 Uio 和 Claude 制作。|感谢观看！", 2.5)

KEYS = {x["key"]: i for i, x in enumerate(LINES)}
assert len(KEYS) == len(LINES)
