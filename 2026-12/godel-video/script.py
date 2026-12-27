"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {
    'Königsberg': '[Königsberg](/kˈɜːnɪɡzbˌɜːɡ/)', 'Gödel': '[Gödel](/ɡˈɜːdəl/)', 'Hilbert': '[Hilbert](/hˈɪlbət/)', 'von Neumann': 'von [Neumann](/nˈYmən/)', 'Goodstein': '[Goodstein](/ɡˈʊdstIn/)', 'Uio': '[Uio](/jˈuː ˈI ˈQ/)',
}

SHOTS = [
 ('radio', 1.6, [
  ("Königsberg, the eighth of September, 1930. | The most famous mathematician in the world is on the radio.", "柯尼斯堡，1930年9月8日。 | 世界上最有名的数学家，正在电台讲话。", 0.6),
  ("In mathematics, says David Hilbert, | there is no such thing as an unanswerable question. | We must know. We will know.", "大卫·希尔伯特说，在数学里， | 没有答不了的问题。 | 我们必须知道，我们必将知道。", 1.0),
  ("It's a wonderful line. | It's now carved on his grave.", "这句话真精彩。 | 如今就刻在他的墓碑上。", 0.8),
  ("There was only one problem. | The day before, in the same city, | a quiet man of twenty-four had mentioned that it couldn't work.", "只有一个问题。 | 就在前一天，在同一座城市， | 一个二十四岁的安静的年轻人提了一句：这行不通。", 1.2)], .2),
 ('title', 5.2, [], .3),
 ('office', .4, [
  ("Here is Hilbert's dream, | as an office.", "这就是希尔伯特的梦想： | 一间办公室。", 0.6),
  ("At the counter sits a clerk. | The clerk has a short list of things everybody agrees on, | a book of rules, and two stamps.", "柜台后面坐着一位办事员。 | 他有一张短短的清单，上面是人人同意的事， | 有一本规则，还有两枚印章。", 0.6),
  ("Proved. | And disproved.", "已证明。 | 已否证。", 0.7),
  ("The rules are so plain that a machine could follow them. | No genius is required. It's an office.", "规则简单到机器都能照办。 | 不需要天才。这是办公室。", 0.8)], .2),
 ('queue', .3, [
  ("Bring any sentence about whole numbers. | Seven is prime.", "拿任何一句关于整数的话来。 | “七是质数。”", 0.4),
  ("Proved.", "已证明。", 0.6),
  ("Two and two make five.", "“二加二等于五。”", 0.4),
  ("Disproved.", "已否证。", 0.7),
  ("Every sentence gets a stamp. | No sentence ever gets both. | That was the plan for the whole of mathematics.", "每句话都会盖上一个章。 | 没有哪句话会盖上两个。 | 整个数学，都要这么办。", 0.8),
  ("And then there's this one, at the end of the queue. | It has a ticket. It says it's happy to wait.", "还有队伍末尾的这一位。 | 它取了号，说自己不着急。", 1.0)], .2),
 ('liar', .4, [
  ("Why did mathematics need an office? | Because it had recently had a fright.", "数学为什么需要办公室？ | 因为它刚刚受过一次惊吓。", 0.7),
  ("Sentences can talk about themselves. | This sentence is false. | If it's true, it's false. If it's false, it's true.", "句子可以谈论自己。 | “这句话是假的。” | 它要是真的，就是假的；它要是假的，就是真的。", 0.8),
  ("And the trouble spread. A librarian writes a catalogue | of all the catalogues that don't list themselves. | Should it list itself?", "麻烦还会蔓延。一位图书管理员编了一本目录， | 收录所有不收录自己的目录。 | 那它该不该收录自己？", 0.8),
  ("If it does, it shouldn't. | If it doesn't, it must. | Bertrand Russell sent a puzzle like that to a man | whose life's work was at the printer's.", "收了，就不该收。 | 不收，就非收不可。 | 罗素把这样一道难题寄给了一个人， | 而那人毕生的著作正在付印。", 1.0)], .2),
 ('rules', .3, [
  ("So the rule book got strict. | Russell and Whitehead wrote one so careful | that one and one make two arrives on page three hundred and seventy-nine.", "于是规则变得严格了。 | 罗素和怀特海写的那一本，谨慎到 | 第379页才等来“一加一等于二”。", 0.8),
  ("No loose talk. No sentences about sentences. | At this counter, we discuss numbers.", "不许闲聊。不许有谈论句子的句子。 | 在这个柜台，我们只谈数。", 0.8),
  ("Kurt Gödel read the rules very carefully. | Then he found a way to follow every one of them.", "库尔特·哥德尔把规则读得非常仔细。 | 然后他找到了一个办法：每一条都遵守。", 1.1)], .2),
 ('number', .4, [
  ("His idea was to give everything a number.", "他的主意是：给每样东西一个号码。", 0.6),
  ("Start with the signs. Zero is number one. | The equals sign is number two. | And so on.", "先从符号开始。“0”是1号。 | 等号是2号。 | 以此类推。", 0.7),
  ("Now take a sentence. Zero equals zero. | Not a bestseller, but it's true.", "现在拿一个句子：0=0。 | 算不上畅销书，但它是真的。", 0.6),
  ("Its signs are one, two, one. | So multiply: two to the power of one, | three to the power of two, five to the power of one.", "它的符号依次是1、2、1。 | 那就相乘：2的1次方， | 3的2次方，5的1次方。", 0.7),
  ("Ninety. | The sentence is now the number ninety.", "九十。 | 这个句子，现在就是数字90。", 0.9)], .2),
 ('back', .3, [
  ("And you can always get it back. | Take ninety apart: one two, two threes, one five. | One, two, one. Zero equals zero.", "而且随时可以还原。 | 把90拆开：一个2，两个3，一个5。 | 1，2，1。就是0=0。", 0.8),
  ("There is only one way to take a number apart, | so no two sentences ever share a number.", "一个数只有一种拆法， | 所以没有两个句子会撞号。", 0.7),
  ("One plus one equals two, by the way, | is a number with nineteen digits. | Nobody said it would be convenient.", "顺便说一句，“一加一等于二” | 是个十九位数。 | 没人说过这会很方便。", 0.9)], .2),
 ('proofs', .3, [
  ("Now for the clever part. | A proof is just a list of sentences. So a proof gets a number too.", "接下来是高明之处。 | 证明不过是一串句子，所以证明也有号码。", 0.7),
  ("And checking a proof is office work: | is this line on the list, does that one follow the rules? | All of it can be done with sums.", "而检查证明是办公室里的活儿： | 这一行在清单上吗？那一行符合规则吗？ | 统统可以用算术来做。", 0.7),
  ("So the sentence, this one has no proof, | is no longer gossip about sentences. | It's a statement about whole numbers. The office has to let it in.", "所以，“这一句没有证明” | 不再是关于句子的闲话。 | 它是一个关于整数的陈述。办公室必须受理。", 1.0)], .2),
 ('mirror', .4, [
  ("One thing is missing. | How does a sentence talk about itself, | if it isn't allowed to say I?", "还差一样东西。 | 如果不许说“我”， | 句子怎么谈论自己？", 0.7),
  ("Take these words: | has no proof, when it follows its own quotation. | They're a recipe. Now follow it.", "拿这几个字来： | “跟在自己的引文后面，就没有证明”。 | 这是一份配方。照着做。", 0.8),
  ("Write them in quotation marks. | Then write them again.", "先加上引号写一遍。 | 再写一遍。", 1.4),
  ("Read what it says. | It describes one particular sentence. | It's the one you're reading.", "读读它说了什么。 | 它描述了某一个句子。 | 就是你正在读的这一句。", 0.9),
  ("No I, no this, no me. | Gödel did the same thing with numbers.", "没有“我”，没有“这”。 | 哥德尔用数字做到了同样的事。", 1.0)], .2),
 ('counter', .4, [
  ("Next, please.", "下一位。", 1.2),
  ("It has waited very patiently. | It's a perfectly proper sentence of arithmetic. | And it says: this sentence has no proof in this office.", "它一直等得很有耐心。 | 它是一句完全合规的算术语句。 | 它说的是：本句在本办公室没有证明。", 1.2),
  ("The clerk picks up the first stamp. | Suppose we say, proved. | Then it has a proof. So what it says is false, | and the office has just proved something false.", "办事员拿起第一枚印章。 | 假如盖上“已证明”。 | 那它就有证明了。于是它说的是假话， | 而办公室刚刚证明了一句假话。", 0.9),
  ("The clerk puts down the first stamp.", "办事员放下了第一枚印章。", 0.9),
  ("Suppose we say, disproved. | Then the office is claiming that there is a proof. | But there isn't one. That's false as well.", "假如盖上“已否证”。 | 那办公室就等于声称：证明是有的。 | 可是并没有。这也是假的。", 0.9),
  ("The clerk puts down the second stamp.", "办事员放下了第二枚印章。", 1.6)], .2),
 ('true', .3, [
  ("So an honest office can never stamp it. | It has no proof here. | And that is exactly what it says.", "所以，诚实的办公室永远没法给它盖章。 | 它在这里没有证明。 | 而这恰恰就是它说的话。", 0.8),
  ("It's right.", "它说对了。", 1.4)], .2),
 ('theorem', .3, [
  ("That is the first incompleteness theorem. | It isn't about one bad office.", "这就是第一不完备性定理。 | 它说的不是某一间糟糕的办公室。", 0.6),
  ("Take any office with rules a machine could check, | that can do a little arithmetic, | and never contradicts itself.", "任何一间办公室，只要规则能由机器检查， | 会做一点点算术， | 而且从不自相矛盾，", 0.5),
  ("There will always be a sentence | that it can neither prove nor disprove.", "就总会有一个句子， | 它既不能证明，也不能否证。", 1.0)], .2),
 ('add', .3, [
  ("There's an obvious way out. | If the sentence is right, put it on the list. Done.", "有个显而易见的出路。 | 既然这句话是对的，把它写进清单，不就完了。", 0.8),
  ("Certainly. That's a new list. | Which makes it a new office. | Next, please.", "当然可以。那就是一张新清单。 | 也就是一间新办公室。 | 下一位。", 1.4),
  ("You can do this for ever. | There will always be somebody in the queue.", "你可以永远这样做下去。 | 队伍里永远会有人。", 1.0)], .2),
 ('second', .4, [
  ("It gets worse. An inspector calls. | Could the office please certify | that it never contradicts itself?", "还有更糟的。检查员来了。 | 能否请贵办公室开个证明， | 证明自己从不自相矛盾？", 0.7),
  ("It can't. That's the second theorem. | If the office never contradicts itself, | it can't prove that by its own rules.", "开不了。这就是第二定理。 | 如果办公室从不自相矛盾， | 它就无法用自己的规则证明这一点。", 0.7),
  ("And if it ever does hand you that certificate, | be very worried.", "要是哪天它真把那张证明递给你， | 那你可要当心了。", 1.0)], .2),
 ('letter', .3, [
  ("In Königsberg, hardly anyone had noticed. | One man had. His name was John von Neumann, | and he could think faster than most people can listen.", "在柯尼斯堡，几乎没人注意到这件事。 | 有一个人注意到了。他叫约翰·冯·诺依曼， | 他想得比多数人听得还快。", 0.7),
  ("He went home, found the second theorem by himself, | and wrote to Gödel at once.", "他回到家，自己推出了第二定理， | 立刻写信告诉哥德尔。", 0.7),
  ("Gödel's paper had reached the journal three days before.", "哥德尔的论文，三天前就已经寄到编辑部了。", 1.1)], .2),
 ('not', .4, [
  ("Now, this theorem gets invited to a lot of parties, | so let's say what it doesn't mean.", "这条定理常被请去各种场合， | 所以，我们来说说它不是什么意思。", 0.6),
  ("It doesn't mean that nothing is certain. | Two and two are still fine.", "它不是说一切都不确定。 | 二加二，依旧很好。", 0.6),
  ("It doesn't mean that anything goes, | or that your brother-in-law may be right about the moon.", "它不是说怎么讲都行， | 也不是说你姐夫对月亮的看法可能是对的。", 0.6),
  ("It doesn't even say that some truths can never be proved. | Our sentence can be proved. | Just not here. Try next door.", "它甚至没有说，有些真理永远无法证明。 | 我们这句话是可以证明的。 | 只是不在这里。请到隔壁问问。", 0.7),
  ("It says that no single office will ever be enough.", "它说的是：一间办公室，永远不够。", 1.0)], .2),
 ('turing', .3, [
  ("Then couldn't a machine at least warn us, | and pick out the sentences that will never be stamped?", "那么，能不能至少造一台机器提醒我们， | 挑出那些永远盖不了章的句子？", 0.7),
  ("In 1936, Alan Turing asked what a machine can do at all. | He was twenty-four too, by the time it was printed.", "1936年，艾伦·图灵提出一个问题：机器究竟能做什么？ | 论文刊出时，他也是二十四岁。", 0.6),
  ("To show that the answer was no, | he first had to imagine the computer.", "为了证明答案是“不能”， | 他只好先把计算机想象出来。", 1.1)], .2),
 ('goodstein', .4, [
  ("Perhaps you feel that's cheating. | Who cares about sentences that talk about themselves? | All right. Here's one that doesn't.", "也许你觉得这是耍赖。 | 谁在乎那些谈论自己的句子？ | 好吧。这儿有一个不谈自己的。", 0.7),
  ("Take the number four, and write it with twos. | Turn every two into a three. Twenty-seven. | Take away one.", "拿数字4，用2把它写出来。 | 把每个2都换成3。二十七。 | 减去一。", 0.8),
  ("Write that with threes. Turn every three into a four. | Take away one. | Forty-one. Sixty. Eighty-three.", "再用3写出来，把每个3都换成4。 | 减去一。 | 四十一。六十。八十三。", 0.8),
  ("It climbs, and it goes on climbing, | for a number of steps that has a hundred and twenty-one million digits. | And then it comes down to zero.", "它一直往上爬，不停地爬， | 要爬的步数，是个有一亿两千一百万位的数。 | 然后，它降到零。", 0.9),
  ("It does that for every number you start with. | That's a fact. | And the ordinary rules of arithmetic can't prove it.", "不管你从哪个数开始，都是这样。 | 这是事实。 | 而普通算术的规则，证明不了它。", 0.8),
  ("A stronger office can. | It has a queue of its own.", "更强的办公室可以。 | 它门口也排着队。", 1.1)], .2),
 ('end', .5, [
  ("So was Hilbert wrong? | About the office, yes.", "那么，希尔伯特错了吗？ | 关于办公室，是的。", 0.8),
  ("But look at the counter. | A century later, it's still open, | and nobody has run out of work.", "可是，看看那个柜台。 | 快一个世纪了，它还开着， | 谁也没有闲下来。", 0.9),
  ("We must know. We will know. | We'll just never be finished.", "我们必须知道，我们必将知道。 | 只是，永远没有做完的那一天。", 1.6),
  ("And somebody has finally brought it a chair.", "终于有人给它搬来了一把椅子。", 2.4)], .3),
 ('credit', .5, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本视频由 Uio 与 Claude 共同制作。 | 感谢观看！", 2.4)], 1.4),
]
