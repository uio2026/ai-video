"""The narration, English and Chinese, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is (English, Chinese, pause after in seconds);
" | " marks the caption breaks and must match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
NAME, TITLE, LANG = 'One-Light-Day', 'One Light-Day', 'en'
VOICE, SPEED = 'af_aoede', .93
CAPTIONS = dict(en=('Jost', 480, 38, 975, 'fff3dc'), zh=('NotoSansSC', 460, 32, 1024, 'ffd98f'), shade=.75)      # typeface, weight, size, height on the screen, colour
WORKERS, CRF = 3, 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'groove': ['groove.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Titan': '[Titan](/tˈIʔn/)'}
SHOTS = [
 ('hook', 2.6, [
  ("Hello, Voyager.", "你好，旅行者。", 1.55),
  ("That was the Moon.", "刚才那个是月球。", 1.0),
  ("Nothing goes faster than our hello. | It should be there tomorrow, at about this time.", "没有什么能比我们这声问候走得更快。 | 明天大概这个时候，它就到了。", .9),
  ("So we have a few minutes.", "所以，我们有几分钟时间。", .5)], .5),
 ('title', 5.6, [], 0.),
 ('ship', .5, [
  ("I should say that the big dish we sent it from is imaginary. | The real ones are busy.", "得说明一下，发出问候的大天线是想象的。 | 真的那些都忙着呢。", 1.0),
  ("Voyager 1 left in September 1977, | for two planets, and about five years.", "旅行者1号1977年9月出发， | 计划去两颗行星，用五年左右。", .8),
  ("All its computers together have seventy kilobytes of memory. | A photo of your lunch needs fifty times that.", "它所有的计算机加起来，内存只有70KB。 | 你拍一张午饭，就要五十倍。", 1.0),
  ("It also carries a golden record, | for anybody out there who still has a record player.", "它还带着一张金唱片， | 送给外面哪位家里还有唱机的朋友。", .7),
  ("The instructions are on the cover.", "使用说明在封套上。", .7)], .3),
 ('planets', .5, [
  ("In 1979 it reached Jupiter, | and saw a volcano going off on one of the moons. | Nobody had ever seen that anywhere but here.", "1979年，它到了木星， | 看见一颗卫星上有火山正在喷发。 | 除了地球，谁也没在别处见过。", .9),
  ("In 1980, Saturn. | It went in close to look at the moon Titan, | and that threw it up, and out, and away from all the others.", "1980年，土星。 | 它凑近去看土卫六， | 结果被甩了出去，向上，向外，远离所有行星。", .8),
  ("That was the job. It was done. | Nobody told it to stop.", "任务就是这些，做完了。 | 没有人叫它停下。", 1.0)], .3),
 ('dot', .5, [
  ("In February 1990 it turned round, and took a picture of home. | We're in it. All of us. In about a tenth of a pixel.", "1990年2月，它回过头，给家里拍了一张照片。 | 我们都在里面，所有人，大约占十分之一个像素。", 1.3),
  ("Then its cameras were switched off, to save power. | It hasn't seen anything since.", "然后，为了省电，相机关掉了。 | 从那以后，它什么也没看见过。", 1.2)], .3),
 ('edge', .4, [
  ("The Sun blows a bubble around itself, far beyond the planets. | In 2012, Voyager came out on the other side.", "太阳在自己周围吹了一个泡泡，比所有行星都远得多。 | 2012年，旅行者从另一边出来了。", .8),
  ("The gas out there is thinner than any vacuum we can make, | but it rings, like a glass. Inside, low. | Outside, high. That's how we found out.", "那里的气体，比我们造得出的任何真空都稀薄， | 可它会响，像玻璃杯。里面，音低。 | 外面，音高。我们就是这样知道的。", 1.3)], .3),
 ('line', .4, [
  ("Every day, it went another million and a half kilometres. | And on the eighteenth of November 2026, it crossed a line: | one light-day from home.", "每一天，它又走一百五十万公里。 | 2026年11月18日，它越过了一条线： | 离家一光日。", .9),
  ("If the Moon were one step from your door, | Voyager would be further than a marathon.", "如果月球离你家门口只有一步， | 旅行者就比一个马拉松还远。", 1.0),
  ("The line isn't marked. Voyager didn't notice. | And it couldn't have told us. | Four days before, it had stopped making sense.", "那条线没有标记，旅行者也没察觉。 | 它也没法告诉我们。 | 四天前，它就说不出话来了。", .6)], .2),
 ('tone', .4, [
  ("This was all that came.", "传来的只有这个。", 3.0),
  ("It's called the carrier: the note that the news is written on. | There was no news.", "这叫载波，平时消息就写在这个音上。 | 现在，没有消息。", 1.6),
  ("It's as if somebody rings you up, | and is there, and doesn't say a word.", "就像有人打来电话， | 人在，却一个字也不说。", 1.2),
  ("But it was there. | And it was still pointing straight at us.", "可它还在。 | 而且，仍然正对着我们。", 1.8)], .3),
 ('repair', .4, [
  ("So how do you mend something that far away? | A question takes a day to get there. The answer takes another. | Then you find out whether it was a good question.", "那么远的东西，怎么修？ | 一个问题，要走一天。回答，又是一天。 | 然后你才知道，问题问得对不对。", 1.0),
  ("Somebody went through the old papers. | In 1981, the same ship had done much the same thing, | and the people who mended it had written down how.", "有人去翻了旧档案。 | 1981年，同一艘飞船出过差不多的毛病， | 当年修好它的人，把办法写了下来。", .9),
  ("A list of settings had got muddled. | So they sent the right ones, and went home, | and waited, and came back, and waited.", "有一串设置乱掉了。 | 于是他们把正确的发过去，回家， | 等着，回来，再等着。", 1.6)], .2),
 ('speaks', .3, [
  ("On the eighth of December, the note began to talk.", "12月8日，那个音开始说话了。", 3.2),
  ("Temperatures. Voltages. How it was feeling. | And by the nineteenth, it was doing science again, | in a place where only it and its twin have ever been.", "温度，电压，身体怎么样。 | 到了19日，它又在做科学了， | 那个地方，只有它和它的孪生兄弟到过。", 1.2)], .3),
 ('care', .4, [
  ("It loses about four watts a year. | So the engineers go round and switch things off, one by one, | in an order they agreed on years ago.", "它每年少掉大约四瓦。 | 工程师就一样一样地关掉设备， | 顺序是多年前就商量好的。", .9),
  ("Its voice is about as strong as the bulb in a fridge. | One day we won't hear it any more. | It'll still be going.", "它的声音，大约只有冰箱灯泡那么强。 | 总有一天，我们会听不见它。 | 它还会继续走。", 1.5)], .3),
 ('hello', .5, [
  ("And our hello? | It's been going at the speed of light, without a break, since we said it. | It isn't even as far away as the Sun.", "那我们的问候呢？ | 从说出口起，它就以光速赶路，一刻没停。 | 可它连太阳那么远，都还没走到。", 1.3),
  ("Voyager gets it tomorrow. | If there's an answer, it'll be here the day after, at about this time.", "旅行者明天收到。 | 如果有回音，后天大概这个时候到。", 1.1),
  ("We'll leave the light on.", "我们给它留着灯。", 1.6)], .3),
 ('credit', 7.5, [], 0.),
]
