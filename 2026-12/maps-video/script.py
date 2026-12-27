"""The narration: English, Chinese, and where each caption breaks. The compass rose tells it himself.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Agloe': '[Agloe](/ˈæɡlO/)', 'Gauss': '[Gauss](/ɡˈWs/)', 'Mercator': '[Mercator](/məkˈAtɔː/)', 'Gerard': '[Gerard](/ʤˈɛrɑːd/)'}

SHOTS = [
 ('hook', 1.4, [
  ("This is the world. It's a lie.", "这是世界。它在撒谎。", .6),
  ("So is this. And this.", "这张也是。这张也是。", .7),
  ("Every flat map you have ever seen is wrong, | and it isn't the mapmaker's fault.", "你见过的每一张平面地图，都是错的， | 而且，这不怪画地图的人。", .7)], .2),
 ('title', 4.2, [], .2),
 ('orange', .4, [
  ("Take an orange, and draw the world on it. | Now peel it, and press the peel flat.", "拿一只橙子，把世界画上去。 | 然后剥下来，把橙皮压平。", .8),
  ("It tears. Or you can stretch it, until it doesn't. | Those are the only two choices, and the orange dislikes them both.", "它会裂开。要么，你就使劲拉，拉到没有缝。 | 只有这两条路，橙子都不喜欢。", .7),
  ("In 1827, Carl Friedrich Gauss proved that there's no way round it. | You can keep the shapes. You can keep the sizes. You can't keep both.", "1827年，高斯证明：这事没有别的办法。 | 你可以保住形状，也可以保住大小，但不能两样都要。", .7),
  ("So every map has to choose what to lie about.", "所以，每张地图都得选一样来撒谎。", 1.0)], .2),
 ('mercator', .4, [
  ("Gerard Mercator made his choice in 1569, | and he made it for sailors.", "1569年，墨卡托做出了选择。 | 他是为水手选的。", .5),
  ("On his map, you draw a straight line from here to there, | read the angle, and hold your compass to it. You will arrive.", "在他的地图上，从这儿到那儿画一条直线， | 量出角度，让罗盘一直对着它，你就能到。", .6),
  ("I'm a compass. I was very moved.", "我是罗盘。我很感动。", .9),
  ("But to do it, he had to stretch the north, | and the further up you go, the more he stretched.", "可是为了这个，他得把北方拉大。 | 越往上，拉得越厉害。", .8)], .2),
 ('greenland', .4, [
  ("Look at Greenland. It's as big as Africa. | Let's take it for a walk.", "你看格陵兰，跟非洲一样大。 | 我们带它出去走走。", 1.6),
  ("Oh dear.", "哎呀。", 1.2),
  ("Africa is fourteen times the size of Greenland. | You'd never know. Greenland certainly never said anything.", "非洲有十四个格陵兰那么大。 | 从地图上，你可看不出来。格陵兰自己，也从没提过。", 1.1)], .2),
 ('equal', .4, [
  ("All right. Let's keep the sizes, and give up the shapes. | Now every country gets exactly the paper it deserves.", "好吧。那就保住大小，放弃形状。 | 现在，每个国家该占多少纸，就占多少纸。", .6),
  ("One geographer said it looked like wet winter underwear, | hung out to dry on the Arctic Circle.", "有位地理学家说，这看上去像湿透的冬天内衣， | 晾在北极圈上。", .9),
  ("You can share out the damage. You can fold the world into a heart. | You can cut it open, and keep the cuts in the sea, where nobody will mind.", "你可以把损失摊开。可以把世界折成一颗心。 | 也可以剪开它，把口子都留在海里，反正没人介意。", 1.6),
  ("I'm told that somebody minds.", "听说，有人介意。", 1.2)], .2),
 ('flight', .4, [
  ("You're flying from London to Los Angeles. | Why is the plane over Greenland?", "你从伦敦飞往洛杉矶。 | 飞机怎么跑到格陵兰上空去了？", .8),
  ("Because that's the straight way. | The route isn't bent. The paper is.", "因为那才是直路。 | 弯的不是航线，是纸。", 1.2)], .2),
 ('up', .4, [
  ("And who says that north is up? | Old European maps often had the east on top. The Orient. That's why we say: orientate yourself.", "再说，谁规定北在上面？ | 欧洲的老地图，常把东方放在上面。英语里“定位”这个词，本来就是“朝东”。", .6),
  ("Many Arab mapmakers put the south on top.", "许多阿拉伯制图师，把南方放在上面。", 1.0),
  ("There. Nothing has changed, and it feels like an insult. | I only point. I never said which end was up.", "你看，什么都没变，可就是觉得别扭。 | 我只管指方向。哪头朝上，我可没说过。", 1.0)], .2),
 ('agloe', .4, [
  ("Some lies are told on purpose. | In the nineteen thirties, two American mapmakers invented a village, and called it Agloe.", "有些谎，是故意撒的。 | 20世纪30年代，两个美国制图人编了一个村子，叫阿格罗。", .5),
  ("It was a trap. If Agloe ever turned up on somebody else's map, | then somebody else had been copying.", "这是个陷阱。要是别人的地图上也出现了阿格罗， | 那就是抄的。", .6),
  ("And one day, there it was. Got you.", "有一天，它真的出现了。抓到你了。", .9),
  ("But we didn't copy, said the rivals. We sent a man to look. | And at that crossroads stood the Agloe General Store.", "对手说：我们没抄。我们派人去看过。 | 那个路口，真的有一家“阿格罗杂货店”。", .7),
  ("The owner had found the name on a map.", "店主的店名，是从地图上看来的。", 1.4)], .2),
 ('mile', .4, [
  ("So what would a perfect map look like? | Lewis Carroll thought of one, at a scale of a mile to the mile.", "那么，完美的地图是什么样？ | 刘易斯·卡罗尔想出过一张，比例尺是：一英里比一英里。", .6),
  ("It was never unrolled. The farmers objected. | It would have covered the whole country, and shut out the sun.", "这张地图从没打开过。农民们反对。 | 它会盖住整个国家，把太阳都遮住。", .7),
  ("So they used the country itself, as its own map. | It did nearly as well.", "所以，他们就拿国家本身当地图用。 | 差不多一样好使。", 1.2)], .2),
 ('end', .5, [
  ("A map isn't a small world. It's an answer. | So before you believe it, find out what the question was.", "地图不是缩小的世界。地图是一个答案。 | 所以，相信它之前，先弄清楚，问题是什么。", .7),
  ("This one gets you to Lisbon. This one counts forests. | This one was only ever meant to get you home.", "这张，带你去里斯本。这张，用来数森林。 | 这张，只是为了让你回家。", .7),
  ("And every one of them leaves something out.", "而每一张，都漏掉了点什么。", 1.6),
  ("Sorry.", "抱歉。", 1.4)], .2),
 ('credit', .8, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 和 Claude 制作。 | 谢谢观看！", 1.6)], 1.2)]
