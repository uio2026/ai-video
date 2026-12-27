"""The narration: Mandarin, its English captions, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (Chinese, English, pause after in seconds). " | " marks caption breaks and must match in both
languages. Lines marked with ※ at the start are Zhuangzi's own words, and SAY helps the voice with old characters.
"""
SAY = {'北冥': '北名', '鲲': '昆', '硎': '形', '曳尾': '夜尾', '涂中': '图中', '栩栩然': '许许然', '蘧蘧然': '渠渠然', '适志与': '适志于', '为胡蝶与': '为胡蝶于', '为周与': '为周于', '俄然觉': '俄然绝', '庖丁': '袍丁', '哇哇大哭': '哇哇大哭', '吾无与言之矣': '吾无宇言之矣'}

SHOTS = [
 ('hook', 2.2, [
  ("有个人做了一个梦。 | 梦里，他是一只蝴蝶。", "A man had a dream. | In it, he was a butterfly.", 1.0),
  ("他飞得很开心， | 一点儿也不知道，自己是个人。", "He was having a lovely time, | and had no idea that he was a man.", 1.2),
  ("后来，有谁醒了。", "Then somebody woke up.", 1.0),
  ("问题是：谁？", "The question is, who?", 1.6)], .2),
 ('title', 5.6, [], .2),
 ('who', .6, [
  ("这个人叫庄周，后人叫他庄子。 | 他生活在两千三百多年前。", "His name was Zhuang Zhou, and people call him Zhuangzi. | He lived more than two thousand three hundred years ago.", .8),
  ("关于他，我们知道得很少。 | 他留下了一本书，还有一个朋友。", "We know very little about him. | He left a book, and he had a friend.", .8),
  ("书不全是他写的。 | 有些故事，是学生和后来的人写的。", "He didn't write all of the book. | Some of the stories are by students, and by people who came later.", .8),
  ("朋友叫惠施，是个逻辑学家。 | 两个人争论了一辈子。", "The friend was Hui Shi, a logician. | They argued all their lives.", .8),
  ("每一次，都是惠施有理。 | 每一次，他都没听懂。", "Hui Shi was right every time. | And every time, he missed the point.", 1.2)], .3),
 ('kun', .6, [
  ("这本书，从一条鱼开始。", "The book begins with a fish.", 1.0),
  ("※北冥有鱼，其名为鲲。 | 鲲之大，不知其几千里也。", "In the northern dark there is a fish, and its name is Kun. | Kun is so big that no one knows how many thousand miles it measures.", 1.2),
  ("然后，它变成了一只鸟。 | 书里没有解释。", "Then it turns into a bird. | The book does not explain.", 1.2),
  ("※怒而飞，其翼若垂天之云。", "It rouses itself and flies, and its wings are like clouds hung across the sky.", 2.2),
  ("有一只蝉，和一只小斑鸠，看见了。 | 它们笑了：“我们飞到那棵树上就行了， | 跑九万里，图什么呀？”", "A cicada and a little dove saw it, and they laughed. | \"We fly as far as that tree. | Ninety thousand miles? What for?\"", 1.0),
  ("它们说得也没错。 | 只是，它们没去过。", "They weren't wrong. | They just hadn't been.", 1.3)], .3),
 ('tree', .5, [
  ("惠施听完，说：“你的话，就像我家那棵大树。 | 又大，又弯，木匠看都不看一眼。”", "Hui Shi listened, and said: \"Your words are like a big tree I have. | It's huge and it's crooked, and no carpenter gives it a glance.\"", .9),
  ("庄子说：“所以，它还站在那儿呀。”", "\"And that,\" said Zhuangzi, \"is why it's still there.\"", 1.0),
  ("“你干吗不在树底下，睡一觉呢？”", "\"Why don't you have a nap under it?\"", 1.0),
  ("惠施认为，这不算回答。", "Hui Shi did not consider this an answer.", 1.4)], .3),
 ('ding', .5, [
  ("有个厨师叫庖丁，给国君宰牛。 | 他的刀一进一出，都合着音乐的拍子。", "A cook called Ding was cutting up an ox for his lord. | His knife went in and out in time, like music.", .8),
  ("他说，好厨师，一年换一把刀。 | 一般的厨师，一个月换一把。", "A good cook, he said, needs a new knife every year. | An ordinary cook needs one every month.", .8),
  ("※今臣之刀十九年矣， | 而刀刃若新发于硎。", "My knife is nineteen years old, | and its edge might have left the whetstone this morning.", 1.1),
  ("他的秘诀是，不砍骨头。", "His secret was not to hit the bones.", .9),
  ("关节之间有空隙，刀刃又没有厚度。 | 没有厚度的东西，走进有空隙的地方， | 宽敞得很。", "There are gaps between the joints, and the edge has no thickness. | If a thing with no thickness goes into a gap, | there is plenty of room.", .9),
  ("碰到难的地方，他就停一停，看一看， | 刀，轻轻地动一下。", "When he came to a hard place, he stopped, and looked, | and moved the knife a very little.", 1.3),
  ("国君说：“我懂了。 | 你说的，是怎么过日子。”", "\"I see,\" said his lord. | \"You have been telling me how to live.\"", 1.3)], .3),
 ('bridge', .5, [
  ("有一天，两个朋友在桥上散步。", "One day, the two friends were strolling on a bridge.", .8),
  ("庄子说：“你看，鱼游得多自在。 | 这就是鱼的快乐。”", "\"Look how freely the fish are swimming,\" said Zhuangzi. | \"That is what makes fish happy.\"", .9),
  ("惠施说： | ※“子非鱼，安知鱼之乐？”", "Hui Shi said: | \"You are not a fish. How do you know what makes fish happy?\"", 1.0),
  ("庄子说： | ※“子非我，安知我不知鱼之乐？”", "Zhuangzi said: | \"You are not me. How do you know that I don't know?\"", 1.0),
  ("惠施高兴极了：“我不是你，所以我不懂你。 | 你不是鱼，所以你不懂鱼。 | 证明完毕。”", "Hui Shi was delighted. \"I am not you, so I don't know you. | You are not a fish, so you don't know fish. | Proved.\"", 1.0),
  ("“咱们从头说起。”庄子说， | “你问我是怎么知道的， | 说明你已经知道，我知道。”", "\"Let's go back to the beginning,\" said Zhuangzi. | \"You asked me how I know. | So you knew that I know.\"", 1.0),
  ("“我啊，是在这座桥上知道的。”", "\"I know it from up here, on the bridge.\"", 1.2),
  ("鱼，没有发表意见。", "The fish made no comment.", 1.8)], .3),
 ('turtle', .5, [
  ("楚王派了两位大夫来，请庄子去做大官。 | 庄子在钓鱼，头也没回。", "The king of Chu sent two officials to offer Zhuangzi a high post. | He was fishing, and didn't turn his head.", .8),
  ("他说：“听说楚国有一只神龟，死了三千年了。 | 国王把它包得好好的，供在庙堂里。”", "\"I hear there's a sacred turtle in Chu,\" he said. \"It has been dead for three thousand years. | The king keeps it wrapped in a box, in the temple.\"", .9),
  ("“你们说，这只龟， | 是愿意死了，留下骨头让人供着， | 还是愿意活着，在烂泥里拖着尾巴爬？”", "\"Tell me. Would that turtle | rather be dead, and have its bones revered? | Or alive, and dragging its tail in the mud?\"", .9),
  ("两位大夫说：“在烂泥里。”", "\"In the mud,\" said the officials.", .9),
  ("“那么，请回吧。” | ※“吾将曳尾于涂中。”", "\"Then goodbye, gentlemen. | I shall be dragging my tail in the mud.\"", 2.0)], .3),
 ('wife', 1.0, [
  ("后来，庄子的妻子去世了。", "Later, Zhuangzi's wife died.", 1.2),
  ("惠施来吊唁，看见他坐在地上， | 敲着瓦盆，在唱歌。", "Hui Shi came to mourn with him, and found him sitting on the ground, | drumming on a bowl, and singing.", .9),
  ("惠施说：“不哭也就算了， | 还唱歌，太过分了吧？”", "\"It's bad enough not to weep,\" said Hui Shi. | \"But singing? Isn't that going too far?\"", 1.0),
  ("庄子说：“不是的。 | 她刚走的时候，我怎么会不难过呢？”", "\"No,\" said Zhuangzi. | \"When she had just died, how could I not have grieved?\"", 1.4),
  ("“可是我想，最早的时候，她没有生命，没有形体，连气息也没有。 | 后来有了气息，有了形体，有了生命。 | 现在，她又变了回去。”", "\"But then I thought: at the beginning she had no life, no body, not even breath. | Then there was breath, and a body, and a life. | And now she has changed again.\"", 1.2),
  ("“就像春夏秋冬， | 一个接着一个。”", "\"Like spring, summer, autumn and winter, | one after another.\"", 2.0),
  ("“她在天地这间大屋子里，睡着了。 | 我要是一直在旁边哭，就是没有明白。 | 所以，我不哭了。”", "\"She is asleep, in the great house of the world. | If I went on crying beside her, I'd have understood nothing. | So I stopped.\"", 2.4)], .5),
 ('grave', .8, [
  ("再后来，惠施也死了。", "Later still, Hui Shi died too.", 1.2),
  ("有一次，庄子路过他的墓， | 回过头，给身边的人讲了一个故事。", "One day, Zhuangzi was passing his grave. | He turned round, and told the others a story.", 1.0),
  ("从前有个人，鼻尖上沾了一点白灰， | 薄得像苍蝇的翅膀。", "Once there was a man who had a speck of plaster on the tip of his nose, | as thin as a fly's wing.", .7),
  ("他请一个石匠，用斧子把它削掉。 | 石匠抡起斧子，呼的一阵风， | 灰没了，鼻子好好的。", "He asked a mason to take it off with an axe. | The mason swung, and there was a rush of wind. | The plaster was gone, and the nose was fine.", .9),
  ("那个人站在那儿， | 脸色都没变。", "The man just stood there, | and never changed his expression.", 1.1),
  ("国君听说了，也想看一看。 | 石匠说：“削，我还是会削。 | 可是能跟我搭档的那个人，早就不在了。”", "A duke heard of it, and wanted to see it done. | \"I can still swing the axe,\" said the mason. | \"But the man I did it with has been dead a long time.\"", 1.8),
  ("庄子说：“自从他死了， | 我也没有搭档了。”", "\"Since he died,\" said Zhuangzi, | \"I have had no partner either.\"", 1.0),
  ("※“吾无与言之矣。”", "\"There is no one left for me to talk to.\"", 3.2)], .6),
 ('dream', 1.2, [
  ("※昔者庄周梦为胡蝶， | 栩栩然胡蝶也。", "Once Zhuang Zhou dreamed that he was a butterfly, | a butterfly fluttering about.", 1.2),
  ("※俄然觉， | 则蘧蘧然周也。", "Suddenly he woke, | and there he was, solid and plain, Zhuang Zhou.", 1.4),
  ("※不知周之梦为胡蝶与， | 胡蝶之梦为周与？", "He did not know if he was Zhou, who had dreamed of being a butterfly, | or a butterfly, dreaming that it was Zhou.", 2.0),
  ("他没有回答。 | 要是惠施还在，一定有话要说。", "He left it there. | If Hui Shi had been around, he would have had something to say.", 1.6),
  ("两千三百多年过去了。 | 到现在，也没有人把谁叫醒。", "That was more than two thousand three hundred years ago. | So far, nobody has woken anybody up.", 2.4)], .4),
 ('credit', 1.4, [
  ("本片由 Uio 和 Claude 制作。 | 感谢观看。", "This video was created by Uio and Claude. | Thanks for watching!", 1.6)], 5.2),
]
