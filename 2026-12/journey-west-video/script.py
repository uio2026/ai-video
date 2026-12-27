"""The narration: who speaks, Chinese, English, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (speaker, Chinese, English, pause after in seconds). " | " marks caption breaks and must match in both languages.
Speakers: n the storyteller, p Pigsy, m Monkey, t Tripitaka, s Sandy, g Guanyin, w the turtle.
"""
SHOTS = [
 ('hook', 1.2, [
  ('n', "从前有四个旅伴，要走十万八千里。 | 四个里头，算得上人的，只有一个。", "Once there were four travellers with 108,000 li to walk. | Only one of them was, strictly speaking, a person.", .7),
  ('p', "师父，到了没有？", "Master, are we there yet?", .5),
  ('t', "才走了三里。", "We've gone three li.", 1.0)], .2),
 ('title', 4.6, [], .2),
 ('monkey', .3, [
  ('n', "先说这只猴子。 | 他是从石头里蹦出来的，没爹没妈，本事很大。", "Let's begin with the Monkey. | He hatched from a stone. No parents, enormous talent.", .5),
  ('n', "一个筋斗，十万八千里。 | 请记住这个数。", "One somersault takes him 108,000 li. | Please remember that number.", .9),
  ('n', "天庭请他上去做官，管马。 | 官名很好听，叫弼马温。几品呢？", "Heaven offers him a post, minding the horses. | It has a splendid title. And what rank is it?", .5),
  ('n', "没有品。", "It hasn't got one.", .8),
  ('n', "猴子不干了。他自己封自己一个： | 齐天大圣。", "The Monkey resigns, and promotes himself: | Great Sage, Equal of Heaven.", .9)], .2),
 ('palm', .4, [
  ('n', "他闹得太凶，如来佛只好伸出一只手： | 跳得出我的手心，天宫就归你。", "He makes such trouble that the Buddha holds out a hand. | Jump off my palm, and heaven is yours.", .7),
  ('n', "猴子一个筋斗，翻到天边，看见五根柱子。 | 他写下：齐天大圣，到此一游。", "One somersault, and he's at the edge of the sky. Five pillars. | He writes: The Great Sage was here.", .5),
  ('n', "为了保险，又在柱子底下撒了一泡尿。", "And to be quite sure, he relieves himself against one of them.", .9),
  ('n', "回来低头一看，字，在佛祖的手指头上。", "Back again, he looks down. The writing is on the Buddha's finger.", .5),
  ('n', "尿，也在。", "So is the rest.", 1.1),
  ('n', "于是，他在山底下，压了五百年。", "Which is how he came to spend five hundred years under a mountain.", .8)], .2),
 ('four', .4, [
  ('n', "五百年后，来了一个和尚，唐僧。 | 他要去西天，取佛经。", "Five hundred years later, along comes a monk, Tripitaka. | He's walking to the West, to fetch the scriptures.", .4),
  ('n', "他心善，胆小，谁的话都信， | 除了猴子的。", "He's kind, easily frightened, and believes everybody, | except the Monkey.", .7),
  ('n', "路上，又收了两个徒弟。 | 猪八戒，力气大，胃口更大，一有麻烦，就有主意。", "On the way he picks up two more disciples. | Pigsy is strong, always hungry, and has one idea for every crisis.", .3),
  ('p', "咱们分了行李，散伙吧！", "Let's share out the luggage and go home!", .6),
  ('n', "沙和尚，话不多。 | 他说的，多半是大家已经看见的事。", "Sandy says little, | and mostly what everyone has already seen.", .4),
  ('s', "大师兄，师父被妖怪抓走了。", "Big Brother, a demon has carried off the Master.", .6),
  ('n', "还有一匹白马，其实是一条龙。 | 没人问过他的意见。", "And the white horse is really a dragon. | Nobody has asked for his opinion.", .9)], .2),
 ('why', .4, [
  ('n', "有人要问了：猴子一个筋斗， | 不就是十万八千里吗？", "Now hold on, you'll say. One somersault | is exactly 108,000 li, isn't it?", .3),
  ('n', "背上师父，翻一个，不就到了？", "Put the Master on his back, jump once, and they're there.", .7),
  ('n', "书里，猪八戒也是这么问的。", "In the book, Pigsy asks exactly that.", .5),
  ('m', "我能保他的命，替不了他的苦。", "I can keep him alive. I can't take his hardships for him.", .7),
  ('n', "这条路，得他自己走。 | 一步，也不能少。", "He has to walk it himself. | Every single step.", .9),
  ('p', "那，到了没有？", "So, are we there yet?", .35),
  ('m', "没有！", "No!", .8)], .2),
 ('bones', .5, [
  ('n', "白骨精听说，吃一口唐僧肉，长生不老。", "The White Bone Demon has heard that one bite of Tripitaka makes you immortal.", .4),
  ('n', "她变成一个姑娘，来送饭。 | 猴子，一棒打下去。", "She comes as a girl, bringing lunch. | The Monkey hits her with his staff.", .6),
  ('n', "她变成一个老太太，来找女儿。 | 又是一棒。", "She comes as an old woman, looking for her daughter. | He hits her again.", .6),
  ('n', "她变成一个老头，来找老太太。", "She comes as an old man, looking for the old woman.", 1.1),
  ('n', "师父看见的，是三条人命。 | 猴子看见的，是同一个妖怪。", "The Master has seen three murders. | The Monkey has seen one demon, three times.", .8),
  ('n', "师父念起紧箍咒，把他赶走了。", "So the Master tightens the band on his head with a spell, and sends him away.", 1.0),
  ('s', "二师兄，师父又被抓走了。", "Second Brother, the Master's been carried off again.", .5),
  ('n', "他们只好去把猴子请回来。", "They have to go and ask the Monkey back.", .7)], .2),
 ('fan', .4, [
  ('n', "前面，是八百里的火焰山。 | 要过去，得借一把芭蕉扇。", "Ahead lie eight hundred li of burning mountains. | To cross, they must borrow a certain fan.", .4),
  ('n', "扇子的主人，正好跟猴子有仇。", "Its owner, as it happens, can't stand the Monkey.", .5),
  ('n', "第一次，她扇了一下， | 把他扇出去五万多里。", "The first time, she waves it once, | and he lands fifty thousand li away.", .6),
  ('n', "第二次，他变成小虫，钻进她肚子里。 | 扇子借到了。假的。", "The second time, he turns into an insect and gets into her stomach. | He's given the fan. It's a fake.", .7),
  ('n', "第三次，他变成她的丈夫，把扇子骗到手。 | 她丈夫变成猪八戒，又骗了回去。", "The third time, he turns into her husband, and gets it. | Her husband turns into Pigsy, and gets it back.", .7),
  ('n', "最后，天兵天将都来了。 | 就为了一把扇子。", "In the end it takes the armies of heaven. | For a fan.", 1.0)], .2),
 ('road', .4, [
  ('n', "就这样，走了十四年。", "And so it goes on, for fourteen years.", .6),
  ('n', "妖怪不少，读者还发现一个规律： | 有后台的，最后都被接走了。", "There are a lot of demons, and readers have noticed a pattern. | Those with friends in heaven get taken home.", .4),
  ('n', "没后台的，都被打死了。", "Those without get the stick.", .9),
  ('p', "师父，到了没有？", "Master, are we there yet?", .4),
  ('t', "快了。", "Nearly.", 1.0)], .2),
 ('temple', .6, [
  ('n', "终于，到了灵山。 | 佛祖答应，把经书给他们。", "At last, the Vulture Peak. | The Buddha agrees to give them the scriptures.", .5),
  ('n', "管书的两位，笑着问了一句： | 带了什么礼物没有？", "The two in charge of the library have just one question. | Did you bring us a present?", .7),
  ('n', "没有。", "They didn't.", .8),
  ('n', "经书还是给了。走到半路，打开一看， | 一个字，也没有。", "They get the scriptures all the same. Halfway down, they open one. | There isn't a word in it.", 1.6),
  ('n', "他们回去告状。佛祖笑着说，他知道。 | 上一回，经书卖得太便宜了。", "They go back to complain. The Buddha smiles. He knows. | Last time, he says, they let them go too cheaply.", .8),
  ('n', "不过，没有字的，才是真经。 | 你们还看不懂，换有字的吧。", "Besides, the ones with no words are the true ones. | You can't read those yet. Take some with writing.", 1.2)], .2),
 ('count', .4, [
  ('n', "回家就快了，金刚驾着云，送他们。 | 这时候，观音菩萨在翻账本。", "Going home is quick. Guardians carry them on a cloud. | Meanwhile, Guanyin is going through the books.", .5),
  ('g', "七十八，七十九，八十。", "Seventy-eight, seventy-nine, eighty.", .8),
  ('g', "少了一难。", "We're one ordeal short.", .8),
  ('n', "九九八十一，才算圆满。差一个，也不行。", "Nine times nine is eighty-one, and only that is complete. Eighty won't do.", .8),
  ('n', "云，没有了。", "The cloud goes away.", 1.8)], .2),
 ('turtle', .5, [
  ('n', "他们掉在一条大河边。 | 一只老鼋说，我驮你们过去。", "They land beside a great river. | An old turtle offers them a ride.", .5),
  ('n', "几年前，也是他驮的。当时他托唐僧， | 问问佛祖，自己还能活多久。", "He carried them once before, years ago, and asked a favour: | find out from the Buddha how long I have to live.", .8),
  ('w', "老师父，我那件事，您问了没有？", "Reverend Master, that little matter of mine. Did you ask?", 2.2),
  ('n', "唐僧，忘了。", "Tripitaka forgot.", 2.6),
  ('n', "第八十一难： | 答应人家的事，忘了问。", "Ordeal number eighty-one: | you promised to ask, and it slipped your mind.", 1.0),
  ('n', "经书摊在石头上晒，粘破了一角。 | 猴子说，天地都不全，经书缺一点，正好。", "They dry the scriptures on the rocks, and a corner tears off. | Heaven and earth aren't complete either, says the Monkey. It fits.", 1.0)], .2),
 ('band', .5, [
  ('n', "最后，论功行赏。 | 唐僧成了佛，猴子，也成了佛。", "And finally, the honours. | Tripitaka becomes a Buddha. So does the Monkey.", .4),
  ('n', "猪八戒，封了净坛使者。 | 就是负责把供桌吃干净。", "Pigsy is made Cleanser of the Altars. | His duty is to eat what's left on them.", .5),
  ('p', "他们都成佛，我怎么是这个？", "They all get to be Buddhas. Why am I this?", .7),
  ('n', "猴子，只求一件事。", "The Monkey asks for one thing only.", .4),
  ('m', "师父，把这个箍，摘了吧。", "Master, take this band off my head.", .9),
  ('t', "你摸摸看。", "Feel for it.", 2.4),
  ('n', "没有了。", "It's gone.", 1.2),
  ('n', "什么时候没的，他自己也不知道。", "He never noticed when.", 1.8)], .2),
 ('real', .5, [
  ('n', "真的玄奘，也走过这条路。 | 前后十几年，带回来六百五十七部经。", "The real Xuanzang made this journey too. | It took him some sixteen years, and he brought back 657 texts.", .5),
  ('n', "没有猴子帮忙。", "Without a monkey.", 1.4)], .2),
 ('end', .4, [
  ('p', "师父，到了没有？", "Master, are we there yet?", .7),
  ('t', "到了。", "We're there.", 1.3),
  ('p', "那，什么时候吃饭？", "So when's dinner?", 1.0)], .3),
 ('credit', 1.0, [
  ('n', "本片由 Uio 和 Claude 制作。 | 谢谢观看！", "This video was created by Uio and Claude. | Thanks for watching!", 1.6)], .8)]
