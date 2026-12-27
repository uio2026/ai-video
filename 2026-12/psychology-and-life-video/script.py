"""The narration: who speaks, English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (speaker, English, Chinese, pause after in seconds). " | " marks caption breaks and must match in
both languages. Speakers are in voice.py. The words of the memory test are never "sleep" in either language.
SAY gives the voice a pronunciation for names it would misread.
"""
SAY = {
    'Zimbardo': '[Zimbardo](/zɪmbˈɑɹdO/)',
    "Zimbardo's": "[Zimbardo's](/zɪmbˈɑɹdOz/)",
    'Gerrig': '[Gerrig](/ɡˈɛɹɪɡ/)',
    "Gerrig's": "[Gerrig's](/ɡˈɛɹɪɡz/)",
    'Ruch': '[Ruch](/ɹˈuʃ/)',
    'Milgram': '[Milgram](/mˈɪlɡɹəm/)',
    'Asch': '[Asch](/ˈæʃ/)',
    'Breland': '[Breland](/bɹˈiːlənd/)',
    'Thibault': '[Thibault](/tibˈO/)',
    'Texier': '[Texier](/tˌɛksiˈA/)',
    'Uio': '[Uio](/jˈu ˈI ˈO/)',
}

WORDS = [('Bed', '床'), ('Rest', '休息'), ('Awake', '清醒'), ('Tired', '疲倦'), ('Dream', '做梦'), ('Blanket', '毯子'),
         ('Doze', '打盹'), ('Snore', '打鼾'), ('Nap', '小憩'), ('Peace', '安宁'), ('Yawn', '哈欠'), ('Drowsy', '困倦')]

SHOTS = [
 ('words', 1.6, [
  ('A', "Before we begin, a small experiment. | You are the subject.", "开始之前，先做个小实验。 | 实验对象就是你。", .45),
  ('A', "I'll read you twelve words. | Just try to remember them.", "我会念十二个词。 | 请尽量记住。", .9),
  *[('A', w + '.', z, .42) for w, z in WORDS],
  ('A', "Good. Hold on to those.", "很好，先记着。", .5),
  ('A', "There will be a test. | It's that kind of book.", "待会儿要考。 | 这本书就是这个路数。", .5)], .3),

 ('title', .9, [
  ('A', "It's called Psychology and Life, | and it has been explaining people to themselves since 1937.", "它叫《心理学与生活》， | 从1937年起，就一直在向人解释人。", 3.2)], .3),

 ('ruch', 1.2, [
  ('A', "Its first author was Floyd Ruch, | a professor at the University of Southern California.", "第一位作者是弗洛伊德·鲁赫， | 南加州大学的教授。", .4),
  ('A', "During the Second World War, | the War Department issued it as Education Manual 426.", "二战期间， | 美国陆军部把它列为第426号教育手册。", .5),
  ('A', "In 1967, the seventh edition thanked five psychologists | who had read the manuscript and criticized it.", "1967年，第七版感谢了五位心理学家： | 他们读过书稿，并且提了批评。", .4),
  ('A', "One of them was a young professor in New York, | named Philip Zimbardo.", "其中一位是纽约的年轻教授， | 名叫菲利普·津巴多。", .7),
  ('A', "So the publisher gave him the next one.", "于是，出版社把下一版交给了他。", .6),
  ('A', "By his own account, he rewrote the entire book by hand, | except for one page that Ruch insisted on keeping.", "据他自己说，他用手把整本书重写了一遍， | 只有一页例外，因为鲁赫坚持要留。", .7)], .3),

 ('zimbardo', 1.2, [
  ('A', "Zimbardo grew up poor in the Bronx. | At five, he spent six months in a hospital for contagious diseases.", "津巴多在纽约布朗克斯的穷人家长大。 | 五岁时，他在传染病医院里住了半年。", .5),
  ('A', "In high school, he was voted most popular. | The smartest kid in the class, he said, was one Stanley Milgram,", "高中时，他被选为最受欢迎的学生。 | 而班上最聪明的，据他说，是一个叫斯坦利·米尔格拉姆的，", .2),
  ('A', "who would go on to convince people | they were giving strangers electric shocks.", "此人日后会让许多人相信， | 自己正在电击陌生人。", .5),
  ('A', "It must have been quite a class.", "那个班，想必很热闹。", .7),
  ('A', "He became psychology's great explainer: | a shyness clinic, a television series, | and fifty years of teaching the introductory course.", "他成了心理学最出色的讲解人： | 开害羞诊所，拍电视系列片， | 入门课一教就是五十年。", .5),
  ('A', "He died in 2024, at ninety-one.", "2024年，他去世了，享年九十一岁。", 1.0)], .3),

 ('gerrig', 1.2, [
  ('A', "For the fourteenth edition, he was joined by Richard Gerrig, | who studies what stories do to us.", "到第十四版，理查德·格里格加入了。 | 他研究的是，故事会对我们做些什么。", .5),
  ('A', "Gerrig showed that a well-told story | can make you doubt things you already know.", "格里格发现，一个讲得好的故事， | 能让你怀疑自己早就知道的事。", .4),
  ('A', "Such as whether George Washington | will ever become president.", "比如，乔治·华盛顿 | 到底能不能当上总统。", 2.6),
  ('A', "He does.", "能。", 1.0),
  ('A', "The twentieth edition, from 2012, lists Gerrig alone.", "2012年的第二十版，署名只剩格里格一人。", .6)], .3),

 ('house', 1.2, [
  ('A', "It has sixteen chapters. | First, what psychologists do, and how they find things out.", "全书十六章。 | 先讲心理学家做什么，又怎样弄清一件事。", .5),
  ('A', "Then it puts you together, from the inside out. | The brain. | The senses. | Consciousness.", "然后由内到外，把你拼装起来。 | 大脑。 | 感官。 | 意识。", .2),
  ('A', "Learning. | Memory. | Thinking. | Intelligence.", "学习。 | 记忆。 | 思维。 | 智力。", .5),
  ('A', "Then a whole life: growing up, | wanting things, | feeling things, | and turning into somebody in particular.", "接着是整个人生：长大， | 想要， | 感受， | 慢慢变成独一无二的某个人。", .5),
  ('A', "What can go wrong. | And what can help.", "哪里会出毛病。 | 什么能帮上忙。", .5),
  ('A', "And in the last room, the strangest influence of all: | other people.", "最后一个房间里，是最古怪的影响力： | 别人。", .8),
  ('A', "Let's visit four of the rooms.", "我们去其中四间看看。", .5)], .2),

 ('hat', 1.3, [
  ('A', "Chapter four: perception. | Here is a top hat.", "第四章：知觉。 | 这是一顶礼帽。", .3),
  ('A', "Is it taller than it is wide?", "它的高度，是不是大于宽度？", 1.8),
  ('A', "It certainly looks it. | Let's measure.", "看上去确实如此。 | 我们量一量。", 2.6),
  ('A', "Exactly the same.", "一模一样。", .8),
  ('A', "So now you know. | Look again.", "现在你知道了。 | 再看一眼。", 2.0),
  ('A', "Knowing didn't help, did it?", "知道了也没用，对吧？", .8),
  ('A', "You don't see the world as it is. | You see your brain's best guess, | delivered with total confidence.", "你看见的不是世界本来的样子， | 而是大脑最好的猜测， | 还说得斩钉截铁。", .7)], .3),

 ('raccoon', 1.3, [
  ('A', "Chapter six: learning. | Reward an animal for doing something, and it will do it again.", "第六章：学习。 | 动物做了一件事，你奖励它，它就会再做。", .5),
  ('A', "Keller and Marian Breland trained animals for a living. | They taught a raccoon to put a coin in a piggy bank, in return for food.", "布里兰夫妇以训练动物为生。 | 他们教一只浣熊把硬币投进存钱罐，换取食物。", .6),
  ('A', "One coin: reluctantly, yes.", "一枚硬币：不太情愿，但行。", 1.4),
  ('A', "Two coins: no.", "两枚硬币：不行。", .7),
  ('A', "It rubbed them together. It dipped them in, | took them out, | and rubbed them some more.", "它把硬币搓来搓去，伸进去， | 又拿出来， | 接着再搓。", 1.0),
  ('A', "That is what raccoons do with food. | The reward was real, but so was the raccoon.", "浣熊对付食物，就是这样的。 | 奖励是真的，可浣熊也是真的。", .7),
  ('A', "Experience writes on you. | But never on a blank page.", "经历会在你身上写字。 | 但那从来不是一张白纸。", .8)], .3),

 ('test', 1.3, [
  ('A', "Chapter seven: memory. | And here is your test.", "第七章：记忆。 | 现在，考试开始。", .7),
  ('A', "Was “blanket” on my list?", "我念过“毯子”吗？", 1.5),
  ('A', "Yes.", "念过。", .6),
  ('A', "Was “dream”?", "“做梦”呢？", 1.3),
  ('A', "Yes.", "念过。", .6),
  ('A', "Was “sleep”?", "“睡觉”呢？", 2.4),
  ('A', "No.", "没有。", .9),
  ('A', "It was never there. | You can go back and check.", "从来没念过。 | 不信可以倒回去查。", .9),
  ('A', "In a well-known study from 1995, | the missing word came to mind about half the time.", "在1995年一项著名的研究里， | 那个没出现的词，约有一半的时候会被“想起来”。", .5),
  ('A', "If it came to you, nothing is broken. | Memory doesn't replay. It rebuilds, | and it adds whatever ought to have been there.", "如果你也想起了它，你没有毛病。 | 记忆不是重播，而是重建， | 还会顺手补上“本该有”的东西。", .9)], .3),

 ('crash', .5, [
  ('A', "And it can be nudged. | In 1974, students watched a film of a car crash.", "记忆还可以被人推一把。 | 1974年，一群学生看了一段撞车的影片。", .5),
  ('A', "Some were asked how fast the cars were going | when they hit each other.", "有人被问到：两辆车 | “碰上”的时候，速度有多快？", .4),
  ('A', "Others, how fast they were going | when they smashed into each other.", "另一些人被问到：两辆车 | “猛撞在一起”的时候，速度有多快？", .9),
  ('A', "A week later: did you see any broken glass? | In the “smashed” group, more than twice as many said yes.", "一周后再问：你看见碎玻璃了吗？ | “猛撞”那一组，说“看见了”的人多出一倍不止。", .8),
  ('A', "There was no broken glass.", "其实，根本没有碎玻璃。", 1.0),
  ('A', "The word trick keeps working, whenever it is repeated. | The famous crash is still waiting for its big modern retest.", "背单词的把戏，反复重做都灵。 | 著名的撞车实验，还在等一次大规模的现代复查。", 1.4)], .3),

 ('asch', 1.3, [
  ('A', "The last chapter: other people. | You've signed up for a test of eyesight.", "最后一章：别人。 | 你报名参加了一项视力测验。", .5),
  ('A', "Which line matches the one on the left? | It's B. | Obviously, it's B.", "哪条线和左边那条一样长？ | 是B。 | 显然是B。", .6),
  ('A', "But the others answer first.", "不过，别人先回答。", .8),
  ('1', "A.", "A。", .35), ('2', "A.", "A。", .35), ('3', "A.", "A。", .35), ('4', "A.", "A。", .5), ('5', "Mm. A.", "嗯……A。", .8),
  ('B', "Your turn.", "轮到你了。", 1.9),
  ('B', "Everyone else was in on it. | It was the 1950s, and Solomon Asch wanted to see what you would do.", "其他人全是串通好的。 | 那是1950年代，所罗门·阿施想看看你会怎么办。", .5),
  ('B', "About a third of the time, people went along with the wrong answer. | Roughly a quarter never did. Not once.", "大约三分之一的时候，人们会跟着答错。 | 约有四分之一的人，一次也没有跟。", .6),
  ('B', "In 2023, a team in Switzerland published a repeat. | The result was almost exactly the same.", "2023年，瑞士的一个团队发表了重做的结果， | 几乎一模一样。", 1.5)], .3),

 ('prison', 1.8, [
  ('B', "The same chapter holds the book's most famous study, | and its most troubled. It is Zimbardo's own.", "同一章里，有全书最著名的研究， | 也是问题最多的一项。它出自津巴多本人。", .7),
  ('B', "In August 1971, in a basement at Stanford, he set up a pretend prison. | Chance decided which students were guards, and which were prisoners.", "1971年8月，他在斯坦福的一间地下室里布置了一座假监狱。 | 哪些学生当看守，哪些当囚犯，全凭随机决定。", .7),
  ('B', "It was planned for two weeks. He stopped it after six days. | Some guards had turned cruel, and some prisoners had broken down.", "原定两周，第六天他就叫停了。 | 有些看守变得残忍，有些囚犯精神崩溃了。", 1.0),
  ('B', "The lesson, said the book, was the power of the situation. | “No one taught the participants to play their roles.”", "书上说，这显示了情境的力量。 | “没有人教过参与者如何扮演自己的角色。”", 1.1),
  ('B', "But the recordings were kept. | In 2019, the researcher Thibault Le Texier published what he found in the archive.", "可是，录音保存了下来。 | 2019年，研究者蒂博·勒泰克西耶发表了他在档案里的发现。", .5),
  ('B', "Before any prisoner arrived, the guards had been told | what the study was looking for, | and given ideas for making prisoners feel powerless.", "囚犯还没来，看守们就已经被告知 | 这项研究想看到什么， | 还得到了一些让囚犯感到无力的点子。", .8),
  ('B', "Zimbardo defended the study for the rest of his life, | as a warning about what roles and pressure can do to us.", "津巴多一直为这项研究辩护，直到去世。 | 他说，它警示我们，角色和压力能把人变成什么样。", .8),
  ('B', "The distress was real. | What it proves is still in dispute.", "那些痛苦是真实的。 | 它究竟证明了什么，至今仍有争议。", 2.0)], .5),

 ('check', 1.3, [
  ('B', "So, can you trust the book? | Fair question. Psychology asked it too.", "那么，这本书还能信吗？ | 问得好。心理学自己也问过。", .5),
  ('B', "In 2015, researchers reported on repeats of a hundred published studies. | Of the originals, ninety-seven percent had found a clear effect.", "2015年，研究者公布了重做一百项已发表研究的结果。 | 原来的研究，有97%发现了明确的效应。", .4),
  ('B', "Of the repeats, thirty-six percent did.", "重做之后，只剩36%。", 1.6),
  ('B', "That was three years after the twentieth edition. | Some of its pages have aged.", "那时，第二十版已经出版三年。 | 书里有些内容，确实旧了。", .6),
  ('B', "But look who caught it. | Psychologists, checking psychologists.", "可是，看看是谁发现的： | 是心理学家，在检查心理学家。", .6),
  ('B', "And how to check is right there, in chapter two. | Who was asked? | What were they told? | Compared with what? | And did anyone try it again?", "而怎样检查，就写在第二章里。 | 问的是谁？ | 事先跟他们说了什么？ | 跟什么作比较？ | 有没有人重做过？", .7),
  ('B', "Answers can expire. | Those questions don't.", "答案会过期。 | 这些问题不会。", .9)], .3),

 ('reveal', 1.2, [
  ('B', "Which brings us back to your experiment. | It's still running.", "说到这儿，回到你的那个实验。 | 它还没结束。", .8),
  ('B', "This is the desk when we started.", "这是开场时的桌子。", 1.7),
  ('B', "And this is the desk now.", "这是现在的桌子。", 2.2),
  ('B', "The mug was red.", "杯子原来是红的。", 1.0),
  ('B', "The cactus was a fern.", "仙人掌原来是蕨草。", 1.0),
  ('B', "The duck has acquired a hat.", "鸭子多了顶帽子。", 1.0),
  ('B', "The whole desk was green.", "整张桌子原来是绿的。", 1.2),
  ('B', "And that pencil | has been a carrot since chapter six.", "还有那支铅笔， | 从第六章起就是根胡萝卜了。", 1.8),
  ('B', "It's called change blindness, | and it's in chapter four.", "这叫“变化盲视”， | 第四章里就有。", .5)], .2),

 ('door', .4, [
  ('B', "In one study, a stranger stopped people to ask for directions. | Two men barged through, carrying a door. | And behind it, the stranger was swapped for someone else.", "在一项研究里，一个陌生人拦住路人问路。 | 两个人抬着一扇门，从中间硬穿过去。 | 就在门后，问路的人被掉了包。", .8),
  ('B', "Eight people out of fifteen didn't notice.", "十五个人里，有八个没有察觉。", .9),
  ('B', "And you may not have noticed | that I'm not the one who started this film.", "你可能也没有察觉： | 影片开头说话的人，并不是我。", 1.1),
  ('A', "That was me. Hello again.", "是我。又见面了。", .6),
  ('B', "I took over at the eye test.", "测视力那会儿，我接的班。", .5),
  ('A', "In a lab, when the voice changed halfway through, | about half the listeners never noticed.", "在实验室里，中途换了说话的人， | 大约一半的听众没有察觉。", .9)], .3),

 ('close', .6, [
  ('A', "So no, you don't see everything, | or remember everything, | or decide everything by yourself.", "所以，你并没有看见一切， | 也没有记住一切， | 更没有事事都由自己决定。", .6),
  ('B', "You're not defective. | You're a person.", "你没有坏。 | 你只是个人。", .8),
  ('A', "There's a book about it.", "有本书，专门讲这个。", 1.5),
  ('B', "It's enormous. Try the library.", "书特别厚。去图书馆借吧。", 1.5)], .3),

 ('credit', .5, [
  ('A', "This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 和 Claude 制作。 | 感谢观看！", 3.2)], 1.6),
]
for _, _, L, _ in SHOTS:
    for sp, en, zh, _ in L: assert en.count(' | ') == zh.count(' | '), en
assert not any('sleep' in e.lower() or '睡' in z for e, z in WORDS)
