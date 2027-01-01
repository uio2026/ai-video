"""The narration in English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. {1838|eighteen thirty-eight} shows the first part and speaks the second. take=1 is for a line of
two or three words, which the voice would swallow if it stood alone. README.md and CREDITS.md name the sources.
"""
import os
NAME, TITLE = 'Hold-Still-How-the-Camera-Works', 'Hold Still: How the Camera Works and Where It Came From · 别动！相机的原理与历史'
WORKERS, CRF = int(os.environ.get('WORKERS', 4)), 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'prepare': ['prepare.py'], 'studio': ['studio.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
CAST = {'nar': ("An English woman of about fifty with a warm, clear, slightly low voice and a dry sense of humour. She has been a portrait photographer for thirty years and has told thousands of people to hold still. Friendly, unhurried, precise, amused; she talks to one person across a table, with natural pauses and lively intonation, never like an advertisement.",
         "Come in, sit down, and never mind the cables. People always think the camera is the difficult part. It isn't. The difficult part is the person in front of it, who has just remembered that they have hands. So we talk for a while, and then, when nobody is thinking about it any more, I press the button.", 190)}
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('street', 1.8, [
  n("This is one of the busiest streets in Paris. | It's eight o'clock on a spring morning, around {1838|eighteen thirty-eight}.", "这是巴黎最热闹的街道之一。 | 时间大约是1838年，一个春天的早晨，八点钟。", .7),
  n("There should be carriages here, and crowds, and people selling things. | So where is everybody?", "这里本该有马车、有人群、有小贩。 | 那么，人都到哪儿去了？", 1.1),
  n("They're all there. They're just moving. | The camera had to stare at this street for several minutes, | and whatever moved was gone before it had noticed.", "他们都在。只是他们在动。 | 相机要盯着这条街看好几分钟， | 凡是在动的，它还没看清，就已经走了。", .7),
  n("Except here. Down in the corner, a man has stopped to have his boots polished. | He stood still, and so he stayed.", "只有这里例外。角落里，有个人停下来擦靴子。 | 他站着没动，所以他留了下来。", .8),
  n("He's probably the first person in any photograph. | Nobody knows his name, and he never found out.", "他很可能是照片里出现的第一个人。 | 没有人知道他叫什么，他自己也从来不知道这件事。", .7),
  n("As for the one doing the polishing, some people think it's really a water pump. | In that case, it was very good at holding still, too.", "至于那个擦鞋的，有人认为其实是一台水泵。 | 真是那样的话，它也很会站着不动。", .8),
  n("In October {2026|twenty twenty-six}, Paris put up a plaque on the spot. | It calls them an unforeseen detail.", "2026年10月，巴黎在原地立了一块牌子。 | 上面把他们叫作“一个意料之外的细节”。", .9)], .3),
 ('title', 5.2, [], .2),
 ('plan', .7, [
  n("We're going to build a camera, from nothing, one part at a time. | Every part is there because somebody had a problem.", "我们要从零开始造一台相机，一个零件一个零件地来。 | 每个零件的背后，都有一个人遇到了麻烦。", .7),
  n("And one more thing. I've just opened a shutter, and I'm going to leave it open until the end. | Please forget about it.", "还有一件事。我刚刚打开了一个快门，要一直开到片子结束。 | 请您把它忘掉。", 1.0)], .2),
 ('boots', .7, [
  n("This is our model. Red rubber boots. | They don't need polishing, and they are extremely good at holding still.", "这是我们的模特：一双红色的橡胶靴。 | 它们不用擦，而且特别会保持不动。", .8),
  n("Light falls on them, and flies off in every direction. | Some of it lands on this sheet of paper. So why is there no picture on the paper?", "光照在靴子上，再向四面八方弹开。 | 其中一部分落在这张纸上。那么，纸上为什么没有图像？", .8),
  n("Because every spot on the paper gets a little light from every part of the boots. | All the pictures are there at once, and together they look like nothing.", "因为纸上的每一个点，都收到了靴子每一处的一点光。 | 所有的图像同时都在，叠在一起，就什么也看不出来了。", 1.0)], .2),
 ('hole', .6, [
  n("So we take nearly all of the light away. A dark box, | and in the front of it, one small hole.", "所以，我们把光几乎全部拿走。一只黑箱子， | 前面开一个小孔。", .9),
  n("Now the light from the top of a boot can reach only one place. | The light from the toe can only reach another. | And because the rays cross in the hole, the picture is upside down.", "现在，靴筒顶端的光只能到达一个地方， | 靴尖的光只能到达另一个地方。 | 光线在小孔处交叉，所以图像是倒过来的。", 1.0),
  n("No lens, no film, no battery. A box with a hole in it. | That is already a camera.", "没有镜头，没有胶片，没有电池。一只带孔的箱子。 | 这就已经是一台相机了。", .9)], .3),
 ('old', .6, [
  n("It's so simple that nobody invented it. People noticed it. | In China, more than two thousand years ago, the followers of {Mozi|Mo-tzuh} wrote down why the picture turns over.", "它太简单了，谈不上是谁发明的，只是有人注意到了。 | 两千多年前的中国，墨子的门人就写下了图像为什么会倒过来。", .8),
  n("In Cairo, about a thousand years ago, {Ibn al-Haytham|Ibn al Haitham} worked it out with lamps, | and called it the dark room. | In Latin, that became camera obscura.", "大约一千年前，在开罗，海什木用几盏灯弄清了其中的道理， | 把它叫作“暗室”。 | 到了拉丁语里，就成了 camera obscura。", .7),
  n("So the word camera just means room. | We kept the room, and forgot the dark.", "所以，camera 这个词的本意就是“房间”。 | 我们留下了“房间”，忘掉了“暗”。", .9),
  n("You own two of them, by the way. In each of your eyes the picture is standing on its head, | and your brain has never mentioned it.", "对了，您自己就有两台。在您的每只眼睛里，图像都是头朝下的， | 而大脑从来没有跟您提过这件事。", .9),
  n("It still happens by itself. This is a temple in Thailand. There's a small hole in the wall, | and the pagoda outside is hanging upside down in the dark.", "直到今天，它还会自己发生。这是泰国的一座寺庙，墙上有个小孔， | 外面的佛塔就倒挂在黑暗里。", .8),
  n("In {1544|fifteen forty-four} Gemma Frisius used one in Louvain to watch an eclipse, | and to keep his eyesight.", "1544年，赫马·弗里修斯在鲁汶用它来观看日食， | 顺便保住了自己的眼睛。", .8),
  n("And look what's in it. Colour. Movement. Every single leaf. | A picture that has everything, except a memory. Cover the hole, and it never happened.", "再看看图像里有什么。颜色。动作。每一片叶子。 | 它什么都有，就是没有记忆。把孔一遮，就像什么都没发生过。", 1.1)], .3),
 ('bright', .6, [
  n("It has one other flaw. It's terribly dark. | So make the hole bigger. Now it's bright, and you can't tell what it is.", "它还有一个毛病：太暗了。 | 那就把孔开大一点。现在亮了，可是看不出是什么了。", .8),
  n("Small hole: sharp, but dark. Big hole: bright, but blurred. | For a long time, that was the choice.", "小孔：清楚，但是暗。大孔：明亮，但是模糊。 | 很长时间里，人们只能二选一。", .9)], .2),
 ('lens', .6, [
  n("Then in {1568|fifteen sixty-eight}, a Venetian called Daniele Barbaro told his readers to take a lens | from an old man's spectacles, and put it in the hole.", "后来在1568年，威尼斯人达尼埃莱·巴尔巴罗告诉读者： | 从老人的眼镜上取一块镜片，放进孔里。", .9),
  n("Glass bends light, and this shape bends it most at the edge. | So all the light that left one point of the boot meets again in one point, however big the hole is.", "玻璃会让光线转弯，而这种形状，越靠边缘弯得越多。 | 于是，从靴子上一点出发的光，又重新会合到一点，不管孔有多大。", .9),
  n("And that's what a lens is for. | It lets you have a big hole, and a sharp picture.", "镜头的用处就在这里。 | 它让你既有大孔，又有清晰的图像。", .8),
  n("But only at one distance. Everything nearer or farther away is a blur, | so from now on, somebody has to focus.", "不过只在一个距离上才清晰。更近的、更远的，都是模糊的， | 所以从此以后，得有人来对焦。", .8),
  n("And when there's light to spare, you can make the hole small again, | with a ring of metal blades. That's the aperture. | The smaller it is, the more of the picture is sharp.", "光线充足的时候，还可以把孔重新缩小， | 用一圈金属叶片。这就是光圈。 | 光圈越小，清晰的范围就越大。", .9),
  n("For two and a half centuries painters carried boxes like this about, and traced the picture by hand. | Everything was ready. Only the paper couldn't remember anything.", "在两个半世纪里，画家们带着这样的箱子到处走，用手把图像描下来。 | 一切都准备好了，只是纸什么也记不住。", 1.0)], .3),
 ('window', .8, [
  n("Burgundy, {1826|eighteen twenty-six} or {1827|twenty-seven}. {Nicéphore Niépce|Nisephor Nyeps} coats a metal plate with a kind of asphalt, | puts it in the box, and points the box out of his window.", "勃艮第，1826年或1827年。尼塞福尔·涅普斯在金属板上涂了一层沥青， | 放进箱子，把箱子对准窗外。", .8),
  n("Where the light falls, the asphalt goes hard. He washes the rest away, | and he is left with this.", "光照到的地方，沥青会变硬。他把其余的洗掉， | 剩下的就是这个。", 1.1),
  n("Look at it from the right side, and there's a roof, and a tower, and a yard. | It's the oldest photograph from a camera that still exists.", "换个角度看，能看到屋顶、塔楼和院子。 | 这是现存最早的用相机拍下的照片。", .8),
  n("It took at least eight hours, and perhaps several days. | That's why the sun is shining on both sides of the yard at once.", "拍它至少用了八个小时，也可能是好几天。 | 所以，阳光同时照在院子的两边。", .9),
  n("So now the picture has a memory. But it has cost us the colour. | The boots are still red. You'll have to take my word for it, for about eighty years.", "图像终于有了记忆，代价是失去了颜色。 | 靴子还是红的。接下来大约八十年，您只能相信我的话了。", 1.1)], .3),
 ('silver', .7, [
  n("His partner was called {Louis Daguerre|Louis Da-gair}. He ran a theatre of illusions, and he was in a hurry. | He took a plate of polished silver, and made it sensitive with iodine.", "他的合伙人叫路易·达盖尔，经营一家幻景剧院，是个急性子。 | 他拿一块抛光的镀银板，用碘让它对光敏感。", .8),
  n("Now comes the strange part. After a few minutes he takes the plate out, and there is nothing on it. | Then he holds it over warm mercury, and Paris comes out of the metal.", "奇怪的事情来了。几分钟后，他把板取出来，上面什么也没有。 | 接着他把它放在温热的水银上方，巴黎就从金属里浮现出来。", 1.0),
  n("The picture had been there all along, much too faint for anybody to see. | It's called a latent image. Please remember that. We're going to need it.", "图像其实一直都在，只是太淡，谁也看不见。 | 这叫“潜影”。请记住这个词，我们待会儿要用到它。", .9),
  n("Photographic film does the same thing. It's full of tiny crystals of a silver salt. | Where light hits one, it knocks a few atoms of silver loose. About four are enough.", "后来的胶片也是这样。里面布满了微小的银盐晶体。 | 光打中一颗，就会敲出几个银原子。大约四个就够了。", .8),
  n("Nobody could ever see four atoms. But the developer finds them, and turns the whole crystal into silver. | That makes the trace about a billion times stronger.", "四个原子，谁也看不见。可是显影液找得到，并把整颗晶体都变成银。 | 这样，痕迹就增强了大约十亿倍。", 1.0),
  n("In August {1839|eighteen thirty-nine}, France gave his invention to the whole world, for nothing. | Except to England, where his agent had taken out a patent five days earlier.", "1839年8月，法国把他的发明免费送给了全世界。 | 英国除外：他的代理人五天前刚在那里申请了专利。", .8),
  n("But each plate was one picture, and there was no second one. | In England, Henry Talbot was working on paper, | and his pictures came out the wrong way round: light was dark, and dark was light.", "不过，一块板只有一张照片，没有第二张。 | 在英国，亨利·塔尔博特用的是纸， | 他的图像是反过来的：亮的变暗，暗的变亮。", .8),
  n("This one is from {1835|eighteen thirty-five}. It's the size of a postage stamp, and it's the oldest negative that we have. | From one negative, you can print as many pictures as you like.", "这一张是1835年的，只有邮票那么大，是现存最早的负片。 | 有了一张负片，照片想印多少张就印多少张。", 1.0)], .3),
 ('portrait', .7, [
  n("Now everybody wanted a portrait. Philadelphia, autumn of {1839|eighteen thirty-nine}. | Robert Cornelius takes the cap off the lens, | sits down in front of it, and holds still. For minutes.", "现在，人人都想要一张肖像。费城，1839年秋天。 | 罗伯特·科尼利厄斯取下镜头盖， | 坐到镜头前，一动不动。坐了好几分钟。", .8),
  n("On the back he wrote: the first light picture ever taken. It wasn't. | But it may well be the first selfie.", "他在背面写道：有史以来第一张光的图画。其实不是。 | 但这很可能是第一张自拍。", .9),
  n("If you couldn't hold still, there was help. | This iron stand stood behind you, out of sight, and held your head.", "要是您坐不住，也有办法。 | 这个铁架子就藏在您身后，把您的头固定住。", .8),
  n("That's one reason why everybody's great-great-grandparents look so cross. | Try keeping up a smile for a minute.", "大家的曾曾祖父母看上去都那么严肃，这是原因之一。 | 您试试笑着坚持一分钟。", .9),
  n("And this is Willy, in Wales, around {1853|eighteen fifty-three}. | Willy wasn't listening.", "这是威利，大约1853年，在威尔士。 | 威利没听话。", 1.1)], .3),
 ('race', .6, [
  n("So from here on, it's a race. | How short can it get?", "从这里开始，就是一场竞赛。 | 时间到底能缩到多短？", .7),
  n("In Vienna, Joseph Petzval calculates a much brighter lens, with the help of soldiers from the artillery. | Gunners were good at sums.", "在维也纳，约瑟夫·佩茨瓦尔算出了一种明亮得多的镜头，帮他计算的是炮兵。 | 炮兵都很会算数。", .8),
  n("In London, Frederick Scott Archer pours sticky collodion on a sheet of glass, | and now a few seconds can be enough. But only while it's wet, | so the darkroom has to come along. This one went to the Crimean War.", "在伦敦，弗雷德里克·斯科特·阿彻把黏稠的火棉胶倒在玻璃上， | 几秒钟就可能够了。不过只在它还湿着的时候， | 所以暗房也得带上。这一辆去了克里米亚战争。", .8),
  n("In {1871|eighteen seventy-one} a doctor called Richard Maddox tries gelatine, and the plates can be dry. | Soon they need only a fraction of a second.", "1871年，一位叫理查德·马多克斯的医生试着用明胶，玻璃板终于可以是干的了。 | 不久，只需要几分之一秒。", .9)], .2),
 ('shutter', .6, [
  n("And that's a new kind of problem. | Until now you took the cap off the lens, you counted, and you put it back. | No hand can do that in a fiftieth of a second.", "于是出现了新的麻烦。 | 以前，您取下镜头盖，数几下，再盖回去。 | 没有哪只手能在五十分之一秒里做完这件事。", .8),
  n("This is an early shutter, from {1875|eighteen seventy-five}. In the museum, it happens to stand next to a boot polish outfit. | I promise that I didn't arrange that.", "这是早期的一个快门，1875年的。在博物馆里，它碰巧摆在一套擦靴用具旁边。 | 我保证，这不是我安排的。", .9),
  n("So the camera gets a shutter: a few thin blades in the lens, that spring open, and shut. | Or two curtains in front of the film, that run across one after the other, with a gap between them.", "所以相机有了快门：镜头里几片薄薄的叶片，弹开，又合上。 | 或者是胶片前面的两道帘子，一前一后跑过去，中间留一条缝。", .9)], .2),
 ('horse', .6, [
  n("California, June {1878|eighteen seventy-eight}. A horse gallops past twelve cameras, and breaks twelve threads. | Every thread fires a shutter.", "加利福尼亚，1878年6月。一匹马从十二台相机前飞奔而过，扯断十二根线。 | 每一根线都触发一个快门。", .9),
  n("And there it is. There's a moment when all four hooves are off the ground. | It just doesn't look the way that painters had always painted it.", "看到了。有那么一瞬间，四只马蹄全部离开地面。 | 只不过，跟画家们一直以来画的不是一回事。", .9),
  n("Show the pictures quickly, one after the other, and the horse runs. | That's the cinema. It's also what you're looking at right now: thirty pictures a second.", "把这些照片一张接一张快速播放，马就跑起来了。 | 这就是电影。您现在看的也是这个：每秒三十张图片。", 1.0)], .2),
 ('bill', .6, [
  n("So now there are three ways to pay for a picture: | the size of the hole, the time, and how sensitive the film is. | Save on one of them, and you pay more with another.", "现在，拍一张照片有三种付账的办法： | 孔的大小、时间，还有胶片的感光度。 | 一样省下来，另一样就得多付。", .8),
  n("Here's some rain. At a fifteenth of a second it's lines. At a thousandth of a second, it's drops. | The boots don't mind either way.", "来点雨。十五分之一秒，雨是一条条线。千分之一秒，雨是一颗颗水珠。 | 靴子倒是无所谓。", 1.0)], .2),
 ('button', .7, [
  n("All this still took a chemist and a strong back. | Then in {1888|eighteen eighty-eight}, George Eastman sells a box with a roll of film in it: | a hundred pictures, for twenty-five dollars.", "这一切还是得懂化学，还得有力气。 | 1888年，乔治·伊士曼开始卖一种装着胶卷的盒子： | 能拍一百张，二十五美元。", .8),
  n("You press the button, they do the rest. When it's full, you post the whole camera to the factory, | and it comes back with your pictures, and a new film.", "您只管按下按钮，其余的他们来做。拍完了，就把整台相机寄回工厂， | 再寄回来时，带着您的照片，还有一卷新胶卷。", .8),
  n("And for the first time, people photograph nothing in particular. | A day at the beach. A small elephant. Each other.", "于是，人们第一次开始随便拍。 | 海边的一天。一头小象。彼此。", .9),
  n("Oskar Barnack loved photography, but he had asthma, and cameras were heavy. | So he built a small one, for a strip of cinema film. That's the Leica, from {1925|nineteen twenty-five}.", "奥斯卡·巴纳克喜爱摄影，可是他有哮喘，相机又太重。 | 于是他造了一台小的，用的是电影胶片。这就是1925年的徕卡。", .9),
  n("Others put a mirror behind the lens, so that you see exactly what the film is going to see. | And when you press the button, the mirror jumps up, the curtains run, | and the mirror falls down again. That's the sound a camera makes.", "还有人在镜头后面装了一面镜子，胶片会看到什么，您就先看到什么。 | 按下按钮时，镜子弹起，帘子跑过， | 镜子再落下。相机的“咔嚓”声，就是这么来的。", 1.3),
  n("In {1943|nineteen forty-three} Edwin Land takes a picture of his daughter, who is three. Why can't she see it now, she asks. | Five years later, she can. It takes a minute.", "1943年，埃德温·兰德给三岁的女儿拍照。她问：为什么不能现在就看？ | 五年以后，可以了。只要一分钟。", 1.0)], .3),
 ('grey', .9, [
  n("There's still something missing. | You've probably noticed.", "还缺一样东西。 | 您大概已经发现了。", 1.0),
  n("Your eye sees colour with three kinds of cells. | So in {1861|eighteen sixty-one}, the physicist James Clerk Maxwell has a ribbon photographed three times, | through a red filter, a green one, and a blue one.", "您的眼睛靠三种细胞看见颜色。 | 所以在1861年，物理学家麦克斯韦请人把一条缎带拍了三次， | 分别透过红色、绿色和蓝色的滤镜。", .8),
  n("Three grey pictures. Shine each of them through its own filter again, lay them on top of each other, | and the colour is back.", "三张灰色的照片。让每一张再透过自己的滤镜投出来，叠在一起， | 颜色就回来了。", .9),
  n("It should never have worked, because his plates couldn't see red. | Most probably the red cloth also reflected ultraviolet, | which nobody in the room could see, and the plates could.", "照理说这根本不该成功，因为他的底片看不见红色。 | 最可能的解释是，红色的布还反射了紫外线。 | 在场的人谁也看不见，底片却看得见。", 1.0),
  n("Fifty years later, {Sergei Prokudin-Gorskii|Sergay Prokoodin Gorsky} travels through the Russian Empire, | and photographs everything three times, one after the other. | This isn't a painted postcard. This is {1911|nineteen eleven}.", "五十年后，谢尔盖·普罗库金-戈尔斯基走遍俄罗斯帝国， | 每样东西都连着拍三次。 | 这不是上了色的明信片。这是1911年。", 1.0),
  n("And what did everybody have to do in the meantime? They had to hold still. | The people did. The water didn't.", "那么，在这段时间里，大家得做什么呢？得保持不动。 | 人做到了。水没有。", 1.1)], .3),
 ('potato', .6, [
  n("Meanwhile, in Lyon, the Lumière brothers had found a way to do it in one go. With potatoes. | They dyed grains of potato starch orange, green and violet, | and spread millions of them over a glass plate.", "与此同时，里昂的卢米埃尔兄弟找到了一次拍成的办法。用的是土豆。 | 他们把土豆淀粉颗粒染成橙、绿、紫三色， | 在玻璃板上铺了几百万颗。", .8),
  n("Every grain is a filter for the bit of film behind it. | Take a few steps back, and they all melt into one picture.", "每一颗淀粉，都是它后面那一小点胶片的滤镜。 | 往后退几步，它们就融成了一幅画面。", 1.2),
  n("There you are. | I told you they were red.", "您看。 | 我说过，它们是红的。", 1.3)], .4),
 ('number', .7, [
  n("One part of our camera is still a chemist. | Let's take that out.", "我们的相机里，还有一个零件是化学家。 | 把它拿掉吧。", .9),
  n("Washington, {1957|nineteen fifty-seven}. A computer sees a photograph, probably for the first time. | This is Walden, who is three months old, in a hundred and seventy-six dots by a hundred and seventy-six.", "华盛顿，1957年。一台计算机看见了一张照片，很可能是有史以来第一次。 | 这是三个月大的沃尔登，由176乘176个点组成。", .8),
  n("In {1969|nineteen sixty-nine}, at Bell Labs, Willard Boyle and George Smith sketch a chip that was meant to be a memory. | Light falls on the silicon, knocks electrons loose, and they collect in rows of tiny buckets.", "1969年，在贝尔实验室，威拉德·博伊尔和乔治·史密斯画出了一种芯片，本来是想用来做存储器的。 | 光照在硅上，敲出电子，电子就积在一排排小桶里。", .8),
  n("Then the buckets are emptied into each other, from one to the next, and counted at the end of the row. | Light used to leave a mark. Now it leaves a number.", "然后，一桶倒进下一桶，依次传下去，在队尾一一计数。 | 从前，光留下的是痕迹。现在，光留下的是数字。", 1.0),
  n("Kodak, {1975|nineteen seventy-five}. Steven Sasson, who is twenty-five, builds this. It weighs as much as a newborn baby, | and it saves a picture on a cassette, in twenty-three seconds.", "柯达公司，1975年。二十五岁的史蒂文·萨森造出了这个。它跟一个新生儿一样重， | 把一张照片存进磁带，要二十三秒。", .8),
  n("He shows it to his bosses. As he remembers it, they said: that's cute, but don't tell anyone about it. | They were selling film, after all.", "他拿去给上司看。据他回忆，他们说：挺可爱的，不过别告诉别人。 | 毕竟，他们是卖胶卷的。", .9),
  n("His camera had a hundred dots by a hundred. These are our boots, the way it would have seen them. | You can very nearly recognise them.", "他的相机有100乘100个点。如果用它来拍我们的靴子，就是这个样子。 | 差一点就能认出来了。", .9),
  n("And silicon can't see colour, either. So Bryce Bayer, also at Kodak, puts a filter on every dot: | one red, one blue, two green, over and over again. | It's the potatoes again, only tidier.", "而且，硅也看不见颜色。于是，同样在柯达的布赖斯·拜耳给每个点盖上一片滤镜： | 一红、一蓝、两绿，不断重复。 | 又是土豆那一招，只是整齐多了。", .8),
  n("So every dot knows one colour, and the other two are worked out from its neighbours. | Two thirds of the colour, in nearly every picture you take, is an educated guess.", "所以，每个点只知道一种颜色，另外两种是根据邻居推算出来的。 | 您拍的几乎每一张照片里，有三分之二的颜色，是有根据的猜测。", 1.1)], .3),
 ('phone', .7, [
  n("In the nineteen-nineties Eric Fossum's team, at a NASA laboratory, | puts nearly the whole camera on one small chip, that needs hardly any power. | And so it moves into your pocket.", "二十世纪九十年代，埃里克·福萨姆的团队在美国航天局的一个实验室里， | 把几乎整台相机做进了一块小芯片，而且几乎不费电。 | 就这样，它搬进了您的口袋。", .8),
  n("Here it is. And look: a dark box, a few millimetres deep. A hole. | A lens, or rather six or seven of them, made of plastic. And a plate. | Every part that we've built is still in there.", "就是它。您看：一只黑箱子，只有几毫米深。一个孔。 | 一枚镜头，其实是六七枚，用塑料做的。还有一块底片。 | 我们造的每个零件，都还在里面。", 1.0),
  n("But in such a small box there's very little light. So at night, the phone takes a whole row of pictures, | lays them on top of each other, and leaves out whatever has moved.", "可是箱子这么小，里面的光很少。所以到了晚上，手机会连着拍一串照片， | 叠在一起，再把动过的东西去掉。", .8),
  n("Just like a certain street in Paris. | And for those few seconds, says Google's help page, there's one thing that you have to do.", "就像巴黎的某条街。 | 谷歌的帮助页面说，在这几秒钟里，您只需要做一件事。", .9),
  n("Hold still.", "别动。", 1.6, take=1)], .4),
 ('far', .6, [
  n("Meanwhile, cameras have been nearly everywhere. | One looked back from the Moon. One lives on Mars, and takes pictures of itself.", "与此同时，相机几乎去过了所有地方。 | 有一台从月球回望地球。有一台住在火星上，给自己拍照。", .8),
  n("In {2017|twenty seventeen}, telescopes all around the Earth worked together as one, and stared at two black holes. | One of them is so enormous that it hardly changes from one day to the next. | Its picture was ready in two years.", "2017年，地球各处的望远镜联合成一台，盯着两个黑洞看。 | 其中一个大得惊人，一天过去，几乎看不出变化。 | 它的照片两年就做好了。", .8),
  n("The other one, in our own galaxy, changes within minutes. That picture took three years longer. | It wouldn't hold still.", "另一个就在我们的银河系里，几分钟就变一个样。那张照片又多花了三年。 | 它不肯保持不动。", 1.2)], .4),
 ('plate', .8, [
  n("Which reminds me. | Our shutter is still open.", "说到这个，我想起来了。 | 我们的快门还开着呢。", .9),
  n("For nearly a quarter of an hour, every picture in this film has been falling on the same plate, | one on top of the other. There are more than twenty thousand of them. Let's close it.", "将近一刻钟以来，这部片子的每一幅画面，都落在同一块底片上， | 一幅叠着一幅。一共有两万多幅。现在，把快门关上。", 1.9),
  n("This is all of them together. It looks like nothing. | But so did the plate that {Daguerre|Da-gair} took out of his camera. So let's develop it.", "这就是它们全部叠在一起的样子。看上去什么也没有。 | 可是达盖尔从相机里取出的那块板，也是这样。那就来显影吧。", 5.5),
  n("Everything that moved is gone. The horse, the ribbon, the rain. Even the boots. | That pale stripe along the bottom is the subtitles. They never held still, but they never left.", "动过的都不见了。马、缎带、雨。连靴子也不见了。 | 底下那条浅色的带子，是字幕。它们从来没有停下来，可也从来没有离开。", 1.6),
  n("And there is somebody there.", "那里，还有一个人。", 2.4),
  n("He's been in every single picture since the beginning, | right in front of you, and much too faint to notice. | A latent image.", "从一开始，他就在每一幅画面里， | 就在您眼前，只是太淡，您没有察觉。 | 一个潜影。", 1.5),
  n("He didn't do anything special. | He just held still.", "他什么特别的事也没做。 | 他只是没有动。", 2.6)], .5),
 ('end', 1.2, [
  n("This video was created by {Uio|U-I-O} and Claude Code. | Thank you for watching.", "本视频由 Uio 和 Claude Code 制作。 | 感谢观看。", 1.5),
  n("You can move now.", "您可以动了。", .6, take=1)], 2.6),
]
