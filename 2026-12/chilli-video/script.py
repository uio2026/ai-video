"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
import os
NAME, TITLE = 'Nobody-Is-on-Fire', 'Nobody Is on Fire · 没有人着火'
WORKERS, CRF = int(os.environ.get('WORKERS', 3)), 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'things': ['things.py'], 'heat': ['heat.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': 'Yoo-ee-oh', '1997': 'nineteen ninety-seven', '2019': 'twenty nineteen', '2021': 'twenty twenty-one', 'capsaicin': 'cap-say-uh-sin'}
VOICE = ("A man of about forty with a calm, clear, light baritone and natural standard English. He operates a scientific camera and reports exactly what it shows, no more and no less. Even, precise, very composed, with dry humour underneath and a hint of pride in the instrument. Close to the microphone, speaking to one person. Never dramatic, never like an advertisement.",
         "The instrument shows what is there, and I read it out. That is the whole of my job. If somebody is excited, it is usually somebody else.", 115)
EXTRA = {}
ECHO = {}
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('cold', 1.4, [
  n("This is a heat camera. It can't see colours. | It only sees how warm things are.", "这是一台热像仪。它看不见颜色， | 只看得见东西有多热。", .8),
  n("The tea is almost white. That's seventy degrees. | The hand is orange. The table is blue, like the room.", "茶几乎是白色的，那是七十度。 | 手是橙色的。桌子是蓝色的，和房间一样凉。", 1.0),
  n("And this is the hottest thing on the table.", "而这个，是桌上最“火辣”的东西。", 6.2),
  n("Somebody's mouth is on fire. | The camera can't find it.", "有人的嘴里着火了。 | 热像仪却找不到火在哪儿。", 1.6)], .3),
 ('title', 5.2, [], .3),
 ('gate', .8, [
  n("Let's go in. A tongue, thirty-six degrees. | In its nerve endings sit gates, far too small for any camera. | So from here on, it's a drawing.", "我们进去看看。舌头，三十六度。 | 它的神经末梢上有许多小门，小到什么相机都拍不到。 | 所以从这里起，是画出来的。", .8),
  n("As long as things are pleasant, this gate stays shut. | At about forty-three degrees, it opens.", "只要温度舒服，这扇门就关着。 | 到了大约四十三度，它就会打开。", .8),
  n("And the nerve reports: hot. Let go.", "神经随即报告：烫！快松开！", 1.0),
  n("It's a very good gate. It has saved you from a great deal of soup.", "这扇门好得很。它从许多碗热汤里救过你。", 1.6),
  n("Now the chilli. It brings a molecule called capsaicin, | which fits into the same gate, and opens it. At thirty-six degrees.", "现在轮到辣椒。它带来一种分子，叫辣椒素， | 正好能卡进这扇门，把它打开。就在三十六度。", 1.0),
  n("And the nerve sends the only report that it has. | Hot. Let go.", "神经发出的，是它唯一会发的那份报告。 | 烫！快松开！", 1.2),
  n("So the alarm is real, and so is the pain. | Only the fire is missing.", "所以，警报是真的，疼也是真的。 | 只是没有火。", 1.6)], .3),
 ('found', .8, [
  n("For a long time, nobody could find that gate. | In 1997, a laboratory in San Francisco took thousands of genes from nerve cells, | and tried them out in cells that don't mind chilli at all.", "很长时间里，谁也找不到这扇门。 | 1997年，旧金山的一间实验室从神经细胞里取出成千上万个基因， | 放进对辣椒毫无反应的细胞里，逐一试验。", 1.0),
  n("Nothing. Nothing. Nothing.", "没反应。没反应。没反应。", 1.2),
  n("And then one of them lit up. | They warmed the dish, and it lit up again. One gate, for both.", "然后，有一个亮了。 | 他们把培养皿加热，它又亮了。同一扇门，管着两件事。", .9),
  n("That was worth half a Nobel Prize, in 2021. | The other half was for touch.", "2021年，这项发现得了半个诺贝尔奖。 | 另外半个，颁给了触觉。", 1.6)], .3),
 ('bird', 1.0, [
  n("This is a bird. It's having lunch.", "这是一只鸟。它在吃午饭。", 3.0),
  n("A bird has that gate as well, and it opens for heat. | But capsaicin leaves it cold.", "鸟也有这扇门，遇热也会开。 | 可辣椒素对它不起作用。", 1.2),
  n("That suits the plant. Birds drop the seeds whole, somewhere else. | Seeds that had been eaten by desert mice didn't come up at all.", "这正合辣椒的意。鸟会把种子完整地带到别处。 | 而被沙漠老鼠吃过的种子，一粒也没有发芽。", 1.2),
  n("So you could say that the fire is a sign on the door. | Birds only.", "可以说，这把“火”就是门上的一块牌子： | 仅限鸟类。", 1.6)], .3),
 ('mould', .9, [
  n("Or was it meant for somebody else? | In Bolivia there's a wild chilli. Some of its plants are hot, and some are mild.", "又或者，它针对的另有其人？ | 玻利维亚有一种野生辣椒，有的植株辣，有的不辣。", .9),
  n("Where more insects pierce the fruit, more mould gets in, | and more of the plants are hot. The capsaicin protects the seeds.", "哪里刺破果皮的虫子多，钻进去的霉菌就多， | 辣的植株也就多。辣椒素保护着种子。", 1.2),
  n("So perhaps this war was never about us. | We just walked into it, with our mouths open.", "所以，这场仗也许根本与我们无关。 | 我们只是张着嘴，闯了进去。", 1.8)], .3),
 ('help', .8, [
  n("You'll be wanting some help now. | In 2019, seventy-two people swallowed burning tomato juice, for science, | and then tried seven drinks against it.", "你现在大概需要帮忙。 | 2019年，七十二个人为了科学，喝下辣得烧嘴的番茄汁， | 再用七种饮料来解辣。", 1.0),
  n("Everything helped a little. Even water.", "什么都有点用。连水也有。", 1.0),
  n("What helped most was milk. Skimmed or whole, it didn't matter. | And a sweet cherry drink did just as well.", "最管用的是牛奶。脱脂还是全脂，都一样。 | 一种很甜的樱桃饮料，效果也差不多。", 1.0),
  n("Nobody is quite sure how they do it. | Bravery was not tested.", "它们究竟是怎么做到的，还没人说得准。 | 硬撑这一项，没有测试。", 1.8)], .3),
 ('mint', .8, [
  n("By the way, there's a gate for cold as well. | And mint has the key to that one.", "顺便说一句，还有一扇管冷的门。 | 薄荷，有那扇门的钥匙。", 1.0),
  n("The breath feels like ice. It's thirty-four degrees. | Nobody is freezing, either.", "呼出的气，感觉像冰，其实有三十四度。 | 也没有人挨冻。", 1.8)], .3),
 ('taste', .8, [
  n("I'm told that, for the sake of accuracy, I have to taste one myself.", "他们说，为了严谨，我得亲自尝一个。", 4.2),
  n("It's twenty-one degrees.", "它是二十一度。", 1.5),
  n("It is twenty-one degrees.", "它，是，二十一度。", 1.9),
  n("The instrument says that it's twenty-one degrees.", "仪器显示，它是二十一度。", 2.4)], .3),
 ('again', .7, [
  n("And here is the strangest animal of all. | It's told that there's a fire. It knows that there isn't. | And it orders another one.", "而最奇怪的动物，在这里。 | 有人告诉它着火了。它知道没有。 | 然后，它又点了一份。", 1.2),
  n("Psychologists have a name for that. Benign masochism. | You enjoy the alarm, because you know that it's false.", "心理学家给它起了个名字：良性自虐。 | 你享受那警报，正因为知道它是假的。", 1.6)], .3),
 ('face', .8, [
  n("But let's turn the camera round.", "不过，我们把镜头转过来。", 2.4),
  n("The nose is getting warmer. | That has been measured, with a camera like this one.", "鼻子正在变热。 | 这是有人用这样的热像仪测出来的。", 1.2),
  n("And the forehead has begun to sweat. | Sweat takes the heat away. You can see it: it's dark.", "额头也开始出汗了。 | 汗会带走热量。你看得见：那里是暗的。", 1.4),
  n("The body is putting out a fire that was never there. | With real water.", "身体正在扑灭一场从未发生的火。 | 用的是真的水。", 2.6)], .3),
 ('end', 1.8, [
  n("And that is your tea. | It's gone cold.", "而这，是你的茶。 | 已经凉了。", 1.8),
  n("So now there's nothing warm on this table at all. | Only something hot.", "现在，桌上已经没有一样热的东西了。 | 只剩下一样辣的。", 2.2),
  n("This video was created by Uio and Claude Code. Thanks for watching.", "本片由 Uio 和 Claude Code 制作。感谢观看。", 1.6),
  n("Could somebody pass me the milk?", "谁能把牛奶递给我？", 3.6)], .8),
]
