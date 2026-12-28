"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
import os
NAME, TITLE = 'Nobody-Has-Seen-It', 'Nobody Has Seen It · 谁也没见过'
WORKERS, CRF = int(os.environ.get('WORKERS', 2)), 18
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': 'Yoo-ee-oh', 'Sargasso': 'Sar-gasso', 'Trieste': 'Tree-est', 'Azores': 'Uh-zorz', 'BC': 'B C', 'Schmidt': 'Shmitt', 'Pliny': 'Plinny', '1876': 'eighteen seventy-six', '1904': 'nineteen oh four'}
VOICE = ("A woman of about fifty-five with a low, soft, slightly grainy alto voice and natural standard British English. She has presented wildlife films for thirty years and speaks quietly, as if the animal were very near and might hear her. Patient, warm, precise, very dry. Unhurried, close to the microphone, never sing-song, never theatrical.",
         "Stay low, and keep your voice down. It's just there, under the bank, and it knows that we're here. I've been waiting for this since Tuesday, and so, I believe, has it.", 172)
EXTRA = {}
ECHO = {'Keep still.': ('There. Keep still.', .98)}                 # said again with the words of an earlier take, from that second on
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('cold', 5.4, [
  n("There. Keep still.", "在那儿。别动。", 1.8),
  n("That's an eel, crossing a wet field at night, | on its way to somewhere else.", "这是一条鳗鱼，夜里正穿过一片湿草地， | 要到别的地方去。", .9),
  n("Please don't ask it anything personal.", "请不要问它任何私人问题。", 1.8),
  n("People have been eating eels for thousands of years. | And nobody has ever seen two of them mate in the wild. | Nobody has found an egg there, either.", "人类吃鳗鱼，吃了几千年。 | 可从来没有人见过，两条欧洲鳗鲡在野外交配。 | 也没有人在野外找到过它们的卵。", 1.0),
  n("It isn't for want of looking.", "不是没有找过。", 1.0)], .3),
 ('title', 6.2, [], .4),
 ('mud', .8, [
  n("Aristotle looked. He cut eels open, | and he found no eggs, and no milt.", "亚里士多德找过。他剖开鳗鱼， | 没有找到卵，也没有找到精。", .9),
  n("So he looked at where they turn up, and that was mud. | Eels, he wrote, come out of the mud.", "于是他去看鳗鱼从哪儿冒出来，那地方是泥。 | 他写道，鳗鱼是从泥里生出来的。", .9),
  n("It was wrong, but it wasn't stupid. | He wrote down what he had seen, and what he hadn't.", "他错了，但这并不蠢。 | 看见了什么，没看见什么，他都写了下来。", 1.0),
  n("Pliny had another idea. They rub against rocks, he said, | and the bits that come off are the children.", "普林尼有另一种说法：鳗鱼在石头上蹭来蹭去， | 蹭下来的碎屑，就是它们的孩子。", 1.2)], .3),
 ('knife', .8, [
  n("Trieste, 1876. A student of nineteen has a knife, | a basin of eels, and one question. Where are the males?", "的里雅斯特，1876年。一个十九岁的学生，手里有一把刀， | 一盆鳗鱼，和一个问题：雄的在哪儿？", .9),
  n("He opened about four hundred. In many of them there was a small organ with lobes. | It could be what everybody was looking for. He couldn't say for certain, so he didn't.", "他剖开了大约四百条。其中许多条里，有一个小小的、分叶的器官。 | 它可能就是大家在找的东西。他没有把握，所以没有下定论。", 1.1),
  n("It was. But it only ripens after the eel has left our rivers for good, | and nobody could have told him that.", "它就是。可是要等鳗鱼永远离开河流以后，它才会成熟。 | 当时没有人能告诉他这一点。", 1.0),
  n("He moved on to other questions. | His name was Sigmund Freud.", "他转而去研究别的问题了。 | 他的名字，叫西格蒙德·弗洛伊德。", 1.8)], .3),
 ('leaf', .8, [
  n("Now this, everybody had seen. A little fish, flat as a leaf and clear as glass. | It had its own name in the books.", "而这个，大家都见过：一种小鱼，扁得像片叶子，透明得像玻璃。 | 书里还给了它自己的名字。", .9),
  n("In the eighteen nineties, two Italians kept some in a tank. | And it turned into an eel.", "十九世纪九十年代，两个意大利人把它养在水箱里。 | 它变成了一条鳗鱼。", 1.5)], .3),
 ('ship', .7, [
  n("1904. A Danish ship catches one of these leaves in the open Atlantic. | It's seven and a half centimetres long.", "1904年，一艘丹麦船在大西洋上捞到了一片这样的“叶子”。 | 它长七厘米半。", .7),
  n("Johannes Schmidt has a simple idea. | A smaller one must be closer to home.", "约翰内斯·施密特想到一个简单的道理： | 越小的，离老家就越近。", .9),
  n("So he sails towards smaller. For years. | One ship is wrecked. A world war gets in the way.", "于是他朝着“更小”航行。一年又一年。 | 沉了一艘船，又赶上一场世界大战。", .9),
  n("Forty-five millimetres.", "四十五毫米。", 1.0), n("Twenty-five.", "二十五。", 1.0, take=1), n("Ten.", "十。", 1.2, take=1),
  n("And here, in the Sargasso Sea, in 1921, five. | It's a few days old.", "就在这里，马尾藻海，1921年：五毫米。 | 它才出生几天。", 1.0),
  n("So this is it. The moment you've been waiting for.", "那么，就是这里了。你一直在等的那一刻。", 2.6),
  n("No. He never saw a parent, and he never saw an egg.", "没有。他从没见过父母，也从没见过一粒卵。", 1.1)], .3),
 ('lives', .8, [
  n("Here is what we can say. An eel has five lives.", "我们能说的，是这些。鳗鱼有五种活法。", .9),
  n("First it's a leaf. It drifts across an ocean, | and it takes a year, or two, or three. People argue about that.", "起初，它是一片叶子，漂过一整片大洋。 | 要一年，两年，还是三年？这一点还有争论。", .9),
  n("At the coast it turns to glass. | You could read a newspaper through it.", "到了海岸，它变成玻璃。 | 隔着它，能读报纸。", .9),
  n("Then it's yellow. It goes up a river, finds a ditch that it likes, | and stays there for ten or twenty years.", "然后，它变黄。它游进河里，找到一条中意的水沟， | 一住就是十年、二十年。", 1.0),
  n("And one autumn, it turns silver. Its eyes grow. Its gut shrinks. It stops eating. | It has five thousand kilometres to go, at least, and it hasn't packed any lunch.", "某一年秋天，它变成银色。眼睛变大，肠子萎缩，不再进食。 | 前面至少还有五千公里，而它连午饭都没带。", 1.2),
  n("And the fifth life?", "那第五种呢？", 2.4),
  n("We haven't met.", "我们还没见过面。", 1.2)], .3),
 ('tags', .7, [
  n("A few years ago, in the Azores, | researchers fastened transmitters to twenty-six big eels, and let them go.", "几年前，在亚速尔群岛， | 研究人员给二十六条大鳗鱼装上发射器，然后放走了它们。", .8),
  n("For months, nothing. Then the transmitters came loose, floated up, | and said where they were.", "好几个月，毫无音讯。后来，发射器脱落，浮上水面， | 报出了自己的位置。", 1.0),
  n("Five were in the Sargasso Sea. | And one was in the very place where the young ones must begin.", "五个，在马尾藻海。 | 还有一个，就在幼鳗诞生的那片海域里。", 1.0),
  n("In all those centuries, no grown eel had ever been traced so far. | And now, the moment you've been...", "这么多个世纪，从来没有一条成年的欧洲鳗鲡，被追踪到这么远。 | 那么现在，你一直在等的那一……", .8),
  n("No. That's where the transmitter let go. | What it did next, nobody saw.", "没有。发射器就是在那里脱落的。 | 后来它做了什么，谁也没看见。", 1.6)], .4),
 ('fewer', 1.0, [
  n("There's something else that you should know.", "还有一件事，你应该知道。", .9),
  n("Take the young eels that came to Europe's coasts around 1970, | and call them a hundred.", "把1970年前后，来到欧洲海岸的幼鳗， | 算作一百条。", 1.2),
  n("Now there are about six.", "现在，大约是六条。", 1.6),
  n("And on the North Sea, one.", "在北海沿岸，只有一条。", 1.8),
  n("There are dams across the rivers. The marshes have been drained. | And eels are smuggled out alive, by the million.", "河上筑起了水坝，沼泽被排干。 | 还有数以百万计的鳗鱼，被活着走私出去。", .9),
  n("They could be gone before anybody has seen it.", "也许还没等到有人看见，它们就已经没有了。", 2.0)], .4),
 ('dark', 1.0, [
  n("So let's go there. The right sea. The right month. | A few hundred metres down.", "那我们就去那里。对的海，对的月份。 | 几百米深的地方。", 1.4),
  n("Keep still.", "别动。", 7.5),
  n("Here. Probably.", "就在这里。大概吧。", 4.2),
  n("We don't have this picture. | Everybody who ever looked had to stop at this point, and say so.", "这个画面，我们没有。 | 每一个找过它的人，都只能停在这里，然后承认：没看见。", 2.6),
  n("But a few days later, every spring, | there's this.", "可是每年春天，过上几天， | 就会有它。", 5.0)], .2),
 ('end', .6, [
  n("This video was created by Uio and Claude Code. Thanks for watching. | If you do see it, please tell somebody.", "本片由 Uio 和 Claude Code 制作。感谢观看。 | 你要是真看见了，请务必告诉别人。", .8)], 4.0),
]
