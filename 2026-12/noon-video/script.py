"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
import os
NAME, TITLE = 'The-Sun-Would-Like-a-Word', 'The Sun Would Like a Word · 太阳有话要说'
WORKERS, CRF = int(os.environ.get('WORKERS', 2)), 18
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'1582': 'fifteen eighty-two', '1700': 'seventeen hundred', '1800': 'eighteen hundred', '1900': 'nineteen hundred', '2000': 'two thousand', '2100': 'twenty-one hundred', '1712': 'seventeen twelve', '1752': 'seventeen fifty-two',
       '1918': 'nineteen eighteen', '1655': 'sixteen fifty-five', 'Lilio': 'Leelyo', 'Luigi': 'Loo-ee-jee', 'Ávila': 'Ah-vee-la', 'Cassini': 'Casseeny', 'Uio': 'Yoo-ee-oh'}
VOICE = ("A woman of about sixty with a low, rich, warm voice and natural standard British English. She speaks like a great stage actress in private: unhurried, dignified, very dry, slightly offended and quite amused by it. Clear, close, intimate, never shouting, never sing-song.",
         "I am not in the habit of complaining. I get up, I do my work, and I go down again. But there is one small matter, and I think that I have waited long enough.", 170)
EXTRA = {}
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('cold', 3.4, [
  n("This is a church in Bologna. There's a hole in the roof. | They put it there on purpose.", "这是博洛尼亚的一座教堂。屋顶上有个洞。 | 是故意开的。", .9),
  n("Every day, around noon, weather permitting, I come in.", "每天中午前后，天气允许的话，我会进来。", 1.0),
  n("Good afternoon. I'm the Sun. | Well. This much of me.", "下午好。我是太阳。 | 嗯，这么大一块的太阳。", .9),
  n("I'd like to say a few words about the calendar. | Nobody has asked me to. It's a complaint.", "关于历法，我想说几句。 | 没有人请我说。这是投诉。", .8)], .3),
 ('title', 5.2, [
  n("In 1582, people looked at their calendars, and then at me, | and decided that one of us was ten days wrong.", "1582年，人们看了看日历，又看了看我， | 认定我们俩当中，有一个错了十天。", .8),
  n("I'd like to show you how that happened. | All you need is a floor.", "我想让你看看，这是怎么回事。 | 只需要一块地板。", .6)], .3),
 ('line', 1.0, [
  n("The hole is as wide as a coin, and twenty-seven metres up. | On the floor there's a strip of brass that runs due north.", "洞口像硬币那么大，离地二十七米。 | 地上嵌着一条黄铜，指向正北。", .6),
  n("Once a day I cross it. That takes about two minutes, | and in the middle of it, it's noon. Not by the clock. Really noon.", "每天一次，我从它上面走过。大约两分钟， | 走到正中间，就是正午。不是钟上的正午，是真的正午。", .8),
  n("The man who looks after the church likes a warm chair. | He moves it a little every day. He's the best astronomer in the building.", "看守教堂的人，喜欢坐暖和的椅子。 | 他每天把椅子挪一点点。整座楼里，数他最懂天文。", .9)], .2),
 ('year', .8, [
  n("In June I stand high, and I land here, | ten metres from the point below the hole.", "六月里我站得高，落在这里， | 离洞口正下方十米。", .6),
  n("In December I'm low, and I land all the way down there, by the door. | Sixty-seven metres.", "十二月我站得低，就一直落到那头，快到大门口了。 | 六十七米。", .7),
  n("Down the church, and back up the church. | That's a year. The rest is paperwork.", "沿着教堂走过去，再沿着教堂走回来。 | 这就是一年。其余的，都是文书工作。", .9)], .2),
 ('count', .8, [
  n("But how long is it, exactly? | In spring there's a day when light and dark are equal. On that day, I land on this mark.", "可是，一年到底有多长？ | 春天里有一天，昼夜一样长。那一天，我落在这个记号上。", .6),
  n("Now count the noons until I'm back. | Three hundred and sixty-three. Sixty-four. Sixty-five. | And I'm not there yet. I'm nine centimetres short.", "现在来数正午，数到我回来为止。 | 三百六十三。六十四。六十五。 | 我还没到。差九厘米。", .7),
  n("A year later, eighteen. Then twenty-seven. After four years I'm thirty-five centimetres short, | and that is one day's walk. So put in one extra day.", "再过一年，差十八。然后是二十七。四年之后，差三十五厘米， | 正好是我一天走的路。那就多加一天。", .7),
  n("Julius Caesar did exactly that. Every fourth year, a day more. | It was a very good idea. It was very nearly right.", "尤利乌斯·凯撒就是这么办的：每四年，多一天。 | 主意非常好。差一点点就对了。", .9)], .2),
 ('mm', .6, [
  n("Come closer. | Even with the extra day, I'm not quite on my mark. I'm past it. On average, by three millimetres a year.", "靠近一点。 | 就算加了那一天，我也没有正好落在记号上。我过了头。平均每年，三毫米。", .7),
  n("A year isn't three hundred and sixty-five days and six hours. It's eleven minutes less. | And eleven minutes, on this floor, is three millimetres.", "一年并不是三百六十五天零六小时，而是比这少十一分钟。 | 十一分钟，在这块地板上，就是三毫米。", .7),
  n("Who would make a fuss about three millimetres?", "谁会为三毫米小题大做呢？", 1.0),
  n("After a hundred years, it's the length of a shoe. | After four hundred, a good long step. | After twelve and a half centuries, three and a half metres.", "一百年后，是一只鞋那么长。 | 四百年后，是大大的一步。 | 过了十二个半世纪，是三米半。", .9)], .3),
 ('ten', .8, [
  n("It would have been nobody's business, except for Easter. | Easter hangs on the beginning of spring, and the Church had written that down as the twenty-first of March.", "本来这不关谁的事，除了复活节。 | 复活节取决于春天哪天开始，而教会早就写定了：三月二十一日。", .6),
  n("But by 1582, I was on my mark on the eleventh. | On the twenty-first, I was already ten steps up the church.", "可是到了1582年，我十一日就已经踩在记号上了。 | 到二十一日，我早往前走了十步。", .7),
  n("The repair was the work of a doctor from the south of Italy, Luigi Lilio. | He died before anybody could thank him. It has two parts.", "修补的办法，出自意大利南部的一位医生，路易吉·利利奥。 | 还没等到有人谢他，他就去世了。办法分两步。", .6),
  n("Part one: throw away ten days. | In Rome, people went to bed on Thursday the fourth of October, and got up on Friday the fifteenth.", "第一步：扔掉十天。 | 罗马的人们，十月四日星期四上床睡觉，起床时是十五日，星期五。", .9),
  n("That night, in Spain, Teresa of Ávila died. | On the fourth, or on the fifteenth. It was the same night.", "就在那天夜里，阿维拉的特蕾莎在西班牙去世。 | 是四日，也可能是十五日。那是同一个夜晚。", 1.3)], .3),
 ('rule', .6, [
  n("Part two: in every four hundred years, leave out three of the extra days. | 1700, 1800 and 1900 had no twenty-ninth of February. 2000 had one. 2100 won't.", "第二步：每四百年里，少加三天。 | 1700、1800和1900年都没有二月二十九日。2000年有。2100年不会有。", .7),
  n("That leaves you twenty-seven seconds out, every year. On this floor, a tenth of a millimetre. | It'll be a whole day in about three thousand years. I can live with that.", "这样一来，你们每年只差二十七秒。在这块地板上，是十分之一毫米。 | 大约三千年才差出一整天。这我可以接受。", .9)], .2),
 ('world', .6, [
  n("But the idea came with the name of a pope on it. | So for a long time, half of Europe would rather disagree with me than agree with him.", "可是，这个主意上签的是一位教皇的名字。 | 所以很长一段时间里，半个欧洲宁可跟我作对，也不肯跟他一致。", .7),
  n("Sweden wanted to do it slowly, lost count during a war, and gave up. | To get back in step, it had a thirtieth of February, in 1712. I was there. It was a Friday.", "瑞典想慢慢来，结果打着仗就数乱了，只好放弃。 | 为了重新对齐，1712年的瑞典有过一个二月三十日。我在场。那天星期五。", .8),
  n("Britain held out until 1752, and Russia until 1918, | which is why the October Revolution has its birthday in November.", "英国硬撑到1752年，俄国撑到1918年， | 所以十月革命的生日，在十一月。", .9)], .2),
 ('cassini', .8, [
  n("And was the repair right? In 1655 a young astronomer called Cassini offered to check. | This line is his. He's the reason for the hole in the roof.", "那么，修对了吗？1655年，一位叫卡西尼的年轻天文学家，提出来检查一下。 | 这条线就是他的。屋顶上有个洞，也是因为他。", .5),
  n("He told the city that it was for the calendar. And the calendar passed. | But he had another question, and Galileo's trial was only twenty-two years ago. So he asked it quietly.", "他对市里说，这是为了历法。历法也确实通过了检查。 | 但他还有另一个问题。伽利略受审，才过去二十二年。所以，他问得很小声。", .7),
  n("In winter I seem to hurry. In summer I take my time. | Do I really? Or does it only look like that, because in winter I'm nearer?", "冬天，我好像走得急。夏天，我好像慢悠悠的。 | 真是这样吗？还是因为冬天我离得近，才看起来这样？", .6),
  n("If it's only a trick of distance, then I have to look larger by as much as I look faster. | So he measured my light on this floor, summer and winter.", "如果只是远近造成的错觉，那我看起来快了多少，就该大了多少。 | 于是，他在这块地板上量我的光，量夏天的，也量冬天的。", .7),
  n("Faster: seven percent. Larger: only three. | So it wasn't a trick. Something really does speed up, just as Kepler had said.", "快了：百分之七。大了：只有百分之三。 | 所以不是错觉。真的有什么东西在加速，正如开普勒所说。", 1.0),
  n("Not me, by the way.", "顺便说一句，不是我。", 1.4)], .1),
 ('twist', .6, [
  n("I should have mentioned it earlier. | I haven't been walking up and down this church.", "我应该早点说的。 | 在这座教堂里走来走去的，不是我。", 1.0),
  n("I stay where I am. It's the floor that moves.", "我一直待在原地。动的是地板。", 1.6),
  n("You lean towards me, and you lean away, and you go round, | and you bring the church with you.", "是你们朝我倾过来，又朝外倾过去，还绕着我转， | 连教堂也一起带着。", .9),
  n("I have never been early. I have never been late. | I have never been anywhere.", "我从来没有早到过，也从来没有迟到过。 | 我哪儿也没去过。", 1.6)], .3),
 ('end', 1.0, [
  n("On the first of January, at about a quarter past twelve, | you'll carry this floor under my light again, and I'll be here. Sixty-five metres down.", "一月一日，大约十二点一刻， | 你们会再把这块地板送到我的光底下。我会在这里，六十五米处。", .8),
  n("It isn't the beginning of anything, as far as I can tell. It's a floor tile. | But if you've decided that it's a new year, then it is one.", "在我看来，它不是任何事情的开始。它就是一块地砖。 | 不过，既然你们决定这是新的一年，那就是新的一年。", .8),
  n("And in 2100, there's no twenty-ninth of February. Please tell somebody. | Somebody young. They'll have to remember.", "还有，2100年没有二月二十九日。请转告一个人。 | 一个年纪小的。得靠他记着。", .9),
  n("Happy New Year. The chair is warm.", "新年快乐。椅子是暖的。", 1.6),
  n("This video was created by Uio and Claude Code. | Thanks for watching. Weather permitting, I'll be back at noon.", "本片由 Uio 和 Claude Code 制作。 | 感谢观看。天气允许的话，正午见。", .6)], 4.5),
]
