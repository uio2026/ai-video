"""The narration. "|" marks where one caption gives way to the next; English and Chinese break together."""

LINES, CHAPTERS = [], []


def chapter(key, en, zh, years=""):
    CHAPTERS.append((len(LINES), key, en, zh, years))


def say(key, en, zh, gap=0.6, read=None):
    """gap: silence after the line. read: wording for the voice where spelling misleads it."""
    assert en.count("|") == zh.count("|"), key
    if read:
        assert read.count("|") == en.count("|"), key
    LINES.append({"key": key, "en": en, "zh": zh, "gap": gap, "read": read or en})


# ------------------------------------------------------------------ cold open
chapter("open", "", "")
say("o_moon",
    "For as long as there have been people, there has been the Moon:| close enough to see every night,| and far beyond our reach.",
    "自从有了人，就有了月亮：|近得每晚都能看见，|却又远得遥不可及。", 1.0)
say("o_lucian",
    "In the second century, a Syrian writer named Lucian| told of a ship caught up by a whirlwind and carried to the Moon,| where its sailors found the King of the Moon at war with the King of the Sun.",
    "公元二世纪，叙利亚作家琉善|讲了一个故事：一艘船被旋风卷起，一直送到月亮上，|船员们发现，月亮国王正和太阳国王打仗。", 0.8)
say("o_lies",
    "He warned his readers that every word was a lie.| But he had found a new kind of story,| one that begins with a question: what if?",
    "他提醒读者，书里的每一个字都是假的。|但他找到了一种新的故事，|一种从一个问题开始的故事：假如……？", 1.0)
say("o_this",
    "Science fiction is the literature of that question.| What if we could reach the Moon? Build a mind? Travel through time?| Every age asks it in its own way,| and its answers show what that age hoped for, and what it feared.",
    "科幻，就是关于这个问题的文学。|假如我们能登上月球？能造出一个心智？能穿越时间？|每个时代都用自己的方式发问，|而它的回答，透露出那个时代的希望，也透露出它的恐惧。", 1.2)

# ------------------------------------------------------------------ title
chapter("title", "", "")
say("t_name",
    "Tomorrow, imagined.| A history of science fiction.",
    "想象明天。|科幻简史。", 1.4)

# ------------------------------------------------------------------ 1 other worlds
chapter("worlds", "Other worlds", "别处的世界", "160 – 1771")
say("w_kepler",
    "Then astronomy gave the question an edge.| In 1608, Johannes Kepler wrote a dream of a journey to the Moon.| Its people, he imagined, would swear that their world stood still while the heavens turned around them,| just as we cannot feel the Earth move.| It was a story written to defend Copernicus.",
    "后来，天文学让这个问题有了锋芒。|1608年，约翰内斯·开普勒写下了一个飞往月球的梦。|他设想，月球上的居民会坚称自己的世界纹丝不动，是天空在围着他们旋转，|正如我们感觉不到地球在动。|这是一个为哥白尼辩护的故事。")
say("w_godwin",
    "Others found more colourful ways up.| In 1638, Francis Godwin's hero was towed to the Moon by a flock of wild swans.| Cyrano de Bergerac imagined a machine lifted by fireworks,| one of the first rockets in fiction.",
    "也有人想出了更奇妙的上天办法。|1638年，弗朗西斯·戈德温笔下的主人公被一群野天鹅拖上了月球。|西拉诺·德·贝热拉克则想象了一台靠烟火升空的机器，|这是小说中最早的火箭之一。")
say("w_cavendish",
    "In 1666, Margaret Cavendish, a duchess who argued with the new experimental science,| wrote The Blazing World.| A young woman crosses the North Pole into another world,| and becomes its empress.",
    "1666年，与新兴实验科学争论不休的公爵夫人玛格丽特·卡文迪什，|写下了《燃烧的世界》。|一位年轻女子穿过北极，进入另一个世界，|成为那里的女皇。")
say("w_future",
    "Until then, other worlds lay somewhere far away in space.| In 1771, Louis-Sébastien Mercier placed one in time.| His hero falls asleep, and wakes in the Paris of the year 2440.| The future had become a place to visit.",
    "在那之前，别处的世界总在遥远的空间里。|1771年，路易-塞巴斯蒂安·梅西耶把它放进了时间。|他的主人公睡了一觉，醒来已是2440年的巴黎。|未来，成了一个可以造访的地方。",
    1.0, read="Until then, other worlds lay somewhere far away in space.| In 1771, Louis-Sébastien Mercier placed one in time.| His hero falls asleep, and wakes in the Paris of the year twenty-four forty.| The future had become a place to visit.")

# ------------------------------------------------------------------ 2 the modern prometheus
chapter("prometheus", "The Modern Prometheus", "现代普罗米修斯", "1816 – 1826")
say("s_summer",
    "In 1816, a volcano on the far side of the world had dimmed the Sun, and summer never came.| Storms kept a group of young writers indoors at a villa by Lake Geneva,| and Lord Byron challenged each of them to write a ghost story.",
    "1816年，世界另一端的一座火山让太阳变得黯淡，夏天始终没有到来。|暴风雨把几位年轻作家困在日内瓦湖畔的一座别墅里，|拜伦勋爵提议：每人写一个鬼故事。")
say("s_mary",
    "Mary Godwin, eighteen years old and soon to be Mary Shelley,| imagined a student who builds a creature from the parts of the dead,| and gives it life, not by magic, but by science.",
    "十八岁的玛丽·戈德温，也就是不久后的玛丽·雪莱，|想象了一个用死者的躯体拼造出生命的学生，|他赋予这个造物生命，靠的不是魔法，而是科学。")
say("s_monster",
    "Frankenstein, published in 1818, has no ghosts.| Its horror is a creature brought to life and then abandoned,| and a maker who will not answer for what he has made.",
    "1818年出版的《弗兰肯斯坦》里没有鬼。|它的恐怖在于：一个造物被赋予生命，又被抛弃；|而它的创造者，不肯为自己造出的东西负责。")
say("s_first",
    "Many historians call it the first true science fiction novel.| It asks the genre's oldest question about technology:| not, can we build it,| but, what do we owe to what we build?",
    "许多学者认为，它是第一部真正的科幻小说。|它提出了科幻关于技术最古老的问题：|不是“能否造出”，|而是“我们对造物负有什么责任”。", 0.8)
say("s_last",
    "Eight years later, Mary Shelley wrote The Last Man,| in which a plague empties the Earth late in the twenty-first century.| Science fiction had learned to imagine the end of the world.",
    "八年后，玛丽·雪莱写下了《最后的人》：|二十一世纪末，一场瘟疫让地球人迹全无。|科幻学会了想象世界的终结。", 1.0)

# ------------------------------------------------------------------ 3 extraordinary voyages
chapter("voyages", "Extraordinary voyages", "奇异旅行", "1863 – 1901")
say("v_verne",
    "In Paris, a law graduate turned playwright named Jules Verne| filled notebooks with the latest geography, physics and engineering.| In 1863, with the publisher Pierre-Jules Hetzel,| he began the novels that became the Extraordinary Voyages.",
    "在巴黎，一位学过法律、写过剧本的年轻人儒勒·凡尔纳，|在笔记本里记满了最新的地理、物理和工程知识。|1863年，他与出版人皮埃尔-儒勒·埃策尔合作，|开始写作后来被称为“奇异旅行”的系列小说。")
say("v_voyages",
    "His travellers cross Africa in a balloon,| climb down to the centre of the Earth,| and sail twenty thousand leagues under the sea in Captain Nemo's submarine, the Nautilus.",
    "他笔下的旅行者乘气球飞越非洲，|深入地心，|乘着尼摩船长的潜水艇“鹦鹉螺号”，在海底航行两万里。")
say("v_moon",
    "In 1865, he sent three men to the Moon,| fired from a giant cannon in Florida.| In the sequel, they come home and splash down in the Pacific.",
    "1865年，他把三个人送往月球，|发射用的是佛罗里达的一门巨炮。|在续集里，他们返回地球，落进了太平洋。")
say("v_real",
    "A century later, real machines caught up.| The first nuclear submarine was named Nautilus,| and Apollo 8 carried three astronauts from Florida around the Moon| and down into the Pacific.",
    "一个世纪后，真实的机器追了上来。|世界上第一艘核潜艇被命名为“鹦鹉螺号”；|阿波罗8号载着三名宇航员，从佛罗里达出发绕月飞行，|最后落进了太平洋。", 0.8)
say("v_robida",
    "Verne made the wonders of his day feel within reach.| The French artist Albert Robida drew the century to come:| airships over Paris,| and a téléphonoscope, a screen that brings the theatre and the news into the home.",
    "凡尔纳让那个时代的奇迹显得触手可及。|法国画家阿尔贝·罗比达则画出了即将到来的世纪：|巴黎上空的飞艇，|还有“电传视镜”——一块把剧院和新闻送进家里的屏幕。",
    read="Verne made the wonders of his day feel within reach.| The French artist Albert Robida drew the century to come:| airships over Paris,| and a telephonoscope, a screen that brings the theatre and the news into the home.")
say("v_wells",
    "Across the Channel, H. G. Wells, a draper's apprentice who had studied biology,| used science to ask darker questions.",
    "英吉利海峡对岸，当过布店学徒、后来学了生物学的H·G·威尔斯，|用科学提出了更黑暗的问题。")
say("v_time",
    "In The Time Machine, in 1895, a traveller rides to the year 802,701| and finds that humanity has split in two:| the idle Eloi above, and the Morlocks who toil below.| Class had become evolution.",
    "1895年的《时间机器》里，一位旅行者来到公元802701年，|发现人类已经一分为二：|地面上游手好闲的埃洛伊人，和在地下劳作的莫洛克人。|阶级，变成了进化。",
    read="In The Time Machine, in 1895, a traveller rides to the year eight hundred and two thousand, seven hundred and one,| and finds that humanity has split in two:| the idle Eloi above, and the Morlocks who toil below.| Class had become evolution.")
say("v_martians",
    "In The War of the Worlds, Martians invade England with heat-rays and poison smoke,| and the British learn what it is to be colonised.| Wells reminded his readers what Europeans had done to the people of Tasmania.",
    "《世界大战》里，火星人带着热射线和毒烟入侵英格兰，|英国人尝到了被殖民的滋味。|威尔斯在书里提醒读者：欧洲人曾对塔斯马尼亚的原住民做过什么。")
say("v_paths",
    "Verne grumbled that Wells simply invented his science.| Between them, they opened the two roads the genre still travels:| the adventure of the possible,| and the warning of what we might become.",
    "凡尔纳曾抱怨，威尔斯的科学都是编出来的。|但他们两人一起，开辟了科幻至今仍在走的两条路：|一条通往可能性的冒险，|一条通往对我们可能变成什么的警告。", 1.0)

# ------------------------------------------------------------------ 4 machines and dreams
chapter("machines", "Machines and dreams", "机器与梦", "1902 – 1929")
say("m_melies",
    "In 1902, the stage magician Georges Méliès borrowed from Verne and Wells| for a short film, A Trip to the Moon.| His capsule lands in the Man in the Moon's eye,| and science fiction became a picture that moved.",
    "1902年，魔术师出身的乔治·梅里爱借用凡尔纳和威尔斯的故事，|拍成了短片《月球旅行记》。|炮弹一头扎进月亮人的眼睛，|科幻从此成了会动的画面。")
say("m_rokeya",
    "In 1905, in Madras, the Bengali writer Rokeya Sakhawat Hossain published Sultana's Dream.| In her Ladyland, women run the country with solar power and flying cars,| and the men stay at home.",
    "1905年，孟加拉作家罗琪雅·萨卡瓦特·侯赛因在马德拉斯发表了《苏尔塔娜之梦》。|在她的“女儿国”里，女人们用太阳能和飞车治理国家，|男人们则待在家里。")
say("m_forster",
    "In 1909, E. M. Forster imagined people living alone in underground rooms,| talking through glowing screens,| and serving a vast Machine that no one understood any more.",
    "1909年，E·M·福斯特想象人们各自独居在地下的房间里，|隔着发光的屏幕交谈，|侍奉着一台再也没有人弄得懂的庞大“机器”。")
say("m_robot",
    "In 1920, the Czech writer Karel Čapek wrote a play about artificial workers who rise against their makers.| His brother Josef suggested a name for them, from the Czech word for forced labour:| robots.",
    "1920年，捷克作家卡雷尔·恰佩克写了一部剧本，讲人造的工人起来反抗它们的创造者。|他的哥哥约瑟夫根据捷克语中“苦役”一词，给它们起了个名字：|机器人。",
    read="In 1920, the Czech writer Karel Chah-pek wrote a play about artificial workers who rise against their makers.| His brother Joseph suggested a name for them, from the Czech word for forced labour:| robots.")
say("m_we",
    "At the same time, in Petrograd, Yevgeny Zamyatin wrote We:| a city of glass where every citizen is a number and privacy is a crime.| It was banned in the Soviet Union, and it helped shape Orwell's Nineteen Eighty-Four.",
    "同一时期，在彼得格勒，叶夫根尼·扎米亚京写下了《我们》：|一座玻璃之城，每个公民都是一个编号，隐私就是罪行。|这本书在苏联遭禁，后来影响了奥威尔的《一九八四》。", 0.8)
say("m_rockets",
    "Some readers set out to build what they had read.| Konstantin Tsiolkovsky, inspired by Verne, worked out the mathematics of the rocket.| Robert Goddard read The War of the Worlds at sixteen,| and in 1926 he launched the first liquid-fuelled rocket.",
    "有些读者动手去造他们读到的东西。|受凡尔纳启发，康斯坦丁·齐奥尔科夫斯基推导出了火箭的数学。|罗伯特·戈达德十六岁时读了《世界大战》，|1926年，他发射了世界上第一枚液体燃料火箭。")
say("m_luxun",
    "In China, in 1903, the young Lu Xun translated Verne's From the Earth to the Moon.| To lead the Chinese people forward, he wrote,| one must begin with science fiction.",
    "在中国，1903年，青年鲁迅翻译了凡尔纳的《月界旅行》。|他写道：“导中国人群以进行，|必自科学小说始。”", 1.0,
    read="In China, in 1903, the young Lu Shun translated Verne's From the Earth to the Moon.| To lead the Chinese people forward, he wrote,| one must begin with science fiction.")

# ------------------------------------------------------------------ 5 the golden age
chapter("golden", "The golden age", "黄金时代", "1926 – 1957")
say("g_gernsback",
    "In April 1926, Hugo Gernsback, an immigrant from Luxembourg who sold radio parts in New York,| launched Amazing Stories, the first magazine of what he called scientifiction.| Soon he settled on a better name: science fiction.",
    "1926年4月，从卢森堡移民到纽约、做无线电零件生意的雨果·根斯巴克，|创办了《惊奇故事》，第一本专门刊登他所谓“科学小说”的杂志。|不久，他改用了一个更好的名字：科幻。")
say("g_pulps",
    "Printed on cheap pulp paper behind gaudy covers,| magazines like Amazing, Wonder and Astounding| filled the newsstands with rockets, robots and ray guns.| Their letter pages let readers find each other,| and in 1939 the first World Science Fiction Convention met in New York.",
    "这些杂志印在廉价的纸浆纸上，封面艳丽夺目。|《惊奇故事》《奇异故事》《新奇科幻》|让报摊上堆满了火箭、机器人和射线枪。|读者来信栏让科幻迷们找到了彼此；|1939年，第一届世界科幻大会在纽约召开。")
say("g_campbell",
    "At Astounding, the editor John W. Campbell demanded real science and real consequences.| His writers, among them Isaac Asimov, Robert Heinlein and Arthur C. Clarke,| made the years around 1940 a golden age.",
    "在《新奇科幻》，主编约翰·W·坎贝尔要求故事里有真正的科学、真实的后果。|他手下的作家，包括艾萨克·阿西莫夫、罗伯特·海因莱因和阿瑟·C·克拉克，|让1940年前后成了科幻的黄金时代。")
say("g_asimov",
    "Asimov, a young chemist, gave his robots three laws to keep people safe,| then wrote story after story about how the laws could go wrong.| Along the way, he coined the word robotics.",
    "年轻的化学家阿西莫夫给他的机器人定下了保护人类的三定律，|又写了一个又一个故事，探讨这些定律会怎样出错。|“机器人学”这个词，也是他顺手造出来的。")
say("g_clarke",
    "In 1945, Clarke proposed relay satellites in an orbit where they would seem to hang still above the Earth.| Today that orbit is crowded with them,| and it is sometimes called the Clarke orbit.",
    "1945年，克拉克提出：把中继卫星放进一条轨道，让它们看上去静止地悬在地球上空。|如今，这条轨道上已经挤满了卫星，|人们有时就叫它“克拉克轨道”。")
say("g_atom",
    "Then, in August 1945, atomic bombs destroyed Hiroshima and Nagasaki.| Wells had written of atomic bombs thirty years before.| Science fiction no longer seemed like fantasy.",
    "随后，1945年8月，原子弹摧毁了广岛和长崎。|三十多年前，威尔斯就在小说里写过“原子弹”。|科幻看起来，不再只是幻想了。", 1.0)
say("g_fears",
    "The fears of the age found their stories.| Aldous Huxley's Brave New World kept people content with pleasure and drugs;| George Orwell's Nineteen Eighty-Four ruled them with fear and endless surveillance.| In Japan, the atomic age gave birth to Godzilla.",
    "那个时代的恐惧，找到了自己的故事。|阿道司·赫胥黎的《美丽新世界》用享乐和药物让人们心满意足；|乔治·奥威尔的《一九八四》用恐惧和无休止的监视统治人们。|在日本，原子时代催生了哥斯拉。")
say("g_sputnik",
    "And on the fourth of October, 1957, the Soviet Union put Sputnik into orbit.| Its beeping could be heard on radios around the world.| The space age had begun, and science fiction had become the news.",
    "1957年10月4日，苏联把“斯普特尼克1号”送入轨道。|全世界的收音机都能听到它的嘀嘀声。|太空时代开始了，科幻成了新闻。", 1.0)

# ------------------------------------------------------------------ 6 inner space
chapter("inner", "Inner space", "内太空", "1957 – 1979")
say("i_newwave",
    "As real rockets reached orbit, many writers turned inward.| In Britain, J. G. Ballard argued that the frontier worth exploring was inner space, the human mind,| and a New Wave of writers brought experiment, sex and politics into the genre.",
    "当真正的火箭飞进轨道，许多作家却把目光转向了内心。|在英国，J·G·巴拉德主张，真正值得探索的疆域是“内太空”，也就是人的心灵；|一股“新浪潮”把实验写法、性与政治带进了科幻。")
say("i_dune",
    "In 1965, Frank Herbert's Dune made a desert planet into a story of ecology, religion and power.| In 1969, Ursula K. Le Guin's The Left Hand of Darkness| imagined a world whose people have no fixed sex.",
    "1965年，弗兰克·赫伯特的《沙丘》把一颗沙漠行星写成了关于生态、宗教与权力的故事。|1969年，厄休拉·勒古恩的《黑暗的左手》|想象了一个人们没有固定性别的世界。")
say("i_east",
    "In Poland, Stanisław Lem's Solaris described a planet-wide ocean that may be a mind,| one that humans can never understand.| In the Soviet Union, the brothers Arkady and Boris Strugatsky| imagined aliens who visit the Earth and leave without even noticing us.",
    "在波兰，斯坦尼斯瓦夫·莱姆的《索拉里斯星》描写了一片覆盖整颗行星的海洋，它也许是一个心灵，|一个人类永远无法理解的心灵。|在苏联，阿尔卡季和鲍里斯·斯特鲁伽茨基兄弟|想象外星人造访了地球，又离开了，甚至没有注意到我们。",
    read="In Poland, Stanislav Lem's Solaris described a planet-wide ocean that may be a mind,| one that humans can never understand.| In the Soviet Union, the brothers Arkady and Boris Strugatsky| imagined aliens who visit the Earth and leave without even noticing us.")
say("i_trek",
    "On American television, Star Trek, first broadcast in 1966,| sent a crew of many nations out to explore in peace.| Ten years later, a campaign of fans' letters| helped name NASA's first space shuttle Enterprise.",
    "在美国电视上，1966年开播的《星际迷航》|把一支来自多个民族的船员队伍送上太空，去和平地探索。|十年后，影迷们发起写信运动，|促成美国宇航局把第一架航天飞机命名为“企业号”。")
say("i_2001",
    "In 1968, Stanley Kubrick and Arthur C. Clarke made 2001: A Space Odyssey,| in which a calm computer named HAL decides that the crew must die.| That December, Apollo 8 sent home this photograph of the Earth rising over the Moon.",
    "1968年，斯坦利·库布里克和阿瑟·C·克拉克拍出了《2001太空漫游》，|片中，一台名叫HAL的电脑平静地做出决定：船员必须死。|同年12月，阿波罗8号传回了这张照片：地球从月球的地平线上升起。",
    read="In 1968, Stanley Kubrick and Arthur C. Clarke made two thousand and one: A Space Odyssey,| in which a calm computer named Hal decides that the crew must die.| That December, Apollo 8 sent home this photograph of the Earth rising over the Moon.")
say("i_moon",
    "On the twentieth of July, 1969, Neil Armstrong and Buzz Aldrin walked on the Moon.| The oldest dream of science fiction had come true.| And the most surprising sight of all was the Earth itself, small and fragile.",
    "1969年7月20日，尼尔·阿姆斯特朗和巴兹·奥尔德林在月球上行走。|科幻最古老的梦想成真了。|而最出人意料的景象，是地球本身：那么小，那么脆弱。", 1.0)
say("i_human",
    "Philip K. Dick kept asking what is real, and what makes us human.| Joanna Russ, Samuel Delany and Octavia Butler| asked who had been left out of the future, and wrote them back in.",
    "菲利普·K·迪克不停地追问：什么是真实？是什么让我们成为人？|乔安娜·拉斯、塞缪尔·德拉尼和奥克塔维娅·巴特勒|追问谁被排除在了未来之外，又把他们写了回去。")
say("i_starwars",
    "And in 1977, Star Wars, a fairy tale set long ago and far away,| made science fiction the biggest business in cinema.",
    "1977年，《星球大战》，一个发生在很久以前、很远地方的童话，|让科幻成了电影业最大的生意。", 1.0)

# ------------------------------------------------------------------ 7 cyberspace
chapter("cyber", "Cyberspace", "赛博空间", "1980 – 1999")
say("c_screens",
    "By the 1980s, the future was arriving through screens.| Home computers, video games and global networks| changed what writers dreamed of, and what they feared.",
    "到了1980年代，未来是从屏幕里到来的。|家用电脑、电子游戏和全球网络，|改变了作家们梦想的东西，也改变了他们恐惧的东西。")
say("c_gibson",
    "In 1984, William Gibson's Neuromancer opened under a sky| the colour of television, tuned to a dead channel.| Two years earlier he had coined the word cyberspace,| for a shared hallucination of data, before most people had ever been online.",
    "1984年，威廉·吉布森的《神经漫游者》以这样一片天空开篇：|它的颜色，像调到空频道的电视。|两年前，他造出了“赛博空间”这个词，|用来指一场由数据构成、众人共享的幻觉，那时大多数人还从没上过网。")
say("c_punk",
    "Cyberpunk, as it came to be called, imagined high technology and low life:| hackers, giant corporations, and bodies rebuilt with machines.| In Ridley Scott's Blade Runner, adapted from a novel by Philip K. Dick,| the androids seem more human than the people who hunt them.",
    "这类作品后来被称为“赛博朋克”：高科技，低生活。|黑客、巨型企业，还有用机器改造过的身体。|雷德利·斯科特根据菲利普·K·迪克的小说拍出了《银翼杀手》，|片中的复制人，似乎比追捕他们的人更有人性。")
say("c_japan",
    "In Japan, Akira and Ghost in the Shell| drew neon cities, psychic children, and minds that live inside networks,| and their animation inspired filmmakers around the world.",
    "在日本，《阿基拉》和《攻壳机动队》|描绘了霓虹之城、身怀异能的孩子，和栖身于网络之中的心灵，|它们的动画启发了世界各地的电影人。")
say("c_butler",
    "In 1993, Octavia Butler's Parable of the Sower foresaw an America of climate disaster and walled towns.| That same year, the critic Mark Dery coined a word for Black visions of the future:| Afrofuturism.",
    "1993年，奥克塔维娅·巴特勒的《播种者寓言》预见了一个气候灾难频发、城镇高墙林立的美国。|同一年，评论家马克·德里为黑人对未来的想象造了一个词：|非洲未来主义。")
say("c_web",
    "Then the World Wide Web arrived.| Neal Stephenson's Snow Crash named the metaverse,| and the vocabulary of science fiction became the vocabulary of everyday life.",
    "随后，万维网来了。|尼尔·斯蒂芬森的《雪崩》为“元宇宙”命了名，|科幻的词汇，变成了日常生活的词汇。", 1.0)

# ------------------------------------------------------------------ 8 many worlds
chapter("many", "Many worlds", "众声", "2000 – today")
say("n_world",
    "In this century, science fiction has become a conversation of the whole world.",
    "在这个世纪，科幻成了全世界共同参与的对话。")
say("n_liu",
    "In China, Liu Cixin, an engineer at a power station in Shanxi,| began to serialise The Three-Body Problem in 2006.| An alien civilisation circles three suns whose motion can never be predicted,| and it sets out for the Earth.",
    "在中国，山西一座发电厂的工程师刘慈欣，|于2006年开始连载《三体》。|一个外星文明围绕着三颗运动永远无法预测的太阳，|它向地球出发了。",
    read="In China, Liu Tsi-shin, an engineer at a power station in Shanxi,| began to serialise The Three-Body Problem in 2006.| An alien civilisation circles three suns whose motion can never be predicted,| and it sets out for the Earth.")
say("n_hugo",
    "In Ken Liu's translation it won the Hugo Award in 2015,| the first translated novel to do so.| In 2023, Chengdu hosted the World Science Fiction Convention.",
    "2015年，刘宇昆翻译的英文版获得雨果奖，|成为第一部获得这一奖项的翻译小说。|2023年，成都举办了世界科幻大会。")
say("n_voices",
    "N. K. Jemisin became the first writer to win the Hugo for best novel three years running,| for a trilogy about a world of earthquakes and the people it enslaves.| Nnedi Okorafor, Ted Chiang, Hao Jingfang and many others| have widened the future further.",
    "N·K·杰米辛成为第一位连续三年获得雨果奖最佳长篇小说奖的作家，|她的三部曲讲述一个地震频发的世界，和被它奴役的人。|恩内迪·奥科拉福、特德·姜、郝景芳和许多作家，|把未来拓得更宽。",
    read="N. K. Jemisin became the first writer to win the Hugo for best novel three years running,| for a trilogy about a world of earthquakes and the people it enslaves.| Nnedi Okorafor, Ted Chiang, How Jing-fong and many others| have widened the future further.")
say("n_now",
    "As the planet warms, novels like Kim Stanley Robinson's The Ministry for the Future| imagine how we might still choose a liveable world.| And now that machines have learned to talk,| the old questions of Čapek and Asimov have become questions for engineers.",
    "随着地球变暖，金·斯坦利·罗宾逊的《未来部》这样的小说，|想象我们怎样仍能选择一个宜居的世界。|而如今，机器学会了说话，|恰佩克和阿西莫夫当年提出的问题，成了工程师们要回答的问题。", 1.0,
    read="As the planet warms, novels like Kim Stanley Robinson's The Ministry for the Future| imagine how we might still choose a liveable world.| And now that machines have learned to talk,| the old questions of Chah-pek and Asimov have become questions for engineers.")

# ------------------------------------------------------------------ closing
chapter("close", "", "")
say("x_job",
    "Science fiction has rarely predicted the future exactly.| That was never its job.| It lets us rehearse tomorrow,| to try out its wonders and its dangers while there is still time to choose.",
    "科幻很少准确地预言未来。|那本来也不是它的任务。|它让我们预演明天：|趁还来得及选择，先试一试明天的奇迹和危险。", 1.0)
say("x_moon",
    "Lucian called his voyage to the Moon a pack of lies.| Eighteen centuries later, people stood there| and looked back at the Earth.| The question is still open, and it belongs to all of us:| what if?",
    "琉善说，他的月球之旅全是谎言。|十八个世纪后，人们站在了月球上，|回望地球。|这个问题依然敞开着，它属于我们每一个人：|假如……？", 2.0)
say("x_credit",
    "This video was created by Uio and Claude.| Thanks for watching!",
    "本视频由 Uio 与 Claude 制作。|感谢观看！", 3.0)

KEYS = {x["key"]: i for i, x in enumerate(LINES)}
assert len(KEYS) == len(LINES)
