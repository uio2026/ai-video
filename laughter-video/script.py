"""The programme of the evening, English and Chinese, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is (English, Chinese, pause after in seconds, options);
who = the voice. " | " marks the caption breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
NAME, TITLE, LANG = 'Why-Is-That-Funny', 'Why Is That Funny?', 'en'
CAPTIONS = dict(en=('PatrickHand', None, 45, 978, 'fff4dc'), zh=('LXGW', None, 35, 1031, 'ffd08a'), shade=.55)
WORKERS, CRF = 3, 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'crowd': ['crowd.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'2019': 'twenty nineteen', '1,200': 'twelve hundred', 'Provine': 'Pro-vine'}
# name: (how the voice is described, the words of its first take, its pitch in hertz)
CAST = {
 'prof': ('A shy English scientist of about forty-five on a small stage: a light tenor, soft and precise, a little nervous, very serious about everything, dry, with careful pauses, close to the microphone.', 'Good evening. My name is not important. I have brought some slides, but there is no projector, so I shall describe them.', 145),
 'gone': ('A shy English scientist of about forty-five with a light tenor voice who has completely lost control and is laughing, helpless giggling between the words, breathless, wheezing, trying to go on and failing.', 'I am so sorry. Ha ha ha! He just, ha ha, he just stands there! Oh dear. Ha ha ha ha!', 190),
 'grand': ('A pompous old philosopher with a deep, booming, slow bass voice, theatrical and very sure of himself, English.', 'Permit me, sir, to explain the whole of human nature. It will not take long, and I shall be right.', 95)}
def p(en, zh, pause=.6, **k): return en, zh, pause, dict(who='prof', **k)
def g(en, zh, pause=.6, **k): return en, zh, pause, dict(who='gone', **k)
def t(en, zh, pause=.6, **k): return en, zh, pause, dict(who='grand', **k)
SHOTS = [
 ('joke', 3.0, [
  p("Good evening. A joke. | A man goes to the doctor. He says: Doctor, nobody notices me. | The doctor says: Next, please.", "晚上好。讲个笑话。 | 一个人去看病，说：大夫，谁都不理我。 | 大夫说：下一位。", 3.0),
  p("The doctor, you see, doesn't notice him. | Which is what the man has just complained about. | That is why it's funny.", "您看，大夫也没理他。 | 而他刚刚抱怨的，正是这件事。 | 所以好笑。", 2.6)], .3),
 ('title', 5.4, [], 0.),
 ('count', .9, [
  p("To the evidence. A psychologist, Robert Provine, | had 1,200 laughs written down, in cafés and on pavements, | and what somebody had said just before.", "我们来看证据。心理学家罗伯特·普罗文 | 让人在咖啡馆、在街上，记下了一千二百次笑声， | 还有笑之前，有人刚说了什么。", .6),
  p("At most one in five came after anything like a joke. | The others came after great lines like: | It was nice meeting you, too.", "其中最多五分之一，跟在像笑话的东西后面。 | 其余的，跟在这样的名句后面： | “我也很高兴认识您。”", 2.2),
  p("And the person talking laughed more than the person listening.", "而且，说话的人笑得比听的人还多。", 1.4)], .3),
 ('company', .8, [
  p("People laughed thirty times more in company than alone. | So a laugh isn't a verdict. | It's more like waving.", "有伴的时候，人笑的次数是独处时的三十倍。 | 所以，笑不是打分。 | 更像是招手。", 1.2)], .3),
 ('rat', .8, [
  p("Tickle a young rat, and it chirps, | much too high for us to hear. | Brought down to our ears, it goes like this.", "挠一挠小老鼠，它会叽叽叫， | 声音太高，我们听不见。 | 降到我们能听见的地方，是这样的。", 2.8),
  p("The researchers asked, carefully, whether that might be something like laughter. | Others say: not very like. | The rat came back for more.", "研究的人小心翼翼地问：这会不会有点像笑？ | 另一些人说：不太像。 | 老鼠又跑回来，要再来一次。", 1.2)], .3),
 ('tickle', .8, [
  p("You can't tickle yourself, by the way. | Your brain knows what your hand is about to do, | and takes the edge off.", "顺便说一句，您挠不了自己的痒。 | 大脑知道手马上要干什么， | 提前把劲儿卸了。", .5),
  p("Go on. Try. | Nobody's looking.", "您试试。 | 没有人在看。", 2.4)], .3),
 ('theories', .8, [
  p("Why is anything funny at all? | There are four good theories.", "到底为什么会好笑？ | 有四种很好的理论。", .8),
  t("We laugh because we are better than the other fellow.", "我们笑，是因为我们比别人强。", 1.6),
  p("That doesn't explain a cucumber in a hat.", "那解释不了一根戴帽子的黄瓜。", 1.7),
  t("Laughter lets off steam.", "笑，是在放气。", .8),
  p("Then a kettle would be the funniest thing in the kitchen.", "那厨房里最好笑的，就该是水壶了。", 1.7),
  t("We expect one thing, and get another.", "我们以为是这样，结果是那样。", .8),
  p("On Monday I expected my umbrella. | Nobody laughed.", "星期一，我以为伞在包里。 | 没有人笑。", 1.6),
  t("Something is wrong, and nobody is hurt.", "有什么不对，可是谁也没受伤。", .8),
  p("My socks don't match.", "我的袜子不是一双。", 2.6),
  p("Each of them has a point. | None of them has a laugh.", "每一种都有道理。 | 没有一种能让人笑。", 1.1)], .3),
 ('tape', .8, [
  p("Now, watch. | A man goes to the doctor. Nobody notices me. | Next, please.", "现在，请注意。 | 一个人去看病：谁都不理我。 | 下一位。", 2.6),
  p("You heard an audience. | I'm afraid there isn't one. It's a tape.", "您听见观众了。 | 很抱歉，没有观众。那是录音。", 1.6),
  p("In 2019, a laboratory in London added laughter to forty really bad jokes. | On the whole, people found them funnier.", "2019年，伦敦的一个实验室给四十个很烂的笑话配上笑声。 | 总的来说，大家觉得更好笑了。", .7),
  p("Almost all of mine are bad.", "我的笑话，差不多都很烂。", 1.2)], .3),
 ('lose', .8, [
  p("I'll try it once more, without the tape. | A doctor goes to a man. He says: Nobody, please.", "我再试一次，不用录音。 | 一个大夫去看病人，说：没人，请进。", .6),
  g("No. The next man says, ha ha, Doctor, I notice... | Oh dear. Ha ha ha ha!", "不对。下一位说，哈哈，大夫，我理…… | 哎呀。哈哈哈哈！", .4),
  g("I'm so sorry. He just, ha ha ha, he just stands there!", "对不起。他就，哈哈哈，他就站在那儿！", 3.2)], .3),
 ('again', .8, [
  p("Right. | A man goes to the doctor. He says: Doctor, nobody notices me.", "好。 | 一个人去看病，说：大夫，谁都不理我。", 5.0),
  p("It isn't any better than it was. | It's only that now, it's ours.", "它一点儿也没变好笑。 | 只不过现在，它是我们的了。", 2.0)], .4),
 ('credit', 6.4, [], 0.),
]
