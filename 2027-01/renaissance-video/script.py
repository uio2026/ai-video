"""The narration in English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. {1418|fourteen eighteen} shows the first part and speaks the second. take=1 is for a line of
two or three words, which the voice would swallow if it stood alone. README.md and CREDITS.md name the sources.
"""
import os
NAME, TITLE = 'The-Renaissance-in-a-Dozen-Eggs', 'The Renaissance in a Dozen Eggs · 一打鸡蛋里的文艺复兴'
WORKERS, CRF = int(os.environ.get('WORKERS', 4)), 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'prepare': ['prepare.py'], 'studio': ['studio.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
CAST = {'nar': ("An English man of about sixty with a warm, slightly husky baritone voice. He keeps hens, reads history in the evening, and finds most of it funny and some of it sad. Relaxed, dry, kind and precise; he talks to one person across a kitchen table, with natural pauses and lively intonation, never like an advertisement or a lecture.",
         "Good morning. Mind the step, and mind the hens. I was just going to make some breakfast, so you have come at the right time. Sit down, and I'll tell you something while the water gets hot. It is quite a long story, and I have never managed to tell it without breaking something.", 112)}
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('egg', 1.6, [
  n("This is an egg. | Around {1418|fourteen eighteen}, in Florence, somebody used one to win a building contract.", "这是一个鸡蛋。 | 1418年前后，在佛罗伦萨，有人用它赢下了一项工程。", .7),
  n("The city had a cathedral with a hole in the roof, more than forty metres across, | and nobody knew how to close it.", "这座城市有一座大教堂，屋顶上留着一个四十多米宽的洞， | 谁也不知道该怎么把它盖上。", .6),
  n("A goldsmith called {Filippo Brunelleschi|Filippo Broonelleskee} said that he could. | He wouldn't say how. So they told him to explain himself.", "一个叫菲利波·布鲁内莱斯基的金匠说他能， | 但不肯说怎么做。于是大家要他讲清楚。", .6),
  n("He asked for an egg. | Whoever can make this stand up on a piece of marble, he said, should build the dome.", "他要了一个鸡蛋。 | 他说：谁能让它在大理石上立起来，就由谁来建穹顶。", .8),
  n("They all tried, and none of them could. | Then he knocked one end of it flat, and there it stood.", "大家都试了，没有一个成功。 | 接着他把一头磕平，鸡蛋就立住了。", 1.0),
  n("Well, we could have done that, they said. | Yes, he said. And you could build the dome, too, if I showed you my plan.", "“这个我们也会啊。”他们说。 | “没错，”他说，“我要是给你们看了图纸，穹顶你们也会建。”", .9),
  n("It was printed more than a century later, and it may not be true. | The dome is.", "这个故事一百多年后才印成书，未必是真的。 | 但穹顶是真的。", .9)], .3),
 ('title', 5.0, [], .2),
 ('box', .5, [
  n("The word Renaissance means being born again. | So it ought to be possible to tell it with eggs.", "“文艺复兴”这个词，原意是“再次出生”。 | 所以，用鸡蛋来讲它，应该讲得通。", .6),
  n("I have a box here with room for a dozen. | That was the first.", "我这里有个盒子，能装一打。 | 刚才那是第一个。", .7)], .3),
 ('florence', .5, [
  n("Why Florence? Start with the money. | It had wool, silk, and banks with branches from London to Naples, | and its gold coin was trusted everywhere.", "为什么是佛罗伦萨？先说钱。 | 它有羊毛、丝绸，银行分号从伦敦开到那不勒斯， | 它的金币到处都有人认。", .6),
  n("It had guilds that tried to outdo each other in public, in marble and bronze, | and no king to tell them to stop.", "它的行会喜欢在大庭广众之下，用大理石和青铜互相较劲， | 而且没有国王叫它们住手。", .6),
  n("And two generations earlier, the plague had killed perhaps half of the city. | Those who were left had more to inherit, and a great deal to pray about.", "两代人以前，瘟疫夺走了大约半座城的人。 | 活下来的人继承得更多，要祈祷的事也更多。", .8),
  n("It also had Rome, a few days down the road: a whole ruined city to measure. | Brunelleschi went there and dug about, and people took him for a treasure hunter.", "几天路程之外还有罗马：一整座可以拿来测量的废墟。 | 布鲁内莱斯基去那里东挖西挖，大家还以为他在找宝藏。", .7),
  n("In {1420|fourteen twenty} he began. There was no forest of timber to hold the dome up. | He laid the bricks in a herringbone, | so that each ring held itself while the mortar was still wet.", "1420年，他动工了。没有用成片的木架来支撑穹顶。 | 他把砖砌成人字形， | 灰浆还没干，每一圈就已经自己撑住了自己。", .7),
  n("It took sixteen years, and perhaps four million bricks. | There's still no bigger dome of brick in the world.", "前后用了十六年，大约四百万块砖。 | 直到今天，世界上还没有比它更大的砖砌穹顶。", .7),
  n("As for its shape, I leave that to you. | I only count the eggs.", "至于它的形状像什么，您自己看吧。 | 我只管数鸡蛋。", 1.0)], .3),
 ('ovo', .7, [
  n("The second egg is two thousand years old, and it's in a book. | Ab ovo. From the egg.", "第二个鸡蛋有两千岁了，它在一本书里。 | Ab ovo：“从蛋说起”。", .6),
  n("The Roman poet Horace says it about storytellers who begin much too early. | But that was the great idea of the time: | to go back to the egg, and begin again.", "这是罗马诗人贺拉斯的话，说的是那些讲故事开头太早的人。 | 可这恰恰是那个时代的大主意： | 回到蛋那里，重新来过。", .7),
  n("Back to the Romans, and behind them to the Greeks. | Most of it had never been lost. Monks had been copying Latin books for centuries.", "回到罗马人，再回到罗马人背后的希腊人。 | 其实大部分并没有失传，修道士们抄了几百年的拉丁文书。", .6),
  n("And the Greeks had been read in Baghdad, in Cairo and in Córdoba, | by scholars who translated them, argued with them, and added a good deal of their own.", "而希腊人的书，在巴格达、开罗和科尔多瓦一直有人读。 | 那里的学者翻译它们，和它们争论，还添上了自己的许多东西。", .7),
  n("But there were gaps, and people went hunting. | In {1417|fourteen seventeen} Poggio Bracciolini, a papal secretary who had just lost his pope, | searched the monasteries of Germany.", "但总有缺漏，于是有人去搜寻。 | 1417年，教宗秘书波焦·布拉乔利尼刚刚没了教宗， | 就去翻德意志的修道院。", .6),
  n("He found a poem that hardly anybody had read for hundreds of years. | Everything is made of atoms, it says, and there's no need to be afraid of the gods.", "他找到一首几百年来几乎没人读过的长诗。 | 诗里说：万物都由原子构成，不必害怕神灵。", .8),
  n("People who studied such things were called humanists. | They taught grammar, history, poetry, and how to win an argument. | And they thought that a human life was worth a closer look.", "研究这些的人被称为人文主义者。 | 他们教语法、历史、诗歌，还教怎么吵赢。 | 他们认为，人的一生值得仔细看一看。", .7),
  n("They also invented the Middle Ages, | which is what you call everybody else's thousand years when you're very pleased with your own.", "“中世纪”也是他们发明的： | 一个人对自己的时代太满意，就会这样称呼别人的一千年。", 1.0)], .3),
 ('yolk', .7, [
  n("The third egg is in the paint. | In those days nearly every panel in Italy was painted with yolk: | powdered colour, a little water, and egg.", "第三个鸡蛋在颜料里。 | 那时候，意大利的木板画几乎都是用蛋黄画的： | 颜料粉、一点水，加上鸡蛋。", .6),
  n("Cennino Cennini wrote the handbook. | For young faces, he says, take the egg of a town hen, because its yolk is paler. | The country hen is for the old and the sunburnt.", "琴尼诺·琴尼尼写了一本手册。 | 他说，画年轻人的脸，要用城里母鸡的蛋，因为蛋黄颜色浅。 | 乡下母鸡的蛋，留给年老的和晒黑的。", .8),
  n("It dries almost at once. So every shadow is made of little strokes, thousands of them. | Go close enough, and you can count them.", "它几乎一画就干，所以每一处阴影都是用成千上万的细笔画堆出来的。 | 凑近了看，数都数得出来。", .7),
  n("A painter was a craftsman. | In Florence he belonged to the same guild as the doctors and the pharmacists. | His contract said how much gold he had to use, and how much blue.", "画家是手艺人。 | 在佛罗伦萨，他和医生、药剂师同属一个行会。 | 合同里写明他要用多少金，用多少蓝。", .6),
  n("The best blue was ground from a stone that came from Afghanistan. | It's on the Virgin's cloak because it was the most expensive thing in the shop.", "最好的蓝色，是用阿富汗运来的石头磨成的。 | 它总出现在圣母的斗篷上，因为那是店里最贵的东西。", .8),
  n("Now watch what happens to the people. About {1290|twelve ninety}. | About {1305|thirteen hundred and five}. | About {1425|fourteen twenty-five}.", "现在请注意看画里的人。约1290年。 | 约1305年。 | 约1425年。", .7),
  n("They've been given weight. They've been given a floor to stand on. | And they've been given something to cry about.", "他们有了重量，有了可以站立的地面， | 也有了值得一哭的事。", 1.0)], .3),
 ('hang', .7, [
  n("The fourth egg hangs on a chain. | Piero della Francesca painted it in the {1470s|fourteen seventies}, for the Duke of Urbino.", "第四个鸡蛋挂在一根链子上。 | 这是皮耶罗·德拉·弗朗切斯卡在1470年代为乌尔比诺公爵画的。", .6),
  n("Everything in this room has been worked out. You could build it. | The trick is called perspective, and it needs one ruler and one decision.", "这间屋子里的一切都是算出来的，你真能照着把它建起来。 | 这一招叫透视，只需要一把尺子和一个决定。", .7),
  n("The decision is where you stand. Then every line that runs away from you | goes to the same point.", "那个决定就是：你站在哪里。定下来之后，每一条远离你的线， | 都通向同一个点。", 1.0),
  n("Brunelleschi had shown it with a painted panel, a peephole and a mirror. | In {1435|fourteen thirty-five} Leon Battista Alberti wrote down the rules, and then anybody could do it.", "布鲁内莱斯基用一块画板、一个小孔和一面镜子演示过它。 | 1435年，莱昂·巴蒂斯塔·阿尔贝蒂写下了规则，从此人人都能做。", .7),
  n("It's more than a trick. Until then, a picture was simply there, for God and everybody. | This one knows where you are.", "这不只是技巧。在那以前，画就是画，给上帝看，也给所有人看。 | 而这一幅，知道你站在哪里。", .9),
  n("The man on his knees has paid for it. | Federico da Montefeltro was a soldier for hire, with one of the best libraries in Italy. | You always see this side of him. He'd lost the other eye in a tournament.", "跪着的这位是出钱的人。 | 费代里科·达·蒙特费尔特罗，一位雇佣军统帅，拥有意大利数一数二的藏书。 | 你永远只看得到他的这一侧，另一只眼睛在比武时没了。", .7),
  n("That was how it worked. Dukes, popes and bankers had money, and a bad conscience. | Painters turned both of them into something beautiful.", "事情就是这样运转的。公爵、教宗和银行家有钱，也有一颗不安的良心。 | 画家把这两样都变成了美。", .8),
  n("And the egg? It stands for the Virgin birth. | Or for the duke's family, whose badge was an ostrich. | Scholars have been arguing for a hundred years. One article is called: Not an Ostrich Egg?", "那个蛋呢？象征圣母童贞生子。 | 也可能指公爵的家族，他们的徽记是鸵鸟。 | 学者们争了一百年。有篇论文的标题就叫《不是鸵鸟蛋？》", 1.0)], .3),
 ('oil', .7, [
  n("The fifth egg is missing. | North of the Alps, in Bruges, {Jan van Eyck|Yan van Ike} didn't need one. He mixed his colours with oil.", "第五个鸡蛋不见了。 | 在阿尔卑斯山以北的布鲁日，扬·凡·艾克用不着它。他用油调颜料。", .7),
  n("Oil dries slowly. You can lay it on as thin as glass, one coat over another, | and come back tomorrow and change your mind.", "油干得慢。可以涂得像玻璃一样薄，一层盖着一层， | 明天回来，还能改主意。", .6),
  n("Look at the brass. Look at the dog. | And look at the mirror: there's the whole room again, from behind, with two more people coming in.", "看这黄铜。看这只狗。 | 再看这面镜子：整间屋子又出现了一遍，是从背后看的，还有两个人正走进来。", .7),
  n("And on the wall, in his best handwriting: | Jan van Eyck was here, {1434|fourteen thirty-four}.", "墙上，他用最漂亮的字写着： | 扬·凡·艾克到此，1434年。", 1.0),
  n("So there was more than one Renaissance, and they did business with each other. | The Medici bank had a man in Bruges called Tommaso Portinari, and he sent this home.", "所以，文艺复兴不止一个，而且它们彼此有生意往来。 | 美第奇银行在布鲁日有个经理，叫托马索·波蒂纳里，他把这幅画寄回了家。", .7),
  n("It reached Florence in {1483|fourteen eighty-three}. The painters went to look, | and stopped in front of three shepherds with rough hands and no manners.", "1483年，画运到了佛罗伦萨。画家们都跑去看， | 在三个双手粗糙、毫无规矩的牧羊人面前停住了脚。", .7),
  n("Two years later, one of them painted these. | He'd been paying attention.", "两年后，其中一位画了这几个人。 | 看来他当时看得很仔细。", .7),
  n("Soon nearly everybody in Italy was painting with oil. | The hens took it well.", "没过多久，意大利几乎人人都改用油画了。 | 母鸡们对此表示理解。", 1.0)], .3),
 ('white', .7, [
  n("The sixth is only the white. Beaten to a froth and left to stand, it turns into a glue | that holds gold on the pages of books.", "第六个只用蛋清。打成泡沫，再静置一阵，就成了一种胶， | 用来把金箔粘在书页上。", .7),
  n("A book like this took months, and at the end there was one. | In Mainz, about {1455|fourteen fifty-five}, Johannes Gutenberg finished about a hundred and eighty at once.", "这样一本书要做好几个月，做完了也只有一本。 | 1455年前后，约翰内斯·谷登堡在美因茨一口气做出了约一百八十本。", .7),
  n("China and Korea had printed with movable type long before him. | What he had was a small alphabet, a good mould for the letters, | and a great many customers.", "中国和朝鲜早就用过活字印刷了。 | 他有的是一套很小的字母表、一个好用的铸字模具， | 还有一大批顾客。", .7),
  n("By {1500|fifteen hundred} there were presses in more than two hundred towns, | and millions of books.", "到1500年，两百多座城市有了印刷所， | 书有了几百万册。", .6),
  n("In Venice, Aldus Manutius made them small. Virgil, to put in your bag, | in a new, slanting letter, which we still call Italic.", "在威尼斯，阿尔杜斯·马努提乌斯把书做小了：一本能装进包里的维吉尔， | 用一种新的斜体字印成，英文至今还叫它“意大利体”。", .7),
  n("Before that, you went to the book. | Now the book went with you, and you could disagree with it in private.", "在那以前，是人去找书。 | 现在书跟着人走，你还可以私下里不同意它。", .8),
  n("You've been looking at the result for some minutes, by the way. | The letters at the bottom of the screen go back to Claude Garamont, in Paris, in the sixteenth century.", "顺便说一句，成果您已经看了好几分钟了。 | 屏幕下方的英文字母，出自十六世纪巴黎的克洛德·加拉蒙。", 1.0)], .3),
 ('leda', .7, [
  n("The seventh is Leonardo's, and there are two of it. | Leda and the swan, and four babies, fresh from the shell.", "第七个是列奥纳多的，而且是一对。 | 丽达与天鹅，还有四个刚出壳的婴儿。", .7),
  n("His own painting is lost. This is somebody's copy. | But it's what he always wanted to know: how does one thing come out of another?", "他自己的原作已经失传，这是别人的摹本。 | 但这正是他一辈子想弄清楚的事：一样东西，是怎么从另一样里长出来的？", .7),
  n("Water, hair, plants, wings. A child, curled up in the womb like a chick. | About seven thousand pages of it are left. He never published one.", "水流、头发、植物、翅膀，还有一个孩子，像小鸡一样蜷在母腹里。 | 这样的手稿留下了大约七千页，他生前一页也没有发表。", .9),
  n("In Milan he was supposed to paint a wall. | You do that into wet plaster, before it dries. You have to be quick. | Leonardo was many things, but he wasn't quick.", "在米兰，他要画一面墙。 | 画壁画得趁灰泥没干，动作要快。 | 列奥纳多有很多优点，但快不在其中。", .7),
  n("So he used egg and oil, on a dry wall, and came and went as he pleased. | Some days he only stood there and looked.", "于是他用鸡蛋和油，画在干墙上，来去随意。 | 有些日子，他只是站在那儿看。", .7),
  n("Twenty years later, a visitor wrote that it was beginning to spoil. | It's the saddest thing that has ever been done with an egg.", "二十年后，一位访客写道，画已经开始坏了。 | 这是人类用鸡蛋做过的最伤心的一件事。", .9),
  n("But look what he was after. Not thirteen holy men in a row. | Somebody has just said: one of you will betray me. | And it goes through the table like a wave.", "但请看他想要的是什么。不是一排十三位圣人。 | 有人刚刚说：你们中间有一个人要出卖我。 | 这句话像波浪一样传过整张桌子。", 1.1)], .3),
 ('columbus', .7, [
  n("You may know the eighth. Columbus is back from his voyage, and at dinner somebody says | that anybody could have found those islands.", "第八个您也许听过。哥伦布航海归来，饭桌上有人说， | 那些岛谁都找得到。", .6),
  n("He asks for an egg. | Yes. It's the same egg.", "他要了一个鸡蛋。 | 对，就是同一个鸡蛋。", .9),
  n("Columbus's dinner was printed in {1565|fifteen sixty-five}. | Brunelleschi's egg had been in print for fifteen years by then. | A good story finds a more famous owner.", "哥伦布的这顿饭，1565年才印成书。 | 那时，布鲁内莱斯基的鸡蛋已经印出来十五年了。 | 好故事总会找到一个更有名的主人。", .9),
  n("And the islands hadn't been waiting to be found. | The people who lived there are called the Taíno. | They had villages and fields, and a word for hurricane.", "而那些岛屿，也并没有在等着被人发现。 | 住在那里的人叫泰诺人。 | 他们有村庄，有田地，“飓风”这个词就来自他们。", .8),
  n("Nobody knows how many they were on Hispaniola. | Some say a hundred thousand, some say far more. | Twenty-two years later, the Spaniards counted about thirty thousand.", "伊斯帕尼奥拉岛上原有多少人，没有人知道。 | 有人说十万，有人说远不止。 | 二十二年后，西班牙人清点时，只剩大约三万。", .9),
  n("War, forced labour, hunger, and illnesses that they'd never met. | And then the ships began to bring people from Africa, who had been sold.", "战争、强迫劳动、饥饿，还有他们从未遇到过的疾病。 | 后来，船只又开始从非洲运来被贩卖的人。", .9),
  n("That's part of the Renaissance, too. | It goes in the box with the others.", "这也是文艺复兴的一部分。 | 它和别的鸡蛋一样，要放进盒子里。", 1.3)], .4),
 ('rome', .7, [
  n("The ninth egg is the biggest. It's in Rome. | Around {1510|fifteen ten}, a pope in a hurry had two painters at work a few rooms apart.", "第九个鸡蛋最大，它在罗马。 | 1510年前后，一位性急的教宗让两位画家同时开工，中间只隔几间屋子。", .7),
  n("Raphael was painting the old Greeks, and giving them the faces of people he knew. | The one in front, who's sulking, is probably Michelangelo.", "拉斐尔在画古希腊人，把熟人的脸安在了他们身上。 | 前面这个生闷气的，多半就是米开朗琪罗。", .8),
  n("Michelangelo was next door, on a scaffold, with paint dripping into his face. | It took him four years.  He wrote a poem about it. | It ends: I'm in the wrong place, and I'm no painter.", "米开朗琪罗就在隔壁的脚手架上，颜料滴了他一脸。 | 他画了四年，还为此写了一首诗， | 结尾说：我来错了地方，我也不是画家。", 1.0),
  n("When he was past seventy, they gave him Saint Peter's, and he designed the dome. | He had grown up in the shadow of the one in Florence.", "他七十多岁的时候，又接手了圣彼得大教堂，设计了穹顶。 | 他是在佛罗伦萨那座穹顶的影子里长大的。", .7),
  n("After his death it was built steeper than his drawing. | Rather more like an egg.", "他去世以后，穹顶建得比他的设计更陡一些， | 也就更像鸡蛋了。", .8),
  n("It was going to be the largest church in the world. | So somebody had to pay for it.", "这将是世界上最大的教堂。 | 所以，总得有人出钱。", .9)], .3),
 ('luther', .7, [
  n("The pope sold forgiveness. | It came as a printed form, with a gap for your name.", "教宗出售赦免。 | 那是一张印好的表格，留着空格填名字。", .7),
  n("In {1517|fifteen seventeen} a professor in Wittenberg wrote down ninety-five objections. | Number eighty-six: the pope is so rich. Why doesn't he build Saint Peter's with his own money?", "1517年，维滕贝格的一位教授写下了九十五条异议。 | 第八十六条说： 教宗这么有钱，为什么不用自己的钱来盖圣彼得大教堂？", .7),
  n("And because there were presses in more than two hundred towns, | Martin Luther was soon famous in all of them.", "因为已经有两百多座城市有了印刷所， | 马丁·路德很快在每一座都出了名。", .7),
  n("The best scholar of the age, Erasmus of Rotterdam, | had already laughed at the monks, | and printed the New Testament in Greek, so that people could check.", "当时最了不起的学者，鹿特丹的伊拉斯谟， | 早就嘲笑过修道士， | 还印出了希腊文的《新约》，好让大家自己去核对。", .7),
  n("So the monks had a saying. Erasmus laid the egg, and Luther hatched it. | That's our tenth.", "于是修道士们有句话：伊拉斯谟下的蛋，路德孵出来的。 | 这就是我们的第十个。", .7),
  n("Erasmus wrote back that he had laid a hen's egg. | What Luther had hatched was quite a different bird.", "伊拉斯谟回信说，他下的是一个鸡蛋， | 路德孵出来的，完全是另一种鸟。", .9),
  n("Europe broke in two, and fought about it for more than a hundred years. | Hieronymus Bosch had already painted hell, | with a man in the middle whose body is a broken egg.", "欧洲裂成两半，为此打了一百多年。 | 在那之前，希罗尼穆斯·博斯已经画过地狱， | 正中央的那个人，身体是一只破蛋。", .7),
  n("He's looking back over his shoulder, | like somebody who would rather not say how it ends.", "他正扭头往回看， | 好像不太想告诉我们结局。", 1.1)], .3),
 ('open', .7, [
  n("So the Church could be wrong. What about the ancients? | In {1543|fifteen forty-three}, two books came out in one year.", "看来教会也会出错。那么古人呢？ | 1543年，同一年里出了两本书。", .6),
  n("In one of them, Nicolaus Copernicus takes the Earth out of the middle, | and sends it round the Sun. | In the other, Andreas Vesalius opens up a human body, | and finds that the old books describe the inside of an ape.", "在第一本里，尼古拉·哥白尼把地球从正中央挪开， | 让它绕着太阳转。 | 在第二本里，安德烈亚斯·维萨里打开人体， | 发现古书上写的其实是猴子的内脏。", .9),
  n("And in May {1564|fifteen sixty-four}, in Bologna, a young Dutchman called Volcher Coiter | takes two hens and twenty-three eggs. | Every day, he opens one.", "1564年5月，在博洛尼亚，一个叫福尔赫·科伊特的荷兰年轻人， | 准备了两只母鸡、二十三个蛋。 | 每天，他打开一个。", .8),
  n("On the third day, in the yolk, there's a red point. | It's beating.", "第三天，蛋黄里有一个红点。 | 它在跳。", 1.4),
  n("Aristotle had written that two thousand years before, and everybody had read it. | For a very long time, hardly anybody had looked.", "两千年前，亚里士多德就写过这件事，人人都读过。 | 可是很长很长时间里，几乎没有人去看一眼。", .8),
  n("That's when it grows up. The Renaissance began by believing the old books. | Number eleven is where it starts to check them.", "它就是在这时候长大的。文艺复兴始于相信古书， | 到了第十一个鸡蛋，它开始检验古书了。", 1.0)], .3),
 ('kepler', .7, [
  n("Number twelve is four hundred and fifty million kilometres long. | It's the path of Mars, and for a while it was an egg.", "第十二个，长四亿五千万公里。 | 它是火星的轨道，有一阵子，它是个鸡蛋。", .7),
  n("Everybody knew that planets move in circles. The Greeks had said so, Copernicus still said so. | A circle is perfect, and so is heaven.", "人人都知道行星走的是圆。希腊人这么说，哥白尼也还这么说。 | 圆是完美的，天空也是完美的。", .7),
  n("In Prague, Johannes Kepler had the best measurements that had ever been made, | and Mars didn't fit. | It was wrong by about a quarter of the width of the Moon.", "在布拉格，约翰内斯·开普勒手里有当时最精确的观测数据， | 火星却对不上。 | 误差大约是月亮宽度的四分之一。", .7),
  n("He could have let it go. | He let go of the circle instead, after two thousand years. | And what did he try next? An egg.", "他本可以睁一只眼闭一只眼。 | 结果他放弃的是圆，用了两千年的圆。 | 接下来他试了什么？一个鸡蛋。", .9),
  n("He fought with that egg for a long time, and it was wrong as well. | The answer came in {1605|sixteen hundred and five}. | It's an ellipse: an egg with two equal ends.", "他和这个蛋纠缠了很久，它也是错的。 | 1605年，答案来了。 | 是椭圆：一个两头一样大的鸡蛋。", .9),
  n("There was no old book to find that in. | And that makes twelve. The box is full.", "这个答案，哪本古书里都找不到。 | 这样就有十二个了。盒子满了。", 1.2)], .3),
 ('left', .8, [
  n("But there's one left over.", "可是，还剩一个。", 1.0),
  n("Who isn't in the box? Nearly everybody. | Most people in those two hundred years couldn't read. | They ploughed, and cooked, and carried things, and buried their children.", "谁不在盒子里？几乎所有人。 | 那两百年里，大多数人不识字。 | 他们种地、做饭、搬东西，埋葬自己的孩子。", .9),
  n("In {1977|nineteen seventy-seven} the historian Joan Kelly asked whether women had had a Renaissance. | Her answer was: not during the Renaissance.", "1977年，历史学家琼·凯利问：女性有过文艺复兴吗？ | 她的回答是：在文艺复兴时期，没有。", .8),
  n("There are exceptions, and they had to be very good. | Sofonisba Anguissola wasn't allowed to study the naked body, as the men did. | So in {1555|fifteen fifty-five} she painted her sisters at chess, | and one of them is laughing.", "例外是有的，而且她们必须非常出色。 | 索福尼斯巴·安圭索拉不能像男人那样研究人体， | 于是在1555年，她画了妹妹们下棋， | 其中一个正在笑。", .9),
  n("Even the name came later. Painters had talked about a rebirth of art. | It was a French historian, in {1855|eighteen fifty-five}, who made a whole age out of it.", "连这个名字也是后来才有的。画家们说过艺术的重生， | 到了1855年，一位法国历史学家才把它变成了整整一个时代。", .9),
  n("So here's the last egg. Seville, {1618|sixteen eighteen}. | The painter's name is Diego Velázquez, and he's eighteen or nineteen.", "所以，这是最后一个鸡蛋。塞维利亚，1618年。 | 画家叫迭戈·委拉斯开兹，十八九岁。", 1.0),
  n("Everything that we've collected is in it. The oil from Bruges. The room that you could walk into. | The weight. The brass. The shadow of a knife.", "我们一路收集的东西，这里全有。布鲁日的油彩。能走进去的空间。 | 重量。黄铜。一把刀的影子。", 1.0),
  n("Two hundred years before, all this would have been for the Queen of Heaven, with gold behind her head. | This is a woman making lunch.", "两百年前，这一切本该献给天上的女王，头后面还要贴上金。 | 而这是一个正在做午饭的女人。", 1.1),
  n("Nobody wrote down her name. | But he looked at her as carefully as anybody has ever looked at anything.", "没有人记下她的名字。 | 但他看她看得那么仔细，不亚于任何人看过的任何东西。", 1.1),
  n("Perhaps that's what was born. Not genius. There had always been genius. | Just the idea that whatever is in front of you deserves a proper look.", "也许，诞生的就是这个。不是天才，天才一直都有。 | 而是这样一个想法：不管眼前是什么，都值得好好看一看。", 1.6)], .6),
 ('end', .8, [
  n("And the egg on the marble? | You can do it without breaking it. I've tried. | It takes patience, and no committee.", "那么，大理石上的那个鸡蛋呢？ | 其实不用磕破也能立起来，我试过。 | 需要耐心，还有，不要开会。", 2.6),
  n("This video was created by {Uio|U-I-O} and Claude. Thanks for watching!", "本片由 Uio 和 Claude 制作。感谢观看！", .8)], 2.0)]
