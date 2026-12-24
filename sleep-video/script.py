"""The narration, English and Chinese, and the settings of the film. The night manager whispers; the staff don't.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is (English, Chinese, pause after in seconds, options);
" | " marks the caption breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
NAME, TITLE, LANG = 'While-You-Were-Out', 'While You Were Out', 'en'
VOICE, SPEED = 'af_nicole', 1.12
CAPTIONS = dict(en=('Jost', 460, 39, 978, 'f6ead2'), zh=('NotoSansSC', 420, 31, 1029, 'f0b8b0'), shade=.7)
WORKERS, CRF = 2, 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'1994': 'nineteen ninety-four', '2013': 'twenty thirteen', '2024': 'twenty twenty-four', '1964': 'nineteen sixty-four'}
def o(who, voice, speed=1., gain=1.): return dict(voice=voice, speed=speed, who=who, gain=gain)
LIFT, A, B, D = o('lift', 'bm_lewis', .95), o('a', 'am_eric', 1.04), o('b', 'am_puck', 1.04), o('d', 'bf_lily', .98)
SHOTS = [
 ('close', 4.2, [
  ("Good night, sir. | Mind the door.", "先生，晚安。 | 小心门。", 2.4),
  ("He thinks the shop is closed now. | He has always thought so.", "他以为，商店现在关门了。 | 他一直都这么以为。", 1.6)], .4),
 ('title', 6.0, [], 0.),
 ('lift', 1.0, [
  ("Going down.", "下行。", .5, LIFT),
  ("Every night the lift makes the same round. | First, drowsing. Then light sleep, where he spends about half the night.", "电梯每天夜里都走同样的路线。 | 先是打盹，再是浅睡，他有将近半夜都待在这里。", .5),
  ("And then the deepest floor.", "然后，是最深的一层。", 1.4),
  ("From there it comes up again, almost to the street, | and stops at a floor that isn't on the board.", "从那里，它又升上来，几乎到了街面， | 却停在一层楼，指示牌上没有。", .5),
  ("Dreams. Mind the step.", "梦境到了。小心脚下。", .8, LIFT),
  ("Once round takes about an hour and a half. | Four or five times a night. | Early on, it lingers at the bottom. Towards morning, up here.", "走一圈，大约一个半小时。 | 一夜四五圈。 | 前半夜，它多停在底层。快到早晨，就多停在这儿。", 1.0)], .3),
 ('records', 1.0, [
  ("At the bottom, the whole building hums one slow note.", "在最底下，整座楼一起哼着一个缓慢的音。", 1.6),
  ("This is Records. | They're playing the day over again.", "这里是档案室。 | 他们正在把白天重放一遍。", .7),
  ("In 1994, two researchers listened to the brain cells of sleeping rats. | Cells that had worked together in the maze that day | were working together again.", "1994年，两位研究者监听了熟睡大鼠的脑细胞。 | 白天在迷宫里一起工作过的细胞， | 又在一起工作了。", .6),
  ("It seems to be how a day becomes a memory. | Some of it. The rest goes in the bin. | Which is also a service.", "一天，好像就是这样变成记忆的。 | 其中一部分。其余的，进了废纸篓。 | 这也是一项服务。", 1.1)], .3),
 ('cleaners', .8, [
  ("Everybody knows the cleaning's done at night.", "谁都知道，打扫是夜里做的。", .3, A),
  ("Says who?", "谁说的？", .3, B),
  ("Rochester, 2013. The brain rinses itself while you sleep. | They saw it. In mice.", "罗切斯特，2013年。人一睡着，大脑就自己冲洗。 | 他们看见了。在小鼠身上。", .3, A),
  ("London, 2024. It rinses slower when you sleep. | They saw it too. Also mice.", "伦敦，2024年。睡着了，反而冲得更慢。 | 他们也看见了。也是小鼠。", .3, B),
  ("They held the mop wrong.", "他们拖把拿反了。", .3, A),
  ("That's what they say about you.", "人家也这么说你。", .7, B),
  ("They've been at it for years. | Nobody knows yet.", "他们吵了好多年。 | 现在还没有人知道。", 1.0)], .3),
 ('window', 1.0, [
  ("On the dream floor, the power to the arms and legs is switched off. | It's safer.", "在梦境这一层，胳膊和腿的电源是关掉的。 | 这样安全些。", 1.0),
  ("More feathers.", "再来点羽毛。", .8, D),
  ("This is the window dresser. | She uses whatever was left lying about today. | She never explains.", "这位是橱窗设计师。 | 今天有什么剩下的，她就用什么。 | 她从来不解释。", .6),
  ("The horse is your aunt. The train is made of soup. | You've come without your trousers.", "那匹马是你姨妈。火车是汤做的。 | 你出门没穿裤子。", .5, D),
  ("He'll understand.", "他会明白的。", .5, D),
  ("He won't.", "他不会。", 1.1)], .3),
 ('boy', .9, [
  ("At New Year 1964, a boy of seventeen kept the shop open | for eleven days and nights. It was for a school science fair.", "1964年新年，一个十七岁的男孩让商店一直开着， | 整整十一个昼夜。是为了学校的科学展。", .7),
  ("By the end, nobody was answering the telephone.", "到最后，电话已经没有人接了。", 1.2),
  ("Then he went to bed, and slept for more than fourteen hours. | Please don't try it. | The record book won't print it any more.", "然后他上床，睡了十四个多小时。 | 请不要试。 | 纪录大全也不再收了。", 1.0)], .3),
 ('dolphins', .9, [
  ("Next door, they can't close at all. | Dolphins have to come up to breathe. | So half the shop sleeps, and the other half minds the till.", "隔壁那家，根本不能关门。 | 海豚得浮上来呼吸。 | 所以半个店睡觉，另外半个店看着钱箱。", .8),
  ("Then they change over.", "然后，换班。", 2.0)], .3),
 ('why', .9, [
  ("And why does anybody close? | Eyes shut, lying down, with lions about?", "可是，为什么要关门呢？ | 闭着眼，躺着，附近还有狮子？", .7),
  ("There are a good many answers. | None of them has the last word. | It's on the manager's desk.", "答案有好几个。 | 哪一个都还不能一锤定音。 | 问题就放在经理的桌上。", 1.4)], .3),
 ('morning', .9, [
  ("Street level.", "到街面了。", .7, LIFT),
  ("Everybody out. | Put the feathers away. Not in that drawer.", "大家下班。 | 把羽毛收好。别放那个抽屉。", 1.6),
  ("Good morning, sir. | There was a message.", "先生，早上好。 | 您有一条留言。", 3.6),
  ("Never mind. | We'll call again.", "没关系。 | 我们会再打来的。", 2.2)], .4),
 ('credit', 6.4, [], 0.),
]
