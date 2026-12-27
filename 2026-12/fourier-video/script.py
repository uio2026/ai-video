"""The narration, English and Chinese, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is (English, Chinese, pause after in seconds);
" | " marks the caption breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
NAME, TITLE, LANG = 'Everything-Is-Circles', 'Everything Is Circles', 'en'
VOICE, SPEED = 'af_nova', .96
CAPTIONS = dict(en=('Jost', 440, 39, 980, 'fbeed6'), zh=('NotoSansSC', 400, 31, 1031, 'ffc98a'), shade=.6)
WORKERS, CRF = 3, 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'1807': 'eighteen oh seven', 'Lagrange': 'La-grahnj', 'Laplace': 'La-plahss', 'Apollonius': 'Apollonius', 'Ptolemy': 'Tolemy', 'Hipparchus': 'Hip-ark-us'}
SHOTS = [
 ('hook', 2.4, [
  ("A lamp on a merry-go-round. | Leave the shutter open, and it draws a circle. | It can't do anything else.", "旋转木马上的一盏灯。 | 让快门一直开着，它就画出一个圆。 | 别的，它都不会。", .9),
  ("Now put a small merry-go-round on its edge. | And another on that. And another.", "现在，在它的边上再放一个小的。 | 小的上面，再放一个。再放一个。", 2.2),
  ("There.", "好了。", 2.0)], .4),
 ('title', 5.6, [], 0.),
 ('cat', .8, [
  ("There is no trick. Every arm just goes round, each at its own steady pace: | once, twice, three times while the big one goes round once. | All we choose is how long the arms are.", "没有机关。每根臂都只会转圈，各按各的速度，稳稳地转： | 大的转一圈，它们转两圈、三圈、四圈。 | 我们能选的，只有臂的长短。", .7),
  ("Three circles make an egg.", "三个圆，是一个蛋。", .7),
  ("Ten make a boot.", "十个，是一只靴子。", .7),
  ("Forty make a cat.", "四十个，是一只猫。", .9),
  ("No whiskers yet. | We'll come to the whiskers.", "还没有胡子。 | 胡子，我们等会儿再说。", 1.0)], .3),
 ('sky', .9, [
  ("The idea is old. Some lights in the sky go forward, stop, | go back a little, and go on.", "这个主意很老了。天上有些光点，往前走，停住， | 退回一点，再往前走。", .6),
  ("So the astronomers of antiquity put circles on circles. | It worked for well over a thousand years.", "于是古代的天文学家把圆放在圆上。 | 这一用，就是一千多年。", .6),
  ("People smile at them now. | Then they take out their telephones, which do the same.", "现在的人笑话他们。 | 笑完掏出手机，手机干的是同一件事。", 1.0)], .3),
 ('fourier', .9, [
  ("Joseph Fourier went to Egypt with Napoleon, | and they say he could never get warm again. | He wore several coats in the sauna.", "约瑟夫·傅里叶跟着拿破仑去过埃及， | 据说回来以后，再也暖和不过来。 | 他洗桑拿，还穿着好几件外套。", .6),
  ("He wrote a theory of heat. | And in 1807 he told the scholars in Paris: | any curve you like, however crooked, is a sum of waves.", "他写了一套热的理论。 | 1807年，他对巴黎的学者们说： | 随便什么曲线，再怎么弯曲，都是许多波加起来的。", .5),
  ("And a wave is only a circle, seen from the side.", "而波，不过是从侧面看过去的圆。", 1.6),
  ("Lagrange and Laplace, the best mathematicians in France, said no.", "拉格朗日和拉普拉斯，法国最好的数学家，说：不行。", 1.0)], .3),
 ('corner', .9, [
  ("They had a point. What about a corner? | A corner is sharp, and circles are round.", "他们说得有道理。拐角怎么办？ | 拐角是尖的，圆是圆的。", .6),
  ("One wave: a hill. | Three. Ten. A hundred: nearly a cliff.", "一个波，是小山。 | 三个。十个。一百个，差不多是悬崖了。", .7),
  ("And at the edge, a little horn. | More waves make it thinner. They never make it shorter.", "悬崖边上，冒出一只小角。 | 波再多，它只会变细，不会变矮。", .7),
  ("So he was right, and they were right. | It took the rest of the century to say exactly how.", "所以他没错，他们也没错。 | 究竟怎么个没错法，数学家又花了大半个世纪才说清楚。", 1.0)], .3),
 ('ear', .9, [
  ("Your ear does this all day without being asked. | Inside is a ribbon, rolled up like a snail. | High notes shake one end of it, low notes the other.", "您的耳朵整天都在做这件事，也没人请它做。 | 里面有一条带子，卷得像蜗牛。 | 高音让这一头抖，低音让那一头抖。", .6),
  ("This is one tone.", "这是一个音。", 1.3),
  ("Two. Three. Four.", "两个。三个。四个。", 1.6),
  ("And that's an organ.", "这就成了一架管风琴。", 1.4)], .3),
 ('photo', .9, [
  ("A photograph is ripples too, of light and dark. | Your telephone cuts it into little squares, adds up ripples in each, | and throws away the finest ones.", "照片也是波纹，明与暗的波纹。 | 手机把它切成小方块，每一块里把波纹加起来， | 再把最细的那些扔掉。", .5),
  ("Nobody misses them.", "没有人想念它们。", 1.0),
  ("And a hospital scanner never takes a picture at all. | It measures the ripples, one after another, | and adds them up into you.", "医院的扫描仪根本不拍照。 | 它一道一道地量出波纹， | 再把它们加成一个您。", 1.2)], .3),
 ('whiskers', .9, [
  ("Right. The whiskers.", "好吧。胡子。", .8),
  ("A whisker is straight and thin, and it ends in a point. | It's everything a circle isn't.", "胡子又直又细，最后是一个尖。 | 圆不是什么，它就是什么。", .6),
  ("With forty circles, it's a moustache.", "四十个圆，是两撇小胡子。", 1.0),
  ("With two hundred, they begin to behave.", "两百个，它们才开始听话。", 1.0),
  ("And the tips are still round. | They always will be.", "可是胡子尖还是圆的。 | 永远都是。", 1.2)], .3),
 ('end', 1.0, [
  ("So this isn't a cat. | It's one lamp, on two hundred circles.", "所以，这不是一只猫。 | 这是一盏灯，骑在两百个圆上。", 1.6),
  ("Don't tell it.", "别告诉它。", 2.4)], .5),
 ('credit', 6.6, [], 0.),
]
