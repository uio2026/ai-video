"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it. A shot named d5 is the fifth morning.
"""
import os
NAME, TITLE = 'No-Further-Questions', 'No Further Questions · 没有问题了'
WORKERS, CRF = int(os.environ.get('WORKERS', 3)), 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'stills': ['hall.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': 'Yoo-ee-oh', '1960': 'nineteen sixty', '2009': 'two thousand and nine', '254': 'two hundred and fifty-four', '66': 'sixty-six', 'about…': 'about,', 'client—': 'client'}
VOICE = ("A man of about fifty-five with a rich, warm, resonant baritone and natural British English. A barrister who has won every case for thirty years by sounding reasonable. Unhurried, silky, amused by himself, very sure of the pause, with a small wounded dignity when things go wrong. Close to the microphone, speaking to a small room. Never shouting, never like an advertisement.",
         "I have only three things to say this morning, and I think you will find that all of them are true. That has always been my trouble. I am right, and it doesn't help.", 105)
EXTRA = {}
ECHO = {"Ladies and gentlemen.": ("Ladies and gentlemen. | My client is not going out there.", 0, 1.42)}      # a line that is taken out of another one: (that line, from second, to second)
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('d1', 3.4, [
  n("Ladies and gentlemen. | My client is not going out there.", "女士们，先生们。 | 我的当事人，是不会出门的。", 1.0),
  n("It's a quarter past seven. It's dark. It's two degrees. | And then there is the matter of the left knee.", "现在是七点一刻。天是黑的。气温两度。 | 此外，还有左膝盖的问题。", .9),
  n("My client will go tomorrow. | Tomorrow is an excellent day. Nobody has ever been cold tomorrow.", "我的当事人明天会去。 | 明天是个好日子。从来没有人在“明天”挨过冻。", 6.2),
  n("Right. Well. | That was day one.", "好吧。嗯。 | 这是第一天。", .9)], .2),
 ('title', 5.0, [], .2),
 ('d2', .9, [
  n("Day two. My client is tired.", "第二天。我的当事人累了。", 3.0)], .1),
 ('d3', 1.6, [
  n("Day three. I don't have to say anything at all. | Just listen to that.", "第三天。我什么都不用说。 | 你们听听外面。", 3.6),
  n("In the rain?", "下着雨也去？", 1.2, take=1)], .1),
 ('d5', .9, [
  n("I've made inquiries. Somebody has moved the shoes. | They used to live in a cupboard, behind the ironing board. | It took a decision to get at them.", "我调查过了。有人动了这双鞋。 | 它们原来住在柜子里，熨衣板后面。 | 想拿出来，先得下个决心。", .7),
  n("Now they stand by the door, | and nobody has to decide anything.", "现在，它们就摆在门边， | 谁也不用再做决定了。", 2.6)], .1),
 ('d8', 2.6, [
  n("And then there's that. The kettle. | First the kettle goes on. Then the shoes go on.", "还有那个。烧水壶。 | 先烧上水，再穿上鞋。", .7),
  n("There is no gap in between. | I work in the gap.", "中间没有空当。 | 而我，就是靠那个空当吃饭的。", 1.3),
  n("The other side calls it a plan. After this, I do that. | Ninety-four tests say that it helps. I say that it's cheating.", "对方管这叫计划：“做完这个，就做那个。” | 九十四项测试说它有用。我说这是作弊。", 2.6)], .1),
 ('d12', .9, [
  n("And it's so small! Ten minutes, once round the block. | I had prepared a magnificent speech against a marathon.", "而且，这事也太小了！十分钟，绕街区走一圈。 | 我准备好的，可是一篇反对马拉松的精彩演说。", 2.8)], .1),
 ('d16', .9, [
  n("I must come back to the knee. | The right knee.", "我必须再谈谈膝盖。 | 右膝盖。", 1.7),
  n("Did I say left? It travels.", "我说过是左边？它会转移。", 2.6)], .1),
 ('d21', 1.2, [
  n("Day twenty-one. I've waited three weeks for this. | Everybody knows that a habit takes twenty-one days.", "第二十一天。我等了整整三个星期。 | 谁都知道，养成一个习惯要二十一天。", .7),
  n("Well? Does it feel like a habit? | My client very nearly cried when the alarm went off.", "怎么样？像个习惯了吗？ | 闹钟响的时候，我的当事人差点哭出来。", .7),
  n("I rest my case.", "我的陈述完毕。", 2.6),
  n("Who delivers post at a quarter past seven?", "谁会在七点一刻送信？", 1.5),
  n("It's from the other side. It says | that the twenty-one days come from a plastic surgeon, in a book of 1960.", "是对方寄来的。信上说， | 二十一天的说法，出自一位整形医生1960年的书。", .5),
  n("His patients needed about three weeks, at least, | to get used to a new face.", "他的病人至少要大约三个星期， | 才能看惯自己的新面孔。", .9),
  n("So it was never about going round the block. | Then how long does it take?", "所以，这和出门走一圈根本没关系。 | 那到底要多久？", .9),
  n("It says, “longer”.", "信上说：“更久。”", 2.8)], .1),
 ('d30', 5.2, [
  n("Good morning.", "早上好。", 2.2, take=1),
  n("The shoes are still here.", "鞋还在。", 1.8),
  n("Oh dear. Oh, what a pity. | Well, that's that, then. The chain is broken. Ruined.", "哎呀。哎呀，真可惜。 | 那就到此为止了。链子断了，前功尽弃。", .7),
  n("We may as well go back to bed until next January.", "不如回去睡觉，明年一月再说。", 1.1),
  n("This is the best day of my life.", "这是我一生中最美好的一天。", 1.9),
  n("Not now.", "现在别来。", 1.2, take=1),
  n("In 2009, researchers in London followed ninety-six people | and their new habits, for twelve weeks.", "2009年，伦敦的研究者跟踪了九十六个人， | 看他们如何养成新习惯，为期十二周。", .6),
  n("Missing one day made hardly any difference. | Missing again and again did.", "漏掉一天，几乎没有影响。 | 一漏再漏，才有。", 1.2),
  n("One day. It says that one day is nothing.", "一天。它说，漏一天不算什么。", 2.0)], .2),
 ('d31', 2.4, [
  n("They've gone already.", "已经走了。", 1.2)], .1),
 ('d34', .9, [
  n("It's raining.", "在下雨。", 1.9, take=1)], .1),
 ('d38', .8, [
  n("The knee. Either knee.", "膝盖。随便哪个膝盖。", 1.9)], .1),
 ('d41', .8, [
  n("What about tomorrow?", "明天怎么样？", 1.9)], .1),
 ('d45', .8, [
  n("It's cold. | It isn't, actually.", "外面冷。 | 其实也不冷。", 2.0)], .1),
 ('d49', 1.6, [
  n("When did it get light?", "天是什么时候亮起来的？", 2.6)], .1),
 ('d53', .8, [
  n("Somebody ought to object.", "总该有人反对一下吧。", 1.8)], .1),
 ('d57', .7, [
  n("I had something. It was about… no. It's gone.", "我本来有话要说的。是关于……算了，忘了。", 1.6)], .1),
 ('d61', .7, [
  n("Ladies and gentlemen, my client—", "女士们，先生们，我的当——", .9)], .1),
 ('d66', 5.2, [
  n("I hadn't even opened my mouth.", "我还没来得及开口呢。", 1.9),
  n("Day sixty-six. That's in the letter, too. | In that study, sixty-six days was the middle value.", "第六十六天。信里也提到了。 | 在那项研究里，六十六天是中间值。", .6),
  n("The quickest needed eighteen. The slowest would have needed 254. | That one was worked out. Nobody waited for it.", "最快的人用了十八天，最慢的人要二百五十四天。 | 后面这个是推算的，没有人真的等到那天。", .8),
  n("So it isn't a deadline. | It's only longer than anybody tells you in January.", "所以，它不是期限。 | 只是比一月份人家告诉你的，要久一些。", 1.0),
  n("And it needn't be a walk. Any small thing will do, | after something that you do anyway.", "也不一定非得是散步。什么小事都行， | 只要跟在一件每天都做的事后面。", 1.1),
  n("People think that a habit is when you like it. | It isn't. It's when nobody asks me any more.", "人们以为，习惯就是你喜欢上了它。 | 不是的。习惯，就是再也没有人来问我了。", 3.6)], .2),
 ('sun', 5.0, [
  n("It's rather nice out there, isn't it?", "外面，其实挺好的，是吧？", 3.4),
  n("No further questions.", "没有问题了。", 5.0)], .2),
 ('end', 1.6, [
  n("This video was created by Uio and Claude Code. | Thanks for watching.", "本片由 Uio 和 Claude Code 制作。 | 感谢观看。", 1.6),
  n("Now I'm told that, as of tomorrow, it's flossing.", "听说，从明天起，要开始用牙线了。", 1.5),
  n("Ladies and gentlemen.", "女士们，先生们。", 1.6, take=1)], .8),
]
