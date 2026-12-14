"""The narration. "|" marks where one caption gives way to the next; English and Chinese break together."""

LINES, CHAPTERS = [], []


def chapter(key, en, zh):
    CHAPTERS.append((len(LINES), key, en, zh))


def say(key, en, zh, gap=0.55, read=None):
    """gap: silence after the line. read: wording for the voice where spelling misleads it."""
    LINES.append({"key": key, "en": en, "zh": zh, "gap": gap, "read": read or en})


# ------------------------------------------------------------------ cold open
chapter("open", "", "")
say("o_when",
    "On the sixth of September, 2012,| at forty-five minutes and twenty-seven seconds past noon,| two swarms of protons met a hundred metres beneath France.",
    "2012年9月6日，|中午12点45分27秒，|两团质子在法国地下一百米处相遇。", 0.9)
say("o_tracks",
    "These are the tracks they left,| drawn from the detector's own record.| There are a hundred and sixty-eight of them.",
    "这是它们留下的径迹，|依照探测器的原始记录绘制，|一共一百六十八条。", 0.7)
say("o_four",
    "Four may be the last trace of something| that lived for less than a billionth of a trillionth of a second.",
    "其中四条，也许是某个东西最后的痕迹，|它存在的时间不到十万亿亿分之一秒。", 0.9)
say("o_theory",
    "To read this picture you need a theory.| It took most of a century to build,| and it has one of the dullest names in science.",
    "要读懂这幅图，需要一个理论。|人们花了大半个世纪才把它建成，|而它的名字，在科学里算得上最平淡的一类。", 1.0)

# ------------------------------------------------------------------ title
chapter("title", "", "")
say("t_name",
    "The Standard Model of particle physics.| Seventeen kinds of particle, three forces,| and rules short enough to carve on a stone.",
    "粒子物理的标准模型。|十七种粒子，三种力，|外加一套短得能刻在石头上的规则。", 0.6)
say("t_plan",
    "Let's build it one piece at a time,| then come back to that collision and read it.",
    "让我们一块一块把它搭起来，|再回到那次碰撞，把它读懂。", 0.9)

# ------------------------------------------------------------------ 1 matter
chapter("matter", "What you are made of", "你由什么组成")
say("m_thomson",
    "The first piece was found in 1897.| J. J. Thomson bent a ray inside a glass tube| and showed that it was a stream of particles,| far lighter than any atom.",
    "第一块在1897年找到。|汤姆孙让玻璃管中的射线发生偏转，|证明它是一股粒子流，|比任何原子都轻得多。")
say("m_electron",
    "The electron.| It has mass, charge and spin.| As far as anyone can measure, it has no size at all.",
    "电子。|它有质量、电荷和自旋。|就目前的测量而言，它完全没有大小。", 0.8)
say("m_nucleus",
    "In 1911 Ernest Rutherford worked out where the rest of the atom is.| Nearly all of its mass sits in a nucleus,| tens of thousands of times smaller than the whole.",
    "1911年，卢瑟福弄清了原子其余的部分在哪里。|几乎全部质量都集中在原子核里，|而核的尺寸只有整个原子的几万分之一。")
say("m_inside",
    "Inside the nucleus are protons and neutrons.| And inside those?",
    "原子核里是质子和中子。|那么它们里面呢？", 0.5)
say("m_slac",
    "From 1968, at a two-mile accelerator in California,| electrons were fired into protons.| Some bounced back hard, off something small inside.",
    "1968年起，在加州一台三公里长的加速器上，|人们用电子轰击质子。|有些电子被猛烈弹开，说明里面有很小的东西。")
say("m_quarks",
    "Murray Gell-Mann and George Zweig had already proposed the pieces.| Gell-Mann called them quarks.",
    "盖尔曼和茨威格早已提出过这些组成部分。|盖尔曼给它们取名“夸克”。")
say("m_two",
    "Two kinds are enough to build you.| Two ups and a down make a proton.| Two downs and an up make a neutron.",
    "组成你，只需要两种。|两个上夸克加一个下夸克，是质子。|两个下夸克加一个上夸克，是中子。")
say("m_charge",
    "The up quark has two thirds of a unit of charge.| The down quark has minus one third.| So the proton carries one, and the neutron none.",
    "上夸克带三分之二个单位的电荷，|下夸克带负三分之一。|所以质子带一个单位电荷，中子不带电。", 0.8)
say("m_pauli",
    "One piece was still missing.| In a common kind of radioactivity, energy seemed to vanish.| In 1930 Wolfgang Pauli suggested, as a desperate remedy,| a particle nobody could see.",
    "还缺一块。|在一种常见的放射性衰变中，能量似乎凭空消失了。|1930年，泡利提出一个他自称“绝望的补救办法”：|存在一种谁也看不见的粒子。")
say("m_neutrino",
    "The neutrino.| It took twenty-six years to catch one.| About sixty billion of them, from the Sun alone,| pass through your thumbnail every second.",
    "中微子。|人们用了二十六年才捕捉到它。|单是来自太阳的中微子，|每秒就有大约六百亿个穿过你的拇指指甲。", 0.7)
say("m_four",
    "Electron, neutrino, up, down.| Four kinds of particle.| Three of them make every atom you have ever touched.",
    "电子、中微子、上夸克、下夸克。|四种粒子。|你碰过的每一个原子，都由其中三种组成。", 1.0)

# ------------------------------------------------------------------ 2 fields
chapter("fields", "Ripples", "涟漪")
say("f_balls",
    "So far this sounds like a box of tiny balls.| The theory says something quite different.",
    "听到这里，它像是一盒小球。|理论说的却完全是另一回事。", 0.6)
say("f_marry",
    "When physicists joined quantum mechanics to Einstein's relativity,| particles stopped being the basic things.| What fills the world is fields.",
    "当物理学家把量子力学和爱因斯坦的相对论结合起来，|粒子就不再是最基本的东西了。|充满世界的，是场。")
say("f_ripple",
    "There is one electron field, and it is everywhere.| An electron is a ripple in it,| the smallest ripple the field allows.",
    "电子场只有一个，而且无处不在。|电子就是它上面的一道涟漪，|是这个场所允许的最小的涟漪。")
say("f_same",
    "That is why every electron is exactly like every other.| They are all ripples in the same thing.",
    "所以每个电子都和其他电子一模一样。|它们都是同一个东西上的涟漪。", 0.8)
say("f_dirac",
    "In 1928 Paul Dirac wrote down an equation for the electron,| and found that it had a second set of solutions.",
    "1928年，狄拉克写下了电子的方程，|却发现它还有另外一组解。")
say("f_positron",
    "Four years later, this photograph was taken in a cloud chamber.| The track is as thin as an electron's, but it bends the wrong way.| It was a positron: antimatter.",
    "四年后，云室里拍到了这张照片。|这条径迹和电子的一样细，弯的方向却相反。|它是正电子，也就是反物质。")
say("f_anti",
    "Every particle in this film has an antiparticle.| A few, like the photon, are their own.",
    "这部片子里的每种粒子都有反粒子。|少数几种，比如光子，反粒子就是它自己。", 0.7)
say("f_pauli",
    "Fields come in two families.| In the matter family, no two particles can share the same state.| That is why atoms take up room,| and why you don't sink through the floor.",
    "场分为两大家族。|在物质这一族里，两个粒子不能处于同一个状态。|正因如此，原子才会占据空间，|你才不会陷进地板里。")
say("f_boson",
    "The other family has no such rule.| Its particles can pile up together,| and they carry the forces.",
    "另一族没有这条规矩。|它们的粒子可以聚在一起，|并且负责传递力。", 1.0)

# ------------------------------------------------------------------ 3 forces
chapter("forces", "Three forces", "三种力")
say("s_where",
    "Where do forces come from?| The theory's answer is one word: symmetry.",
    "力从哪里来？|理论的回答只有一个词：对称。")
say("s_noether",
    "In 1918 the mathematician Emmy Noether proved| that each continuous symmetry in the laws of nature| comes with something that is conserved.| The laws don't change with time, so energy is never lost.",
    "1918年，数学家埃米·诺特证明：|自然定律中每有一种连续对称，|就有一个守恒量与之相伴。|定律不随时间改变，所以能量不会消失。", 0.7,
    read="In 1918 the mathematician Emmy Nöther proved| that each continuous symmetry in the laws of nature| comes with something that is conserved.| The laws don't change with time, so energy is never lost.")
say("s_clock",
    "The electron field has a symmetry of its own.| At every point it carries a phase, like the hand of a clock.| Turn every hand by the same amount, and nothing changes.",
    "电子场也有自己的对称。|它在每一点都带有一个相位，就像钟表的指针。|把所有指针转过同样的角度，什么都不会改变。")
say("s_local",
    "Now let each point turn its hand as it likes.| Neighbours disagree, and the equations break.| To mend them, you must add a new field| that keeps track of the differences.",
    "现在，让每一点随意转动自己的指针。|相邻的点彼此不一致，方程就坏掉了。|要修好它，必须加上一个新的场，|由它来记录这些差别。")
say("s_light",
    "That field is light.| Ask for the freedom to turn the clocks,| and the photon comes with it.",
    "这个场就是光。|只要求指针可以自由转动，|光子就随之出现。", 2.2)
say("s_qed",
    "This is quantum electrodynamics.| It predicts how strongly an electron behaves as a magnet,| and the measurement agrees to about one part in a trillion.",
    "这就是量子电动力学。|它能预言电子的磁性有多强，|而测量结果与预言相符，精确到大约一万亿分之一。", 1.0)
say("g_colour",
    "Quarks carry a second kind of charge, and it comes in three varieties.| They are named after colours: red, green and blue.| They have nothing to do with real colour.",
    "夸克还带有第二种荷，分为三类。|它们以颜色命名：红、绿、蓝，|和真正的颜色毫无关系。")
say("g_eight",
    "Ask for the same freedom here, and you need eight new fields.| Their particles are gluons, and they carry the strong force.",
    "在这里要求同样的自由，就需要八个新的场。|它们的粒子叫胶子，传递强力。")
say("g_tube",
    "Light carries no electric charge. Gluons do carry colour,| so they pull on one another,| and the field between two quarks is squeezed into a narrow tube.",
    "光不带电荷，胶子却带有色荷，|所以胶子之间也互相吸引，|两个夸克之间的场被挤成一根细管。")
say("g_snap",
    "Pull the quarks apart, and the tube stores more and more energy,| until it snaps, and a new quark and antiquark appear at the ends.| No one has ever seen a quark alone.",
    "把夸克拉开，管子储存的能量越来越多，|直到它断开，断口处生出一对新的夸克和反夸克。|从来没有人见过单独的夸克。")
say("g_jets",
    "This picture, made in Hamburg around 1980, shows the gluon at work.| Three sprays of particles:| one from a quark, one from an antiquark, one from a gluon.",
    "这幅图于1980年前后在汉堡得到，显示了胶子的踪迹。|三股粒子喷流：|一股来自夸克，一股来自反夸克，一股来自胶子。")
say("g_mass",
    "Inside a proton, the quarks' own masses| account for only about one percent of the whole.| The rest is the energy of their motion and of the gluon field.| When you step on a scale, that is mostly what you are weighing.",
    "在质子内部，夸克自身的质量|只占总质量的大约百分之一。|其余都是夸克运动和胶子场的能量。|你站上体重秤时，称的主要就是它。", 1.0)
say("w_odd",
    "The third force is the odd one.| The weak force can turn one particle into another.",
    "第三种力很特别。|弱力能把一种粒子变成另一种。")
say("w_beta",
    "A down quark becomes an up quark, and gives off a W.| The W becomes an electron and an antineutrino.| What was a neutron is now a proton.",
    "一个下夸克变成上夸克，放出一个W玻色子。|W再变成一个电子和一个反中微子。|原来的中子，现在成了质子。",
    read="A down quark becomes an up quark, and gives off a W.| The W becomes an electron and an anti-neutrino.| What was a neutron is now a proton.")
say("w_sun",
    "Run another way, it turns protons into neutrons.| Without that step, the Sun could not burn.",
    "反过来，它也能把质子变成中子。|没有这一步，太阳就无法燃烧。", 0.7)
say("w_wu",
    "In 1956 Chien-Shiung Wu chilled radioactive cobalt| almost to absolute zero, and lined up its nuclei.| The electrons came out mostly on one side.",
    "1956年，吴健雄把放射性的钴|冷却到接近绝对零度，让原子核排列整齐。|飞出的电子大多偏向一侧。")
say("w_left",
    "In a mirror, the experiment would come out differently.| Nature can tell left from right.| The W acts only on left-handed matter.",
    "在镜子里，这个实验会得出不同的结果。|自然界分得清左和右。|W只作用于左手性的物质。", 0.7)
say("w_heavy",
    "And the force seems weak because its carriers are heavy.| The W and the Z are some ninety times heavier than a proton.",
    "这种力之所以显得弱，是因为传递它的粒子很重。|W和Z大约有质子的九十倍重。")
say("w_problem",
    "That was a problem.| By the rules of symmetry, they should have no mass at all.| We'll come back to it.",
    "这就成了问题。|按照对称的规则，它们本该完全没有质量。|这一点我们稍后再谈。", 1.0)

# ------------------------------------------------------------------ 4 generations
chapter("three", "Three of everything", "一切都有三份")
say("c_muon",
    "In 1936 a new particle turned up in cosmic rays.| The muon behaves just like an electron,| except that it is two hundred and seven times as heavy.",
    "1936年，宇宙射线里出现了一种新粒子。|缪子的行为和电子一样，|只是重了二百零七倍。")
say("c_rabi",
    "The physicist Isidor Rabi is said to have asked:| who ordered that?",
    "据说物理学家拉比问道：|这是谁点的？", 0.9)
say("c_more",
    "Then came more.| The strange quark. The charm quark.| A still heavier electron, called the tau.| The bottom quark.",
    "接着又来了更多。|奇夸克，粲夸克，|一种更重的“电子”，叫陶子，|还有底夸克。", 0.8)
say("c_data",
    "You can watch them appear in real data.| Here are a hundred thousand pairs of muons recorded by CMS,| each dropped onto the scale at the pair's combined mass.",
    "你可以在真实数据里看着它们出现。|这是CMS记录的十万对缪子，|每一对都落在它们总质量对应的刻度上。")
say("c_charm",
    "This spike is a charm quark bound to its own antiquark.| Two teams announced it on the same day, in November 1974.",
    "这个尖峰，是一个粲夸克和它的反夸克束缚在一起。|1974年11月，两个团队在同一天宣布了它。")
say("c_bottom",
    "These are bottom quarks, first seen in 1977.| And this, far out to the right, is the Z.",
    "这几个是底夸克，1977年首次发现。|右边远处的这个，是Z。")
say("c_top",
    "The top quark was found last, at Fermilab, in 1995.| It weighs as much as a whole atom of tungsten,| and it falls apart before it can join any other quark.",
    "顶夸克是夸克中最后被发现的，1995年，在费米实验室。|它和一整个钨原子一样重，|还来不及与别的夸克结合，就已经衰变。")
say("c_tau",
    "When the tau neutrino was seen in 2000, the set was complete.| Three generations, the same in everything but mass.",
    "2000年发现陶子中微子后，这一套就齐了。|三代粒子，除了质量，其他全都相同。", 0.7)
say("c_fourth",
    "Could there be a fourth?| In the 1990s, CERN made seventeen million Z particles| and studied how they fall apart.| The answer is a count of light neutrinos: 2.996.",
    "会不会有第四代？|1990年代，欧洲核子研究中心制造了一千七百万个Z粒子，|研究它们怎样衰变，|由此数出轻中微子的种类：2.996。",
    read="Could there be a fourth?| In the 1990s, CERN made seventeen million Z particles| and studied how they fall apart.| The answer is a count of light neutrinos: two point nine nine six.")
say("c_ckm",
    "No one knows why there are three.| But in 1973 Makoto Kobayashi and Toshihide Maskawa| showed what three makes possible:| quarks and antiquarks that don't behave quite alike.",
    "没有人知道为什么是三代。|但在1973年，小林诚和益川敏英|指出了三代所带来的可能：|夸克和反夸克的行为可以略有不同。", 1.0,
    read="No one knows why there are three.| But in 1973 Makoto Kobayashi and Toshi-hideh Mass-kawa| showed what three makes possible:| quarks and antiquarks that don't behave quite alike.")

# ------------------------------------------------------------------ 5 Higgs
chapter("higgs", "The weight of empty space", "真空的分量")
say("h_back",
    "Now, back to the problem.| The symmetry behind the weak force| says that the W and the Z should weigh nothing.",
    "现在回到那个问题。|弱力背后的对称性说，|W和Z应该没有质量。")
say("h_1964",
    "In 1964 three groups of theorists found the same way out.| The laws can keep their symmetry,| even if empty space does not.",
    "1964年，三组理论家找到了同一条出路。|定律可以保持对称，|即使真空并不对称。")
say("h_hill",
    "Picture a ball on top of a round hill, with a valley all about it.| Every direction is the same.| But the ball must roll somewhere,| and once it has, one direction is special.",
    "想象一个小球停在圆形山丘的顶上，四周是一圈山谷。|每个方向都一样。|但小球总要滚向某处，|而它一旦滚下，就有一个方向变得特殊。")
say("h_fill",
    "Just after the Big Bang, the Higgs field did the same.| It has been switched on ever since,| at the same strength, in every corner of empty space.",
    "大爆炸后的一瞬间，希格斯场也是如此。|从那以后它一直开启着，|在真空的每个角落，强度都相同。")
say("h_couple",
    "The more strongly a particle feels this field, the more it weighs.| The electron feels it faintly, the top quark strongly,| and the photon not at all.",
    "一种粒子对这个场的感受越强，它就越重。|电子感受得很微弱，顶夸克很强烈，|光子则毫无感觉。", 0.8)
say("h_weinberg",
    "Steven Weinberg and Abdus Salam saw what this could do.| They joined it to an idea of Sheldon Glashow's:| that electromagnetism and the weak force are two sides of one thing.",
    "温伯格和萨拉姆看出了它的用处。|他们把它和格拉肖的一个想法结合起来：|电磁力和弱力，是同一事物的两面。",
    read="Steven Weinberg and Abdus Salaam saw what this could do.| They joined it to an idea of Sheldon Glashow's:| that electromagnetism and the weak force are two sides of one thing.")
say("h_promise",
    "Their theory made promises.| A new kind of neutrino collision: seen in 1973.| The W and the Z, at the predicted weights: found in 1983.",
    "这个理论许下了一些承诺。|一种新的中微子碰撞：1973年看到了。|W和Z，重量与预言相符：1983年找到了。")
say("h_left",
    "That left one.| If the field is real, it should be possible to make it ripple.| That ripple is the Higgs boson.",
    "还剩最后一个。|如果这个场真的存在，就应该能让它起涟漪。|这道涟漪，就是希格斯玻色子。")
say("h_lhc",
    "So CERN built a ring twenty-seven kilometres around,| and brought protons together at almost the speed of light.| About one collision in a billion makes a Higgs.",
    "于是欧洲核子研究中心建起一座周长27公里的环，|让质子以接近光速的速度对撞。|大约每十亿次碰撞，才产生一个希格斯玻色子。")
say("h_data",
    "These are real collisions from that search, weighed one by one.| The pile at ninety-one is the Z.| The small one, at a hundred and twenty-five, is the Higgs.",
    "这些是那次搜寻中的真实碰撞，逐个称出质量。|91处的这一堆，是Z。|125处这小小的一堆，是希格斯。")
say("h_higgs",
    "The discovery was announced on the fourth of July, 2012.| Peter Higgs was in the room.| He had waited forty-eight years.",
    "2012年7月4日，发现对外公布。|彼得·希格斯就坐在会场里。|他已经等了四十八年。", 1.0)

# ------------------------------------------------------------------ 6 one page
chapter("page", "All of it", "全部")
say("p_stone",
    "Here it is, in the short form| carved on a stone in the grounds of CERN.",
    "这就是它的全部，简写的形式，|刻在欧洲核子研究中心院子里的一块石头上。", 0.6)
say("p_lines",
    "The first line is the forces.| The second is matter, and how it feels them.| The third is how matter gets its mass.| The last is the Higgs field itself.",
    "第一行是力。|第二行是物质，以及物质怎样感受力。|第三行是物质怎样获得质量。|最后一行是希格斯场本身。", 0.7)
say("p_count",
    "Six quarks.| Six leptons: the electron, its heavier cousins, and their neutrinos.| Four carriers of force.| And the Higgs.",
    "六种夸克。|六种轻子：电子、它较重的亲属，以及它们的中微子。|四种传递力的粒子。|还有希格斯。", 0.7)
say("p_notes",
    "All through this film, each has sounded a note set by its mass.| The photon and the gluon have no mass, so they have no note.| The neutrinos have one, but nobody knows it yet.| Here are the others, from the electron to the top.",
    "在这部片子里，每种粒子都按自己的质量发出一个音。|光子和胶子没有质量，所以没有音。|中微子有，但还没有人知道是哪个音。|这是其余的粒子，从电子到顶夸克。", 6.4)

# ------------------------------------------------------------------ 7 missing
chapter("missing", "What it leaves out", "它没有说的")
say("x_gravity",
    "The Standard Model is not the whole story.| It says nothing about gravity.",
    "标准模型并不是故事的全部。|它完全没有谈到引力。")
say("x_dark",
    "Galaxies turn as if something unseen were holding them together.| Ordinary matter is only about five percent of the universe.| About the rest, the theory is silent.",
    "星系旋转的样子，仿佛有看不见的东西拉住它们。|普通物质只占宇宙的大约百分之五。|关于其余的部分，这个理论一言不发。")
say("x_neutrino",
    "In 1998, under a mountain in Japan,| neutrinos were found to change from one kind to another as they travel.| That means they have mass.| The original theory gave them none.",
    "1998年，在日本的一座山下，|人们发现中微子会在途中从一种变成另一种。|这说明它们有质量，|而最初的理论认为它们没有。")
say("x_anti",
    "The Big Bang should have made as much antimatter as matter,| and the two should have wiped each other out.| About one particle in a billion was left over.| The theory can't explain why.",
    "大爆炸本应产生同样多的物质和反物质，|两者本应彼此湮灭，什么都不剩。|结果大约每十亿个粒子里，有一个留了下来。|这个理论解释不了原因。")
say("x_numbers",
    "And at least nineteen numbers must be measured and put in by hand.| Nothing in the theory says why they are what they are.",
    "另外，至少有十九个数字必须靠测量得到，再手工填进去。|理论没有说明它们为什么是这些值。")
say("x_cracks",
    "Physicists keep looking for a crack.| In 2022 one experiment found the W too heavy.| Newer ones put it back where the theory says.| So far, the Standard Model holds.",
    "物理学家一直在寻找裂缝。|2022年，一个实验测得W偏重。|更新的实验又把它放回了理论所说的位置。|到目前为止，标准模型依然成立。", 1.1)

# ------------------------------------------------------------------ 8 return
chapter("again", "", "")
say("e_back",
    "So, back to that moment in September.| Most of these lines are debris,| from several collisions that happened at once.",
    "那么，回到九月的那个瞬间。|这些线条大多是碎屑，|来自同时发生的好几次碰撞。")
say("e_four",
    "But these four are electrons and positrons.| This pair came from a Z.| This pair came from another, lighter than usual,| which quantum rules allow.",
    "但这四条，是电子和正电子。|这一对来自一个Z。|这一对来自另一个Z，比通常的轻，|而量子规则允许这样。")
say("e_sum",
    "Put all four together, and the mass is a hundred and twenty-five.",
    "把四条加在一起，质量是125。", 1.0)
say("e_may",
    "One event proves nothing. Other things can look like this.| But if this one was real, then for an instant| the field that fills all of empty space rang, once.",
    "单独一次事件证明不了什么，别的过程也可能留下同样的图样。|但如果它是真的，那么在那一瞬间，|充满整个真空的场响了一声。", 0.9)
say("e_last",
    "And the piece we found last| was written in tracks of the piece we found first.",
    "我们最后找到的那一块，|是由我们最先找到的那一块写下的。", 2.6)
say("e_credit",
    "This video was created by Uio and Claude.| Thanks for watching!",
    "本片由 Uio 和 Claude 制作。|感谢观看！", 3.4,
    read="This video was created by Yoo-ee-oh and Claude.| Thanks for watching!")

KEYS = {x["key"]: i for i, x in enumerate(LINES)}
assert len(KEYS) == len(LINES)
for _x in LINES:
    assert _x["en"].count("|") == _x["zh"].count("|") == _x["read"].count("|"), _x["key"]
