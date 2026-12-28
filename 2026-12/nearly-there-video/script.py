"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it.
The counter in the corner is a promise. mark='x' starts one at the end of a line, and at=('x', 180) makes a line begin exactly that many seconds
later. END is the moment at which the film is over: the counter reaches zero on the last chord, and the chord may fade away.
"""
import os
NAME, TITLE = 'Three-Minutes-Tops', 'Three Minutes, Tops · 最多三分钟'
WORKERS, CRF = int(os.environ.get('WORKERS', 2)), 22
STEPS = {'assets': ['assets.py'], 'land': ['land.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': 'Yoo-ee-oh', 'Hofstadter': 'Hoff-stat-ter', '1994': 'nineteen ninety-four', '1963': 'nineteen sixty-three', '1973': 'nineteen seventy-three'}
VOICE = ("A woman of about thirty-six with a bright, warm, lively mezzo voice and natural standard English. An incurable optimist on a country walk: cheerful, confident, quick, a little out of breath, and very good at not noticing bad news. Natural, conversational, with real amusement. Never like an advertisement, never theatrical.",
         "Oh, it's lovely up here. And look, that's the whole way, right there, so I really don't see what all the fuss is about. We'll be there before the kettle boils.", 205)
EXTRA = {}
ECHO = {}
PROMISE = {'three': 180, 'one': 60, 'last': 70}                     # seconds on the counter after each promise
END = ('last', 72.4)
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('cold', 2.6, [
  n("This is going to take three minutes, tops.", "这事最多三分钟。", 1.5, mark='three'),
  n("There's a hill. There's a path. There's a red flag at the top, | and where the flag is, there's tea.", "有一座山，有一条路，山顶上有一面红旗。 | 旗子在哪儿，茶就在哪儿。", 1.2)], .2),
 ('title', 3.6, [], .4),
 ('walk', .4, [
  n("I've planned this properly. We go up, we get to the flag, we have the tea. | I also went through everything that could go wrong.", "我可是好好计划过的。上山，走到旗子那儿，喝茶。 | 哪些地方可能出岔子，我也全想了一遍。", .7),
  n("I couldn't think of anything.", "一样也没想出来。", 3.6),
  n("That's just a sheep.", "只是一只羊而已。", 2.6),
  n("So, while we walk, here's a true story.", "那么，边走边讲个真事吧。", .8)], .3),
 ('students', .5, [
  n("In 1994, three psychologists reported on students who were writing their final theses. | They'd asked them: when will you hand it in?", "1994年，三位心理学家发表了一项研究，对象是正在写毕业论文的学生。 | 他们问学生：你什么时候能交？", .8),
  n("About 34 days from now, the students said, on average. | That's 34 stitches.", "平均下来，学生们说：大约34天后。 | 这就是34针。", 2.4),
  n("And this is how long it took. | More than 55.", "而实际用了这么久。 | 超过55天。", 1.9),
  n("They'd been asked for something else as well. | What if everything goes as badly as it possibly can?", "研究者还问了另一个问题： | 如果一切都糟到不能再糟，要多久？", .8),
  n("Then it'll be 49, they said. | So on average, real life came in a week after the worst case.", "他们说，那就49天。 | 也就是说，平均来看，现实比最坏的打算还晚了一个星期。", 1.0),
  n("And these were people who study how people think.", "而这些人，学的正是人是怎么想的。", 1.5)], .3),
 ('others', .5, [
  n("There's one group of people who don't make this mistake. Everybody else.", "有一类人不会犯这个错：旁观的人。", 1.0),
  n("In the same study, other students had to guess for one of them. | They named a later day, and they were four times as likely to think of trouble.", "同一项研究里，还让别的学生替当事人估计。 | 他们说的日子更晚，而且想到会出问题的可能性是本人的四倍。", 1.0),
  n("So if you'd like an honest number, ask somebody who's only watching.", "所以，想听实话，就去问一个只在旁边看着的人。", 2.6),
  n("Don't look at me like that.", "别那样看着我。", 1.4)], .3),
 ('check', .4, [
  n("How are we doing? Halfway up, and the flag's just there. | I don't know what people always complain about.", "我们走得怎么样？已经到半山腰了，旗子就在那儿。 | 真不知道大家总在抱怨什么。", 3.0)], .3),
 ('book', .6, [
  n("Of course, those were students. So let's take some experts. | A group in Israel is writing a schoolbook, about how to make good decisions.", "当然了，那是学生。那就看看专家吧。 | 以色列有个小组在编一本教材，教人怎样做出好的决定。", .8),
  n("Everybody writes down a guess. It'll take about two years.", "每个人都写下自己的估计：大约两年。", 1.0),
  n("Then somebody asks the one who has seen other groups like this one. | How long did they need?", "然后，有人去问那位见过不少同类小组的成员： | 他们都用了多久？", 1.0),
  n("He goes quiet. About four in ten never finished, he says. | And none of the others took less than seven years.", "他沉默了一下，说：大约四成，根本没编完。 | 剩下的，没有一个少于七年。", .9),
  n("He'd written down two years himself, a few minutes before.", "就在几分钟前，他自己写的也是两年。", 1.2),
  n("They thought about that. | And then they carried on with the first plan.", "他们想了想。 | 然后，照原计划干了下去。", 1.0),
  n("It took eight.", "结果用了八年。", 1.6, take=1)], .2),
 ('opera', .6, [
  n("And then there's the opera house in Sydney. | It was supposed to be ready in 1963, for seven million dollars.", "还有悉尼歌剧院。 | 它本该在1963年完工，造价七百万澳元。", 1.0),
  n("It opened in 1973. It cost a hundred and two million.", "它1973年才开幕，花了一亿零二百万。", 1.2),
  n("But that wasn't only a bad guess. | They'd begun to build before anybody knew how to make the roof, | because the premier was afraid that somebody might stop him.", "不过，那不只是估计得不好。 | 还没人知道屋顶该怎么造，他们就动工了， | 因为州总理担心，再等下去会有人叫停。", 1.2)], .3),
 ('top', .4, [
  n("But look at us. There's the flag, there's the top, | and the clock says that I was right.", "不过，看看我们。旗子就在那儿，山顶就在那儿， | 时钟也说，我说得没错。", .8),
  n("The flag seems to be on the next hill.", "旗子好像在下一座山上。", 1.7, at=('three', 183.4)),
  n("That's fine. We're nearly there. | Give me one more minute.", "没事。快到了。 | 再给我一分钟。", 1.0, mark='one')], .3),
 ('why', .5, [
  n("Why does everybody do this? | Because a plan is a story. And in the story, it doesn't rain.", "为什么人人都这样？ | 因为计划就是一个故事。在故事里，是不会下雨的。", 4.2),
  n("Say you're going to paint a room. Two walls, and then the other two. | You don't think of the wardrobe that has to be moved, | or the tape that you can't find, or that paint has to dry.", "比方说，你要刷一个房间。先刷两面墙，再刷另外两面。 | 你不会想到，得先把衣柜挪开， | 胶带找不着了，而且，油漆是要晾干的。", 1.0),
  n("We look at the hill in front of us. We go through it step by step, | and every single step makes sense.", "我们看着眼前这座山，一步一步地盘算， | 每一步都合情合理。", .8),
  n("What we don't do is look back at all the other hills.", "我们没做的，是回头看看之前的那些山。", 1.0),
  n("And when somebody reminds us, we say that those were different. | That time, it was the weather. That time, it was the printer. | And that time, there was a sheep.", "有人提醒，我们就说，那几次不一样。 | 那次是因为天气。那次是因为打印机。 | 还有那次，是因为一只羊。", 2.6),
  n("The excuse is a new one every time. | So we don't notice that there's always an excuse.", "每次的理由都是新的。 | 所以我们没注意到：每次都有理由。", 2.6)], .3),
 ('zero', .3, [
  n("Please don't look at that.", "请不要看那个。", 1.6, at=('one', 61.6)),
  n("It's only one more hill.", "就剩一座山了。", 1.6)], .2),
 ('law', .5, [
  n("There's a law about this, by the way, by Douglas Hofstadter. | It says that everything takes longer than you expect, | even when you've allowed for the law.", "顺便说一句，这事还有一条定律，是侯世达提出来的。 | 它说：做什么都比你预想的要久， | 就算你已经把这条定律算进去了。", 1.8),
  n("Well, I've allowed for it.", "嗯，我已经算进去了。", 2.2)], .3),
 ('question', .8, [
  n("So here's what you can do, and it's only one question. | Don't ask: how long will it take?", "那么，你可以这样做，只需要换一个问题。 | 不要问：这要花多久？", 1.0),
  n("Ask: how long did it take last time?", "要问：上次花了多久？", 2.0),
  n("And look it up. An old message, a date on a photo. | Because memory likes to round down, too.", "而且要去查。旧消息，照片上的日期。 | 因为记忆也喜欢往少里算。", 1.0),
  n("In another experiment, students had to connect their guess to the last few times. | They stopped being too hopeful.", "在另一项实验里，学生必须把自己的估计和前几次联系起来。 | 他们就不再过分乐观了。", .8),
  n("They were still wrong, but now they were wrong in both directions.", "还是会估错，不过现在，两个方向都会错了。", 1.2)], .3),
 ('turn', 1.0, [
  n("All right. How long did it take last time?", "好吧。上次花了多久？", 6.5),
  n("We've come a long way.", "我们已经走了好远。", 1.8),
  n("From the front, you only ever see what's still missing.", "一直朝前看，就只看得见还差多少。", 2.0)], .3),
 ('last', .6, [
  n("So. I said three minutes, and that was more than five minutes ago. | My feeling says that the tea is forty seconds away.", "好。我说过三分钟，那已经是五分多钟以前了。 | 我的感觉说，离喝茶还有四十秒。", .8),
  n("So I'm going to say seventy.", "所以，我说七十秒。", 2.6, mark='last'),
  n("Try it today, with something small. The dishes. The way to the station. | The thing that you said you'd finish tonight.", "今天就试试，挑件小事。洗碗。去车站的路。 | 你说过今晚要做完的那件事。", 2.6),
  n("It won't make you any faster. | But whoever is waiting for you will know when to put the kettle on.", "它不会让你变快。 | 但等你的人，会知道什么时候该烧水。", 4.0)], .3),
 ('tea', 3.2, [
  n("We're nearly there.", "快到了。", 8.0),
  n("Oh. You're here already.", "哦，你已经在这儿了。", 9.0),
  n("This video was created by Uio and Claude Code. Thanks for watching.", "本片由 Uio 和 Claude Code 制作。感谢观看。", 1.0)], 2.0),
]
