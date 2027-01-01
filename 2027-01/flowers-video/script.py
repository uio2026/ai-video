"""The narration in English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. {1862|eighteen sixty-two} shows the first part and speaks the second. take=1 is for a line of
two or three words, which the voice would swallow if it stood alone. README.md and CREDITS.md name the sources.
"""
import os
NAME, TITLE = 'Flowers-from-the-Outside-In', 'Flowers, from the Outside In · 花：从外向里看'
WORKERS, CRF = int(os.environ.get('WORKERS', 4)), 21
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'prepare': ['prepare.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
CAST = {'nar': ("A Scottish woman of about forty-five with a bright, clear, mid-range voice and a light Edinburgh accent. She is a botanist who spends her days outdoors on her knees with a magnifying glass, and she is delighted by nearly everything that she finds there. Quick, warm, curious and dry; she talks to one friend beside her, with natural pauses and lively intonation, never like an advertisement or a children's programme.",
         "Oh, come and look at this. No, closer. You'll have to get down on your knees, I'm afraid, and the grass is a wee bit wet. People walk past it every day, and they think they know what it is. Now take the glass, hold it right up to your eye, and tell me what you see.", 205)}
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('daisy', 1.4, [
  n("How many flowers are there in this picture? | One. That's what everybody says.", "这张照片里有几朵花？ | 一朵。人人都这么说。", .8),
  n("Look again. The yellow middle isn't a middle. It's a crowd. | Every one of these has petals of its own, its own pollen, and its own chance of a seed.", "再看看。中间的黄色不是花心，而是一大群。 | 其中每一个都有自己的花瓣、自己的花粉，和自己结籽的机会。", .7),
  n("And the white petals aren't petals. Each of them is a flower, too. | Its job is to be looked at.", "白色的花瓣也不是花瓣。每一片也是一朵花， | 它的工作是让人看见。", .7),
  n("So one daisy is usually more than a hundred flowers, | standing very close together and pretending to be one.", "所以，一朵雏菊通常是一百多朵花， | 紧紧挤在一起，假装自己是一朵。", .8),
  n("And that raises a question. What is a flower?", "这就带来一个问题：花，到底是什么？", .9)], .3),
 ('title', 5.0, [], .2),
 ('plan', .5, [
  n("Most flowers are built in four rings, one inside the other. | Sepals. Petals. Stamens. Carpels.", "大多数花由四个环组成，一环套着一环： | 萼片、花瓣、雄蕊、心皮。", .7),
  n("We're going in from the outside, | and at each ring there's one question.", "我们从外面往里走， | 每到一环，就问一个问题。", .6),
  n("Not every flower has all four. In a lily, you can't tell the first two apart. | A grass has hardly any of them to show. That's when it gets interesting.", "并不是每种花都四环齐全。百合的前两环，你分不出来。 | 草的花，几乎什么都看不见。有意思的地方就在这里。", .7),
  n("And one warning before we start. A flower is a message. | It isn't addressed to you.", "出发前先提醒一句。花是一封信， | 但收信人不是你。", 1.0)], .3),
 ('sepals', .8, [
  n("The first ring: sepals. They're usually green, and hardly anybody ever paints them. | They're the coat that the bud wears.", "第一环：萼片。它们通常是绿色的，几乎没有人去画它们。 | 它们是花苞穿的外套。", .6),
  n("A poppy drops its coat in the moment when it opens, | and the petals come out creased, like a shirt from a suitcase.", "罂粟在开放的那一刻把外套脱掉， | 花瓣出来时皱巴巴的，像刚从行李箱里拿出来的衬衫。", .7),
  n("The question here is: when? | Too early, and the frost gets you. Too late, and your visitors have gone.", "这里的问题是：什么时候开？ | 太早，会被霜打；太晚，客人已经走了。", .6),
  n("So a plant has to know what day it is. Many of them measure the night. | If you switch on a lamp in the middle of it, | a chrysanthemum thinks that it's still summer, and waits.", "所以，植物得知道今天是几号。很多植物靠测量夜的长短。 | 如果你半夜开一会儿灯， | 菊花会以为还是夏天，就继续等。", .7),
  n("Others count the cold. Winter wheat has to be chilled for weeks before it will flower, | so that one warm afternoon in January can't fool it.", "另一些则计算寒冷。冬小麦要冻上好几个星期才肯开花， | 这样，一月里某个暖和的下午就骗不了它。", .7),
  n("It's the leaves that do the measuring. But the flower is made at the tip of the stem. | So somebody has to carry the message.", "负责测量的是叶子，花却长在茎的顶端。 | 所以，得有谁去送信。", .6),
  n("In {1936|nineteen thirty-six} a Russian botanist gave the messenger a name: florigen. | It took seventy years to find it. It's a small protein. It travels up the stem, and it says: now.", "1936年，一位俄国植物学家给这个信使起了名字：成花素。 | 找到它用了七十年。那是一种很小的蛋白质，它沿着茎往上走，说：就是现在。", .9),
  n("And some are very exact. This cactus is called the queen of the night. | She opens after dark, and by the morning it's over.", "有些花非常准时。这种仙人掌叫“夜之女王”。 | 她天黑后开放，到早上就结束了。", .8),
  n("There's a bamboo that flowers once in a hundred and twenty years. | Then all of them do it together, and then they die. Nobody quite knows how they count.", "有一种竹子，一百二十年才开一次花。 | 到时候它们一起开，然后一起死去。没有人完全明白它们是怎么数的。", 1.0)], .3),
 ('petals', .8, [
  n("The second ring is the one that we give to each other. Petals. | And the question is: for whom?", "第二环，是我们互相赠送的那一环：花瓣。 | 问题是：给谁看？", .8),
  n("Nine out of ten flowering plants depend on animals to carry their pollen. | A petal is the sign over the shop.", "十种开花植物里有九种，要靠动物来搬运花粉。 | 花瓣就是店铺门口的招牌。", .7),
  n("A bee can't see red. But she can see ultraviolet, and you can't. | So here's the same flower twice. | Once for you, and once with the ultraviolet put into colours that we can see.", "蜜蜂看不见红色，却看得见紫外线，而你看不见。 | 这是同一朵花的两张照片： | 一张给你看，一张把紫外线换成了我们看得见的颜色。", .7),
  n("There's a target on it. | It was there all the time. It just wasn't for you.", "上面有一个靶心。 | 它一直都在，只是不是给你看的。", .9),
  n("Red is for birds. A hummingbird sees it from a long way off, | and she doesn't need anywhere to sit, so nobody has built her a landing place.", "红色是给鸟看的。蜂鸟老远就能看见， | 而且她用不着坐下，所以也就没有谁给她修停机坪。", .7),
  n("At night, colour is no use. So the flowers of the night are pale, and they smell. | This is a hawk moth. It drinks standing still in the air.", "夜里，颜色派不上用场。所以夜里开的花颜色浅，而且有香味。 | 这是一只天蛾，它悬停在半空中喝。", .7),
  n("A bat comes by ear. | In Cuba there's a vine that hangs a leaf above its flowers, shaped like a dish, | and it throws the bat's own voice straight back: over here.", "蝙蝠靠耳朵找。 | 古巴有一种藤本植物，在花的上方挂着一片碟子形的叶子， | 把蝙蝠自己的声音直接送回去：在这儿。", .8),
  n("And flies like meat. This is the dead-horse arum, and it smells of exactly that. | They crawl in to lay their eggs, they're shut in, | and when they're let out again, they're covered in pollen.", "而苍蝇喜欢肉。这叫“死马海芋”，闻起来也名副其实。 | 苍蝇爬进去产卵，被关在里面， | 等放出来的时候，全身都沾满了花粉。", .9),
  n("The biggest flower in the world does the same thing. Rafflesia, up to a metre across. | Nobody has ever been pleased to get one.", "世界上最大的花也是这一套：大花草，直径可达一米。 | 从来没有人收到它会高兴。", .9),
  n("An honest flower pays its visitors, with nectar or with pollen. | About a third of all orchids don't.", "诚实的花会付给客人报酬，用花蜜，或者用花粉。 | 大约三分之一的兰花不付。", .6),
  n("To a young male bee, this one smells like a female, and feels like one, too. | He does his best. Then he leaves, with a packet of pollen on his head, and falls for the next one.", "在年轻的雄蜂闻来，这一朵就是雌蜂，摸上去也像。 | 他尽了全力，然后头顶一包花粉离开，又爱上了下一朵。", .9),
  n("In {1862|eighteen sixty-two} somebody sent Charles Darwin an orchid from Madagascar. | It keeps its nectar at the bottom of a spur, nearly thirty centimetres down.", "1862年，有人给查尔斯·达尔文寄来一朵马达加斯加的兰花。 | 它把花蜜藏在一根将近三十厘米长的花距底部。", .6),
  n("Then there must be a moth, he wrote, with a tongue as long as that. | Nobody had ever seen one.", "他写道：那么，一定有一种蛾子，舌头也有那么长。 | 谁也没见过这样的蛾子。", .7),
  n("It was described in {1903|nineteen hundred and three}. | Darwin had been dead for twenty-one years.", "1903年，它被正式命名。 | 那时，达尔文已经去世二十一年了。", 1.0),
  n("And then there are the flowers that don't advertise at all. Grasses. | They have no petals, because the wind can't see.", "还有一些花，根本不打广告：草。 | 它们没有花瓣，因为风看不见。", .8),
  n("That's what hay fever is, by the way. | Somebody has mistaken you for a flower.", "顺便说一句，花粉过敏就是这么回事： | 有谁把你错当成一朵花了。", 1.1)], .3),
 ('stamens', .8, [
  n("The third ring: the stamens. And now we come to what it's all about. | How do you meet somebody if you can't walk?", "第三环：雄蕊。现在说到正题了。 | 如果你不会走路，要怎么和别人见面？", .8),
  n("You send dust. Every grain of pollen carries two sperm cells, | in a box so strong that it can last in the mud for millions of years.", "你可以寄出灰尘。每一粒花粉都带着两个精细胞， | 装在一只极其结实的盒子里，能在淤泥里保存几百万年。", .6),
  n("Under an electron microscope, no two kinds are the same. | The ones with spikes hold on to a bee. The smooth, dry ones are for the wind.", "在电子显微镜下，没有两种花粉是一样的。 | 带刺的，是为了抓住蜜蜂；光滑干燥的，是给风的。", .8),
  n("A sage has a lever. The bee pushes in after the nectar, | and the stamens come down and pat her on the back.", "鼠尾草有一根杠杆。蜜蜂往里钻，去够花蜜， | 雄蕊就落下来，拍拍她的背。", .7),
  n("A tomato keeps its pollen locked up. A bumblebee knows the password: | she holds on tight, and hums. Honeybees have never learned it.", "番茄把花粉锁了起来。熊蜂知道暗号： | 她紧紧抱住，然后嗡嗡地哼。蜜蜂一直没学会。", .9),
  n("And there's one thing that most flowers try to avoid, and that's themselves. | Some of them let the pollen out first, and only get ready to receive it a few days later.", "还有一样东西，是大多数花都想避开的，那就是它们自己。 | 有些花先放出花粉，过几天才准备好接收花粉。", .7),
  n("Primroses come in two kinds. Half of them wear it long, and half of them wear it short, | and pollen from one only fits the other. | Darwin said that few things had ever pleased him as much as working that out.", "报春花分两种：一半是长花柱，一半是短花柱， | 一种的花粉只适合另一种。 | 达尔文说，很少有什么事比弄明白这一点更让他高兴。", 1.0)], .3),
 ('carpels', .8, [
  n("The fourth ring, right in the middle: the carpels. | What comes of it?", "第四环，正中央：心皮。 | 结果会怎样？", .7),
  n("A grain lands on the sticky tip. If it's the right kind, it drinks, and swells, and grows a tube, | all the way down through the neck of the flower, towards one cell in the dark.", "一粒花粉落在有黏性的柱头上。如果品种对，它就吸水、膨胀，长出一根管子， | 一路穿过花的颈部，伸向黑暗中的一个细胞。", .7),
  n("In maize that can be thirty centimetres. Every silk on a cob is the neck of one flower. | One silk, one grain.", "在玉米身上，这段路可以长达三十厘米。每一根玉米须，都是一朵花的颈。 | 一根须，一粒玉米。", .7),
  n("Two sperm cells go down. One makes the new plant. The other one makes its packed lunch. | And that's what we live on. Flour is somebody else's lunch.", "两个精细胞一起下去。一个变成新的植物，另一个变成它的便当。 | 我们就靠它活着。面粉，是别人的午饭。", .9),
  n("Then the petals fall. The party's over, and the middle begins to grow. | A fruit is a flower that has finished its work.", "然后花瓣落下。派对结束了，中间的部分开始长大。 | 果实，就是完成了工作的花。", .7),
  n("Take an apple, and turn it over. Those dry little leaves are the first ring, the sepals. | Cut it across, and there are the carpels. Five, in a star.", "拿一个苹果，翻过来。底下那些干枯的小叶子，就是第一环：萼片。 | 横着切开，心皮就在那里。五个，排成一颗星。", .7),
  n("A strawberry carries its fruits on the outside: all the little yellow specks. | And a fig keeps its flowers on the inside, hundreds of them, in the dark.", "草莓把果实背在外面，就是那些黄色的小点。 | 无花果则把花藏在里面，好几百朵，待在黑暗里。", 1.0)], .3),
 ('origin', .8, [
  n("So where do they come from? For most of the Earth's history, there wasn't one flower anywhere. | Ferns, conifers, dinosaurs, and nothing to smell.", "那么，花是从哪里来的？地球历史的大部分时间里，一朵花也没有。 | 只有蕨类、松柏、恐龙，没有什么可闻的。", .7),
  n("Then they appear in the rocks, and before long they're nearly everywhere. | In {1879|eighteen seventy-nine} Darwin called it an abominable mystery.", "后来，它们在岩石里出现了，没过多久，几乎到处都是。 | 1879年，达尔文称之为“可恶的谜”。", .7),
  n("The oldest flowers that nearly everybody accepts are about a hundred and thirty million years old. | The genes say that the story began long before that. Somewhere, a chapter is missing.", "大多数人公认的最古老的花，大约有一亿三千万年。 | 而基因说，故事开始得还要早得多。中间不知在哪儿，缺了一章。", .8),
  n("In {2017|twenty seventeen} botanists worked backwards from hundreds of living kinds, and drew the first one. | It has everything in one flower, in circles of three. Nobody has ever seen it.", "2017年，植物学家从几百种现存的花往回推算，画出了最早的那一朵。 | 它一朵花里什么都有，三个三个地围成圈。没有人见过它。", .8),
  n("This is the nearest that we can get. Amborella, a shrub on the island of New Caledonia. | Its branch of the family left all the others before they had even started.", "这是我们能找到的最接近的了：无油樟，新喀里多尼亚岛上的一种灌木。 | 它这一支，早在其他各支还没开始分家时，就已经离开了。", .8),
  n("Today there are about three hundred and thirty thousand kinds. | Nearly every green thing that you can think of.", "今天，开花植物大约有三十三万种。 | 你能想到的绿色的东西，差不多都是。", 1.0)], .3),
 ('families', .7, [
  n("And you can sort most of them by counting. | Three, three, and six. That's the lilies, and their cousins: | irises, orchids, palms, and every kind of grass.", "它们大多可以靠数数来分类。 | 三、三、六：这是百合和它的亲戚： | 鸢尾、兰花、棕榈，还有所有的草。", .8),
  n("Four petals in a cross: that's a cabbage, or somebody from its family.", "四片花瓣排成十字：那是卷心菜，或者它家里的什么人。", .7),
  n("Five is nearly everybody else. Five petals, and a great many stamens: the rose family. | Cherries, apples, strawberries.", "五，差不多是其余所有的花。五片花瓣，很多很多雄蕊：蔷薇科。 | 樱桃、苹果、草莓。", .7),
  n("Peas have five, too. One flag, two wings, and two stuck together into a boat. | And in the mint family, five have grown together into a mouth.", "豌豆也是五片：一面旗，两只翅膀，还有两片粘成一条船。 | 而在薄荷家，五片长到了一起，成了一张嘴。", .8),
  n("And the daisies, more than thirty thousand kinds of them, | who found out that a hundred small flowers do better business as one big one.", "还有雏菊这一家，三万多种， | 它们发现：一百朵小花合开一朵大花，生意更好。", 1.0)], .3),
 ('used', .8, [
  n("And what have we done with them? First of all, we ate them. | Broccoli is a bunch of buds that never got their chance.", "那我们拿花做了什么？首先，吃。 | 西兰花，就是一束永远没有机会开放的花苞。", .7),
  n("Saffron is three red threads from the middle of a crocus. | It takes about a hundred and fifty flowers to make one gram.", "藏红花，是番红花正中央的三根红丝。 | 大约一百五十朵花，才能做成一克。", .7),
  n("And the flowers that nobody ever looks at, wheat, rice and maize, | give us about half of everything that we eat.", "而那些谁也不看一眼的花，小麦、水稻和玉米， | 给了我们大约一半的食物。", .8),
  n("Vanilla is an orchid. Away from Mexico it flowered, and nothing came of it. | In {1841|eighteen forty-one}, on the island of Réunion, a boy of twelve found out how to do it, | with a little stick and his thumb.", "香草是一种兰花。离开墨西哥以后，它只开花，不结果。 | 1841年，在留尼汪岛，一个十二岁的男孩找到了办法， | 只用一根小棍和他的拇指。", .7),
  n("His name was Edmond Albius, and he was a slave. | Others tried to take the credit. He died poor.", "他叫埃德蒙·阿尔比乌斯，是一名奴隶。 | 有人想抢走他的功劳。他死时很穷。", .6),
  n("Nearly every vanilla pod in the world is still made with that movement of the thumb.", "直到今天，世界上几乎每一根香草荚，都还是靠拇指的这个动作得来的。", 1.1),
  n("Then we began to change them. | A wild rose has five petals. A garden rose can have more than a hundred. | Where did they come from? They used to be stamens.", "后来，我们开始改变花。 | 野蔷薇有五片花瓣，花园里的玫瑰可以有一百多片。 | 它们是从哪儿来的？它们本来是雄蕊。", .8),
  n("We liked the sign so much that we got rid of the shop. | A bee flies straight past.", "我们太喜欢那块招牌，结果把店铺拆了。 | 蜜蜂径直飞了过去。", .9),
  n("And we let them speak for us. Lotus, for something clean that has come out of the mud. | Poppies, for the dead of a war. | In Lisbon, in {1974|nineteen seventy-four}, carnations, in the barrels of the guns.", "我们还让花替我们说话。莲花，说的是出淤泥而不染。 | 虞美人，说的是战争中的死者。 | 1974年，在里斯本，康乃馨插进了枪管。", .9),
  n("Whatever we can't say, we hand over with the stalks wrapped in paper. | The flower has no idea. It's waiting for a fly.", "说不出口的话，我们就用纸包住花茎，递过去。 | 花什么也不知道。它在等一只苍蝇。", 1.1)], .3),
 ('quiz', .7, [
  n("Now it's your turn. Five flowers, and no help. | Who is it for?", "现在轮到你了。五朵花，没有提示。 | 它是给谁的？", .7),
  n("Number one. A tube, with spots on the floor.", "第一朵。一根管子，地板上有斑点。", 2.0),
  n("Bumblebees. The spots say: this way, and wipe your feet.", "熊蜂。斑点的意思是：这边走，请擦脚。", .7),
  n("Number two. White, very long, and it has no smell until the evening.", "第二朵。白色，很长，到傍晚才有香味。", 2.0),
  n("A moth, with a long tongue.", "一只蛾子，舌头很长。", .7),
  n("Number three. No petals, no scent, no colour.", "第三朵。没有花瓣，没有香味，没有颜色。", 2.0),
  n("Nobody. That one is for the wind.", "谁也不给。这是给风的。", .7),
  n("Number four. Red, and nowhere to sit down.", "第四朵。红色，而且没有地方可坐。", 2.0),
  n("A bird.", "一只鸟。", .7, take=1),
  n("And number five. How many flowers is that?", "第五朵。这是几朵花？", 2.2),
  n("Oh, very good. You've been listening.", "哦，很好。你一直在听。", 1.0)], .3),
 ('back', .8, [
  n("There's an old game that people play with a daisy. | She loves me. She loves me not.", "人们爱拿雏菊玩一个古老的游戏。 | 她爱我。她不爱我。", 1.0),
  n("You've been picking whole flowers all along. | And you've been asking somebody who is only interested in flies.", "原来你一直在摘的，是一整朵一整朵的花。 | 而你问的那位，只对苍蝇感兴趣。", 1.0),
  n("But it does do one thing that you can rely on. | In the evening it folds the white ones up over the yellow ones. | And in the morning it opens its eye again.", "不过，有一件事它从不让人失望。 | 傍晚，它把白色的合起来，盖住黄色的。 | 早上，它又重新睁开眼睛。", .8),
  n("That's what the name means. Daisy. The day's eye.", "它的名字就是这个意思。Daisy：白昼之眼。", 1.6)], .5),
 ('end', .6, [n("This video was created by {Uio|U-I-O} and Claude. Thanks for watching!", "本片由 Uio 和 Claude 制作。感谢观看！", .8)], 1.8)]
