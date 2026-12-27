"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must match in both languages.
A fourth entry says when the line begins, in seconds from the start of the shot: the music doesn't wait, so the words do.
SAY gives the voice a pronunciation for words it would misread. Q holds the length of a quarter note in each shot that plays Bach.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Bach': '[Bach](/bˈɑːk/)', 'Potsdam': '[Potsdam](/pˈɒtsdæm/)', 'ricercar': '[ricercar](/ɹˌiːʧəkˈɑː/)', 'Regis Iussu Cantio Et Reliqua Canonica Arte Resoluta': '[Regis](/ɹˈeɪɡɪs/) [Iussu](/jˈʊsuː/) [Cantio](/kˈæntiəʊ/) [Et](/ˈɛt/) [Reliqua](/ɹˈɛlɪkwɑː/) [Canonica](/kænˈɒnɪkɑː/) [Arte](/ˈɑːteɪ/) [Resoluta](/ɹˌɛzəlˈuːtɑː/)'}
Q = dict(hook=.42, rules=.40, follow=.42, crab=.357, stairs=.68, six=.35); START = dict(hook=6.9, rules=6.9, crab=9.6, stairs=5.4, six=5.6)
SHOTS = [
 ('hook', 1.0, [
  ("In May 1747, the King of Prussia handed a visitor a tune. | It went like this.", "1747年5月，普鲁士国王递给一位客人一段旋律。 | 是这样的。", 0),
  ("It sets out politely enough. Then it falls down a hole, | and creeps back out, one half-step at a time.", "它出门时还彬彬有礼。然后一头掉进坑里， | 再半步半步地爬出来。", .8, 22.6),
  ("Some people think it was a trap.", "有人认为，这是个圈套。", 1.0)], .2),
 ('title', 5.0, [], .1),
 ('visit', .5, [
  ("The visitor was Johann Sebastian Bach. He was sixty-two. | They say he wasn't even given time to change his clothes.", "这位客人是约翰·塞巴斯蒂安·巴赫，六十二岁。 | 据说，连换身衣服的时间都没给他。", .6),
  ("The king played the flute, and collected the latest thing in Europe: | pianos. He had them in several rooms. Bach was walked round them all.", "国王会吹长笛，还收藏欧洲最新的玩意儿： | 钢琴。好几个房间都有。巴赫被领着，一架一架试过去。", .6),
  ("Then Bach said: give me a tune, and I'll make you a fugue. | Now. Here.", "然后巴赫说：给我一段旋律，我给您作一首赋格。 | 现在。就在这儿。", .6),
  ("And the king gave him that one.", "国王给的，就是那一段。", 1.2)], .2),
 ('rules', .5, [
  ("A fugue is a conversation with one strict rule. | Everybody has to say the same thing.", "赋格是一场谈话，只有一条规矩。 | 每个人都得说同样的话。", 0),
  ("One voice begins. Alone.", "一个声部先开口。独自一个。", 0, 8.6),
  ("A second one says it too, a little lower. | And the first has to think of something else that goes with it.", "第二个声部也说一遍，低一点。 | 第一个就得另想一句，还要跟它合得上。", 0, 21.6),
  ("Then a third, lower still. | Everybody is talking, and nobody is interrupting.", "然后是第三个，更低。 | 人人都在说话，却没有人打断别人。", 0, 42.4)], 14.2 - 7.0),
 ('follow', .5, [
  ("Now try something. Here it is again, and please don't listen to all of it. | Follow the red marble.", "现在来试一试。再放一遍，不过，请不要全都听。 | 只跟着红色的弹珠。", 13.9),
  ("Once more. It's the same music. | This time, follow the blue one.", "再来一遍。还是同一段音乐。 | 这回，跟着蓝色的。", 13.9),
  ("You can't hear everything at once. Nobody can. | That's why people play it again.", "一次听全，是不可能的。谁都不行。 | 所以人们才会一遍一遍地弹。", 1.0)], .2),
 ('ask', .5, [
  ("The king was astonished, and asked for more. | Six voices.", "国王大为惊讶，又提了个要求。 | 六个声部。", .7),
  ("Bach had ten fingers, and thought about it.", "巴赫有十根手指。他想了想。", 1.1),
  ("Not on that tune, he said, and played six voices on a tune of his own. | Everyone was amazed. Except, probably, Bach.", "他说，这段旋律不行。于是用自己的旋律，弹了六个声部。 | 大家都惊呆了。大概只有巴赫自己不满意。", .8),
  ("He'd been given a problem. | And he took it home.", "人家给了他一道难题。 | 他把难题带回了家。", 1.2)], .2),
 ('parcel', .5, [
  ("Two months later, the first parcel left for Potsdam. | A Musical Offering. All of it was made out of the king's tune.", "两个月后，第一个包裹寄往波茨坦。 | 《音乐的奉献》。全部是用国王的旋律做成的。", .7),
  ("Some of it wasn't quite music yet. | It was puzzles.", "其中有些，还不完全算音乐。 | 是谜题。", 1.1)], .2),
 ('crab', .4, [
  ("This one has a single line of notes, and two players. | One starts at the beginning. The other starts at the end.", "这一首，只有一行音符，却有两个人演奏。 | 一个从头开始。另一个从尾开始。", 0),
  ("They meet in the middle, and go on.", "他们在中间相遇，然后接着走。", 0, 20.8),
  ("Forwards and backwards, at the same time, | without a single wrong note between them.", "正着，倒着，同时进行， | 彼此之间，没有一个音不合。", .9, 35.8)], .2),
 ('stairs', .4, [
  ("This one is a staircase. | It sets out from C, and wanders, and comes home.", "这一首，是一道楼梯。 | 它从C出发，绕来绕去，又回到家。", 0),
  ("Only home has moved. | It's one step higher than it was.", "只是，家搬了。 | 比原来高了一级。", .3, 27.6),
  ("So you go round again. And again. | Beside it Bach wrote: as the notes rise, so may the glory of the king.", "于是再来一圈。又一圈。 | 旁边，巴赫写着：愿国王的荣耀，随音符一同上升。", .5),
  ("He didn't say when to stop.", "他没说，什么时候该停。", 1.6)], .2),
 ('six', .4, [
  ("And there it was. The king's tune, | in six voices.", "还有它。国王的旋律， | 六个声部。", 0),
  ("One.", "一。", 0, 6.6),
  ("Two.", "二。", 0, 17.8),
  ("He called it a ricercar: an old word for a fugue. It means to search.", "他管它叫“利切卡尔”，赋格的老名字。意思是：寻找。", 0, 20.4),
  ("Three.", "三。", 0, 28.7),
  ("And he found a sentence for it. Regis Iussu Cantio Et Reliqua Canonica Arte Resoluta. | The king's tune, and the rest, solved by the art of canon.", "他还为它找到一句拉丁文，首字母正好拼成这个词： | “奉国王之命，此曲与其余，皆以卡农之艺解之。”", 0, 29.9),
  ("Four.", "四。", 0, 41.2),
  ("Five.", "五。", 0, 57.0),
  ("Six.", "六。", 0, 73.8)], 14.6),
 ('answer', 1.0, [
  ("What did the king say? | As far as anybody knows, nothing.", "国王怎么说？ | 就我们所知，什么也没说。", 1.4),
  ("But twenty-seven years later, an ambassador came to visit. | And the king remembered an old man called Bach.", "可是二十七年后，一位大使来访。 | 国王想起了一个叫巴赫的老人。", .7),
  ("He sang him the tune.", "他把那段旋律，唱给大使听。", 5.6),
  ("Bach made a fugue of that, he said. On the spot. | In four voices. Then in five. And then in eight.", "他说，巴赫用它作了一首赋格。当场。 | 先是四个声部。然后五个。最后，八个。", 1.0),
  ("It had been three.", "其实是三个。", 1.2),
  ("But it's that sort of tune. | It grows on you.", "不过，它就是这样一段旋律。 | 越听，越长。", 1.6)], .2),
 ('credit', 1.2, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 和 Claude 制作。 | 谢谢观看！", 2.2)], 1.2)]
