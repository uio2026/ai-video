"""The narration, English and Chinese, and the settings of the film. The guide is patient; the cook is hungry.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is (English, Chinese, pause after in seconds, options);
" | " marks the caption breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
NAME, TITLE, LANG = 'How-to-Boil-an-Egg', 'How to Boil an Egg', 'en'
VOICE, SPEED = 'bm_daniel', .92
CAPTIONS = dict(en=('IMFell', None, 41, 980, 'fbf0d8'), zh=('NotoSerifSC', 600, 31, 1030, 'e8c98a'), shade=.62)
WORKERS, CRF = 3, 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'2025': 'twenty twenty-five', '2015': 'twenty fifteen', 'Ig': 'Igg'}
C = dict(voice='bf_alice', speed=1.02, who='C')
SHOTS = [
 ('hook', 3.4, [
  ("The simplest recipe in the world. | One egg. Water. Heat.", "世界上最简单的菜谱。 | 一个鸡蛋，水，火。", .7),
  ("It asks for two temperatures at once, | in the same shell. It can't be done.", "它要求同一个壳里， | 同时有两种温度。这办不到。", .5),
  ("I'm quite hungry, actually.", "其实我挺饿的。", 1.0, C)], .2),
 ('title', 5.4, [], 0.),
 ('start', .6, [
  ("If you have an egg, take it straight from the fridge, | and lower it into boiling water. Now.", "您手边要是有鸡蛋，从冰箱里直接拿出来， | 放进滚开的水里。就现在。", 1.2),
  ("We'll come back to it.", "我们等会儿再管它。", .8)], .2),
 ('two', 1.2, [
  ("An egg is two dishes in one box. | The white is firm at about eighty-five degrees. | The yolk is at its best at sixty-five.", "一个鸡蛋，是装在一个盒子里的两道菜。 | 蛋白要到八十五度左右才结实。 | 蛋黄在六十五度时最好吃。", .5),
  ("So what do I set the pot to?", "那我把锅调到几度？", .35, C),
  ("The pot has one setting. | A hundred.", "锅只有一档。 | 一百度。", .9)], .2),
 ('threads', 1.2, [
  ("Here is what heat does. An egg is mostly water, | with proteins in it, each one wound up like a ball of thread.", "热是这样起作用的。鸡蛋里大部分是水， | 水里有蛋白质，每一个都像一团绕好的线。", .5),
  ("Warm them, and they come undone. | The loose ends catch each other, and the water can't get out. | That's all that setting is. A tangle, full of water.", "一加热，线团就散开。 | 散开的线头互相缠住，水就出不去了。 | 所谓凝固，就是这样：一团装满水的乱麻。", .9),
  ("It goes one way only. Or nearly. | In 2015 some chemists managed to un-boil an egg white, partly. | It took a machine, and it won them an Ig Nobel Prize.", "这条路只能走一个方向。差不多是这样。 | 2015年，有几位化学家让煮熟的蛋白变回去了一部分。 | 用了一台机器，还得了搞笑诺贝尔奖。", .6),
  ("Could they boil one first?", "他们能不能先煮一个？", 1.1, C)], .2),
 ('late', 1.4, [
  ("The trouble is that heat comes from outside, | and it is always late.", "麻烦在于，热是从外面来的， | 而且总是迟到。", .6),
  ("After four minutes, the outside is at ninety-seven degrees. | The middle is at ten. | Nobody has told it yet.", "四分钟以后，外面是九十七度。 | 最中间是十度。 | 还没有人通知它。", .5),
  ("Is it done?", "好了吗？", .35, C),
  ("No.", "没有。", .9)], .2),
 ('three', 1.4, [
  ("So you don't choose a temperature. You choose a moment. | Sixty grams, cold from the fridge, into boiling water.", "所以您选的不是温度，而是时刻。 | 六十克的鸡蛋，刚出冰箱，下到滚水里。", .5),
  ("Six minutes. | The white holds, and the yolk runs.", "六分钟。 | 蛋白立得住，蛋黄会流。", .9),
  ("Eight. The rim has set, | and the middle hasn't made up its mind.", "八分钟。外圈凝住了， | 中间还拿不定主意。", .9),
  ("Twelve. Firm all the way, and still yellow. | Much longer, and the yolk gets a grey-green ring. | It does no harm. It just looks sad.", "十二分钟。里外都结实，还是黄的。 | 再煮久了，蛋黄外面会有一圈灰绿色。 | 没有害处，只是看着让人难过。", .8),
  ("Whichever you like, then cold water, to stop the clock.", "随您喜欢。时间一到就过凉水，让钟停下。", .4),
  ("Any of them. Please.", "哪个都行。求您了。", .9, C)], .2),
 ('changes', 1.4, [
  ("What changes the time? | A bigger egg: half a minute more. | An egg that has been sitting on the table: almost a minute less.", "什么会改变时间？ | 鸡蛋大一点：多半分钟。 | 鸡蛋在桌上放暖了：少差不多一分钟。", .5),
  ("A mountain: three thousand metres up, water boils at ninety. | Give it a good minute more.", "高山：海拔三千米，水九十度就开了。 | 得多煮一分多钟。", .5),
  ("And furious water is no hotter than calm water. | It is only louder.", "还有，翻腾的开水，并不比安静的开水更烫。 | 只是更吵。", 1.0)], .2),
 ('peel', 1.2, [
  ("And then it won't peel. Two things help: | an egg that is not too fresh, | and that boiling start. Never cold water first.", "然后，它又不好剥了。有两样东西管用： | 鸡蛋不要太新鲜， | 还有，开水下锅。千万别冷水下锅。", .8),
  ("And if you are very young, or old, or pregnant, or ill, | take the twelve.", "如果您年纪很小、很大，或者怀着孕、生着病， | 请选十二分钟的。", .8)], .2),
 ('naples', 1.5, [
  ("In 2025, some engineers in Naples lost patience with all this. | They took two pots. One at a hundred degrees, one at thirty.", "2025年，那不勒斯的几位工程师受够了这一切。 | 他们用了两口锅：一口一百度，一口三十度。", .4),
  ("Two minutes in one, two minutes in the other. | And again. For thirty-two minutes.", "这口锅两分钟，那口锅两分钟。 | 再来。一共三十二分钟。", .3),
  ("Thirty-two.", "三十二。", .7, C),
  ("The white, on the outside, goes hot and cold, hot and cold. | The yolk is too far in to notice. It feels only the average. | And the average of a hundred and thirty is—", "蛋白在外面，忽热忽冷，忽热忽冷。 | 蛋黄太靠里，察觉不到。它只感觉到平均数。 | 而一百和三十的平均数是——", .4),
  ("Sixty-five.", "六十五。", .5, C),
  ("Sixty-five.", "六十五。", 1.0)], .2),
 ('perfect', 1.6, [
  ("Two temperatures, in the same shell. | It can be done, and here it is: | the best egg that science—", "两种温度，在同一个壳里。 | 办得到。它就在这里： | 科学所能煮出的最好的——", 2.2),
  ("Where is the egg?", "鸡蛋呢？", .7),
  ("What egg?", "什么鸡蛋？", 1.4, C),
  ("And the bread?", "面包呢？", .6),
  ("It was a long film.", "这片子太长了。", 1.4, C)], .3),
 ('end', 1.6, [
  ("If you put yours in when I told you to, | you are halfway. Three more minutes.", "如果您是照我说的那一刻下的锅， | 现在正好一半，还要三分钟。", .8),
  ("Don't let her near it.", "别让她靠近。", 1.2)], .3),
 ('credit', 7.0, [], 0.),
]
