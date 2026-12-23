"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Something like te.': 'Something like [te](/tˈeɪ/).', 'something like cha': 'something like [cha](/ʧˈɑː/)', "it's cha": "it's [cha](/ʧˈɑː/)", 'say chá': 'say [cha](/ʃˈɑː/)', 'is said te': 'is said [te](/tˈeɪ/)', 'Cha by land. Te by sea.': '[Cha](/ʧˈɑː/) by land. [Te](/tˈeɪ/) by sea.', 'plus te.': 'plus [te](/tˈeɪ/).', 'Lu Yu': '[Lu Yu](/lˌu jˈu/)', 'Lin Zexu': '[Lin Zexu](/lˌɪn zɜʃˈu/)', 'Fujian': '[Fujian](/fˌuʤiˈɛn/)', 'Pepys': '[Pepys](/pˈips/)', 'herbata': '[herbata](/hɛɹbˈɑtə/)', 'Assam': '[Assam](/æsˈæm/)', 'Singpho': '[Singpho](/sˈɪŋpO/)', 'Macau': '[Macau](/məkˈW/)', 'cup of tee': 'cup of tea'}

SHOTS = [
 ('hook', 1.2, [
  ("Ask people all over the world what they call this, | and nearly everybody says one of two things.", "去问问世界各地的人，这东西叫什么， | 几乎所有人的回答，不外乎两种。", .4),
  ("Something like te. | Or something like cha.", "一种，像“te”。 | 一种，像“cha”。", .7),
  ("Tell me which one you say, | and I'll tell you how it got to you. More or less.", "告诉我你说哪一种， | 我就能告诉你，它是怎么来到你那儿的。八九不离十。", 1.0)], .2),
 ('title', 4.6, [], .2),
 ('leaf', .4, [
  ("It's one leaf. One plant, a kind of camellia, | from the hills where China, Burma and India meet.", "其实是同一片叶子。同一种植物，一种山茶， | 长在中国、缅甸和印度交界的山里。", .6),
  ("They say an emperor was boiling his water under a tree, | and a leaf fell in.", "传说，有位帝王在树下煮水， | 一片叶子，掉了进去。", .6),
  ("It's only a legend. But it's the right sort. | The great discovery is that somebody forgot the lid.", "只是个传说。不过，是个好传说： | 伟大的发现，不过是有人忘了盖盖子。", .9)], .2),
 ('luyu', .4, [
  ("The first book about it was written in the eighth century, by Lu Yu. | He was a foundling, brought up by monks, and he ran away to join some actors.", "第一本讲茶的书，写于八世纪，作者是陆羽。 | 他是个弃儿，被和尚养大，后来逃出去，跟了戏班子。", .4),
  ("He wrote them three books of jokes. Those are lost. | The one about tea isn't.", "他给戏班写了三篇笑话，都失传了。 | 讲茶的那本，没有。", .6),
  ("In his day people put onion in their tea, and ginger, and dates, and orange peel. | Lu Yu wrote that this was ditchwater.", "那时候的人，往茶里放葱、姜、枣、橘皮。 | 陆羽写道：这不过是沟里倒掉的水。", .7),
  ("People have ignored him ever since.", "从那以后，大家一直没听他的。", 1.2)], .2),
 ('horses', .4, [
  ("China had tea, and needed horses. | Its neighbours in the mountains had horses, and by now, they needed tea.", "中原有茶，缺马。 | 山那边的邻居有马，到这时候，也离不开茶了。", .5),
  ("So for centuries tea was pressed into bricks, | carried over the passes on people's backs, and exchanged for cavalry.", "于是几百年里，茶叶压成茶砖， | 靠人背过山口，换回战马。", 1.0)], .2),
 ('words', .5, [
  ("Now, the word. In most of China it's cha. | It went west by land, with the caravans, and turned into chay, and shay, and chai.", "再说这个字。中国大部分地方，读“cha”。 | 它随商队，由陆路西行，变成了chay、shay、chai。", .5),
  ("But on the coast, in Fujian, the same character is said te. | And in the sixteen hundreds, that's where the Dutch came to buy.", "可是在福建沿海，同一个字，读“te”。 | 十七世纪，荷兰人正是到那里买茶的。", .5),
  ("Cha by land. Te by sea.", "走陆路的，是“cha”。走海路的，是“te”。", .7),
  ("Except for the Portuguese, who came by sea before the Dutch, and bought in Macau. | They still say chá.", "葡萄牙人例外。他们比荷兰人先到，也走海路，却是在澳门买的。 | 他们至今说chá。", .5),
  ("And the Poles, who say herbata. | That's herb, plus te. They wanted to be sure.", "还有波兰人，他们说herbata。 | 就是“草药”加上“te”。他们想说得保险一点。", 1.0)], .2),
 ('london', .4, [
  ("In 1660 a Londoner called Samuel Pepys sent out for a cup of tee. | He'd never had one before.", "1660年，伦敦人塞缪尔·佩皮斯叫人去买了一杯“tee”。 | 他从来没喝过。", .5),
  ("By 1800, Britain was buying | twenty-three million pounds of it a year.", "到了1800年，英国人一年要买进 | 两千三百万磅。", .7),
  ("The government had noticed. At one point, the tax was a hundred and nineteen per cent.", "政府早就注意到了。茶税一度高达百分之一百一十九。", .4),
  ("So people bought it from smugglers. Even the clergy. | One country parson wrote it down in his diary.", "于是，大家都找私贩子买。连牧师也不例外。 | 有位乡村牧师，还把这事写进了日记。", .5),
  ("And in Boston, they threw three hundred and forty-two chests of it into the sea.", "在波士顿，人们把三百四十二箱茶叶，倒进了海里。", 1.0)], .2),
 ('opium', 1.0, [
  ("There was a difficulty. China sold its tea for silver, | and there was little else that it wanted.", "有一个难题。中国卖茶，只收白银， | 别的东西，几乎都不想要。", .6),
  ("So British merchants found something that would sell. | Opium, grown in India, and shipped to China against Chinese law.", "于是，英国商人找到了一样卖得出去的东西。 | 鸦片。产自印度，违反中国的法律，运进中国。", .6),
  ("It ruined people by the million.", "它毁掉了数以百万计的人。", .9),
  ("In 1839 an official called Lin Zexu destroyed twenty thousand chests of it. | Britain sent warships.", "1839年，一位名叫林则徐的官员，销毁了两万箱。 | 英国派来了军舰。", .8),
  ("China lost that war, and the next one, and had to pay for both.", "中国输掉了那场战争，又输掉了下一场，还要为两场都付出赔款。", .9),
  ("That is in the cup too.", "这些，也在杯子里。", 1.8)], .2),
 ('fortune', .6, [
  ("Britain still wanted tea that it didn't have to buy from China. | In 1848 it sent a Scottish gardener, Robert Fortune, to get some plants.", "英国还是想要不必向中国买的茶。 | 1848年，派了一个苏格兰园丁，罗伯特·福琼，去弄些茶树来。", .5),
  ("He shaved his head, put on Chinese clothes and a false pigtail, | and told people he came from a province a long way off.", "他剃了头，换上中国衣服，接了根假辫子， | 逢人就说，自己来自一个很远的省份。", .6),
  ("He sent thousands of plants to India in glass boxes. | Most of them died.", "他用玻璃箱，把成千上万株茶苗运到印度。 | 大部分，都死了。", .9)], .2),
 ('assam', .4, [
  ("And India already had tea. | It grew wild in Assam, as tall as a house, and the Singpho people there drank it.", "而印度，本来就有茶。 | 它野生在阿萨姆，长得有房子那么高，当地的景颇人，一直在喝。", .5),
  ("They had shown it to a Scotsman, twenty-five years earlier.", "二十五年前，他们就给一个苏格兰人看过。", 1.2)], .2),
 ('bag', .4, [
  ("Then, about 1908, a New York merchant sent out samples in little silk bags. | They say his customers never took the tea out. They put the whole thing in the pot.", "后来，大约1908年，纽约有个茶商，用小绸袋寄样品。 | 据说，顾客没把茶叶倒出来，连袋子一起，丢进了壶里。", .5),
  ("Which makes it the second time | that tea was improved by somebody not paying attention.", "这么说来，这是第二次了： | 有人一不留神，茶就更进一步。", 1.0)], .2),
 ('end', .5, [
  ("So it's one leaf. It crossed the mountains on people's backs, | and it went round the world in the bottom of ships.", "所以，其实是同一片叶子。它曾在人们的背上，翻过群山， | 也曾在船舱底下，绕过世界。", .6),
  ("And whenever somebody puts the kettle on, the old road is still there, | in the first sound of the word.", "每当有人烧上一壶水，那条古老的路，就还在那里， | 就在这个字的头一个音里。", 1.0),
  ("Which one do you say?", "你说的，是哪一个？", 2.4)], .2),
 ('credit', .8, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 和 Claude 制作。 | 谢谢观看！", 1.6)], 1.0)]
