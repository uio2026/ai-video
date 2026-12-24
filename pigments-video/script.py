"""The narration, English and Chinese, and the settings of the film. The shopkeeper tells it; the customer has a voice of her own.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is (English, Chinese, pause after in seconds, options);
" | " marks the caption breaks and must match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
NAME, TITLE, LANG = 'Not-Available-in-Blue', 'Not Available in Blue', 'en'
VOICE, SPEED = 'bm_fable', .98
CAPTIONS = dict(en=('Alegreya', 560, 42, 976, 'f6f3ea'), zh=('NotoSerifSC', 600, 32, 1027, 'ffdc9a'), shade=1.)
WORKERS, CRF = 4, 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Scheurer': '[Scheurer](/ʃˈɔɪɹə/)', 'Bengal': '[Bengal](/bɛŋɡˈɔːl/)', 'mauve': '[mauve](/mˈQv/)', 'Burne-Jones': '[Burne](/bˈɜːn/) [Jones](/ʤˈQnz/)', 'Han': '[Han](/hˈɑːn/)'}
C = dict(voice='bf_isabella', speed=1.0, who='C')
SHOTS = [
 ('cave', 3.4, [
  ("Good morning. Lovely bison, isn't it? | Finished today.", "早上好。这头野牛不错吧？ | 今天刚画好的。", .7),
  ("It's nice. Do you have it in blue?", "挺好。有蓝色的吗？", 1.2, C),
  ("We do not have it in blue. Nobody has it in blue. | We have soot, chalk, and three kinds of mud.", "没有蓝色的。谁家都没有蓝色的。 | 我们有烟灰、白垩，还有三种泥。", .8),
  ("No painted cave that anyone has found has any blue in it. | There's a stone in Germany with a few blue specks. | I know nothing about that.", "人们找到的所有画过的山洞里，都没有蓝色。 | 德国倒有块石头，上面沾着几点蓝。 | 这事我一概不知。", .8),
  ("When will you have some in?", "什么时候能到货？", .6, C),
  ("Try again in ten thousand years.", "请您一万年以后再来看看。", .8)], .3),
 ('title', 5.0, [], 0.),
 ('egypt', .8, [
  ("Egypt. Sand, copper, lime, and a very hot oven. | It's the first colour we know of | that somebody made, instead of finding it.", "埃及。沙子，铜，石灰，再加一座很烫的炉子。 | 在我们知道的颜色里， | 这是头一个造出来的，不是捡来的。", .7),
  ("Do you have it in blue?", "有蓝色的吗？", .5, C),
  ("Madam. We have it in blue.", "夫人，有蓝色的。", 1.3),
  ("China made one as well, by nearly the same recipe. | Then Han fell, and later Rome, | and both recipes were lost.", "中国也造出了一种，配方几乎一样。 | 后来汉亡了，再后来罗马也亡了， | 两张配方都丢了。", .5),
  ("We have never been good with paperwork.", "我们一向不善于保管文件。", 1.0)], .3),
 ('mine', .6, [
  ("For centuries after that, the best blue there was | came out of one valley, high up in Afghanistan. | Men lit fires in the tunnels, to crack the rock.", "此后好几百年，世上最好的蓝， | 出自阿富汗高山里的一条山谷。 | 人们在坑道里点火，把岩石烧裂。", .6),
  ("It went by donkey, by camel, and by ship. | That's why it's called ultramarine: | from beyond the sea.", "它靠驴、靠骆驼、靠船，运往远方。 | 所以它叫“群青”，西文的原意是： | “来自海的那一边”。", .9)], .2),
 ('florence', .5, [
  ("In Europe, it could cost as much as gold. | So it was kept for the most important person in the picture.", "在欧洲，它可以和黄金一样贵。 | 所以，只留给画里最重要的那个人。", .7),
  ("Do you have it in blue?", "有蓝色的吗？", .7, C),
  ("How much blue was madam thinking of?", "夫人想要多少蓝？", .8),
  ("A small one.", "来个小的。", .7, C),
  ("That is the small one.", "这就是小的。", 1.1)], .3),
 ('mexico', .6, [
  ("There was a red as well. | In Mexico, people had bred it for centuries, | from an insect that lives on a cactus.", "还有一种红。 | 墨西哥人养了它好几百年， | 它来自仙人掌上的一种小虫。", .7),
  ("It takes about seventy thousand of them to make a pound. | They were brushed off by hand.", "大约七万只，才能做出一磅。 | 是用手一只一只刷下来的。", .8),
  ("Spain took the country, and sold the red to all of Europe. | Of everything shipped from there, only silver and gold were worth more. | Those who did the brushing saw little of it.", "西班牙占了那个国家，把这种红卖遍欧洲。 | 从那里运出的货物里，只有金银比它更值钱。 | 而动手刷虫的人，几乎什么也没得到。", 1.4)], .3),
 ('berlin', .5, [
  ("Berlin, around 1706. | A colour-maker is cooking up that same red, | and somebody has sold him dirty potash.", "柏林，1706年前后。 | 一位颜料匠正在熬那种红， | 而有人卖给他的草碱不干净。", .9),
  ("It isn't red.", "它不是红的。", 1.5),
  ("It's an accident. It's cheap. | And anybody can have it.", "这是个意外。它很便宜。 | 而且人人都买得起。", .8),
  ("A hundred years later it had got to Japan, | where a man of seventy painted the sea with it.", "一百年后，它到了日本， | 一位七十岁的老人，用它画了海。", 1.5),
  ("Madam! Today we have nothing but blue!", "夫人！今天我们除了蓝色，什么都没有！", .9),
  ("Hm. I was thinking of green.", "嗯。我现在想要绿的。", 1.2, C)], .3),
 ('green', .6, [
  ("It was the loveliest green that anyone had seen, | and it was made with arsenic.", "那是人们见过的最美的绿， | 是用砒霜做的。", .8),
  ("It went on wallpaper, on dresses, | and on the leaves of artificial flowers.", "它上了墙纸，上了衣裙， | 也上了假花的叶子。", .8),
  ("In 1861 Matilda Scheurer, who dusted such leaves in London, | died of it. She was nineteen.", "1861年，在伦敦给假花叶子撒粉的玛蒂尔达·朔伊雷尔， | 因它而死。她十九岁。", 2.0)], .3),
 ('mummy', .5, [
  ("Then there's this brown. It's called mummy. | That isn't a name. That's the recipe.", "还有这种棕色，叫“木乃伊”。 | 这不是名字，是配方。", 1.1),
  ("The painter Burne-Jones, they say, had thought it was a name. | He took his tube out into the garden, and gave it a funeral.", "据说画家伯恩-琼斯一直以为那只是个名字。 | 他拿着那管颜料走进花园，为它办了葬礼。", .8),
  ("In 1964 a London firm told a newspaper | that it had run out of mummies.", "1964年，伦敦一家颜料行告诉报纸： | 木乃伊用完了。", 1.0),
  ("I don't need brown.", "我不要棕色。", 1.0, C)], .3),
 ('mauve', .5, [
  ("Easter 1856. William Perkin is eighteen, | and he's trying to make a medicine for malaria. | He makes black sludge.", "1856年复活节，威廉·珀金十八岁， | 他想造一种治疟疾的药。 | 结果造出一摊黑泥。", .8),
  ("He washes out the glass, and it goes purple. | Two years later, the Queen is wearing it.", "他去洗瓶子，瓶子变成了紫色。 | 两年后，女王就穿上了它。", 1.2)], .2),
 ('bengal', .6, [
  ("Cloth had long had a blue of its own, from a plant. | In Bengal, farmers were forced to grow it | on land they needed for rice.", "布料早就有自己的蓝，来自一种植物。 | 在孟加拉，农民被迫种它， | 占的是他们种稻的地。", .8),
  ("In 1859 they stopped.", "1859年，他们不种了。", 2.0)], .3),
 ('oregon', .5, [
  ("Oregon, 2009. A laboratory wants something for computers. | It bakes some powders, opens the oven, | and there it is.", "俄勒冈，2009年。一间实验室想给计算机找新材料。 | 他们烤了些粉末，打开炉门， | 它就在那里。", 1.3),
  ("The first new blue of its kind in two hundred years. | Nobody had been looking for it.", "两百年来，头一种这样的新蓝色。 | 谁也没在找它。", 1.2)], .3),
 ('now', .6, [
  ("Do you have it in blue?", "有蓝色的吗？", 1.2, C),
  ("Madam. After fifteen thousand years: | yes. We have it in every blue there is.", "夫人，过了一万五千年： | 有。什么样的蓝都有。", 1.0),
  ("Nearly. This is only light. | Some of them are better in the jar.", "差不多吧。这只是光。 | 有几种，还是罐子里的好看。", .9),
  ("Lovely.", "真好看。", 1.7, C),
  ("And in brown?", "有棕色的吗？", 2.6, C)], .3),
 ('credit', 6.5, [], 0.),
]
