"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'NAND': '[NAND](/nˈænd/)', 'Ariane': '[Ariane](/ˌɑɹiˈɑn/)', 'Uio': '[Uio](/jˈu ˈI ˈO/)'}

SHOTS = [
 ('click', 1.6, [
  ("Click.", "点一下鼠标。", 1.0),
  ("Before your finger came up again, | the machine in front of you had followed more than a billion instructions. | Not one of them was clever.", "在你的手指抬起来之前， | 你面前的机器已经执行了十亿多条指令。 | 没有一条是聪明的。", 0.9),
  ("Meet the idiot. It can't guess what you mean. | It does exactly what you say.", "来认识一下这个傻瓜。它猜不出你的意思。 | 你说什么，它就做什么，一字不差。", 0.7),
  ("Bring me a bottle of milk. | And if there are eggs, bring six.", "给我带一瓶牛奶。 | 要是有鸡蛋，就带六个。", 1.7),
  ("Six bottles of milk. | There were eggs.", "六瓶牛奶。 | 因为有鸡蛋。", 1.2),
  ("What it has is speed. And we've built the modern world on it. | So let's go inside, and see how. | You, wait here.", "它有的只是速度。而整个现代世界，就建在它身上。 | 我们进去看看，这是怎么做到的。 | 你，在这儿等着。", 1.3)], .2),
 ('title', 5.0, [], .3),
 ('dive', .5, [
  ("Down through the lid. This is the main board, | which is mostly roads.", "先穿过外壳。这是主板， | 上面大多是路。", 0.7),
  ("This is the chip. It's the size of a fingernail, | and it's a city.", "这是芯片。只有指甲盖那么大， | 却是一座城市。", 0.7),
  ("This one has twenty-eight billion inhabitants. | If you counted one every second, without sleeping, | you'd be done in nearly nine hundred years.", "这一座里住着二百八十亿个居民。 | 要是你每秒数一个，不睡觉， | 将近九百年才能数完。", 0.8),
  ("And they're very nearly all the same person. | Let's visit one.", "而且它们几乎全都一模一样。 | 我们去拜访其中一个。", 1.0)], .2),
 ('switch', .6, [
  ("This is a transistor. It's a switch.", "这是晶体管。它是一个开关。", 0.7),
  ("Electricity would like to go from here to there, | and there's a gap in the way.", "电想从这儿流到那儿， | 中间却隔着一道缺口。", 0.7),
  ("Put a little charge on the gate above, and the gap closes. | On. | Take it away. | Off.", "在上方的栅极放一点电荷，缺口就接通了。 | 开。 | 拿走电荷。 | 关。", 0.9),
  ("That's its whole life. | It's made of sand, more or less, | cleaned until only one atom in a billion is wrong.", "它的一生就是这样。 | 它差不多是用沙子做的， | 提纯到十亿个原子里，只有一个不对。", 0.8),
  ("There's just one thing that makes it better than the switch on your wall. | You don't need a finger. | One switch can press another.", "它只有一点，胜过你家墙上的开关： | 不用手指去按。 | 一个开关，可以按下另一个。", 1.1)], .2),
 ('gate', .4, [
  ("So let two switches stand in a row, | and the wire at the end goes dark only when both of them are on.", "那就让两个开关排成一排， | 只有两个都打开时，末端的线才会变暗。", 0.7),
  ("Not both. Engineers call it a NAND gate. | It's the most stubborn opinion a wire can have.", "“不能两个都是”。工程师叫它与非门。 | 一根电线能有的最固执的意见，也就是这样了。", 0.7),
  ("But two of them make an and. Three of them make an or. | You can build all of logic out of this one refusal.", "但两个就能拼成“与”，三个就能拼成“或”。 | 光靠这一种拒绝，就能搭出全部逻辑。", 0.7),
  ("In 1937, a student of twenty-one showed, for his master's degree, | that switches can do logic. | It may be the most useful homework ever handed in.", "1937年，一个二十一岁的学生在硕士论文里证明： | 开关可以做逻辑。 | 这也许是史上最有用的一份作业。", 1.0)], .2),
 ('add', .4, [
  ("Now, let's teach it to add. | It only has two fingers, so it counts in ones and zeros.", "现在来教它做加法。 | 它只有两根手指，所以只用一和零来数数。", 0.7),
  ("Nothing and nothing is nothing. One and nothing is one. | One and one is nothing, | carry one.", "零加零是零。一加零是一。 | 一加一，写零， | 进一。", 0.8),
  ("Put eight of those side by side, and pass the carry along. | Twenty-seven and fifteen | is forty-two.", "把八个这样的排在一起，依次把进位传下去。 | 二十七加十五， | 等于四十二。", 0.8),
  ("Nobody in there knows any arithmetic. | The switches fell over, and the answer is the shape they fell in.", "里面没有谁懂算术。 | 开关一个推倒一个，倒下的样子就是答案。", 1.0)], .2),
 ('memory', .4, [
  ("It would also be nice if it remembered things. | Take two gates, and let each of them tell the other what to say.", "要是它还能记住东西就好了。 | 取两个门，让它们互相告诉对方该说什么。", 0.7),
  ("You said one. | You said one. | You said one.", "你说的是一。 | 你说的是一。 | 你说的是一。", 0.7),
  ("That's a memory. It's a rumour with two sources, | and each is the other.", "这就是记忆：一个有两处来源的传言， | 而它们互为来源。", 0.8),
  ("Most of your memory is cheaper than that. It's a tiny bucket of charge, and it leaks. | So something comes round and fills it up again, about fifteen times a second.", "你电脑里的大部分内存更便宜：一只装电荷的小桶，而且会漏。 | 所以得不停地给它补满，每秒大约十五次。", 0.7),
  ("Which is why, when somebody trips over the cable, | the city forgets everything, including your essay.", "所以，一旦有人绊到电源线， | 整座城市就会忘掉一切，包括你的论文。", 1.1)], .2),
 ('clock', .5, [
  ("Now there are billions of switches, all pressing each other. | Without some order, that's just a crowd.", "如今有几十亿个开关，互相按来按去。 | 没有秩序，那只是一群乌合之众。", 0.6),
  ("So there's a clock. On each tick, everybody takes one step, | and then everybody waits.", "所以要有一个时钟。每响一下，大家都走一步， | 然后一起等着。", 1.2),
  ("It ticks about four billion times a second. | Between two ticks, light itself, the fastest thing there is, | gets about as far as the width of your hand.", "它每秒大约响四十亿下。 | 在两下之间，哪怕是世上最快的光， | 也只能走过你手掌的宽度。", 1.1)], .2),
 ('cpu', .4, [
  ("Now we can build the idiot. | It has a desk, with room for a few numbers. | It has a finger, pointing at a line in a long list.", "现在可以造出那个傻瓜了。 | 它有一张桌子，只放得下几个数。 | 它有一根手指，指着一张长长的清单中的一行。", 0.7),
  ("Read the line. Do what it says. | Move the finger down. | That's everything it will ever do.", "读这一行。照着做。 | 手指往下移。 | 它这辈子要做的，就是这些。", 0.8),
  ("And the lines are numbers too. This one means add. | This one means: go back up to line two.", "而且每一行本身也是数字。这个的意思是“加”。 | 这个的意思是：回到第二行。", 0.7),
  ("Here it's adding up all the numbers from one to ten. | It goes round, and round, and it's never bored. | Fifty-five.", "这里，它在把一到十全部加起来。 | 一圈，又一圈，它从不厌烦。 | 五十五。", 1.1)], .2),
 ('exact', .4, [
  ("It will do exactly what you say. | Which is not always the same as what you meant.", "你说什么，它就做什么。 | 而这不一定是你想要的。", 0.8),
  ("In 1996, a new rocket took off with a piece of software from the old one. | The new rocket was faster. | A number came along that was too big for the space it had been given.", "1996年，一枚新火箭升空，带着旧火箭的一段软件。 | 新火箭更快。 | 于是出现了一个数，大得放不进给它留的位置。", 0.7),
  ("So the guidance computer stopped, and sent an error message. | And the main computer, very politely, | steered by the error message.", "导航计算机停止工作，发出一条报错信息。 | 而主计算机非常有礼貌地， | 按照这条报错信息去掌舵。", 0.9),
  ("There was nobody on board. The flight took less than forty seconds. | Every single instruction was followed.", "火箭上没有人。整个飞行不到四十秒。 | 每一条指令都得到了执行。", 1.3)], .2),
 ('layers', .4, [
  ("So why doesn't everyone who writes a program go mad? | Because nobody looks all the way down.", "那写程序的人为什么没有发疯？ | 因为没有人会一路看到底。", 0.7),
  ("Somebody wires switches into gates, and says: just use the gates. | Somebody builds an adder, and says: just say add. | Somebody writes a program that turns words into numbers, | so that you can use words.", "有人把开关连成门，说：你用门就行。 | 有人造出加法器，说：你说“加”就行。 | 有人写了一个程序，把词语变成数字， | 这样你就能用词语了。", 0.8),
  ("Each floor is a promise to the floor above: | you don't have to know.", "每一层都向上面那层许诺： | 你不需要知道。", 0.8),
  ("And at the top, somebody draws a button, | and you never think about any of this.", "而在最顶层，有人画了一个按钮， | 于是你从来不会想到这一切。", 1.0)], .2),
 ('many', .4, [
  ("There's one more trick. You seem to be running fifty programs at once. | You have a handful of idiots.", "还有一个花招。看起来，你同时开着五十个程序。 | 而你只有寥寥几个傻瓜。", 0.7),
  ("So the operating system gives each program a few thousandths of a second. | Then: stop. Remember where you were. Next.", "于是操作系统给每个程序几毫秒。 | 然后：停。记住你做到哪儿了。下一个。", 0.7),
  ("It's one waiter with fifty tables, | who is so quick that everyone believes they have their own.", "就像一个服务员管着五十张桌子， | 跑得太快，每桌客人都以为他是专属的。", 1.1)], .2),
 ('again', .5, [
  ("So. Once more, and slowly this time.", "好。再来一次，这回慢慢来。", 0.6),
  ("Click. A tiny switch closes under your finger. | The mouse sends a number down the wire.", "点击。你手指下面，一个小小的开关合上了。 | 鼠标沿着线发出一个数字。", 0.6),
  ("The idiot is told: stop. Remember where you were. | Somebody pressed something. Where was the arrow?", "傻瓜接到命令：停。记住你做到哪儿了。 | 有人按了什么。箭头当时在哪儿？", 0.6),
  ("It checks every window. It finds the button. | It finds the list that belongs to the button, | and puts its finger on line one.", "它逐个检查窗口，找到了那个按钮， | 找到属于这个按钮的清单， | 把手指放在第一行。", 0.6),
  ("Fetch. Add. Compare. Go back. | A few million coloured dots are worked out, one by one, | and the picture changes.", "读取。相加。比较。返回。 | 几百万个彩色的点被逐一算出， | 画面变了。", 0.7),
  ("And your finger begins to come up.", "这时，你的手指才刚开始抬起。", 1.4)], .3),
 ('clever', .5, [
  ("In 1843, long before there was one to try, | Ada Lovelace wrote that such a machine could do | whatever we know how to order it to perform.", "1843年，这种机器还远没有造出来， | 埃达·洛夫莱斯就写道：它能做的， | 是我们知道如何命令它去做的任何事。", 0.8),
  ("Today some of them write poems, and hold conversations. | It's still the same switches, pressing each other. | Add, multiply, next line.", "如今，有些机器会写诗，会聊天。 | 可那仍然是同样的开关，互相按来按去。 | 相加，相乘，下一行。", 0.8),
  ("Can you make something clever, | out of enough things that aren't? | It's a very good question.", "用足够多不聪明的东西， | 能不能造出一个聪明的东西？ | 这是个非常好的问题。", 0.8),
  ("You have eighty-six billion brain cells, | and not one of them has ever read a book.", "你有八百六十亿个脑细胞， | 没有一个读过书。", 1.6)], .3),
 ('end', .8, [
  ("Oh. You're still here.", "哦。你还在这儿。", 1.0),
  ("I said wait, and it waited. | That's about one and a half trillion ticks.", "我说等着，它就一直等着。 | 差不多等了一万五千亿下。", 0.9),
  ("Thank you. You can go now.", "谢谢你。现在可以走了。", 2.6),
  ("I should have said where.", "我该说清楚去哪儿的。", 1.4)], .4),
 ('credit', .5, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本视频由 Uio 与 Claude 共同制作。 | 感谢观看！", 1.0),
  ("Stop.", "停。", 1.0)], .8),
]
