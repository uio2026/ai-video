"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
What Cervantes and his people say is quoted or shortened from John Ormsby's translation of 1885.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Quixote': '[Quixote](/kihˈQti/)', 'Cervantes': '[Cervantes](/səvˈæntiz/)', 'Avellaneda': '[Avellaneda](/ˌævəljənˈAdə/)', 'Tordesillas': '[Tordesillas](/tˌɔːdəsˈiːjəs/)', 'Lepanto': '[Lepanto](/lɪpˈæntQ/)', 'Sancho': '[Sancho](/sˈænʧQ/)', 'Teresa': '[Teresa](/tərˈAzə/)', 'Gutiérrez': '[Gutiérrez](/ɡˌuːtiˈɛrɛz/)', 'Zaragoza': '[Zaragoza](/zˌærəɡˈQzə/)', 'Álvaro': '[Álvaro](/ˈælvərQ/)', 'Tarfe': '[Tarfe](/tˈɑːfA/)', 'Mari': '[Mari](/mˈɑːri/)', 'Miguel': '[Miguel](/mɪɡˈɛl/)'}

SHOTS = [
 ('hook', 1.8, [
  ("In 1614, Miguel de Cervantes opened a book, | and in it he met Don Quixote.", "1614年，塞万提斯翻开一本书， | 在书里，他遇见了堂吉诃德。", .8),
  ("He hadn't written it.", "可这本书，不是他写的。", 1.0)], .2),
 ('title', 4.6, [], .2),
 ('mill', .4, [
  ("The real one had come out nine years earlier. | A thin old gentleman reads too many stories, and goes out of his mind.", "真正的那本，九年前就出版了。 | 一位瘦瘦的老绅士，故事读得太多，读疯了。", .5),
  ("He puts on some armour, and he attacks a giant.", "他穿上盔甲，去攻打一个巨人。", .7),
  ("His neighbour Sancho comes along on a donkey, | and points out that it's a windmill.", "邻居桑丘骑着驴跟在后面， | 告诉他：那是风车。", 1.3),
  ("Everybody laughed, and everybody bought it. | In Lisbon they printed it without even asking.", "人人都笑，人人都买。 | 里斯本的印刷商，连招呼都不打，就自己印了。", .8)], .2),
 ('wait', .3, [
  ("At the end, Cervantes half promised a second part. | And then he took his time.", "书的结尾，塞万提斯差不多答应了，会有第二部。 | 然后，他就慢慢写。", 1.8),
  ("So somebody else wrote it.", "于是，别人替他写了。", 1.0)], .2),
 ('false', .3, [
  ("He signed himself Avellaneda, of Tordesillas. | To this day, nobody knows who he was.", "那人自称阿维利亚内达，托尔德西利亚斯人。 | 直到今天，也没人知道他是谁。", .5),
  ("In his preface, he makes fun of Cervantes, | for being old, and for having only one hand.", "他在序言里嘲笑塞万提斯， | 说他老，说他只有一只手。", .8)], .2),
 ('hand', .5, [
  ("The hand was a sea battle, at Lepanto, in 1571.", "那只手，是1571年在勒班陀海战里废掉的。", .9),
  ("As for being old, says Cervantes, it hasn't been | in my power to keep time from passing over me.", "至于老，塞万提斯说， | 我又没有本事，让时间不从我身上经过。", 1.2),
  ("He could have gone to court. | He had something better. He had Don Quixote.", "他本来可以去打官司。 | 他有更好的办法。他有堂吉诃德。", 1.0)], .2),
 ('inn', .4, [
  ("So, in the real second part, Don Quixote is having supper at an inn, | when he hears two gentlemen through the wall. They're reading a book about him.", "于是，在真正的第二部里，堂吉诃德正在客店吃晚饭， | 听见隔壁有两位先生。他们在读一本写他的书。", .6),
  ("The wrong one.", "假的那本。", .9),
  ("He takes a look. It says that Sancho's wife is called Mari Gutiérrez. | She's called Teresa. Sancho is beside himself.", "他拿来一看。书上说，桑丘的老婆叫玛丽·古铁雷斯。 | 她明明叫特雷莎。桑丘气坏了。", .6),
  ("A man who gets that wrong, says Don Quixote, | will be wrong about everything.", "堂吉诃德说，连这个都能弄错的人， | 别的也全是错的。", .7),
  ("Cervantes had once called her that himself. | He doesn't bring it up.", "塞万提斯自己，也这么叫过她一次。 | 他没提这事。", 1.2)], .2),
 ('road', .4, [
  ("In the false book, Don Quixote rides in a tournament in Zaragoza. | And that's exactly where the real one was going.", "在假书里，堂吉诃德去萨拉戈萨比武。 | 而真的那位，正要去那儿。", .8),
  ("He turns his horse round.", "他掉转马头。", 1.3),
  ("I will not set foot in Zaragoza, he says. | Then everyone will see that I'm not him.", "他说：我一步也不踏进萨拉戈萨。 | 这样，大家就知道，我不是他。", 1.0)], .2),
 ('devils', .4, [
  ("At the gates of hell, somebody tells him, | the devils are playing tennis, and they play with books.", "有人告诉他，在地狱门口， | 魔鬼们正在打网球，用书当球。", .7),
  ("One of them is hit so hard that its insides fall out. | What was that? asks a devil.", "有一本被打得太狠，内脏都掉出来了。 | 一个魔鬼问：那是什么？", .5),
  ("The second part of Don Quixote, by that man from Tordesillas. | Take it away, says the first. If I had tried to write a worse one, I couldn't have.", "《堂吉诃德》第二部，托尔德西利亚斯那个人写的。 | 拿走，第一个说，就算我存心要写本更糟的，也写不出来。", 1.1)], .2),
 ('tarfe', .4, [
  ("And then Cervantes steals one of his characters. | Don Álvaro Tarfe lives in the false book. One day, he walks into the real one.", "然后，塞万提斯偷了他一个人物。 | 堂阿尔瓦罗·塔尔费，本来住在假书里。有一天，他走进了真书。", .7),
  ("Don Quixote is very polite. | Would the gentleman kindly swear, in front of the mayor, that they have never met?", "堂吉诃德很有礼貌。 | 能不能请这位先生，当着镇长的面发誓：他们从来没见过？", .6),
  ("He does. In writing.", "他照办了。白纸黑字。", .9),
  ("A man in a book finds a book about himself, | and goes to a lawyer, to prove that he's real. In 1615.", "一个书里的人，发现了一本写自己的书， | 于是去找公证人，证明自己是真的。那是1615年。", 1.2)], .2),
 ('death', .8, [
  ("There was one more thing to do, | so that nobody could ever do this again.", "还有一件事要做， | 好让谁也不能再来一次。", 1.0),
  ("Don Quixote goes home, and lies down. | I was mad, he says. Now I am in my senses.", "堂吉诃德回了家，躺下了。 | 他说：我从前是疯的，现在，我清醒了。", 1.0),
  ("Sancho cries, and begs him to get up, and go out again.", "桑丘哭了，求他起来，再出去一趟。", 2.4)], .6),
 ('pen', .6, [
  ("Cervantes hung up his pen, and let it have the last word. | For me alone was Don Quixote born, and I for him.", "塞万提斯把笔挂起来，让笔说最后一句话： | 堂吉诃德只为我而生，我也只为他而生。", 1.4),
  ("He died the following spring.", "第二年春天，他去世了。", 1.4)], .3),
 ('end', .5, [
  ("Since then, people have written about Don Quixote, | and painted him, and danced him, and filmed him. Nobody ever asked.", "从那以后，人们写堂吉诃德， | 画他，跳他，拍他。从来没有人问过一声。", .8),
  ("Neither did we.", "我们也没问。", 4.2)], .2),
 ('credit', .8, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 和 Claude 制作。 | 谢谢观看！", 1.6)], 1.2)]
