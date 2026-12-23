"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (stage of the dive, lead-in seconds, lines, tail seconds). The picture never cuts between them.
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)'}

SHOTS = [
 ('duck', 2.0, [
  ("This is a rubber duck.", "这是一只橡皮鸭。", .9),
  ("Underneath him, there are eleven kilometres of water. | He doesn't know.", "它的身子底下，有一万一千米深的水。 | 它不知道。", 1.0),
  ("Let's go and look.", "我们下去看看。", .6)], .2),
 ('title', 5.2, [], .2),
 ('sun', .3, [
  ("At ten metres, red is the first colour to go. | If you cut your finger down here, you would bleed green.", "到了十米，最先消失的颜色是红色。 | 要是你在这儿割破了手指，流出来的血，看上去是绿的。", .8),
  ("Every ten metres, the sea leans on you a little harder. | One more atmosphere.", "每下十米，海就多压你一点。 | 又是一个大气压。", .7),
  ("Nearly everything you have ever seen of the sea | happens in the first two hundred metres. That's the skin.", "你见过的海里的一切，几乎都发生在 | 最上面这两百米。那只是一层皮。", 1.0)], .3),
 ('dusk', .4, [
  ("Below that, there isn't enough light to grow anything. | There's only enough to be seen by.", "再往下，光已经不够让什么东西生长了。 | 只够让别人看见你。", .7),
  ("So the fish are mirrors. Or they're made of glass. | Or they wear small lamps on their bellies, so that from below, they have no shadow.", "所以这里的鱼，有的像镜子，有的像玻璃。 | 有的肚子上带着小灯，从下面看，就没有影子。", .8),
  ("And every evening, billions of them get up and swim to the surface, | to eat in the dark. They're home before breakfast.", "每天傍晚，几十亿只动物起身，游向海面， | 摸着黑吃饭，天亮前回家。", .6),
  ("It's the largest migration on Earth, and it happens every night. | The navy's sonar took them for the sea floor. A sea floor that rose at sunset.", "这是地球上最大的迁徙，每晚都有。 | 海军的声呐，还以为那是海底。一个太阳落山就往上升的海底。", 1.1)], .3),
 ('dark', .5, [
  ("One thousand metres. That was the last of the sun. | Nobody who lives below this has ever seen a morning.", "一千米。最后一点阳光，到此为止。 | 住在下面的，谁也没见过早晨。", 1.6),
  ("So they make their own.", "所以，他们自己发光。", 2.6),
  ("Three out of four animals in the open water can do it. | Light to find a friend. Light to say: leave me alone.", "开阔水域里，四只动物当中有三只会发光。 | 发光，是为了找朋友。发光，是为了说：别烦我。", 1.6),
  ("And light to bring supper to your door.", "还有的，是为了让晚饭自己上门。", 2.2),
  ("It works every time. Once.", "每次都管用。每位一次。", 1.4),
  ("A sperm whale comes down here for lunch, | on one breath.", "抹香鲸会到这儿来吃午饭， | 只靠一口气。", 1.8)], .3),
 ('snow', .4, [
  ("Three thousand metres, and it's snowing. | Dust, dead plankton, and, I'm sorry to say, a good deal of droppings.", "三千米，下雪了。 | 尘土、死去的浮游生物，还有，不好意思，相当多的粪便。", .7),
  ("Some of it falls for weeks. | Down here, they live on what the sunlight has finished with.", "有些雪，要落好几个星期。 | 住在下面的，就靠阳光用剩的东西过日子。", .9)], .3),
 ('floor', .4, [
  ("And then, mud. | This is what most of our planet looks like. We're the exception.", "然后，是泥。 | 我们的星球，大部分就长这样。我们才是例外。", 1.2),
  ("Once in a while, a whale comes down, and doesn't go up again. | It feeds a town.", "偶尔，会有一头鲸落下来，再也没有上去。 | 它养活一座小镇。", .8),
  ("First the sharks, then the crabs, then worms that eat the bones. | Fifty years later, somebody may still be living there.", "先是鲨鱼，然后是螃蟹，再后来，是吃骨头的虫子。 | 五十年以后，可能还有谁住在那儿。", 1.4)], .3),
 ('trench', .6, [
  ("You'd think that was the bottom. | Then the floor stops.", "你以为这就到底了。 | 可是，海底没了。", 2.2),
  ("Eight thousand three hundred metres. The last fish.", "八千三百米。最后一条鱼。", 1.2),
  ("He's a snailfish. He is pink, he's soft, | and eight hundred atmospheres are sitting on his head.", "它是狮子鱼。粉红色，软软的， | 头顶上，坐着八百个大气压。", .8),
  ("He looks as if somebody has just told him something nice.", "看它的样子，像刚听人说了句好听的。", 1.5),
  ("Below him, no fish has ever been filmed. | Their chemistry runs out.", "再往下，从来没有拍到过鱼。 | 它们身体里的化学，撑不住了。", 1.2)], .3),
 ('bottom', .5, [
  ("Ten thousand nine hundred metres. This is it.", "一万零九百米。这里才是底。", 1.0),
  ("In 1960, two men came down here in a steel ball. | On the way, a window cracked. They kept going.", "1960年，两个人坐着一个钢球，来到这里。 | 半路上，一块窗玻璃裂了。他们继续往下。", .7),
  ("They stayed for twenty minutes. | Then nobody came for fifty-two years.", "他们待了二十分钟。 | 后来，五十二年没有人再来。", 1.2),
  ("Somebody left a plastic bag.", "有人留下了一只塑料袋。", 2.4)], .3),
 ('up', .5, [
  ("Right. Up.", "好了。上去吧。", 9.5),
  ("He hasn't moved. | Don't tell him.", "它一步也没挪。 | 别告诉它。", 1.8)], .2),
 ('credit', .6, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 和 Claude 制作。 | 谢谢观看！", 1.6)], 1.2)]
