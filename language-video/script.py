"""The narration, Chinese and English, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is (Chinese, English, pause after in seconds, options);
who = the voice. " | " marks the caption breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
NAME, TITLE, LANG = 'What-Did-You-Say', '你说什么？', 'zh'
CAPTIONS = dict(en=('NotoSansSC', 500, 43, 972, 'fff3dc'), zh=('AlegreyaSans', None, 35, 1026, 'ffd89a'), shade=.78)
WORKERS, CRF = 4, 22
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'voices': ['voices.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'1999年': '一九九九年', '1786年': '一七八六年', '1861年': '一八六一年', '妈，麻，马，骂。': '妈。麻。马。骂。'}
# name: (how the voice is described, the words of its first take, its pitch in hertz)
CAST = {
 'n': ('一位三十多岁的中国女性，标准普通话，声音明亮、亲切、清楚，对什么都好奇，像在跟朋友讲一件刚发现的趣事，语速自然，有停顿，偶尔带一点笑意，不播音腔。', '哎，我最近发现一件特别有意思的事。您先别急着走，听我慢慢说，保证不耽误您吃饭。', 215)}
def n(zh, en, pause=.7): return zh, en, pause, dict(who='n')
SHOTS = [
 ('whistle', 3.6, [
  n("您听。", "Listen.", 3.6),
  n("这不是鸟。这是一个人，在跟另一个人说话。 | 她说的是：来吃饭。", "That isn't a bird. It is one person talking to another. | She is saying: come and eat.", .9),
  n("对面回了一句。", "And this is the answer.", 2.2),
  n("他说的是： | 啊？", "It means: | Huh?", 1.7)], .3),
 ('title', 6.0, [], 0.),
 ('gomera', 1.0, [
  n("这是大西洋上的戈梅拉岛。山谷太深，绕过去要走很久， | 人们就把西班牙语吹成口哨，几公里外也听得清。", "This is La Gomera, an island in the Atlantic. The ravines are deep, and the way round is long, | so people whistle their Spanish, and are understood kilometres away.", .8),
  n("听惯了的人，脑子里处理口哨的地方，和处理说话的，是同一处。 | 1999年起，岛上的学校，口哨是必修课。", "In people who know it, the brain handles the whistling in the same places as speech. | Since 1999 it has been compulsory in the island's schools.", .9),
  n("所以，语言不是声音，声音可以换。 | 它是一种约定：我这样抖一抖空气，您心里就出现一顿饭。", "So a language isn't the sound. The sound can be exchanged. | It is an agreement: I shake the air like this, and in your mind there is a meal.", 1.2)], .3),
 ('sand', .9, [
  n("您面前的这片沙，就是我的声音。 | 我每说一个字，沙子就堆起来一次。", "The sand in front of you is my voice. | With every word I say, it rises.", .8),
  n("妈，麻，马，骂。 | 同一个音，四道不同的坡。", "mā: mother. má: hemp. mǎ: horse. mà: to scold. | One syllable, four different slopes.", .8),
  n("在一份五百多种语言的调查里，靠音高分辨字词的，占四成。 | 从小说的人不觉得难。 | 后来学的人，常常一开口，就把妈叫成了马。", "In a survey of some five hundred languages, four in ten tell words apart by pitch. | Those who grow up with it don't notice. | Those who learn it later tend to open their mouths and call their mother a horse.", 1.3)], .3),
 ('count', .9, [
  n("世界上有多少种语言？大约七千种。 | 为什么是大约？因为谁也说不清，方言到哪里为止，语言从哪里开始。", "How many languages are there? About seven thousand. | Why about? Because nobody can say where a dialect ends and a language begins.", .9),
  n("假如全世界是一百个人：十二个，生下来说普通话。 | 六个，西班牙语。五个，英语。", "If the world were a hundred people, twelve would have grown up with Mandarin, | six with Spanish, and five with English.", .8),
  n("会说英语的人最多，可是四个里面，有三个是后来学的。", "More people speak English than anything else, but three out of four of them learned it later.", .8),
  n("二十来种语言，就是一半人的母语。 | 剩下的几千种，分给另一半。 | 光是巴布亚新几内亚，一个国家，就有八百多种。", "Some twenty languages are the mother tongues of half of humanity. | The other half shares the thousands that remain. | Papua New Guinea alone has more than eight hundred.", 1.2)], .3),
 ('rivers', .9, [
  n("1786年，加尔各答，一位英国法官在学梵语。他越学越吃惊。", "Calcutta, 1786. A British judge is learning Sanskrit, and the more he learns, the more surprised he is.", .6),
  n("“三”，梵语是 trayas， | 拉丁语是 tres，希腊语是 treis。 | 他说，它们一定出自同一个源头，“而那源头，也许已经不在了”。", "Three is trayas in Sanskrit, | tres in Latin and treis in Greek. | They must have sprung, he says, from \"some common source, which, perhaps, no longer exists\".", 1.0),
  n("后来人们发现，语言像河，会分岔。 | 有一条大河，从印度流到冰岛，将近一半的人，住在它的岸上。", "Languages, it turned out, are like rivers: they divide. | One great river runs from India to Iceland, and nearly half of humanity lives on its banks.", .9),
  n("另一条，很可能从黄河边流出来。三，在藏语里是 sum。 | 大家早就各走各的路了，一数到三，还是一家人。", "Another probably rose by the Yellow River. Three, in Tibetan, is sum. | They went their separate ways long ago. When they count to three, they are still family.", .9),
  n("还有一条，流在海上。它从台湾坐船出发， | 带着一个词：lima，五，也是手。 | 到菲律宾是 lima，到夏威夷是 lima， | 到马达加斯加，是 dimy。", "And one flows over the sea. It set out from Taiwan by boat, | with a word on board: lima, five, and also hand. | In the Philippines it is lima, in Hawaii it is lima, | and in Madagascar it is dimy.", 1.0),
  n("也有些语言，一个亲戚也找不到。比如巴斯克语。 | 问它从哪儿来，没有人答得上。", "And some have no known relatives at all. Basque is one. | Ask where it came from, and nobody can say.", 1.2)], .3),
 ('tea', .9, [
  n("词自己也会走路。茶，就走了两条路。", "Words travel on their own, too. Tea went two ways.", .6),
  n("走陆路的，叫 cha：波斯人，俄国人，印度人，都喝茶。 | 在福建上船的，叫 te。荷兰人把它运回家，于是有了 tea。", "By land it was cha, in Persia, in Russia, in India. | From the harbours of Fujian it was te. The Dutch shipped it home, and so there is tea.", .7),
  n("所以外国朋友一说喝茶，多半就招了： | 当年他家的茶叶，是骑骆驼来的，还是坐船来的。", "So when friends abroad ask for a cup, they mostly give it away: | whether their tea first came by camel, or by boat.", 1.2)], .3),
 ('brain', 1.0, [
  n("那么，语言住在哪儿呢？", "And where does language live?", .7),
  n("1861年，巴黎。医院里有个病人，不管问他什么， | 他都只答一个字：tan。", "Paris, 1861. Whatever they ask him, a patient in the hospital | has one syllable for an answer: tan.", 1.8),
  n("他死后，布罗卡医生看了他的脑子。伤在左边，靠前。 | 后来知道，对大多数人来说，说话这件事，主要住在左边。", "After his death Dr Broca looked at his brain. The damage was on the left, towards the front. | In most people, it turned out, speech lives mainly on the left.", .9),
  n("声调呢？对说普通话的人，它偏在左边，因为它就是字。 | 对听不懂的人，它只是个调子，两边都行。", "And tones? For speakers of Mandarin they lean to the left, because they are words. | For everybody else they are only a tune, and either side will do.", .9),
  n("手语呢？聋人伤了左脑，会丢掉手语， | 可是比划一个喝水的样子，还行。", "And signing? Deaf people with damage on the left can lose their sign language, | and still act out drinking from a glass.", .9),
  n("住在那儿的，不是声音，也不是手。是语言。", "What lives there is not sound, and not hands. It is language.", 1.3)], .3),
 ('gene', .9, [
  n("伦敦有一家人，祖孙三代，将近一半，说话特别吃力。 | 问题出在一个基因里，错了一个字母。", "There is a family in London in which almost half of three generations find speaking very hard. | The cause is one gene, with one letter wrong in it.", .7),
  n("报纸高兴坏了，管它叫“语言基因”。 | 可是老鼠也有，鸟也有，鳄鱼也有。都还没有回电话。", "The newspapers were delighted, and called it the language gene. | But mice have it too, and birds, and crocodiles. None of them has rung back.", 1.4)], .3),
 ('baby', .9, [
  n("学说话，比出生还早。 | 法国的新生儿，哭声多半往上扬。德国的，往下落。 | 都带着口音。", "Learning to speak begins before birth. | French newborns mostly cry on a rising tune, and German ones on a falling one. | They have an accent already.", 1.6),
  n("半岁的孩子，全世界的音都分得清。 | 快到一岁，就只留下家里用得着的。", "At six months, a child can tell apart the sounds of the whole world. | Towards its first birthday it keeps the ones that are used at home.", .8),
  n("美国有人试过：让九个月大的孩子，跟说普通话的人玩。 | 十二次以后，“七”和“西”就分得出来了。 | 换成看录像，一点儿用也没有。", "In America they tried it: babies of nine months played with somebody who spoke Mandarin. | After twelve visits they could tell “qi” from “xi”. | With a video instead, it did nothing at all.", .8),
  n("学说话，得有人在那儿。", "To learn to speak, you need somebody there.", 1.3)], .3),
 ('hands', 1.0, [
  n("可要是谁也不在呢？", "And if nobody is there?", 1.0),
  n("尼加拉瓜的聋孩子，从前各自待在家里，没有人教过他们手语。 | 七十年代末，他们有了学校。老师教他们读嘴唇，没教会。", "In Nicaragua deaf children used to stay at home, each on their own, and nobody had taught them to sign. | At the end of the seventies they got a school. The teachers taught lip-reading. It didn't work.", .8),
  n("可是在操场上，在校车里，他们自己比划起来了。 | 过了几年，更小的孩子来了，把它学过去，改得更齐整。", "But in the playground and on the bus, they began to sign to one another. | A few years later, smaller children came, picked it up, and made it more regular.", .9),
  n("没有老师，没有字典，只有一群有话要说的孩子。 | 一门新的语言，就这么出生了。", "No teacher, no dictionary, only a crowd of children with something to say. | And so a new language was born.", 2.4)], .3),
 ('ways', .9, [
  n("语言不一样，操心的事也不一样。", "Different languages make you mind different things.", .6),
  n("澳大利亚北边，有人不说左右， | 只说东南西北。 | 见面不问吃了吗，问：你往哪边走？回答是：东北偏北，远着呢。", "In the north of Australia there are people who don't say left and right, | only north, south, east and west. | They don't ask how you are. They ask: which way are you going? And you say: north-northeast, a long way.", .6),
  n("在那儿，找不着北的人，连招呼都打不了。", "If you've lost the north there, you can't even say hello.", 1.1),
  n("亚马孙雨林里，有一种语言，您要说“狗咬了人”，就得同时交代： | 是亲眼看见的，是听见的，是猜的，还是别人说的。", "In the Amazon forest there is a language in which, to say \"the dog bit the man\", you have to add | whether you saw it, heard it, worked it out, or were told.", .6),
  n("在那儿撒谎，得多编一样。", "To tell a lie there, you have to make up one thing more.", 1.2),
  n("有的语言，辅音有一百来个，舌头打得噼啪响。 | 有的只有六个，也够用。 | 从来没有哪一种，是简陋的。", "One language has around a hundred consonants, and the tongue cracks like a whip. | Another has six, and they are enough. | There has never been a primitive one.", 1.1)], .3),
 ('speed', .9, [
  n("西班牙语和日语，听着像下冰雹。越南语和泰语，慢悠悠的。 | 有人量了十七种语言： | 说得快的，每个音节装得少。说得慢的，装得多。", "Spanish and Japanese sound like hail on a roof. Vietnamese and Thai take their time. | Seventeen languages have been measured. | The fast ones put less into each syllable, and the slow ones more.", .7),
  n("最后一算，大家每秒钟送出去的，差不多一样：三十九比特。 | 谁也没占着便宜。", "In the end they all send about the same every second: thirty-nine bits. | Nobody gets a better deal.", 1.1)], .3),
 ('huh', .9, [
  n("可是三十九比特，也会掉在地上。 | 有人数过：聊天的时候，平均一分半钟，就有一次没听明白。", "But thirty-nine bits can be dropped, too. | Somebody has counted: when people talk, it happens about every minute and a half.", .7),
  n("这时候，人们会说什么呢？", "And what do people say then?", 5.6),
  n("狗，英语是 dog，日语是 inu，一点儿也不像。词本来就是这样的。 | 只有这一个，查了三十一种语言，几乎一模一样。", "Gou is dog in English and inu in Japanese, and they are nothing like each other. That's how words are. | Only this one is nearly the same, in thirty-one languages.", .8),
  n("因为它得短，得快，得张嘴就来。 | 没听懂的时候，谁也没工夫查字典。", "Because it has to be short, and quick, and ready in the mouth. | When you haven't understood, there's no time for a dictionary.", .8),
  n("人类最通用的一个词，意思是： | 我没听明白，请您再说一遍。", "The word that people share most widely means: | I didn't get that. Please say it again.", 1.6)], .3),
 ('last', 1.2, [
  n("七千种语言里，有四成多，说的人正在变少。 | 常听人说，每两个星期就消失一种。 | 有人真去数了：大约三四个月一种。", "Of the seven thousand, more than four in ten are losing their speakers. | It's often said that one disappears every two weeks. | Somebody really counted: about one in three or four months.", .7),
  n("那也够快了。", "That is fast enough.", 1.2),
  n("到最后，只剩下一个人。他说得再清楚， | 也没有人问他一声：啊？", "In the end there is one person left. However clearly they speak, | there is nobody to say to them: huh?", 4.4)], .4),
 ('back', 1.0, [
  n("也有回来的。八十年代初，会说夏威夷语的孩子，不到五十个。 | 几位老师和家长办了一所幼儿园，进了门，只说夏威夷语。", "Some come back. In the early eighties fewer than fifty children could speak Hawaiian. | A few teachers and parents opened a nursery school. Inside the door, nothing else was spoken.", .8),
  n("现在，有两千来个孩子，用它数数。", "Today some two thousand children count in it.", 5.4),
  n("听见了吗？lima。 | 它还在船上。", "Did you hear that? Lima. | It is still on board.", 1.8)], .4),
 ('end', 6.2, [
  n("七千种说法，说来说去，多半是那么几件事。", "Seven thousand ways of saying it, and mostly it comes down to a few things.", 5.2),
  n("来吃饭。", "Come and eat.", 2.6)], .3),
 ('credit', 6.6, [], 0.),
]
