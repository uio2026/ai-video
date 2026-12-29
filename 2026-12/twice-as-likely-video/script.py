"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
import os
NAME, TITLE = 'Twice-as-Likely', 'Twice as Likely · 风险翻倍'
WORKERS, CRF = int(os.environ.get('WORKERS', 2)), 23
STEPS = {'assets': ['assets.py'], 'rice': ['rice.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': 'Yoo-ee-oh', '1995': 'nineteen ninety-five', '1998': 'nineteen ninety-eight'}
VOICE = ("A woman of about forty-five with a clear, smooth, confident alto voice and natural standard English. She read the evening news for twenty years and has given it up. Quick, exact, dry, with a raised eyebrow in the voice and real warmth underneath. Relaxed, close to the microphone, speaking to one person. Never like an advertisement, never sing-song.",
         "I used to read this sort of thing out loud every evening, with a straight face and very good hair. Then one day I sat down, and I counted. It took four minutes.", 185)
EXTRA = {}
ECHO = {}
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('cold', 1.2, [
  n("“This doubles your risk.”", "“这会让你的风险翻倍。”", 1.5),
  n("That's how a newspaper would say it. | Now the same thing again, as it is.", "报纸会这么说。 | 现在，把同一件事照实再说一遍。", 2.6),
  n("Here are seven thousand grains of rice. | Every one of them is a person. And here's your risk.", "这里有七千粒米。 | 每一粒都是一个人。这，就是你的风险。", 2.4),
  n("Have you found it?", "找到了吗？", 4.2),
  n("Good. Now it's doubled.", "很好。现在，它翻倍了。", 3.4)], .3),
 ('title', 5.6, [], .3),
 ('pill', .7, [
  n("October 1995. All over Britain, doctors get an urgent letter. | The newer kinds of contraceptive pill double the risk of a dangerous blood clot.", "1995年10月，全英国的医生都收到一封紧急通知。 | 几种新型避孕药，会让危险血栓的风险翻倍。", 1.0),
  n("What the studies had found was this. | Of seven thousand women on the older pills, about one had a clot. | On the newer ones, about two.", "研究的发现，其实是这样的。 | 服用旧型避孕药的七千名女性里，大约一人出现血栓。 | 服用新型的，大约两人。", 1.6),
  n("So the headline was true. | Nobody had lied. Nobody had said “out of how many”, either.", "所以，标题说的是真话。 | 没人撒谎。也没人提一句：“是多少人里的？”", 1.4),
  n("Many women heard “double”, and stopped taking it.", "很多女性听到“翻倍”，就停了药。", 1.6)], .3),
 ('cost', 1.4, [
  n("In the year that followed, there were an estimated thirteen thousand | additional abortions in England and Wales.", "据估计，在随后的一年里，英格兰和威尔士 | 多出了一万三千例人工流产。", 1.8),
  n("That's nearly twice as many as there are grains on this table.", "差不多是这张桌上米粒数的两倍。", 2.0),
  n("And pregnancy carries a higher risk of blood clots than those pills did.", "而怀孕带来的血栓风险，比那些药还要高。", 2.6)], .5),
 ('names', .7, [
  n("You see, every change like this has two names. | One is for shouting: a hundred percent more. | One is for counting: one more, in seven thousand.", "你看，这样的变化，都有两个名字。 | 一个用来喊：增加百分之一百。 | 一个用来数：七千人里，多了一个。", 1.2),
  n("Both are correct. Which one you get to hear | depends on what somebody would like you to feel.", "两个都对。你听到的是哪一个， | 要看别人希望你有什么感觉。", 1.4),
  n("In 1998, an American guide to a drug against breast cancer | said that women who took it had 49 percent fewer cases. That's the shouting name.", "1998年，美国有一份预防乳腺癌药物的指南， | 说服药的女性病例少了百分之四十九。这是用来喊的名字。", 1.0),
  n("It also said that cancer of the womb went up: | thirty in ten thousand, instead of eight. That's the counting name.", "它也说，子宫癌变多了： | 一万人里三十例，而不是八例。这是用来数的名字。", 1.2),
  n("The good news, big. The bad news, small. | So let's put both of them in rice.", "好消息，说得大。坏消息，说得小。 | 那我们就把两样都换成米粒。", 1.0),
  n("A thousand women at high risk, five years. | Breast cancer: thirty-three without the drug, seventeen with it. | Cancer of the womb: five without it, eleven with it.", "一千名高风险女性，五年时间。 | 乳腺癌：不服药三十三例，服药十七例。 | 子宫癌：不服药五例，服药十一例。", 1.4),
  n("Sixteen fewer, and six more. | Now you can think about it.", "少了十六例，多了六例。 | 现在，你可以好好想一想了。", 1.6)], .3),
 ('sausage', 1.0, [
  n("Let's practise. I read like a newspaper, and you ask the question. | Ready?", "来练习一下。我像报纸那样念，你来提问。 | 准备好了吗？", .8),
  n("“Sausage panic! Bowel cancer up by eighteen percent!”", "“香肠恐慌！肠癌风险上升百分之十八！”", 1.8),
  n("Out of how many?", "是多少人里的？", 1.0),
  n("Ah.", "啊。", 1.6, take=1),
  n("Of a thousand people who eat hardly any processed meat, | about fifty-six get bowel cancer at some time in their lives. | Of a thousand who eat the most, about sixty-six.", "一千个几乎不吃加工肉的人里， | 一生中大约有五十六人会得肠癌。 | 一千个吃得最多的人里，大约六十六人。", 1.4),
  n("Ten more. That's worth knowing. | It isn't worth running away from a barbecue.", "多了十个。这值得知道。 | 倒也不必一见烤架就跑。", 1.6)], .3),
 ('lottery', .9, [
  n("“Double your chances of winning the lottery!”", "“让你的中奖机会翻倍！”", 1.4),
  n("That's easy. Buy two tickets.", "这很简单。买两张彩票。", 1.2),
  n("Out of how many? In Britain, forty-five million. | That would be about nine hundred kilos of rice.", "是多少里的？在英国，四千五百万。 | 换成米粒，大约九百公斤。", 1.4),
  n("Good luck.", "祝你好运。", 1.8, take=1)], .3),
 ('smoke', .9, [
  n("“Lung cancer: more than twenty times the risk for smokers!”", "“肺癌：吸烟者风险超过二十倍！”", 1.4),
  n("You know what to say.", "你知道该怎么问。", 1.8),
  n("Of a thousand men who've never smoked, | about six get lung cancer before they're seventy-five.", "一千个从不吸烟的男性里， | 大约六人会在七十五岁前得肺癌。", 1.4),
  n("Of a thousand who go on smoking, about a hundred and forty.", "一千个一直吸烟的人里，大约一百四十人。", 4.6),
  n("Sometimes the shouting is right.", "有时候，喊得对。", 1.2),
  n("The question isn't there to calm you down. | It's there to tell you when to be calm.", "这个问题不是用来安慰你的。 | 它是要告诉你，什么时候可以安心。", 1.8)], .3),
 ('sieve', .8, [
  n("Now a harder one. A thousand women, and ten of them have breast cancer. | There's a test. It finds nine out of ten.", "来个难一点的。一千名女性，其中十人患有乳腺癌。 | 有一种检查，十个病人里能查出九个。", 1.0),
  n("And of those who are healthy, it wrongly picks out nine in a hundred.", "而健康的人，每一百个里，它会误报九个。", 1.0),
  n("Your test is positive. How likely is it that you're ill?", "你的结果是阳性。你真的患病的可能有多大？", 3.6),
  n("In 2007, a hundred and sixty gynaecologists were asked. | Most of them said eighty or ninety percent.", "2007年，有人拿这个问题问了一百六十位妇科医生。 | 大多数人回答：百分之八十或九十。", 1.4),
  n("Let's use a sieve.", "我们用筛子来看。", 4.8),
  n("This is everybody with a positive test. | Nine of them are ill. Eighty-nine are not.", "留下来的，都是检查呈阳性的人。 | 九个有病，八十九个没有。", 2.0),
  n("So it's about one in ten. | One doctor in five had found the best answer.", "所以，大约是十分之一。 | 五位医生里，只有一位选对了。", 1.4),
  n("They weren't stupid. They'd been given percentages. | Once they'd learned to count people instead, 87 percent of them got it.", "他们并不笨，只是手里拿到的是百分比。 | 学会改为数人头之后，百分之八十七的人答对了。", 1.4),
  n("Real tests differ. But a positive one is mostly a reason to look again. | And one of the ten slipped through. A sieve is only a sieve.", "真实的检查各不相同。但阳性，多半只说明该再查一次。 | 十个病人里，还漏掉了一个。筛子终究只是筛子。", 1.8)], .4),
 ('keep', 1.0, [
  n("So keep one question. Out of how many? | Ask it when they frighten you, and ask it when they sell you something.", "所以，记住一个问题：是多少人里的？ | 有人吓唬你时，问一句；有人向你推销时，也问一句。", 1.6),
  n("Ask it before you stop taking a medicine, too. | And ask somebody who has seen more than your headlines.", "停药之前，也要问一句。 | 而且要去问一个看过病历、不只看过标题的人。", 1.6),
  n("And don't forget this one. Small isn't the same as nothing. | For the red grain, it was a hundred percent.", "还有，别忘了这一粒。很小，不等于没有。 | 对这粒红米来说，那就是百分之一百。", 3.0)], .4),
 ('end', 2.6, [
  n("“This doubles your risk.”", "“这会让你的风险翻倍。”", 4.4),
  n("You were quicker than I was.", "你比我还快。", 1.6),
  n("This video was created by Uio and Claude Code. Thanks for watching. | Now, if you'll excuse me, all this rice has made me hungry.", "本片由 Uio 和 Claude Code 制作。感谢观看。 | 失陪了，看了这么多米，我都饿了。", 1.3),
  n("I'm having sausages.", "我要去吃香肠了。", 2.4)], .8),
]
