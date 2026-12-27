"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for names it would misread.
"""
SAY = {
    'Wittgenstein': '[Wittgenstein](/vˈɪtɡənʃtˌIn/)',
    "Wittgenstein's": "[Wittgenstein's](/vˈɪtɡənʃtˌInz/)",
    'Ludwig': '[Ludwig](/lˈʊdvɪɡ/)',
    "Ludwig's": "[Ludwig's](/lˈʊdvɪɡz/)",
    'Tractatus': '[Tractatus](/tɹaktˈɑːtəs/)',
    'Keynes': '[Keynes](/kˈAnz/)',
    'Sraffa': '[Sraffa](/sɹˈafə/)',
    'Piero': '[Piero](/pjˈɛəɹQ/)',
    'Brahms': '[Brahms](/bɹˈɑːmz/)',
    'Uio': '[Uio](/jˈuː ˈI ˈQ/)',
}

SHOTS = [
 ('room', 2.6, [
  ("Cambridge, England. | A Friday night in October, 1946.", "英国，剑桥。 | 1946年10月，一个星期五的夜晚。", .5),
  ("About thirty people have squeezed into a room at King's College, | to hear a talk on whether philosophy has any real problems.", "约三十人挤进国王学院的一个房间， | 听一场讲座：哲学究竟有没有真正的问题？", .35),
  ("Within minutes, it has one.", "没过几分钟，它就有了一个。", .9)], .2),
 ('poker', .4, [
  ("A thin man in an open collar | picks up the fireplace poker, and starts waving it about to make his point.", "一个敞着领口的瘦削男人， | 抄起壁炉的拨火棍，边挥边讲道理。", .4),
  ("The speaker, Karl Popper, later said he was asked | for one example of a moral rule. | He offered this:", "主讲人卡尔·波普尔后来说，当时有人要他 | 举出一条道德规则。 | 他答道：", .35),
  ("“Not to threaten visiting lecturers with pokers.”", "“不得用拨火棍威胁来访的讲者。”", 1.0),
  ("At which the thin man threw down the poker, and stormed out.", "瘦男人一听，扔下拨火棍，夺门而去。", .8)], .1),
 ('versions', .3, [
  ("Or he left quietly.", "也可能，他是悄悄走的。", .5),
  ("Or he'd gone before the joke was made.", "也可能，笑话还没讲，他就走了。", .5),
  ("The poker was red hot. | Or it was cold.", "拨火棍烧得通红。 | 又或者，是冷的。", .6),
  ("A room full of professional seekers after truth, | and they could not agree on what had just happened.", "满屋子以追求真理为业的人， | 却说不清刚刚发生了什么。", .6)], .2),
 ('title', .3, [
  ("The man with the poker had spent his life on one question: | how do words connect to the world at all?", "手握拨火棍的那个人，一生都在追问： | 语言究竟怎样与世界相连？", .5),
  ("His name was Ludwig Wittgenstein.", "他叫路德维希·维特根斯坦。", 4.4)], .3),

 ('vienna', 1.6, [
  ("He was born in Vienna in 1889, | the youngest child of one of the richest families in Europe.", "1889年，他生于维也纳， | 是欧洲最富有的家族之一里最小的孩子。", .4),
  ("His father was a king of Austrian steel. | The house had seven grand pianos. | Brahms used to drop by.", "父亲是奥地利的钢铁大王。 | 家里有七架三角钢琴。 | 勃拉姆斯是座上常客。", .6)], .2),
 ('brothers', .3, [
  ("It was a brilliant home, and a merciless one. | Three of Ludwig's four brothers died by suicide.", "这个家才华横溢，却也冷酷无情。 | 路德维希的四个哥哥中，有三个死于自杀。", 1.6),
  ("Among them, Ludwig passed for the ordinary one. | At ten, he built a sewing machine out of wood and wire.", "在兄弟姐妹中，他算是平平无奇的那个。 | 十岁那年，他用木头和铁丝做了一台缝纫机。", .5),
  ("So he became an engineer.", "于是，他当了工程师。", .5)], .2),
 ('kite', .3, [
  ("In the north of England he flew enormous kites, | and patented a propeller with jets at the tips of its blades.", "他在英格兰北部放巨型风筝， | 还为一种叶尖喷气的螺旋桨申请了专利。", .4),
  ("But propellers need mathematics. | Mathematics needs foundations.", "可是，螺旋桨需要数学。 | 数学需要基础。", .3),
  ("And down that hole he went.", "他就这样一头栽进了这个无底洞。", 1.2)], .2),

 ('rhino', 1.4, [
  ("In 1911 he turned up, unannounced, | at the door of Bertrand Russell, the great logician of the age.", "1911年，他不请自来， | 敲开了当世逻辑学大师伯特兰·罗素的门。", .4),
  ("Russell asked him to admit one simple fact: | there was no rhinoceros in the room.", "罗素请他承认一个简单的事实： | 房间里没有犀牛。", .6),
  ("Wittgenstein refused.", "维特根斯坦不肯。", .8),
  ("Russell looked under the desks. | No rhinoceros. | Still, he refused.", "罗素查看了桌子底下。 | 没有犀牛。 | 他还是不肯。", .7),
  ("“My German engineer,” Russell wrote, “I think, is a fool.”", "罗素写道：“我那位德国工程师，我看是个傻瓜。”", .8)], .1),
 ('hippo', .3, [
  ("Forty years later, Russell told the story again. | By then, the rhinoceros was a hippopotamus.", "四十年后，罗素又讲起这件事。 | 这时，犀牛已经变成了河马。", 1.2),
  ("But within a year he had told Wittgenstein's sister | that philosophy's next big step would be taken by her brother.", "但不到一年，他就告诉维特根斯坦的姐姐： | 哲学的下一大步，将由她弟弟迈出。", .7)], .3),

 ('war', 1.4, [
  ("Then came the war. | He volunteered, asked for a dangerous post, | and carried a notebook in his pack.", "战争来了。 | 他志愿入伍，主动要求去危险的岗位， | 背包里还带着一本笔记。", .6),
  ("In it, he wrote about a courtroom in Paris, | where a car crash had been re-enacted with toys.", "他在里面写到巴黎的一个法庭， | 那里用玩具重演了一场车祸。", .5)], .2),
 ('court', .3, [
  ("This toy stands for that car. | This doll, for that man. | Put them in order, and the model says something: | it was like this.", "这个玩具代表那辆车， | 这个玩偶代表那个人。 | 把它们摆好，模型就说出了一件事： | 当时就是这样。", .6),
  ("And that, he thought, is what a sentence does.", "他想，句子做的正是这件事。", .6)], .2),
 ('picture', .3, [
  ("“The fly is on the poker.”", "“苍蝇在拨火棍上。”", .5),
  ("If the world is arranged that way, it's true.", "如果世界正是这样排列，它就是真的。", 1.3),
  ("And if not, it's false. | Either way, you know exactly what it claims.", "如果不是，它就是假的。 | 不论真假，你都清楚它说的是什么。", .5),
  ("Language is a picture of the world.", "语言，是世界的图像。", .7)], .2),
 ('limits', .3, [
  ("Then what about the things no picture can hold? | What is good. What is beautiful. | Why there is a world at all.", "那么，图像装不下的东西呢？ | 何为善，何为美， | 为什么竟会有一个世界。", .6),
  ("Those, he decided, cannot be said. | They can only show themselves. | And they were what mattered most.", "他断定，这些不可说。 | 它们只能自己显现。 | 而它们，才是最重要的。", .8)], .3),
 ('tractatus', .5, [
  ("The result was the Tractatus: | fewer than a hundred pages, with every remark numbered, | as if the universe came with an index.", "成果就是《逻辑哲学论》： | 不到一百页，每一条都编了号， | 仿佛宇宙自带索引。", .5),
  ("It opens: “The world is everything that is the case.”", "开篇写道：“世界是一切发生的事情。”", .6),
  ("It closes by announcing that whoever understands the book | will see that it is nonsense. | It's a ladder. | Climb it, then throw it away.", "结尾却宣布：谁读懂了这本书， | 就会明白它是无意义的。 | 它是一架梯子， | 爬上去，然后把它扔掉。", .9),
  ("And then comes number seven. | “Whereof one cannot speak, | thereof one must be silent.”", "接着，是第七条。 | “对于不可说的东西， | 我们必须保持沉默。”", 0)], 0),
 ('silence', 8.5, [
  ("That was number seven.", "刚才那就是第七条。", .8)], .2),

 ('quit', .4, [
  ("He believed he had solved the problems of philosophy. | So, quite logically, he quit.", "他相信自己已解决了哲学的问题。 | 于是，合乎逻辑地，他不干了。", .5),
  ("He gave his entire fortune to his brother and sisters, | who were already rich. | The money, he's said to have reasoned, couldn't spoil them any further.", "他把全部财产送给了哥哥姐姐， | 他们本来就很有钱。 | 据说他的理由是：钱已经没法把他们惯得更坏了。", .7)], .2),
 ('school', .3, [
  ("He taught in mountain village schools, with passion, and with a heavy hand. | In 1926 he struck a boy, who collapsed. | He resigned.", "他在山村学校教书，满怀热情，却也动手打人。 | 1926年，他打了一个男孩，孩子昏倒在地。 | 他辞了职。", 1.2)], .2),
 ('house', .3, [
  ("Then he helped to design a house for his sister. | He spent a year on the door handles. | And another on the radiators.", "后来，他参与为姐姐设计一座房子。 | 光是门把手，就花了一年。 | 暖气片，又花了一年。", .6),
  ("And when the house was all but finished, | he had a ceiling raised. | By three centimetres.", "房子眼看就要完工， | 他却叫人把一处天花板抬高。 | 抬高三厘米。", 1.2)], .3),

 ('train', 1.4, [
  ("In 1929 he went back to Cambridge. | The economist John Maynard Keynes reported to his wife:", "1929年，他重返剑桥。 | 经济学家凯恩斯向妻子报告：", .3),
  ("“Well, God has arrived. | I met him on the 5.15 train.”", "“好吧，上帝驾到。 | 我在五点一刻那班火车上接到了他。”", .8),
  ("God, it turned out, did not have a doctorate.", "只是，上帝还没有博士学位。", .5)], .1),
 ('viva', .3, [
  ("So he handed in the Tractatus. | His examiners were Russell, and G. E. Moore.", "于是他交上了《逻辑哲学论》。 | 考官是罗素和摩尔。", .4),
  ("At the end he consoled them: | “Don't worry. I know you'll never understand it.”", "答辩结束时，他安慰两位考官： | “别担心，我知道你们永远也不会懂的。”", .7),
  ("He passed.", "他通过了。", .9)], .2),
 ('gesture', .5, [
  ("And then he began to take his own masterpiece apart.", "然后，他动手拆解自己的杰作。", .5),
  ("The story goes that a friend, the Italian economist Piero Sraffa, | flicked his fingers under his chin, as they do in Naples, | and asked: “What is the logical form of that?”", "据说，有位朋友，意大利经济学家斯拉法， | 像那不勒斯人那样，用指尖往下巴外一弹， | 问道：“这个的逻辑形式是什么？”", .9),
  ("It means something. | Everyone can see it means something. | But it isn't a picture of anything.", "它有意思， | 谁都看得出它有意思。 | 可它不是任何东西的图像。", 1.6)], .6),

 ('tools', 1.5, [
  ("So the new Wittgenstein said: | don't ask what a word stands for. | Look at how it is used.", "于是，新的维特根斯坦说： | 别问一个词代表什么， | 看看它怎样使用。", .5),
  ("Words are like the tools in a toolbox: | a hammer, a saw, a pot of glue. | Nobody asks what glue is a picture of.", "词语就像工具箱里的工具： | 锤子，锯子，一罐胶水。 | 没人会问，胶水是什么东西的图像。", .7)], .2),
 ('slab', .3, [
  ("A builder shouts: “Slab!” | He isn't naming it. He means, bring me one.", "建筑工人喊：“石板！” | 他不是在给它命名，而是说：拿一块来。", .5),
  ("Shouted from the top of a ladder, | it may also mean something more urgent.", "要是从梯子顶上喊出来， | 意思可能就更紧急了。", 1.7)], .2),
 ('city', .3, [
  ("Giving orders, telling jokes, thanking, cursing, praying: | he called them language-games.", "下命令，讲笑话，道谢，咒骂，祈祷： | 他称之为“语言游戏”。", .5),
  ("And language, he said, is like an old city: | a maze of crooked little streets, | with straight new suburbs all around.", "他说，语言像一座古城： | 中间是迷宫般的弯曲小巷， | 四周是笔直的新区。", .7)], .3),
 ('games', .3, [
  ("But then, what is a game? | Chess is one. So is football. So is patience. | So is a child throwing a ball at a wall.", "那么，什么是游戏？ | 下棋是，踢球是，单人纸牌也是。 | 孩子对着墙扔球，也是。", .5),
  ("What do they all have in common? | Don't say there must be something. | Look.", "它们有什么共同点？ | 别说“肯定有”， | 去看。", 1.4)], .1),
 ('faces', .3, [
  ("There is no single thread. | Only resemblances, criss-crossing, like the faces in a family: | this one's nose, that one's eyebrows.", "没有一条贯穿始终的线， | 只有交错的相似，就像一家人的脸： | 这个人的鼻子，那个人的眉毛。", .5),
  ("And we all play perfectly well without the definition.", "没有定义，我们照样玩得好好的。", .7)], .2),
 ('beetle', .5, [
  ("What about words for what's inside us, like pain?", "那么，“疼”这类说内心感受的词呢？", .4),
  ("Suppose everyone has a box, | and what's in it, we all call a beetle. | You may look only in your own.", "假设每人都有一个盒子， | 里面的东西，大家都叫它“甲虫”。 | 你只能看自己的那一个。", .5),
  ("Yours might hold a beetle. | Mine might hold something else entirely. | One might even be empty.", "你的盒子里也许是只甲虫， | 我的也许完全是别的东西， | 有的甚至可能是空的。", .7),
  ("And still we would all chat happily about our beetles. | The word gets its meaning out here, between us, | not from whatever is hidden in the box.", "可大家照样会开开心心地聊各自的甲虫。 | 这个词的意义来自外面，来自我们之间， | 而不是盒子里藏着的东西。", .8)], .3),
 ('duck', .4, [
  ("What do you see? | A duck.", "你看到了什么？ | 一只鸭子。", 1.0),
  ("And now, a rabbit?", "现在呢，一只兔子？", 1.0),
  ("Not one line has moved. | What changed was how you see it.", "线条一根也没动， | 变的是你看它的方式。", .5),
  ("That, he came to think, is philosophy's real work. | Not new facts. New ways of looking at the old ones.", "他后来认为，这才是哲学真正的工作： | 不是发现新的事实，而是换个角度看旧的事实。", .8)], .3),
 ('bottle', .4, [
  ("His aim, he said, was to show the fly the way out of the fly-bottle.", "他说，他的目标，是给苍蝇指出飞出捕蝇瓶的路。", .6),
  ("The fly keeps hitting the glass, because it can see exactly where it wants to go. | But the way out is behind it. | It has been open all along.", "苍蝇不停地撞玻璃，因为它明明看得见想去的地方。 | 可出口就在它身后， | 一直都敞开着。", 1.0)], .3),

 ('cinema', 1.0, [
  ("He was not easy company. | He lectured from a deck chair, with long, agonised silences. | Then he'd rush to the cinema, and sit in the very front row.", "他不是个好相处的人。 | 他坐在折叠躺椅上讲课，时常陷入漫长而痛苦的沉默。 | 下了课就冲去电影院，坐在第一排。", .7)], .2),
 ('hospital', .3, [
  ("In the Second World War, he left his professor's chair | to work as a porter in a London hospital.", "二战期间，他离开教授的席位， | 到伦敦一家医院当勤杂工。", .4),
  ("He delivered the patients their medicines. | And, it's said, advised them not to take them.", "他给病人送药， | 据说，还劝他们别吃。", 1.0)], .3),
 ('end', .8, [
  ("He died in Cambridge in April 1951, | three days after his sixty-second birthday.", "1951年4月，他在剑桥去世， | 三天前刚过六十二岁生日。", .6),
  ("His second great book, the Philosophical Investigations, was still unpublished. | He had never been quite satisfied with it.", "他的第二部巨著《哲学研究》还没有出版， | 他始终不够满意。", .6),
  ("His last words were for his friends. | “Tell them I've had a wonderful life.”", "他最后的话留给朋友们： | “告诉他们，我度过了美好的一生。”", 2.6)], .5),

 ('again', 1.0, [
  ("So, what about that poker?", "那么，那根拨火棍呢？", .5),
  ("Ask the young Wittgenstein what a poker is, | and he might have drawn you a diagram.", "问年轻的维特根斯坦：什么是拨火棍？ | 他也许会给你画一张图。", .4),
  ("The older one would say: see how it's used. | To stir a fire. | To make a point. | To end an evening.", "年长的他会说：看看它怎么用。 | 用来拨火。 | 用来讲道理。 | 用来结束一个夜晚。", 1.0)], .2),
 ('way_out', .3, [
  ("So the next time an argument goes round and round, bumping against the glass, | try his question.", "所以，下次争论兜着圈子、不停撞玻璃时， | 试试他的问题。", .4),
  ("Not “Who is right?” | But “What are we doing with this word?”", "不问“谁对谁错？” | 而问“我们在拿这个词做什么？”", .6),
  ("The way out may have been open all along.", "出口，也许一直都开着。", 4.2)], .3),
 ('coda', .3, [
  ("And there was no rhinoceros in the room.", "还有，房间里没有犀牛。", 1.6),
  ("Probably.", "大概吧。", 2.0)], .2),
 ('credit', .5, [
  ("This video was created by Uio and Claude Code. | Thanks for watching!", "本片由 Uio 与 Claude Code 制作。 | 感谢观看！", 2.5)], 1.5),
]

CREDITS_CARD = True


def check():
    for sid, _, lines, _ in SHOTS:
        for en, zh, _ in lines:
            assert len(en.split(' | ')) == len(zh.split(' | ')), (sid, en)
check()
if __name__ == '__main__':
    print(sum(len(en.replace('|', '').split()) for _, _, L, _ in SHOTS for en, _, _ in L), 'words')
