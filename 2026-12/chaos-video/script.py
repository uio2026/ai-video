"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', '.506': 'point five oh six', 'One, two, seven': 'One, two, seven'}

SHOTS = [
 ('hook', 1.6, [
  ("In the winter of 1961, a man typed .506, | and went for a coffee.", "1961年冬天，有个人输入了 .506， | 然后去喝咖啡了。", 1.0),
  ("He'd left something out. One, two, seven, at the end.", "他漏掉了一点东西：末尾的 1、2、7。", 1.0),
  ("When he came back, | it was different weather.", "等他回来， | 天气已经是另一种天气了。", 1.4)], .2),
 ('title', 5.0, [], .2),
 ('clock', .5, [
  ("For three hundred years, people thought of the universe as a clock. | If you knew exactly how it stands now, you could work out everything to come.", "三百年来，人们把宇宙想成一只钟。 | 只要确切知道它现在的样子，就能算出将来的一切。", .7),
  ("And if you knew it nearly exactly? | Then you'd be nearly right.", "那如果只是差不多知道呢？ | 那就差不多算得对。", .9),
  ("It's a very reasonable idea. | It's wrong.", "这个想法非常合理。 | 但它是错的。", 1.3)], .2),
 ('machine', .4, [
  ("Edward Lorenz had some weather of his own. | It was twelve equations, in a computer the size of a desk. | Line by line, it printed its days.", "爱德华·洛伦茨有一份自己的天气： | 十二个方程，装在一台书桌大小的计算机里。 | 它一行一行，打印出一天又一天。", .7),
  ("Margaret Hamilton had programmed it, and Ellen Fetter after her. | A few years later, Hamilton was leading the team that wrote the software for the Moon landing.", "玛格丽特·汉密尔顿给它编过程序，后来是艾伦·费特。 | 几年以后，汉密尔顿带队写出了登月用的软件。", .8),
  ("One day, Lorenz wanted to see a stretch of weather again. | So he typed in the numbers from the printout.", "有一天，洛伦茨想把一段天气再看一遍。 | 他就照着打印纸，把数字输了进去。", .7),
  ("The printout had three decimals. | The machine had been thinking in six.", "打印纸上只有三位小数。 | 机器心里，想的是六位。", 1.2)], .2),
 ('coffee', .4, [
  ("At first, the two lines ran together.", "起初，两条线走在一起。", 2.2),
  ("Then, not quite.", "后来，有一点不一样。", 2.4),
  ("Then one of them had a storm, | and the other had a lovely day.", "再后来，一边是风暴， | 另一边是大晴天。", 1.2),
  ("The machine wasn't broken. Nobody had made a mistake. | One part in four thousand had eaten all the rest.", "机器没有坏，谁也没有算错。 | 是四千分之一，吃掉了剩下的全部。", 1.2)], .2),
 ('double', .4, [
  ("It's because the gap doubles. | And doubles again. | And again.", "因为差距会翻倍。 | 再翻倍。 | 再翻倍。", .9),
  ("Doubling keeps quiet for a long time. | And then there's nothing else.", "翻倍很久都不声不响。 | 然后，就只剩下它了。", 1.4)], .2),
 ('pendulum', .4, [
  ("Here's a pendulum hanging from a pendulum. | And here's another one, let go from the same place, | give or take a hair.", "这是一个挂在摆上的摆。 | 这是另一个，从同一个地方放开， | 只差一根头发丝。", 4.4),
  ("The same rules. The same push. | There's no chance in it anywhere.", "同样的规则，同样的起点。 | 里面没有一点运气。", 3.2),
  ("And there they go.", "瞧，分道扬镳了。", 4.6),
  ("That's what chaos means. It doesn't mean random. | It means that nearly isn't good enough.", "这就是混沌的意思。它不是随机。 | 它是说：差不多，是不够的。", 1.3)], .2),
 ('butterfly', .4, [
  ("Lorenz boiled his weather down to three equations, | and drew where they went.", "洛伦茨把天气浓缩成三个方程， | 画出了它们走过的地方。", 3.0),
  ("It never repeats itself. | And it never leaves.", "它从不重复自己。 | 它也从不离开。", 1.6),
  ("He used to talk about the flap of a seagull. | For a lecture in 1972, somebody changed the title to a butterfly, | while he was abroad and couldn't be asked.", "他原来说的，是海鸥扇一下翅膀。 | 1972年的一次演讲，有人把题目改成了蝴蝶， | 当时他在国外，没法问他。", .9),
  ("The picture had been one all along.", "而那张图，其实一直就是只蝴蝶。", 1.6),
  ("And no, a butterfly doesn't make a storm. | It's one breath among a great many billions.", "还有，蝴蝶造不出风暴。 | 它只是亿万次呼吸里的一次。", 1.2)], .2),
 ('rabbits', .5, [
  ("Now for the strange part. Here's a rule about rabbits. | Rabbits make more rabbits. Too many rabbits go hungry.", "奇怪的来了。有一条关于兔子的规则： | 兔子会生兔子；兔子太多，就会挨饿。", .7),
  ("Turn up the births. At first, the number settles down. | Then it jumps between two. | Then four. Then eight. | Then it goes mad.", "把出生率调高。一开始，数目会稳定下来。 | 接着，它在两个数之间跳。 | 然后是四个，八个。 | 然后，它疯了。", 1.6),
  ("But look at the madness closely. | There are gaps in it, where everything is calm. | And in the gaps is the whole picture again, very small.", "可是，凑近看看这片疯狂。 | 里面有些空隙，一切都很平静。 | 空隙里，又是整张图，小小的。", 1.6)], .2),
 ('forecast', .5, [
  ("So is the forecast no use? | For about ten days, it's rather good. | At around two weeks, there seems to be a wall.", "那么，天气预报没用吗？ | 十天左右，它相当准。 | 到两个星期上下，似乎有一堵墙。", .8),
  ("And there's a trick. Don't ask for one answer. | Start dozens of forecasts, each a little different.", "有个窍门：别只要一个答案。 | 同时启动几十个预报，每个都差一点点。", 1.6),
  ("If they stay together, trust them. | If they don't, take an umbrella. And a hat.", "如果它们走在一起，就相信它们。 | 如果散开了，带把伞，再戴顶帽子。", 1.0),
  ("And the climate? That's another question. | I can't tell you where this dot will be next year. | I can tell you that it'll be on the butterfly.", "那么气候呢？那是另一个问题。 | 我说不出这个点明年会在哪儿。 | 但我能告诉你，它一定在那只蝴蝶上。", 1.6)], .2),
 ('end', .5, [
  ("There is a perfect forecast for the whole of next year. | All it needs is every number in the world, | down to the last decimal.", "明年全年的完美预报，是存在的。 | 它只需要世界上的每一个数字， | 精确到最后一位小数。", 1.2),
  ("There isn't a last decimal.", "可是，没有最后一位。", 1.8),
  ("Lorenz had only gone out for an hour.", "洛伦茨只不过出去了一个小时。", 2.2)], .2),
 ('credit', 1.0, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 与 Claude 制作。 | 感谢观看！", 1.4)], 4.8),
]
