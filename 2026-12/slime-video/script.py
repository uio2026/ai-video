"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
import os
NAME, TITLE = 'It-Has-No-Idea', 'It Has No Idea · 它什么都不知道'
WORKERS, CRF = int(os.environ.get('WORKERS', 2)), 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'grow': ['slime.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': 'Yoo-ee-oh', 'Physarum polycephalum': 'Fie-sah-rum polly-seffa-lum', '2010': 'twenty ten', 'Utsunomiya': 'Oo-tsoo-no-mee-ya', 'Chiba': 'Chee-ba', 'Yokohama': 'Yoko-hah-ma'}
VOICE = ("A man of about fifty with a full, warm, velvety baritone voice and natural standard English. He introduces great performers on stage and can't help admiring everybody. Generous, elegant, easily carried away, then caught out and a little embarrassed. Dry, natural, close to the microphone, speaking to one person. Never shouting, never like an advertisement.",
         "I have worked with some very great artists, and I have never seen anything like it. Such control. Such judgement. I'm sorry, I've just been told that it was an accident.", 112)
EXTRA = {}
ECHO = {}
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('cold', 1.8, [
  n("This is one single cell. | It has no brain, no nerves, and no plans.", "这是一个细胞，只有一个。 | 它没有大脑，没有神经，也没有计划。", 1.4),
  n("In a few minutes, it's going to design a railway.", "再过几分钟，它将设计出一张铁路网。", 1.8),
  n("Watch it think.", "看，它在思考。", 1.6),
  n("No. It can't think. Just watch it.", "不对，它不会思考。看着就好。", 1.4)], .2),
 ('title', 5.4, [
  n("That was the title. It didn't notice.", "刚才那是片名。它没注意到。", 1.5)], .2),
 ('what', .5, [
  n("It's called Physarum polycephalum. It isn't a plant, and it isn't an animal. | People call it a slime mould. It isn't a mould, either.", "它叫多头绒泡菌。它不是植物，也不是动物。 | 人们叫它黏菌，可它也不是真菌。", 1.0),
  n("One cell can have millions of nuclei and cover a whole table. | It creeps a centimetre or more in an hour.", "一个细胞可以有上百万个细胞核，铺满一整张桌子。 | 它一小时能爬一厘米，甚至更远。", 1.0),
  n("It even has a sort of memory, but it keeps it on the floor. | Where it has been, it leaves slime, and where there's slime, it would rather not go again.", "它甚至有某种记忆，不过是存在地上的。 | 爬过的地方会留下黏液，有黏液的地方，它就不太想再去。", 1.2),
  n("I should say that this one is a simulation. It started with the first picture, | it follows a few simple rules, and I'm not allowed to touch it until the end.", "要说明一下，这一个是模拟出来的。它从第一个画面就开始生长， | 只遵守几条简单的规则。结束之前，我不许碰它。", 1.4)], .2),
 ('maze', .6, [
  n("In the year 2000, researchers in Japan put one in a maze.", "2000年，日本的研究人员把它放进了一座迷宫。", 1.4),
  n("First, it goes everywhere. Every corner, every dead end. | It isn't looking for the way. It's trying all of them at once.", "一开始，它哪儿都去。每个角落，每条死路。 | 它不是在找路，而是同时把每条路都走一遍。", 2.6),
  n("Then they put food at both ends.", "然后，他们在两头放上食物。", 2.4),
  n("And now it lets go. First of the dead ends. | Then of the longer ways round.", "现在，它开始放手。先放弃死路， | 再放弃绕远的路。", 3.4),
  n("A few hours later there's a single tube left, | and it takes the shortest way.", "几个小时后，只剩下一根管子， | 走的正是最短的路。", 1.8),
  n("Brilliant! What foresight!", "太聪明了！多有远见！", 1.0),
  n("I mean: no. No foresight. I do apologize.", "我是说：不，没有远见。非常抱歉。", 1.6)], .3),
 ('how', .8, [
  n("So how does it do it? Come closer. | This is one of its tubes, and it pulses.", "那它是怎么做到的？靠近一点。 | 这是它的一根管子，它在搏动。", 1.2),
  n("Everything inside flows one way for about a minute, and then it flows back.", "里面的东西朝一个方向流大约一分钟，然后再流回来。", 1.6),
  n("Here the way divides. One side is shorter. | So more gets through on that side.", "路在这里分成两条。其中一条短一些， | 所以那一边流过的更多。", 1.6),
  n("And now the whole secret. | A tube with a lot of flow gets thicker. A tube with little flow gets thinner.", "全部的秘密就在这里。 | 流得多的管子会变粗，流得少的管子会变细。", 1.6),
  n("Thicker, so more flows. More flows, so it gets thicker. | And the other one starves.", "变粗，就流得更多；流得更多，就变得更粗。 | 另一根，就慢慢饿死了。", 2.4),
  n("Nobody has compared the two. | Nobody here even knows that there were two.", "没有谁比较过这两条路。 | 这里甚至没有谁知道，曾经有两条路。", 1.8)], .3),
 ('tokyo', .8, [
  n("In 2010, it got a map. | This is the land around Tokyo, with thirty-six flakes of oats, one for each town.", "2010年，它得到了一张地图。 | 这是东京周围的土地，放着三十六片燕麦，每座城镇一片。", 1.0),
  n("The bright parts are mountains and sea. It keeps away from light.", "明亮的地方是山和海。它会避开光。", 1.0),
  n("It starts in Tokyo. And off it goes. | Yokohama. Chiba. Utsunomiya. And it's never even bought a ticket.", "它从东京出发。这就上路了。 | 横滨，千叶，宇都宫。它可连一张票都没买过。", 3.0),
  n("And then it tidies up, as before. | In the laboratory, that took about a day.", "然后，和刚才一样，它开始收拾。 | 在实验室里，这花了大约一天。", 5.0)], .3),
 ('rail', .6, [
  n("And here's the real railway.", "而这是真正的铁路。", 3.0),
  n("They measured both. The length of all the lines together: about the same. | How direct the journeys are: the same.", "他们把两者都量了一遍。线路总长：差不多。 | 路线有多直接：一样。", 1.2),
  n("What happens if one line breaks? There the railway was better. | Four breaks in a hundred would cut somebody off. With the slime, fourteen.", "如果断了一条线呢？这一点，铁路更强。 | 一百次断线里，铁路有四次会让某地断联。黏菌是十四次。", 1.4),
  n("Still. One cell, one day, against generations of engineers. | It's a genius!", "话虽如此。一个细胞，一天时间，对阵几代工程师。 | 真是个天才！", 1.4),
  n("No.", "不是。", 1.2, take=1)], .3),
 ('not', .6, [
  n("It didn't know about trains. It didn't choose the towns: somebody put them there. | It never had to buy land, or win a vote.", "它不知道什么是火车。城镇也不是它选的，是别人摆好的。 | 它不必买地，也不必争取选票。", 1.2),
  n("It isn't always this good, either. Every dish came out a little different. | And it would have done all of it for breadcrumbs.", "它也不是每次都这么好。每个培养皿的结果都不太一样。 | 而且，换成面包屑，它也照做不误。", 1.4),
  n("What's true is smaller, and I think it's better. | A good network can grow without anybody who sees the whole of it.", "真相没那么惊人，但我觉得更有意思。 | 一张好的网络，可以在没有谁看见全局的情况下长出来。", 2.2),
  n("So people have turned slime moulds into formulas, and left out the slime. | One was tried on road maps. Another has traced the threads of gas between the galaxies.", "于是，人们把黏菌写成了公式，省去了黏液。 | 有一个用在公路图上，另一个描出了星系之间的气体细丝。", 2.0)], .3),
 ('cut', .8, [
  n("Now I'm allowed to touch it. Once.", "现在，我可以碰它了。只许一次。", 2.6),
  n("Sorry.", "对不起。", 2.0, take=1),
  n("It doesn't know that it's been cut. | Here, a little less is flowing. There, a little more. That's all the news it ever gets.", "它不知道自己被切断了。 | 这里流得少了一点，那里流得多了一点。它能得到的消息，仅此而已。", 2.6),
  n("This video was created by Uio and Claude Code. Thanks for watching.", "本片由 Uio 和 Claude Code 制作。感谢观看。", 2.6),
  n("And while I was saying that, it's found another way.", "而就在我说这句话的时候，它已经找到了另一条路。", 1.6),
  n("Brilliant.", "太聪明了。", 2.2, take=1),
  n("I'm leaving it at that.", "这次，我就不改口了。", 4.0)], .8),
]
