"""The narration, English and Chinese, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is (English, Chinese, pause after in seconds);
" | " marks the caption breaks and must match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
NAME, TITLE, LANG = 'The-Man-Who-Did-Nothing', 'The Man Who Did Nothing', 'en'
VOICE, SPEED = 'af_kore', .88
CAPTIONS = dict(en=('PlexSans', 420, 36, 978, 'dcf7e4'), zh=('NotoSansSC', 350, 30, 1026, '8fcfa4'), shade=.5)
WORKERS, CRF = 4, 19
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'beam': ['beam.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Petrov': '[Petrov](/pətɹˈɔf/)', 'Stanislav': '[Stanislav](/stˈænɪslɑf/)'}
SHOTS = [
 ('dark', 4.6, [
  ("Just after midnight, on the twenty-sixth of September 1983. | A bunker outside Moscow.", "1983年9月26日，午夜刚过。 | 莫斯科城外的一座地堡。", 1.0),
  ("One man has the chair tonight. | It isn't his shift. He's filling in.", "今晚，这把椅子归一个人。 | 本不该他值班，他是来顶替的。", .9),
  ("Lieutenant Colonel Stanislav Petrov is forty-four. | His job is to watch for the end of the world, | and to ring up if he sees it.", "斯坦尼斯拉夫·彼得罗夫中校，四十四岁。 | 他的工作是盯着世界末日， | 看见了，就打个电话。", 1.2)], .3),
 ('title', 5.6, [], 0.),
 ('autumn', .8, [
  ("Nobody trusts anybody that autumn. | Three and a half weeks earlier, a Soviet fighter shot down a Korean airliner | that had lost its way.", "那个秋天，谁也不相信谁。 | 三个半星期前，一架苏联战斗机击落了一架韩国客机， | 它只是偏离了航线。", .9),
  ("There were two hundred and sixty-nine people on board.", "机上有两百六十九人。", 1.6),
  ("Now there are satellites, that look down on the American missile fields, | and a new computer that looks at what they see. | It was put into service in a hurry.", "现在有了卫星，俯视着美国的导弹发射场， | 又有一台新计算机，替他们看卫星所见。 | 它是赶工投入使用的。", 1.2)], .4),
 ('alarm', 3.0, [
  ("The word is LAUNCH.", "屏幕上的字是：发射。", 2.6),
  ("One missile, from America. | The computer also says how sure it is. | Highest.", "一枚导弹，来自美国。 | 计算机还给出了可信度： | 最高。", 1.6),
  ("It would be here in about half an hour.", "大约半小时后，它就会到。", 1.2)], .4),
 ('phone', .6, [
  ("He doesn't have a button. He has a telephone. | Whoever picks it up will ring somebody else, | and that one will wake the people who can decide.", "他面前没有按钮，只有一部电话。 | 接电话的人会再打给另一个人， | 那个人，再去叫醒能做决定的人。", 1.0),
  ("They would have a few minutes.", "他们只会有几分钟。", 1.2),
  ("For a while, he said later, he couldn't move.", "他后来说，有一阵子，他动弹不得。", 1.8)], .4),
 ('more', 1.2, [
  ("A second one.", "第二枚。", 2.4),
  ("A third.", "第三枚。", 2.0),
  ("A fourth. | A fifth.", "第四枚。 | 第五枚。", 2.0),
  ("Now the screen says: MISSILE ATTACK.", "现在屏幕上写着：导弹袭击。", 2.2)], .3),
 ('think', .8, [
  ("He thinks.", "他在想。", 1.6),
  ("Nobody starts a war like this. | If they come, they come by the hundred. | Who sends five?", "没有人会这样开战。 | 要来，就是成百地来。 | 谁会只派五枚？", 1.2),
  ("The machine is new, and he knows how it was finished. | Quickly.", "这台机器是新的，他知道它是怎么完工的： | 匆匆忙忙。", 1.1),
  ("And the radars on the ground see nothing. | But it's early. They can't see over the horizon.", "地面雷达什么也没看见。 | 可是还早，地平线以下，它们看不到。", 1.2),
  ("He isn't sure. | For the rest of his life, he'll say that he wasn't sure.", "他没有把握。 | 往后一辈子，他都说，当时没有把握。", 1.6)], .3),
 ('decide', 1.4, [
  ("He picks up the telephone, and says: | a false alarm.", "他拿起电话，说： | 误报。", 4.0)], .2),
 ('wait', 1.0, [
  ("If he's wrong, they'll know in a quarter of an hour.", "如果他错了，一刻钟后就会知道。", 13.0),
  ("Nothing comes.", "什么也没有来。", 3.4)], .4),
 ('sun', .8, [
  ("What the satellite had seen was the Sun. | It stood just at the edge of the Earth, where the satellite was looking, | and it lit the tops of some high clouds.", "卫星看见的，是太阳。 | 它正好停在地球边缘，卫星盯着的那个地方， | 照亮了一些高云的云顶。", 1.4),
  ("Clouds. Above the missile fields, | at the one place and in the one minute that mattered.", "几朵云。就在导弹发射场上空， | 偏偏在那个地方，偏偏在那一分钟。", 1.6)], .4),
 ('log', .6, [
  ("At first he was praised. | Then somebody opened the logbook for that night. It was empty.", "起初，他受到表扬。 | 后来，有人翻开了那一夜的值班日志。是空的。", 1.2),
  ("They asked him why. | He said that he'd had the telephone in one hand, and the intercom in the other, | and that he didn't have a third hand.", "他们问他为什么。 | 他说，一只手拿着电话，另一只手拿着对讲机， | 他没有第三只手。", 1.6),
  ("For this, he was reprimanded.", "为这事，他挨了处分。", 1.4)], .3),
 ('others', .6, [
  ("That's how he told it. The accounts differ, | about how many missiles there were, and whom he told. | And he didn't hold the world in his hand alone.", "这是他自己的讲法。各种说法并不一致， | 有几枚导弹，他报告了谁，都有出入。 | 而且，把世界握在手里的，不只他一个人。", .9),
  ("There were others above him, who could have doubted too. | They never had to.", "他上面还有别人，也可能会起疑心。 | 只是他们用不着了。", 1.6)], .3),
 ('end', .8, [
  ("He died in 2017, in a small flat outside Moscow. | It took the newspapers four months to notice.", "2017年，他在莫斯科城外的一套小公寓里去世。 | 过了四个月，报纸才发现。", 1.3),
  ("For ten years, his wife had known nothing about that night. | When she did hear of it, she asked him what he had done.", "整整十年，他的妻子对那一夜毫不知情。 | 后来她听说了，就问他：你做了什么？", 1.0),
  ("Nothing, he said. | I did nothing.", "什么也没做，他说。 | 我什么都没做。", 3.0)], .3),
 ('credit', 6.5, [], 0.),
]
