"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it. The long pauses are for the viewer.
"""
import os
NAME, TITLE = 'Dont-Write-This-Down', "Don't Write This Down · 别记下来"
WORKERS, CRF = int(os.environ.get('WORKERS', 2)), 18
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'light': ['bake.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Simonides': 'Sigh-monny-deez', 'Quintilian': 'Quin-tillian', 'BC': 'B C', 'Uio': 'Yoo-ee-oh'}
VOICE = ("A man of about sixty-five with a gentle, warm, slightly husky voice and natural standard British English. A retired teacher, kind and a little absent-minded, with a twinkle and very dry humour. Unhurried, close to the microphone, speaking to one person. Clear, never theatrical, never sing-song.",
         "Come in, come in. Mind the step. I had them in my hand a minute ago, I'm quite sure of it. Well, never mind. Sit down, and I'll show you something rather useful.", 112)
EXTRA = {}
def n(en, zh, pause=.55, **o): return en, zh, pause, o
# the ten places in their order, and what is in them
PLACES = ['door', 'hall', 'bath', 'table', 'stairs', 'window', 'bed', 'cupboard', 'hatch', 'roof']
THINGS = ['lemon', 'string', 'fish', 'candles', 'glove', 'soap', 'trumpet', 'rice', 'umbrella', 'buttons']
SHOTS = [
 ('cold', 2.6, [
  n("I'm going to read you ten things. | Don't write this down.", "我要给你念十样东西。 | 别记下来。", 1.1),
  n("Lemons. String. A fish. Candles. Gloves. | Soap. A trumpet. Rice. An umbrella. Ten buttons.", "柠檬。绳子。一条鱼。蜡烛。手套。 | 肥皂。一把小号。大米。一把伞。十颗纽扣。", 1.0),
  n("Now you.", "该你了。", 9.5, take=1),
  n("Take your time. I'm only looking for my keys.", "慢慢来。我正好找找我的钥匙。", 4.2),
  n("If you got five or six, that's quite normal. | If you got all ten, you wrote it down.", "想起五六样，很正常。 | 十样全想起来了，那你就是记下来了。", .8)], .3),
 ('title', 4.6, [
  n("There's an old way to do this better. It's more than two thousand years old, | and all it takes is a house. You can borrow mine.", "有个老办法，能记得更牢。它有两千多年了， | 只需要一座房子。我的可以借给你。", .6)], .3),
 ('empty', .4, [
  n("Come in. We'll walk through it once, and there's nothing to learn yet. | Just notice where you are.", "请进。我们先走一遍，现在还什么都不用学。 | 只要留意自己在哪儿。", .5),
  n("One: the door.", "一，门口。", 1.0), n("Two: the hall.", "二，门厅。", 1.3), n("Three: the bath.", "三，浴池。", 1.5), n("Four: the table.", "四，餐桌。", 1.5), n("Five: the stairs.", "五，楼梯。", 1.9),
  n("Six: the window.", "六，窗户。", 1.5), n("Seven: the bed.", "七，床。", 1.5), n("Eight: the cupboard.", "八，柜子。", 1.5), n("Nine: the hatch.", "九，天窗口。", 1.8), n("And ten: the roof.", "十，屋顶。", 1.4),
  n("Ten places, always in the same order. | You know your way round already, and it was no effort at all.", "十个地方，顺序永远不变。 | 你已经认得路了，而且一点都不费劲。", .8)], .2),
 ('poet', .9, [
  n("They say that it began with a poet from an island like this one, called Simonides. | He was called away from a banquet, and behind him the roof came down.", "据说，这办法始于一位诗人，西摩尼得斯。他的家乡，就是这样一座小岛。 | 宴席上，有人把他叫了出去。他刚走，屋顶就塌了。", .7),
  n("Nobody inside could be recognised. | But he closed his eyes, and he could see who had been sitting where. | So every family was given back its own dead.", "里面的人，已经无法辨认。 | 可他闭上眼睛，还看得见谁坐在哪里。 | 于是，每一家都领回了自己的亲人。", 1.2),
  n("Part of that is a fable. The Romans already thought so. | But what he noticed is true. A place remembers for you.", "这故事有一部分是传说，罗马人就已经这么看了。 | 但他发现的事是真的：地方，会替你记住。", 1.0)], .2),
 ('full', .7, [
  n("So round we go again, and this time there are things going on. | Look at each one as if you'll have to describe it to the police.", "那我们再走一圈。这回，屋里有事发生。 | 每一样都要看仔细，就当待会儿得讲给警察听。", .6),
  n("The door. There's a lemon in it, as big as you are. | You have to squeeze past, and it minds.", "门口。卡着一只柠檬，跟你一样大。 | 你得挤过去。它不太高兴。", .9),
  n("The hall. Somebody has tied it up with string, | every hook to every other hook, and gone home pleased.", "门厅。有人用绳子把它捆了起来， | 每个钩子连着每个钩子，然后满意地回家了。", .9),
  n("The bath. There's a fish in it. | It would like a towel, please, and some privacy.", "浴池。里面有一条鱼。 | 它想要一条毛巾，还想要一点隐私。", 1.0),
  n("The table. Four candles have sat down to dinner. | Nobody has served them, and they're getting shorter.", "餐桌。四根蜡烛坐下来等着吃饭。 | 一直没人上菜，它们越等越矮。", 1.0),
  n("The stairs. On the fifth step, there's a golden glove. | It's waving at you. Do wave back.", "楼梯。第五级台阶上，有一只金手套。 | 它在向你招手。你也招招手吧。", .7),
  n("That one isn't my idea. It's from a Roman textbook, about eighty-five BC. | Put a golden hand at every fifth place, it says, and you won't lose count.", "这个不是我想出来的，出自一本罗马课本，大约公元前85年。 | 书上说：每到第五个地方，就放一只金手，这样不会数乱。", .8),
  n("The window. A bar of soap, the size of a mattress, is trying to climb out. | It keeps slipping.", "窗户。一块床垫那么大的肥皂，正想翻窗出去。 | 可它老是打滑。", 1.0),
  n("The bed. There's a trumpet in it, fast asleep. | It snores. You'd expect that.", "床。里面有一把小号，睡得正香。 | 它打呼噜。这也难怪。", 1.7),
  n("The cupboard. Don't open the cupboard. | It's rice. It's all rice.", "柜子。千万别打开柜子。 | 是大米。全是大米。", 1.1),
  n("The hatch. An umbrella went up the steps, and then it opened. | Now it's stuck, and it blames the weather.", "天窗口。一把伞走上台阶，然后撑开了。 | 现在它卡住了，还怪天气不好。", 1.1),
  n("And the roof. The sky has been buttoned on to it, with ten big buttons. | Please don't touch them.", "最后是屋顶。天空是扣在上面的，用了十颗大纽扣。 | 请不要碰。", 1.1),
  n("The same old book says which pictures stay with you: the beautiful, the ugly and the ridiculous. | Anything ordinary falls out of your head. Like keys. Have you seen them?", "那本老书还说，什么样的画面能留下来：美的，丑的，可笑的。 | 平平常常的东西，转眼就忘了。比如钥匙。你看见我的钥匙了吗？", .9)], .2),
 ('ask', .8, [
  n("Now the part that matters. It's all gone. | At each place, say what was there. Out loud, if you're alone.", "接下来才是关键。东西全都不见了。 | 每到一处，说出那里有过什么。没有旁人的话，就说出声来。", .8),
  n("The door.", "门口。", 5.4), n("The hall.", "门厅。", 5.2, take=1), n("The bath.", "浴池。", 5.2), n("The table.", "餐桌。", 5.2), n("The stairs. The fifth step.", "楼梯。第五级。", 5.2),
  n("The window.", "窗户。", 5.2, take=1), n("The bed. Listen.", "床。你听。", 6.0), n("The cupboard. You were warned.", "柜子。提醒过你了。", 5.2), n("The hatch.", "天窗口。", 5.2, take=1), n("The roof.", "屋顶。", 5.4, take=1)], .2),
 ('test', .7, [
  n("Notice what you just did. I didn't read you the list again. You went and fetched it. | That is the part that works.", "想想你刚才做了什么。我没有再念一遍清单，是你自己去取回来的。 | 真正管用的，就是这一步。", .7),
  n("In one experiment, some students read a text four times. | Others read it once, and then had to say what was in it, three times. | Five minutes later, the readers were ahead: eighty-three percent to seventy-one.", "有一项实验：一些学生把课文读了四遍； | 另一些只读一遍，然后回忆三次。 | 五分钟之后，反复读的人领先：83%比71%。", .8),
  n("A week later, the readers had forty percent left. | The others had sixty-one.", "一个星期之后，反复读的人还记得40%。 | 回忆的那些人，61%。", .9),
  n("Reading it again feels like learning. | Asking yourself is learning.", "再读一遍，感觉像在学习。 | 问问自己，才是在学习。", .9)], .2),
 ('back', .8, [
  n("And now turn round. From the roof, back down to the door. | You say it, I'll walk.", "现在，掉过头来。从屋顶，一路走回门口。 | 你来说，我来走。", 33.5),
  n("You never learned it backwards. Nobody does. | But you can walk through a house in either direction.", "你从来没有倒着背过。谁也不会倒着背。 | 可是一座房子，从哪头走都行。", .9)], .2),
 ('good', .8, [
  n("What's it good for? Lists, names, the order of a speech. | In one study, people with ordinary memories practised for six weeks, half an hour at a time. | Four months later, they were still better at it.", "它有什么用？记清单，记名字，记演讲的顺序。 | 有一项研究，让记性普通的人练了六个星期，每次半小时。 | 四个月以后，他们还是比别人记得牢。", .7),
  n("It won't make you understand anything. | Nobody has ever understood a lemon by putting it in a door.", "它不能帮你理解任何事。 | 从来没有人因为把柠檬塞进门里，就理解了柠檬。", .8),
  n("And some people see no pictures in their minds at all. | In tests, they still knew just as well as anybody where things had been. | So let the places do the work.", "还有些人，脑子里根本看不见画面。 | 可在测试里，东西原来在哪儿，他们记得和别人一样准。 | 那就让地方来出力。", .7),
  n("Tomorrow, before breakfast, walk through it once more. | If you don't, the house slowly empties.", "明天早饭之前，再走一遍。 | 不然，房子会慢慢变空。", .9)], .2),
 ('keys', .7, [
  n("For your next list, use your own house. Mine is full.", "下一张清单，请用你自己的房子。我的已经满了。", .8),
  n("I'd see you out, but I still can't find my...", "我本想送送你，可我还是找不到我的……", 1.9),
  n("Ah.", "啊。", 1.5, take=1),
  n("I never gave them a place. | And you walked past them every time, and didn't say a word.", "我从来没给它们安排过地方。 | 你呢，每次都从旁边走过，一声不吭。", 1.2),
  n("This video was created by Uio and Claude Code. Thanks for watching. | Don't write that down.", "本片由 Uio 和 Claude Code 制作。感谢观看。 | 这句也别记下来。", .6)], 5.0),
]
