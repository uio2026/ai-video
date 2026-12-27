"""The narration, Chinese and English, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is (Chinese, English, pause after in seconds, options);
who = the voice, ch = the chapters that are quoted. " | " marks the caption breaks and must match in both languages.
What stands in “ ” is the novel's own text.
"""
NAME, TITLE, LANG = 'The-Back-of-the-Embroidery', '绣品的背面', 'zh'
CAPTIONS = dict(en=('NotoSerifSC', 600, 42, 976, 'fff6e2'), zh=('Alegreya', 520, 33, 1028, 'f6d9a2'), plate=('2c1712', .80))
WORKERS, CRF = 3, 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'《红楼梦》': '红楼梦', '《石头记》': '石头记'}
# name: (how the voice is described, the words of its first take, its pitch in hertz)
CAST = {
 'n': ('一位四十岁左右的中国女性，标准普通话，声音温润、沉静、清晰，像在灯下给人讲一本心爱的书，语速从容，带一点含蓄的笑意，不夸张。', '这本书，我从十几岁读到现在。每一回翻开，它都不太一样。您坐近一点，我慢慢讲。', 200),
 'l': ('一位七十多岁的中国乡下老太太，嗓门大，声音沙哑爽朗，说话快人快语，朴实风趣，带一点北方口音，见过世面不怯场。', '哎哟，我的老天爷！这么大的屋子，柱子上还贴着金呢！我们庄稼人哪里见过这个！', 215),
 'd': ('一位神秘的老道士，中国男性，声音苍老低沉，略带沙哑，语气郑重，一字一顿，像在警告别人。', '施主留步。贫道有一句话，你听也罢，不听也罢，只是将来不要后悔。', 110),
 't': ('一位十八九岁的中国大家闺秀，声音清亮、果断，压着怒气和悲伤，标准普通话，字字分明。', '你们今日抄的，是我的屋子。明日，就轮到别人来抄你们的了。', 235)}
def n(zh, en, pause=.7, ch=None): return zh, en, pause, dict(who='n', ch=ch)
def l(zh, en, pause=.7, ch=None): return zh, en, pause, dict(who='l', ch=ch)
SHOTS = [
 ('stone', 3.4, [
  n("很久以前，天破了一个洞。女娲炼石补天， | 炼了三万六千五百零一块，用了三万六千五百块。", "Long ago there was a hole in the sky. The goddess Nüwa melted stones to mend it: | she made thirty-six thousand five hundred and one, and used thirty-six thousand five hundred.", .7),
  n("“只单单剩了一块未用。”", "\"One alone was left over.\"", 1.2, 1),
  n("这块石头闲得慌，求人带它到人间去看看。 | 看见了什么，它后来都写在了自己身上。", "The stone was bored, and asked to be taken to see the world. | What it saw there, it later wrote upon itself.", 1.2)], .4),
 ('title', 6.4, [], 0.),
 ('two', 1.0, [
  n("这本书叫《红楼梦》，也叫《石头记》。 | 它像一幅双面绣。", "The book is called Dream of the Red Chamber, or The Story of the Stone. | It is like embroidery with two sides.", .7),
  n("正面，是一座园子：诗，螃蟹，菊花， | 还有一群聪明的女孩子。", "On the front is a garden: poems, crabs, chrysanthemums, | and a great many clever girls.", 1.0),
  n("背面，是线头：账本，欠债， | 还有做活的人。", "On the back are the loose ends: ledgers, debts, | and the people who do the work.", 1.2),
  n("大家都爱看正面。", "Everybody likes the front.", 1.1)], .4),
 ('three', 1.0, [
  n("贾家有个男孩，生下来嘴里就含着一块玉。就是那块石头。 | 他叫宝玉，最怕的，是读书做官。", "The Jia family has a boy who was born with a piece of jade in his mouth. It is our stone. | He is called Baoyu, and dreads nothing so much as a career.", .7),
  n("表妹黛玉没了母亲，来投靠外婆家。 | 她“步步留心，时时在意”，“惟恐被人耻笑了他去”。", "His cousin Daiyu has lost her mother and comes to live with them. | She \"watches her every step\", \"for fear of being laughed at\".", .7, 3),
  n("宝玉看了她一眼，说： | “这个妹妹我曾见过的。”", "Baoyu looks at her once and says: | \"I have met this cousin before.\"", 1.0, 3),
  n("还有一位宝钗，端庄，周全，戴着一把金锁。 | 三个人，没有哪一种安排，能让三个人都如愿。", "And there is Baochai, composed and kind, who wears a golden locket. | Three people, and no arrangement in which all three can have their wish.", 1.3)], .4),
 ('liu', 1.0, [
  n("有一天，乡下来了一位刘姥姥。 | 家里过不了冬，她来攀一门远亲。", "One day Granny Liu arrives from the country. | Her family won't get through the winter, and she has remembered a distant connection.", .7),
  n("管家的凤姐说：“这是二十两银子， | 暂且给这孩子做件冬衣罢。”", "Xifeng, who runs the house, says: \"Here are twenty taels. | Have a winter coat made for the child.\"", .6, 6),
  l("二十两！", "Twenty!", .7),
  n("够她一家，过一年。", "Her family can live on that for a year.", 1.1)], .4),
 ('crab', 1.0, [
  n("后来她又来了，背着自家地里的瓜菜，来道谢。 | 正赶上园子里吃螃蟹。她一看，就算起账来。", "She comes again, with vegetables from her own field, to say thank you. | The garden is having crabs. She takes one look, and does the sum.", .5),
  l("“这样螃蟹，今年就值五分一斤。十斤五钱，五五二两五，三五一十五， | 再搭上酒菜，一共倒有二十多两银子。阿弥陀佛！ | 这一顿的钱够我们庄家人过一年了。”", "\"Crabs like these are five fen a pound this year. Ten pounds, five qian; five fives, two taels five; three fives, fifteen; | with the wine and the dishes, that's more than twenty taels. Merciful Buddha! | One meal, and we farmers could live on it for a year.\"", .8, 39),
  n("大家都笑她。", "Everybody laughs at her.", .9),
  n("又请她吃一道茄子。 | 她吃不出那是茄子，问，怎么做的？", "They give her a dish of aubergine. | She can't tell that it is one, and asks how it's made.", .5),
  l("“我的佛祖！倒得十来只鸡来配他， | 怪道这个味儿！”", "\"Lord Buddha! Ten chickens or so, just to keep it company! | No wonder it tastes like that!\"", 1.4, 41)], .4),
 ('mirror', 1.0, [
  n("书里有一面镜子，两面都能照人。 | 送镜子来的道士，只交代了一句话。", "There is a mirror in the book, with two faces. | The priest who brings it has one instruction.", .7),
  ("“千万不可照正面，只照他的背面， | 要紧，要紧！”", "\"On no account look into the front. Look only into the back. | It matters! It matters!\"", 1.0, dict(who='d', ch=12)),
  n("那个人偏照了正面，死了。 | 有人说，这也是在教我们，怎么读这本书。", "The man looks into the front, and dies. | Some say it also tells us how to read the book.", 1.2)], .4),
 ('flowers', 1.2, [
  n("春天，花落了一地。黛玉不忍心让人踩， | 把花扫起来，埋了。", "In spring the blossoms fall. Daiyu can't bear to have them trodden on. | She sweeps them up, and buries them.", .9),
  n("“侬今葬花人笑痴， | 他年葬侬知是谁？”", "\"They laugh to see me bury flowers now. | Who will it be that buries me, one day?\"", 2.6, 27)], .4),
 ('back', 1.4, [
  n("现在，翻过来。", "And now, turn it over.", 1.4),
  n("丫头金钏儿，跟宝玉说了一句玩笑话，被赶了出去。 | 她投了井。", "Jinchuan, a maid, shares a joke with Baoyu, and is dismissed. | She throws herself into the well.", 1.7, None),
  n("后来有一夜，他们打着灯笼，抄了自己家的园子， | 一只箱子，一只箱子地翻。三小姐探春说：", "Then one night, by lantern light, they search their own garden, | chest by chest. Tanchun, the third daughter, says:", .4),
  ("“必须先从家里自杀自灭起来， | 才能一败涂地！”", "\"A house must first begin to kill itself from within. | Only then can it fall in utter ruin!\"", 1.2, dict(who='t', ch=74)),
  n("丫头晴雯，长得太好，嘴太快。她正病着， | “四五日水米不曾沾牙，恹恹弱息，如今现从炕上拉了下来”。 | 她没有活过那个秋天。", "Qingwen, a maid, is too pretty, and too quick with her tongue. She is ill: | \"four or five days without food or water, hardly breathing, and now she was dragged from her bed\". | She does not live through that autumn.", 2.2, 77)], .5),
 ('needle', 1.0, [
  n("绣到第八十回，针停了。", "At chapter eighty, the needle stops.", 3.0),
  n("曹雪芹写了十年，改了五遍。书还没有完，人先走了。 | 后面的稿子，再也找不到了。", "Cao Xueqin worked on it for ten years and rewrote it five times. He died before the book was finished. | The drafts of what came next have never been found.", .9),
  n("后来的四十回，是另一个人，用另外的线，接着绣的。 | 这个人是谁，到今天也不知道。", "The last forty chapters were sewn by somebody else, with other thread. | To this day we don't know who.", .8),
  n("在这些针脚里，宝玉娶了宝钗。同一个时辰，黛玉死了。 | 后来家抄了，人散了。", "In these stitches Baoyu is married to Baochai, and in that same hour Daiyu dies. | Then the house is confiscated, and everyone is scattered.", 1.6)], .4),
 ('again', 1.0, [
  n("凤姐的小女儿巧姐， | 差一点被自己的亲戚卖掉。", "Xifeng's little daughter, Qiaojie, | is nearly sold off by her own relations.", .9),
  n("这时候，有人敲门。", "And then there is a knock at the door.", 1.8),
  l("我来接孩子。", "I've come for the child.", 1.3),
  n("第五回里，早就写过一句： | “偶因济村妇，巧得遇恩人。”", "Chapter five had said so, long before: | \"A village woman once was helped by chance; by happy chance she proves the one who saves.\"", .8, 5),
  n("这一次，刘姥姥没有算账。", "This time, Granny Liu doesn't do the sum.", 2.0)], .5),
 ('snow', 1.2, [
  n("最后，线，一根一根，抽掉了。 | “落了片白茫茫大地真干净。”", "At the last, thread by thread, it is all drawn out. | \"And there is nothing but the white, white earth, and clean.\"", 2.2, 5),
  n("石头回到了山下，身上写满了字。", "The stone is back at the foot of its mountain, covered with writing.", 1.2),
  n("“满纸荒唐言，一把辛酸泪！”", "\"Pages of idle words, and one handful of bitter tears.\"", 1.4, 1),
  n("正面，背面。 | 翻开第一回，就都是您的了。", "The front, and the back. | Open chapter one, and both are yours.", 2.2)], .5),
 ('credit', 7.0, [], 0.),
]
