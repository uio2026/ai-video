"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'A, C, G and T': 'A, C, G, and T', 'A only goes with T': '[A](/ˈA/) only goes with T'}

SHOTS = [
 ('hook', 1.4, [
  ("In nearly every cell of your body, there's a knitting pattern.", "你身上几乎每一个细胞里，都有一份编织图。", .9),
  ("It's two metres long, | and it's folded into something too small to see.", "它有两米长， | 折好了，塞在小得看不见的地方。", .9),
  ("It tells the cell how to make you. | And nobody is sure what most of it is for.", "它告诉细胞，怎么把你织出来。 | 而其中大部分有什么用，谁也说不准。", 1.3)], .2),
 ('title', 5.0, [], .2),
 ('stitches', .4, [
  ("There are only four stitches. A, C, G and T. | You have three thousand million of them, in a row.", "针法只有四种：A、C、G、T。 | 你有三十亿针，排成一行。", .8),
  ("The yarn has two strands, and they're fussy. | A only goes with T, and C only goes with G.", "毛线有两股，而且很挑剔。 | A 只配 T，C 只配 G。", .8),
  ("So if you pull them apart, | each half remembers what the other one was.", "所以，把它们拆开以后， | 每一半都记得另一半是什么样。", 1.2)], .2),
 ('copy', .4, [
  ("That's how it's copied, | every time a cell divides. All of it, in a few hours.", "它就是这样抄写的： | 细胞每分裂一次，全文抄一遍，只花几个小时。", .8),
  ("Somebody reads along behind the needles, | and unpicks the mistakes.", "有个校对员，跟在织针后面， | 把织错的拆掉。", .8),
  ("In the end, about one stitch in a thousand million is wrong.", "到最后，大约十亿针里，才错一针。", 1.1)], .2),
 ('read', .4, [
  ("But a pattern isn't a jumper. | Something has to read it, and knit.", "不过，编织图不是毛衣。 | 得有谁照着它，动手织。", .8),
  ("It reads three stitches at a time. | Every three of them say, add this bead. Or they say, stop.", "它一次读三针。 | 每三针的意思是：加上这颗珠子。或者是：停。", .9),
  ("The beads make a string. The string folds itself up. | That's a protein, and proteins do nearly everything in you.", "珠子连成一串，这一串自己折起来。 | 这就是蛋白质。你身上的事，几乎都是它们在做。", 1.2)], .2),
 ('same', .4, [
  ("Every cell has the whole pattern. | The one in your eye, and the one in your toenail.", "每个细胞都有整份图纸。 | 眼睛里的有，脚趾甲里的也有。", .8),
  ("The difference is in the bookmarks. | The toenail never opens the page about seeing.", "区别在于书签。 | 脚趾甲从来不翻“怎么看东西”那一页。", 1.0),
  ("It's probably for the best.", "这样大概最好。", 1.3)], .2),
 ('photo', .5, [
  ("In 1952, Rosalind Franklin and her student Raymond Gosling | took the best picture of the yarn that anyone had seen. | It was an X, made of dots.", "1952年，罗莎琳德·富兰克林和她的学生雷蒙德·葛斯林， | 拍下了当时最清楚的一张毛线照片。 | 是一个由小点组成的 X。", .8),
  ("A colleague showed it to James Watson. She wasn't told. | Watson and Francis Crick built the model, | with her measurements in it.", "一位同事把它给詹姆斯·沃森看了，没有告诉她。 | 沃森和弗朗西斯·克里克搭出了模型， | 里面用着她测出的数据。", .8),
  ("The prize went to three men, in 1962. | She had died four years earlier.", "1962年，奖颁给了三位男士。 | 她在四年前已经去世了。", 1.6)], .3),
 ('misprint', .5, [
  ("Now and then, a stitch comes out different. | You have about seventy that neither of your parents had.", "偶尔，会有一针跟原来不一样。 | 你身上大约有七十针，是父母都没有的。", .8),
  ("Most of them do nothing at all. | Some do harm, and that's nobody's fault.", "大多数什么也不影响。 | 有些会带来病痛，那不是谁的错。", 1.4),
  ("And once in a while, | a jumper turns up with a third sleeve.", "而每隔很久， | 会冒出一件有三只袖子的毛衣。", 1.6)], .2),
 ('milk', .4, [
  ("It sounds silly, until somebody finds a use for it. | A few thousand years ago, one changed stitch | let some grown-ups go on drinking milk.", "听上去很傻，直到有人发现它的用处。 | 几千年前，有一针变了， | 让一些成年人能继续喝牛奶。", .8),
  ("That was in Europe. In Africa, herders got there too. | With different stitches.", "那是在欧洲。在非洲，牧民们也做到了， | 用的是另外几针。", 1.2)], .2),
 ('banana', .4, [
  ("It's a very old pattern. | Six in ten of your genes have a cousin in the banana.", "这份图纸非常古老。 | 你的基因里，十个有六个能在香蕉里找到表亲。", 1.0),
  ("That doesn't make you mostly banana. | It means that burning sugar, and dividing, and being alive | were worked out once, a very long time ago.", "这不等于说，你大半是香蕉。 | 它的意思是：怎么烧糖，怎么分裂，怎么活着， | 很久很久以前，就已经想好了。", 1.2)], .2),
 ('rest', .4, [
  ("And the rest? The parts that spell out proteins | are only one or two stitches in a hundred.", "那其余的呢？真正写着蛋白质的部分， | 一百针里只有一两针。", .8),
  ("Some of the others are bookmarks and switches. | Some are very old jokes, | that do nothing but copy themselves.", "其他的，有些是书签和开关。 | 有些是很老的笑话， | 除了复制自己，什么也不干。", .9),
  ("How much of it matters? | One study said eight per cent. Another had said eighty. | It depends on what you mean by matters.", "到底有多少是要紧的？ | 有一项研究说，百分之八。另一项说过，百分之八十。 | 这要看你说的“要紧”是什么意思。", 1.2)], .2),
 ('scissors', .4, [
  ("These days we can change a stitch on purpose. | There are people who were ill, and aren't any more.", "如今，我们能有意改动一针了。 | 有些人原来病着，现在不病了。", .9),
  ("It's a wonderful tool. | It's also a pair of scissors.", "这是了不起的工具。 | 它也是一把剪刀。", 1.4)], .2),
 ('you', .5, [
  ("So is the pattern you? | Identical twins have the same one. | They still argue about the window.", "那么，图纸就是你吗？ | 同卵双胞胎的图纸一样。 | 他们照样为开不开窗吵架。", 1.0),
  ("A pattern doesn't know who'll do the knitting, | or what the weather will be, | or where you'll go in it.", "图纸不知道谁来织， | 不知道天气会怎样， | 也不知道你会穿着它去哪儿。", 1.3)], .2),
 ('end', .5, [
  ("If you laid all of it end to end, everything in all your cells, | it'd go to the Sun and back, a good many times.", "如果把你全身细胞里的线首尾相连， | 能去太阳再回来，好多个来回。", 1.1),
  ("And nowhere on it does it say | what you should do on Tuesday.", "而上面没有一处写着， | 星期二你该干什么。", 2.2)], .2),
 ('credit', 1.0, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 与 Claude 制作。 | 感谢观看！", 1.4)], 4.8),
]
