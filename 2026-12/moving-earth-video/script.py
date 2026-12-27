"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Tharp': '[Tharp](/θˈɑːp/)', 'Heezen': '[Heezen](/hˈiːzən/)', 'Wegener': '[Wegener](/vˈeɪɡənə/)'}

SHOTS = [
 ('hook', 1.2, [
  ("The top of Mount Everest is made of limestone. | And in the limestone, there are bits of sea creatures.", "珠穆朗玛峰的山顶，是石灰岩。 | 石灰岩里，有海洋动物的碎片。", 1.0),
  ("It's nearly nine kilometres up, | and the nearest beach is hundreds of kilometres away.", "那里海拔将近九千米， | 离最近的海滩有好几百公里。", .9),
  ("Somebody is going to have to fill in a form.", "看来，得有人填张表了。", 1.2)], .2),
 ('title', 4.4, [], .2),
 ('claim', .4, [
  ("This is a claim for damage to a continent. | The other party is also a continent.", "这是一份理赔申请，受损的是一块大陆。 | 肇事的另一方，也是一块大陆。", .9),
  ("Question one. When did the accident happen? | About fifty million years ago.", "第一问：事故发生在什么时候？ | 大约五千万年前。", .8),
  ("Question two. Is the vehicle still moving? | Yes.", "第二问：车辆是否仍在移动？ | 是。", 1.3),
  ("That isn't a mistake. | We'd better go back to the beginning.", "没有填错。 | 我们还是从头说起吧。", .8)], .2),
 ('fit', .5, [
  ("Look at a map, and you'll see it. | South America and Africa look like two halves of a broken plate.", "看看地图，你也会发现： | 南美洲和非洲，像一只盘子摔成的两半。", .7),
  ("People noticed as soon as the maps were good enough. | Most of them said, how nice, and got on with their day.", "地图刚画得像样，就有人注意到了。 | 大多数人说声“真有意思”，就忙别的去了。", .9)], .2),
 ('wegener', .4, [
  ("In 1912, a weather scientist called Alfred Wegener | did not get on with his day.", "1912年，有个研究天气的人，叫阿尔弗雷德·魏格纳， | 他没有去忙别的。", .8),
  ("The same small reptile lay in the rocks of Brazil and of southern Africa. | It was about as long as your arm. | It had not swum the Atlantic.", "巴西和非洲南部的岩石里，有同一种小型爬行动物。 | 它跟你的胳膊差不多长。 | 它可游不过大西洋。", .8),
  ("Old mountain ranges stopped at one coast, | and went on at the other.", "古老的山脉在这边海岸断掉， | 又在对岸接着延伸。", .7),
  ("So he said that the continents had once been together, | and had drifted apart.", "于是他说，各个大陆曾经连在一起， | 后来才漂开。", .9),
  ("Geologists asked him what on earth could push a continent. | He suggested the spin of the planet, and the pull of the Moon and the Sun. | It was far too weak.", "地质学家问他：到底什么力量推得动一块大陆？ | 他猜是地球的自转，以及月亮和太阳的引力。 | 这些力，差得太远了。", .8),
  ("His evidence was good, and his engine was wrong. | So they threw out both.", "他的证据很好，他的发动机是错的。 | 于是人们把两样一起扔了。", 1.0),
  ("Wegener died on the ice of Greenland, in 1930. | The rest of the evidence was under water.", "1930年，魏格纳在格陵兰的冰原上去世。 | 剩下的证据，都在水底。", 1.0)], .2),
 ('tharp', .5, [
  ("In 1952, in New York, Marie Tharp was drawing the floor of the Atlantic, | from echoes that ships had sent down into the dark.", "1952年，在纽约，玛丽·萨普正在画大西洋的海底， | 用的是船只向黑暗深处发出的回声。", .7),
  ("The ships didn't take women. | She got a desk, and the numbers.", "那些船不让女性上。 | 她得到的是一张桌子，和一堆数字。", .8),
  ("Down the middle of the ocean ran a chain of mountains. | And down the middle of the mountains ran a crack.", "大洋正中，有一条山脉。 | 山脉正中，有一条裂缝。", .8),
  ("A crack would mean that the sea floor was being pulled apart. | Her colleague, Bruce Heezen, called it girl talk.", "有裂缝，就意味着海底正在被拉开。 | 她的同事布鲁斯·希曾说，这是“女孩子的闲话”。", 1.0),
  ("Then somebody plotted the earthquakes on a map of the same size. | They lay in the crack, one after another.", "后来，有人在同样大小的地图上标出了地震。 | 它们就在裂缝里，一个挨着一个。", .8),
  ("He came round. | The crack hadn't moved. | Well. Two and a half centimetres a year.", "他改了主意。 | 裂缝可是一动没动。 | 好吧，每年动两厘米半。", 1.1)], .2),
 ('stripes', .4, [
  ("Here's what happens in there. | Hot rock comes up, cools, and turns into new floor.", "裂缝里是这样的： | 滚烫的岩石涌上来，冷却，变成新的海底。", .6),
  ("And as it sets, | it writes down which way north is.", "它在凝固的时候， | 会记下北方在哪边。", .8),
  ("Now and then, the magnetic field of the Earth turns over. | So the floor has stripes, | and the left side matches the right.", "每隔一段时间，地球的磁场会翻个身。 | 所以海底有一道道条纹， | 而且左边和右边对得上。", .8),
  ("It's a tape recorder as wide as an ocean. | Nobody had thought to press play.", "这是一台跟大洋一样宽的录音机。 | 只是没人想到要按播放键。", .8),
  ("Lawrence Morley worked it out in 1963, and two journals turned him down. | Fred Vine and Drummond Matthews worked it out as well. | Theirs was printed.", "1963年，劳伦斯·莫利想通了，两家期刊都退了他的稿。 | 弗雷德·瓦因和德拉蒙德·马修斯也想通了。 | 他们的登了出来。", 1.0)], .2),
 ('sink', .4, [
  ("If the world keeps making new floor, | it ought to be getting bigger. | It isn't.", "如果世界不停地造新海底， | 它就该越来越大。 | 可是并没有。", .8),
  ("So the old floor has to go somewhere. | It goes down.", "所以旧海底总得有个去处。 | 它往下走。", .7),
  ("By now it's cold and heavy. | At the edge of the ocean it bends, | and sinks under its neighbour.", "这时它又冷又重。 | 到了大洋边缘，它弯下去， | 沉到邻居的底下。", .8),
  ("And there, at last, is the engine. | The plates aren't mostly pushed. They're pulled, by their own sinking edge, | like a tablecloth that has started to slide off the table.", "发动机终于找到了。 | 板块主要不是被推着走，而是被自己下沉的边缘拉着走， | 就像一块开始滑下桌子的桌布。", .9),
  ("That's why the sea floor is young. | Almost all of it is less than two hundred million years old. | On land there are rocks of four billion.", "所以海底很年轻。 | 几乎全都不到两亿岁。 | 而陆地上，有四十亿岁的岩石。", .7),
  ("Continents are too light to sink. | They float on top, and get pushed together, | like the skin on hot milk.", "大陆太轻，沉不下去。 | 它们浮在上面，被推挤到一起， | 就像热牛奶上的那层奶皮。", 1.0)], .2),
 ('india', .5, [
  ("Which brings us to the accident.", "这就说到了那场事故。", .8),
  ("India used to live in the south, next to Antarctica. | It came loose, and went north, | at well over ten centimetres a year.", "印度原来住在南方，挨着南极洲。 | 它脱了身，一路向北， | 每年走十几厘米。", .7),
  ("For a continent, | that's reckless driving.", "对一块大陆来说， | 这算危险驾驶。", 1.0),
  ("On the shallow sea floor along its front edge lay the shells of animals | that had died hundreds of millions of years before. | They weren't expecting to be promoted.", "它前缘的浅海海底，躺着一些动物的壳， | 它们几亿年前就死了。 | 它们没想到还会高升。", 1.1),
  ("Then India met Asia. | Neither would go under. Both were too light.", "然后，印度遇上了亚洲。 | 谁也不肯往下沉，两边都太轻。", .8),
  ("So it folded. | And the floor of that sea went up, and up, and up.", "于是，地面起了褶皱。 | 那片海底一直往上升，往上升。", 2.4),
  ("That's the top of Everest.", "那就是珠峰的山顶。", 1.4)], .3),
 ('still', .5, [
  ("Back to question two. Is the vehicle still moving? | Four or five centimetres a year. | It's about as fast as your fingernails.", "回到第二问：车辆是否仍在移动？ | 每年四五厘米。 | 跟你的指甲长得差不多快。", .9),
  ("The mountains are still going up. | Rain and ice and rivers take most of it down again, and carry it to the sea.", "山还在升高。 | 雨水、冰川和河流又把大半削下来，送回海里。", .9)], .2),
 ('quake', .8, [
  ("But rock doesn't give way evenly. | It holds for hundreds of years, and then it lets go in a minute.", "但岩石不会均匀地让步。 | 它撑上几百年，然后在一分钟里松开。", 1.0),
  ("Many millions of people live on top of it. | For them, this has never been a slow story.", "有千千万万的人住在它上面。 | 对他们来说，这从来不是一个缓慢的故事。", 1.8)], .5),
 ('edges', .5, [
  ("Put the earthquakes of the world on one map, | and they draw the edges for you.", "把全世界的地震标在一张地图上， | 它们会替你把边界画出来。", .8),
  ("There are seven or eight big pieces, and a good many small ones. | You're on one now.", "大块的有七八块，小块的还有不少。 | 你现在就在其中一块上。", .8),
  ("Where they pull apart, there's Iceland. | Where one goes under, there's Japan, and the Andes.", "拉开的地方，有冰岛。 | 一块沉到另一块底下的地方，有日本，有安第斯山。", .7),
  ("And where they slide past each other, there's California. | Los Angeles is on its way to San Francisco. | House prices may be affected.", "而互相擦身而过的地方，有加利福尼亚。 | 洛杉矶正在去旧金山的路上。 | 房价或受影响。", 1.0)], .2),
 ('future', .5, [
  ("So where is it all going? | Nobody can say for certain. We're talking about two hundred million years.", "那么，这一切要往哪儿去？ | 谁也说不准，我们说的可是两亿年。", .8),
  ("Perhaps the Atlantic grows until the Pacific is gone. | Perhaps the Atlantic changes its mind.", "也许大西洋越来越宽，直到太平洋消失。 | 也许大西洋改了主意。", .8),
  ("In most versions, everybody ends up in one piece again. | It has happened before, more than once.", "在多数版本里，大家最后又拼成了一整块。 | 这种事以前也发生过，不止一次。", 1.0)], .2),
 ('fault', .4, [
  ("Which leaves the last question on the form. | Whose fault was it?", "表上只剩最后一问了： | 责任在哪一段？", 1.0),
  ("The geologists have put down | several thousand.", "地质学家在断层一栏填的是： | 好几千条。", 1.6),
  ("As for the shells on the summit, | they've gone further than any climber. | And they never moved a muscle.", "至于山顶上那些贝壳， | 它们走得比任何登山者都远。 | 而且，一步也没迈。", 1.8)], .2),
 ('credit', 1.2, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 与 Claude 制作。 | 感谢观看！", 1.5)], 5.0),
]
