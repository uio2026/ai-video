"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
import os
NAME, TITLE = 'The-Most-Boring-Box-in-the-World', 'The Most Boring Box in the World · 世界上最无聊的箱子'
WORKERS, CRF = int(os.environ.get('WORKERS', 2)), 18
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'light': ['bake.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'1954': 'nineteen fifty-four', '1956': 'nineteen fifty-six', '1963': 'nineteen sixty-three', '2025': 'twenty twenty-five', 'McLean': 'Muh-clain', "McLean's": "Muh-clain's", 'Felixstowe': 'Feelix-stow', 'Uio': 'Yoo-ee-oh'}
VOICE = ("A man of about fifty with a deep, even, deadpan voice and natural standard English. He sounds like a patient customs officer who has read out ten thousand forms and is secretly fond of every one of them. Dry, calm, exact, close to the microphone, with small pauses. Never theatrical, never like an advertisement.",
         "One item, grey, no markings. I'm required to ask what's inside. You're not required to be interesting about it. Thank you. That's the nicest answer I've had all day.", 98)
EXTRA = {}
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('cold', 2.4, [
  n("This is a film about a box. | I'm sorry.", "这是一部关于箱子的片子。 | 对不起。", 3.2),
  n("There's nothing in it. | I thought it best to be honest from the start.", "里面什么都没有。 | 我觉得，还是一开始就说实话比较好。", .9),
  n("It has no engine, no screen and no clever parts. The doors open. | That's the only thing it does, and you've just seen it.", "它没有发动机，没有屏幕，也没有什么巧妙的零件。门能开。 | 它就会这一样，你刚才已经看过了。", .9),
  n("And it brought you your shoes, and very likely the chair you're sitting on, | and it changed what half the world does for a living.", "可是，你的鞋是它送来的，你坐的椅子多半也是。 | 半个世界靠什么谋生，也因为它变了样。", .8)], 1.7),
 ('title', 5.2, [
  n("Watch the doors.", "请看门。", .5)], 1.5),
 ('hold', 1.6, [
  n("New York, 1954. A ship called the Warrior is being loaded for Germany. | Sacks, barrels, crates, cartons. One at a time.", "1954年，纽约。一艘叫“勇士号”的船正在装货，要开往德国。 | 麻袋，木桶，板条箱，纸箱。一件一件来。", .6),
  n("Somebody counted them. A hundred and ninety-four thousand, | five hundred and eighty-two pieces.", "有人数过。一共十九万四千 | 五百八十二件。", .8),
  n("It took six days to get them on board, and every single one had to be found a place, by hand. | It was hard, it was skilled, and people got hurt.", "装船用了六天，每一件都得靠人手，给它找到位置。 | 这活儿很重，要手艺，也常有人受伤。", .7),
  n("Some of it was whisky, and some of the whisky went missing. A docker's pay, the joke went, | was twenty dollars a day, and all the Scotch you could carry home.", "有些货是威士忌，有些威士忌就不见了。当时有个笑话，说码头工人的工钱是 | 一天二十美元，外加你搬得回家的全部威士忌。", .8)], 1.6),
 ('lorry', 1.6, [
  n("Malcom McLean owned lorries, and a lorry earns nothing while it waits. | At the docks, it waited.", "马尔科姆·麦克莱恩是开卡车公司的。卡车一等，就不挣钱。 | 而到了码头，就得等。", .9),
  n("Everybody else was trying to unload faster. McLean's idea was not to unload at all. | Leave everything in the box, and move the box.", "别人都在想怎么卸得更快。麦克莱恩的主意是，根本不卸。 | 东西留在箱子里，搬箱子。", .8),
  n("He didn't invent it. There had been boxes on trains, carts and ships for more than a century. | But he saw that the box was the easy part. Everything round it had to change.", "箱子不是他发明的。火车上，马车上，船上，用箱子早就用了一百多年。 | 但他看出来了：箱子好办，要改的是箱子周围的一切。", .8)], 1.6),
 ('ideal', 1.6, [
  n("On the twenty-sixth of April 1956, an old tanker called the Ideal X left Newark for Houston, | with fifty-eight boxes on her deck. Loading them had taken less than eight hours.", "1956年4月26日，一艘叫“理想X号”的旧油轮，从纽瓦克开往休斯敦， | 甲板上放着五十八只箱子。装上去，还不到八小时。", .7),
  n("To load a ton by hand cost five dollars and eighty-three cents. | With the box, it was less than sixteen cents.", "用人手装一吨货，要五美元八十三美分。 | 用箱子，不到十六美分。", .8),
  n("That was the company's own arithmetic, and it left out the ships, the cranes and the harbours. | But still. Sixteen cents.", "这是公司自己算的账，船、吊车和码头的钱都没算进去。 | 不过，也还是……十六美分。", .9)], 1.6),
 ('corner', 1.6, [
  n("Now for the part that really matters. It isn't the box. | It's the corner.", "现在来看真正要紧的部分。不是箱子。 | 是角。", 1.0),
  n("A block of steel with holes in it, eight to a box. A crane can take hold of it. | Or a lock goes in, and makes a quarter of a turn.", "一块带孔的钢，每只箱子八个。吊车可以抓住它。 | 或者插进一把锁，转四分之一圈。", 1.3),
  n("That's it. That was the exciting bit.", "就这样。最精彩的部分已经演完了。", .9),
  n("An engineer called Keith Tantlinger worked it out, and McLean's company held the patents. | In January 1963, it let everybody use them.", "这是工程师基思·坦特林格想出来的，专利在麦克莱恩的公司手里。 | 1963年1月，公司把专利开放给了所有人。", .8),
  n("A lock that only fits your own boxes is worth something. | A lock that fits everybody's is worth rather more.", "只配得上自家箱子的锁，值点钱。 | 配得上所有箱子的锁，值钱得多。", .8)], 1.6),
 ('length', 1.5, [
  n("Then they had to agree how long a box is. | It took years. There were committees.", "接下来，大家得商量好，箱子该有多长。 | 商量了好多年。还成立了委员会。", 1.0),
  n("McLean's boxes were thirty-five feet long. The big company in the Pacific had twenty-four. | So the standard became twenty, and forty.", "麦克莱恩的箱子长三十五英尺。太平洋上的那家大公司，用二十四英尺。 | 于是，标准定为二十，和四十。", .7),
  n("Which was nobody's box. | That's how you know that it was fair.", "谁家的箱子都不是这个尺寸。 | 可见很公平。", .9)], 2.4),
 ('docks', 2.0, [
  n("A box needs a crane, and somebody to drive it. | It doesn't need twenty men in the hold.", "搬箱子，要一台吊车，和一个开吊车的人。 | 不再需要船舱里的二十个人。", 1.0),
  n("On the docks of Manhattan, nine tenths of the work disappeared in about ten years. | The ships went across the river to New Jersey, where there was room for the boxes.", "曼哈顿的码头上，大约十年之间，十分之九的活儿没有了。 | 船都去了河对岸的新泽西，那边有地方放箱子。", 1.0),
  n("Some of the men were looked after. | In New York, their union won them a full year's pay, whether there was work or not. | In English port towns, twenty years later, there were still fewer jobs than elsewhere.", "有些人得到了安置。 | 在纽约，工会替他们争取到了全年的工资，不管有没有活儿干。 | 而在英格兰的港口城镇，二十年之后，工作还是比别处少。", 1.0),
  n("They had known how to load a ship. | It's a great deal to know, and nobody asked them again.", "他们曾经知道，怎样装满一艘船。 | 那是很大的学问，后来再也没有人问过他们。", 2.4)], 2.0),
 ('ports', 1.6, [
  n("The ports that won had mostly been mud. | A marsh in New Jersey. A small harbour in Suffolk, called Felixstowe.", "赢了的港口，原先大多是烂泥地。 | 新泽西的一片沼泽。英国萨福克郡的一个小港，叫费利克斯托。", .7),
  n("One study looked at trade between rich countries, over twenty years, | and gave the box the credit for a rise of about seven hundred percent. | That's more than any trade agreement. And nobody ever held a summit about the box.", "有一项研究，看了富裕国家之间二十年的贸易， | 认为箱子带来的增长，大约是百分之七百。 | 比任何贸易协定都多。可从来没有人为箱子开过峰会。", .9)], 1.6),
 ('shop', 1.6, [
  n("When it costs next to nothing to move a thing, it hardly matters where it's made. | So a shirt is sewn here, from cloth woven there, with buttons from somewhere else.", "搬一样东西几乎不花钱的时候，在哪儿做，就不那么要紧了。 | 于是一件衬衫，在这里缝，布在那里织，扣子又来自别处。", .8),
  n("That made many things cheap, and some places rich, and some factories very quiet. | The box had no opinion. It's a box.", "很多东西因此便宜了，有些地方富了，有些工厂静了下来。 | 箱子没有意见。它是箱子。", .9)], 1.6),
 ('shut', 1.4, [
  n("So what's in this one?", "那么，这一只里装着什么？", 3.4),
  n("It won't open. It's sealed. | And I don't know what's in it, and neither does the crane, or the ship. The driver has a number. | It could be pianos. It could be eleven tonnes of garlic.", "打不开，上了封条。 | 里面是什么，我不知道，吊车不知道，船也不知道。司机手里只有一个号码。 | 可能是钢琴。也可能是十一吨大蒜。", .9),
  n("And that's the invention, really. | A world that works because nobody has to look inside.", "其实，这才是真正的发明。 | 一个谁也不用往里看，照样转得动的世界。", 1.2)], .3),
 ('end', .8, [
  n("In 2025, about two hundred and eighty million boxes were carried by sea. | Fewer than fifteen hundred fell in. The rest arrived, and nobody said a word about it.", "2025年，大约有两亿八千万只箱子走了海路。 | 掉进海里的，不到一千五百只。其余的都到了，谁也没提起过。", .9),
  n("This was one of them.", "这是其中的一只。", 2.8),
  n("If something in your room came from far away, it was probably in here first. | It was dark, it took weeks, and nothing happened. Nothing at all.", "你房间里要是有什么东西来自远方，它多半先在这里面待过。 | 一片漆黑，一待几个星期，什么也没发生。什么都没有。", 1.1),
  n("It's the most boring box in the world. | I take back the apology.", "这是世界上最无聊的箱子。 | 刚才那句对不起，我收回。", 1.6),
  n("This video was created by Uio and Claude Code. | Thanks for watching. Mind the doors.", "本片由 Uio 和 Claude Code 制作。 | 感谢观看。小心，要关门了。", .6)], 4.0),
]
