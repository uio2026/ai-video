"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {
    'Mendeleev': '[Mendeleev](/mˌɛndəlˈAəf/)', 'Newlands': '[Newlands](/nˈuləndz/)', 'Dmitri': '[Dmitri](/dəmˈitɹi/)', 'eka-silicon': '[eka](/ˈAkə/) silicon', 'Eka-': '[eka](/ˈAkə/) ', 'Eka': '[Eka](/ˈAkə/)', 'Moseley': '[Moseley](/mˈOzli/)',
    'mendelevium': '[mendelevium](/mˌɛndəlˈiviəm/)', 'oganesson': '[oganesson](/ˌOɡənˈɛsən/)', 'technetium': '[technetium](/tɛknˈiʃiəm/)', 'Uio': '[Uio](/jˈu ˈI ˈO/)',
}

SHOTS = [
 ('letter', 1.8, [
  ("In 1875, a French chemist discovers a new metal. | It's so soft-hearted that it melts in your hand.", "1875年，一位法国化学家发现了一种新金属。 | 它心肠软得很，放在手心里就化了。", 0.6),
  ("He weighs it, works out its density, and publishes: | four point seven.", "他称了重，算出密度，发表了结果： | 4.7。", 0.7),
  ("Then he hears from a Russian, who says that's wrong. | It ought to be about five point nine.", "接着，一个俄国人传来话，说这个数错了。 | 应该是5.9左右。", 0.7),
  ("The Russian has never seen the metal. | Nobody in Russia has.", "这个俄国人从没见过这种金属。 | 整个俄国都没人见过。", 0.8),
  ("The chemist purifies his sample, and tries again. | Five point nine.", "化学家把样品提纯，重新测了一次。 | 5.9。", 1.3)], .2),
 ('title', 5.4, [], .3),
 ('party', .4, [
  ("How do you know the weight of a guest | who hasn't arrived?", "一位客人还没到， | 你怎么会知道他有多重？", 0.7),
  ("You need a very good seating plan.", "你得有一张极好的座位表。", 0.9),
  ("It's the 1860s, and chemistry is giving a dinner. | There are about sixty guests, and it's chaos.", "时间是19世纪60年代，化学正在设宴。 | 来了六十来位客人，场面一片混乱。", 0.6),
  ("Sodium explodes if you pour it a glass of water. | Fluorine attacks the plates. | Arsenic has brought something for the soup.", "给钠倒杯水，它就爆炸。 | 氟会腐蚀盘子。 | 砷给汤里带了点东西。", 0.7),
  ("Each of them burns here in its own true colour. | And nobody knows who should sit next to whom.", "在这里，每一位都燃着自己真实的颜色。 | 可谁该挨着谁坐，没人知道。", 1.0)], .2),
 ('line', .3, [
  ("One thing you can do is weigh them. | Hydrogen is the lightest. Call it one. | Then line up the rest.", "有一件事能做：称一称。 | 氢最轻，就算它是1。 | 其余的依次排好。", 0.7),
  ("And now something odd happens as you walk along the line. | Lithium: a soft metal that fizzes in water.", "沿着队伍走过去，怪事来了。 | 锂：一种软金属，遇水就冒泡。", 0.5),
  ("Seven places on, sodium. Soft, and it fizzes. | Seven more, potassium. | You may want to stand back.", "再过七位，钠。软的，也冒泡。 | 再过七位，钾。 | 你最好往后站一站。", 1.0)], .2),
 ('octaves', .3, [
  ("In 1866, John Newlands told the Chemical Society in London | that the elements repeat like notes in a scale.", "1866年，约翰·纽兰兹在伦敦告诉化学会： | 元素像音阶一样，会循环往复。", 0.6),
  ("A gentleman rose, and asked | whether he had tried putting them in alphabetical order.", "一位先生站了起来，问道： | 您有没有试过按字母顺序排？", 1.0),
  ("They didn't print his paper. | Twenty-one years later, they gave him a medal.", "他们没有刊登他的论文。 | 二十一年后，皇家学会给他颁了一枚奖章。", 0.9)], .2),
 ('fold', .3, [
  ("So take the line, and each time somebody fizzes, | start a new row.", "那么，拿起这条队伍，每逢有人冒泡， | 就另起一行。", 0.8),
  ("Now look down the columns, not along the rows. | Every column is a family.", "现在别横着看，竖着看。 | 每一列都是一家人。", 0.7),
  ("Here are the ones that fizz. | Here are the ones that bleach your curtains.", "这一家会冒泡。 | 这一家会漂白你的窗帘。", 1.0)], .2),
 ('mendeleev', .4, [
  ("Saint Petersburg, 1869. | Dmitri Mendeleev is writing a textbook, | and he can't decide what goes in the next chapter.", "圣彼得堡，1869年。 | 德米特里·门捷列夫正在写一本教科书， | 却拿不准下一章该写什么。", 0.6),
  ("They say he wrote the elements on cards, and played patience with them. | They say he saw the table in a dream.", "据说他把元素写在卡片上，当纸牌来玩。 | 据说他在梦里看见了这张表。", 0.7),
  ("There's no good evidence for either. | But good stories always find a chair.", "两种说法都没有可靠的证据。 | 不过，好故事总能找到座位。", 0.9)], .2),
 ('gap', .4, [
  ("What he did do was this. | After zinc, the next guest in line was arsenic. | So its chair was here, below aluminium.", "他真正做的是这件事。 | 锌的后面，下一位客人是砷。 | 所以它的座位在这儿，铝的下面。", 0.8),
  ("But arsenic is nothing like aluminium. | It behaves exactly like phosphorus, | two chairs along.", "可是砷和铝毫无相似之处。 | 它的脾气和磷一模一样， | 而磷在过去两个座位的地方。", 0.8),
  ("A sensible person would give up on the plan. | Mendeleev moved arsenic to where it belonged.", "明智的人会放弃这张座位表。 | 门捷列夫却把砷挪到了它该坐的地方。", 0.7),
  ("And he left two chairs empty.", "然后，他让两把椅子空着。", 1.6),
  ("He wasn't saying that his table had holes in it. | He was saying that there were guests | whom nobody had met.", "他不是说自己的表有漏洞。 | 他是说，还有几位客人， | 谁也没见过。", 1.1)], .2),
 ('neighbours', .3, [
  ("Then he wrote out their place cards. | Eka-aluminium. Eka-silicon. | Eka is Sanskrit for one. One below aluminium.", "接着，他给他们写好了座位卡。 | “类铝”。“类硅”。 | 他用的“eka”是梵语的“一”：铝下面的第一个。", 0.7),
  ("And how do you describe a stranger? | You ask the neighbours.", "怎样描述一个陌生人呢？ | 去问邻居。", 0.7),
  ("Heavier than this one, lighter than that one. | Softer than him, shinier than her. | Somewhere in the middle: that's your guest.", "比这位重，比那位轻。 | 比他软，比她亮。 | 取个中间，就是这位客人。", 1.0)], .2),
 ('arrivals', .4, [
  ("The first to arrive was gallium, in 1875, | with the wrong density.", "第一个到的是镓，1875年， | 还带着错误的密度。", 0.7),
  ("Then scandium, in 1879.", "然后是钪，1879年。", 0.6),
  ("And in 1886, germanium. | He'd said it would weigh seventy-two. It weighs seventy-two point six. | He'd said it would be grey. It was grey.", "1886年，锗来了。 | 他说它重72。它重72.6。 | 他说它是灰色的。它就是灰色的。", 0.8),
  ("People stopped laughing at the empty chairs.", "人们不再嘲笑那些空椅子了。", 1.2)], .2),
 ('wrong', .3, [
  ("He was no wizard, though. | By one count, he predicted eighteen elements, and nine turned up.", "不过，他并不是巫师。 | 据一种统计，他预言了十八种元素，来了九种。", 0.7),
  ("He even laid two places for guests lighter than hydrogen. | They never came. | They're still not coming.", "他甚至给比氢还轻的客人留了两个座位。 | 他们一直没来。 | 现在也不会来了。", 1.0)], .2),
 ('noble', .4, [
  ("And then somebody turned up who wasn't on the plan at all.", "后来，来了一位座位表上根本没有的客人。", 0.7),
  ("In 1894, two scientists found a gas that did nothing. | It wouldn't burn. It wouldn't mix. It wouldn't talk to anybody.", "1894年，两位科学家发现了一种什么都不做的气体。 | 它不燃烧，不化合，跟谁都不说话。", 0.7),
  ("They called it argon, which is Greek for lazy. | It had been in the room the whole time. | It's nearly one percent of every breath you take.", "他们叫它“氩”，希腊语里是“懒惰”的意思。 | 它其实一直都在屋里。 | 你每吸一口气，里面将近百分之一都是它。", 0.7),
  ("Mendeleev hoped it was only some odd kind of nitrogen. | It wasn't. And it had brought its family.", "门捷列夫希望它只是一种古怪的氮。 | 它不是。而且，它还带来了一家子。", 0.7),
  ("So they put in a whole new column, right at the end. | For people who hadn't come to eat.", "于是大家在最边上，加了整整一列。 | 专门留给不是来吃饭的人。", 1.2)], .2),
 ('moseley', .4, [
  ("One thing still bothered everyone. | Tellurium is heavier than iodine, but it has to sit before it.", "还有一件事让大家不安。 | 碲比碘重，却必须坐在碘的前面。", 0.7),
  ("Weight was almost the right order. Almost.", "按重量排，几乎是对的。几乎。", 0.8),
  ("In 1913, Henry Moseley fired electrons at one element after another, | and measured the X-rays that came back.", "1913年，亨利·莫塞莱用电子轰击一种又一种元素， | 测量它们发出的X射线。", 0.6),
  ("They went up in perfect steps. One, two, three, four. | He was counting the charge at the heart of the atom.", "结果像台阶一样整齐：一，二，三，四。 | 他数的，是原子核心的电荷。", 0.7),
  ("So every chair had a number. | And now you could count the empty ones.", "于是，每把椅子都有了号码。 | 现在，空椅子也能数清了。", 0.9),
  ("Moseley was killed at Gallipoli in 1915. | He was twenty-seven.", "1915年，莫塞莱在加里波利阵亡。 | 他二十七岁。", 1.6)], .3),
 ('shells', .4, [
  ("But why this shape? | Why two, then eight, then eight, then eighteen?", "可为什么是这个形状？ | 为什么先是2，然后8，再8，再18？", 0.7),
  ("Because of electrons. They live around the atom in layers, | and each layer has only so much room.", "因为电子。它们一层一层地住在原子周围， | 而每一层的地方都有限。", 0.7),
  ("What the neighbours see is the outside. | One electron in the outer layer, and you fizz. | One missing, and you bleach the curtains.", "邻居看见的，只是最外面。 | 最外层有一个电子，你就会冒泡。 | 差一个电子，你就会漂白窗帘。", 0.7),
  ("None missing, none to spare, | and you haven't come to eat.", "不缺，也不多， | 那你就不是来吃饭的。", 0.8),
  ("That's all a column is. | The same outside, on a bigger inside.", "一列，不过如此。 | 外面一样，里面更大。", 1.1)], .2),
 ('hydrogen', .3, [
  ("Which leaves hydrogen. | It has one electron, so it sits with the metals that fizz.", "那么，氢怎么办？ | 它有一个电子，所以和会冒泡的金属坐一起。", 0.7),
  ("It's also one short of a full layer, | so it belongs with the curtain bleachers.", "可它也只差一个就满了， | 所以又该和漂白窗帘的坐一起。", 0.7),
  ("Hydrogen makes up most of the ordinary matter in the universe, | and it has never known where to sit.", "宇宙中的普通物质，大部分是氢， | 它却从来不知道该坐哪儿。", 1.2)], .2),
 ('made', .4, [
  ("Chair forty-three stayed empty for a long time. | The guest had been, and gone. | Technetium decays, and the Earth is old.", "43号椅子空了很久。 | 客人来过，又走了。 | 锝会衰变，而地球已经很老了。", 0.7),
  ("In 1937 it was found again, | in a piece of scrap metal from a machine in California.", "1937年，人们又找到了它， | 就在加利福尼亚一台机器拆下的废金属里。", 0.8),
  ("After that, we stopped waiting for guests, and began to make them. | Past uranium, nearly all of them are home-made.", "从那以后，我们不再等客人，开始自己造。 | 铀以后的，几乎全是自制的。", 0.7),
  ("The further along the table, the shorter they stay. | Of oganesson, number one hundred and eighteen, | a handful of atoms have ever been seen.", "座位越靠后，待的时间越短。 | 第118号，鿫， | 人们总共只见过几个原子。", 0.7),
  ("They stay for about a thousandth of a second. | They didn't even take off their coats.", "它们只待大约千分之一秒。 | 连外套都没来得及脱。", 1.2)], .2),
 ('full', .4, [
  ("But look. | Every chair has a name on it.", "可是你看。 | 每把椅子上，都有了名字。", 1.6),
  ("Is that the end? Nobody knows. | People are trying to make the next one now. | It would need a new row.", "这就是尽头吗？没有人知道。 | 现在就有人在造下一个。 | 那得另起一行了。", 1.0)], .2),
 ('end', .5, [
  ("One last guest. | In 1955, in Berkeley, somebody made seventeen atoms | of element one hundred and one.", "还有最后一位客人。 | 1955年，在伯克利，有人造出了十七个原子， | 是第101号元素。", 0.7),
  ("They called it mendelevium.", "他们叫它“钔”。", 1.3),
  ("So the man who laid the table finally has a chair. | It lasts for about an hour and a quarter.", "于是，摆好这张桌子的人，终于有了自己的座位。 | 它大约能维持一小时一刻钟。", 0.8),
  ("Which, for a dinner party, | is about right.", "对一场晚宴来说， | 刚刚好。", 1.8),
  ("Hydrogen is still standing.", "氢还站着呢。", 2.4)], .3),
 ('credit', .5, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本视频由 Uio 与 Claude 共同制作。 | 感谢观看！", 2.4)], 1.4),
]
