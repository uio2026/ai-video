"""The narration: English, Chinese, and where each caption breaks. The receptionist tells it herself.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Cantor': '[Cantor](/kˈæntɔː/)', 'Halle': '[Halle](/hˈælə/)', 'Hilbert': '[Hilbert](/hˈɪlbət/)', 'nth': '[nth](/ˈɛnθ/)', 'Georg': '[Georg](/ɡˈAɔːk/)'}

SHOTS = [
 ('hook', 1.6, [
  ("I work nights at a motel with infinitely many rooms. | Tonight, every one of them is taken.", "我在一家汽车旅馆上夜班。旅馆有无穷多个房间。 | 今晚，每一间都住了人。", .7),
  ("And then the bell goes.", "这时候，铃响了。", 1.6)], .2),
 ('title', 4.4, [], .2),
 ('one', .4, [
  ("One man, one suitcase, no booking. | Anywhere else, I'd have to send him away.", "一个男人，一只箱子，没有预订。 | 换作别处，我只能请他走。", .5),
  ("Here, I pick up the microphone. | Would every guest please move to the room next door. One up.", "在这儿，我拿起话筒： | 请每位客人，搬到隔壁房间。号码加一。", .9),
  ("One goes to two. Two goes to three. | Nobody ends up in the corridor, because there is no last room.", "一号搬到二号，二号搬到三号。 | 没有谁会被挤到走廊上，因为没有最后一间。", .6),
  ("Room one is free. Here's your key. | Full, plus one, is full.", "一号房空出来了。这是您的钥匙。 | 客满，加一，还是客满。", 1.0)], .2),
 ('bus', .4, [
  ("At two in the morning, a bus pulls in. It's infinitely long. | I can't see the end of it, and neither can the driver.", "凌晨两点，开来一辆大巴。无穷长。 | 我看不见车尾，司机也看不见。", .6),
  ("One up won't do it this time. | So: would everybody please look at your room number, and double it.", "这回，加一可不够了。 | 所以：请各位看一下自己的房号，乘以二。", .8),
  ("One goes to two. Two goes to four. Three goes to six. | They all land in the even rooms, and every odd room is empty.", "一号去二号，二号去四号，三号去六号。 | 大家都住进了双号房，单号房，全空了。", .6),
  ("There are infinitely many odd numbers. | One for each seat on the bus. Good night.", "单号，有无穷多个。 | 大巴上每个座位，正好一间。晚安。", 1.0)], .2),
 ('buses', .4, [
  ("At three, infinitely many buses. | Each of them infinitely long.", "三点，来了无穷多辆大巴。 | 每一辆，都无穷长。", .8),
  ("I had a coffee.", "我喝了杯咖啡。", 1.3),
  ("Then I drew a square. Buses down the side, seats along the top. | And I went through it corner by corner.", "然后，我画了一张方格。竖着是车，横着是座位。 | 我从角上开始，一条斜线、一条斜线地走。", .6),
  ("Everybody gets a number, sooner or later. | Mostly later.", "每个人都会轮到一个号，或早，或晚。 | 多半是晚。", .7),
  ("That's the whole secret of this place. | If you can stand in a queue, I can find you a room.", "这地方的全部秘密，就在这儿： | 只要你们排得成队，我就有房间。", 1.0)], .2),
 ('lamps', .5, [
  ("I began to think there was always room. | Then, just before dawn, the lamp people came.", "我开始觉得，总是有房间的。 | 后来，天快亮的时候，来了一群“灯人”。", .6),
  ("They don't have names. Each of them wears a string of lamps that never ends. | On, off, on, on, off. And for every string there could be, there's one of them.", "他们没有名字。每个人身上，挂着一串没有尽头的灯。 | 亮，灭，亮，亮，灭。只要是可能有的灯串，就有一个这样的人。", .6),
  ("I said: fine. Form a queue. | They said: we can't.", "我说：行，排队吧。 | 他们说：我们排不了。", .7),
  ("Everybody says that.", "谁都这么说。", 1.0)], .2),
 ('diagonal', .4, [
  ("So let's suppose they did, and this is the list. | This one in room one, this one in room two, and so on, for ever.", "那就假设他们排好了，这就是名单。 | 这位住一号，这位住二号，一直排下去。", .6),
  ("Now take the first lamp of the first guest, and switch it. | The second lamp of the second guest. Switch it. The third of the third.", "现在，看第一位客人的第一盏灯，拨一下。 | 第二位的第二盏，拨一下。第三位的第三盏。", .8),
  ("That makes a new string. So it's one of them. | Which room is this one in?", "这就成了一串新的灯。那么，它也是他们中的一位。 | 这一位，住几号房？", .9),
  ("Not room one. The first lamp is wrong. Not room two. | And not room n, because the nth lamp is different.", "不是一号，第一盏灯不对。也不是二号。 | 也不是n号，因为第n盏灯，不一样。", .7),
  ("There's somebody standing here who isn't on my list. | And my list was complete.", "有一位客人站在这儿，却不在我的名单上。 | 而我的名单，是齐全的。", 1.4),
  ("It doesn't matter which list I make. | There's always somebody left in the car park.", "不管我怎么排， | 停车场里，总还剩着人。", 1.2)], .2),
 ('cantor', .8, [
  ("The man who found that out was called Georg Cantor. | Some infinities are bigger than others.", "发现这件事的人，叫格奥尔格·康托尔。 | 有些无穷，比另一些更大。", .7),
  ("Important people told him that it was nonsense, and some of them were unkind. | He was ill for years, and he died in a clinic in Halle, in 1918.", "有些大人物说，这是胡闹，话还说得很难听。 | 他病了很多年，1918年，在哈勒的一家诊所里去世。", .9),
  ("David Hilbert, who thought up this motel, said that nobody | would ever drive us out of the paradise that Cantor had made.", "大卫·希尔伯特，就是想出这家旅馆的人，他说： | 没有人能把我们，从康托尔创造的乐园里赶出去。", 1.4)], .2),
 ('between', .4, [
  ("Cantor had one more question. Is there anything in between? | More than my rooms, and fewer than the lamp people?", "康托尔还有一个问题：中间，还有没有别的？ | 比我的房间多，又比灯人少？", .7),
  ("It turns out that the rules of mathematics don't say. | You can have it either way.", "后来才知道，数学的规则里，没说。 | 你说有，行。你说没有，也行。", .6),
  ("I've worked for managers like that.", "这样的经理，我也遇到过。", 1.1)], .2),
 ('end', .5, [
  ("It's morning. The sign is still on. | We're full. Come in.", "天亮了。招牌还亮着。 | 客满了。请进。", 1.2),
  ("Unless you're wearing lamps.", "除非，您身上挂着灯。", 1.8)], .2),
 ('credit', .8, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 和 Claude 制作。 | 谢谢观看！", 1.6)], 1.2)]
