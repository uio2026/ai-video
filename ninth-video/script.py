"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
The long pauses belong to the music.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Schiller': '[Schiller](/ʃˈɪlə/)'}

SHOTS = [
 ('hook', 3.2, [
  ("Vienna, the seventh of May, 1824. | The hall is roaring.", "维也纳，1824年5月7日。 | 大厅里欢声雷动。", .8),
  ("The composer has his back to it. | He's still turning the pages.", "作曲家背对着这一切。 | 他还在翻谱子。", 3.4),
  ("We'll come back for him. | First, what was all that noise about?", "待会儿我们再回来找他。 | 先说说，他们在喧闹什么？", 1.0)], .2),
 ('title', 7.6, [], .2),
 ('books', .5, [
  ("Ludwig van Beethoven had been losing his hearing | for more than twenty years.", "路德维希·凡·贝多芬的听力， | 二十多年来一直在丧失。", .7),
  ("So visitors wrote down what they wanted to say, in little books. | And he mostly answered out loud.", "来访的人，就把要说的话写在小本子上。 | 而他多半是开口回答。", .8),
  ("Which means their half has survived, and his hasn't. | It reads something like this.", "也就是说，他们那一半留下来了，他那一半没有。 | 读起来大概是这样。", 6.4),
  ("We made that one up. | The real ones have a good deal of shopping in them.", "这一段是我们编的。 | 真的那些里面，有不少买东西的清单。", 1.0)], .2),
 ('poem', .4, [
  ("There was a poem he'd wanted to set since he was young. | Friedrich Schiller's Ode to Joy.", "有一首诗，他年轻时就想谱成曲。 | 弗里德里希·席勒的《欢乐颂》。", .7),
  ("He got round to it about thirty years later. | He'd been busy.", "大约三十年后，他才动手。 | 他一直很忙。", 1.1)], .2),
 ('first', 5.2, [
  ("It starts with almost nothing. Two notes, shivering, | as if the players were still tuning up.", "开头几乎什么也没有。两个音，在发抖， | 好像乐手们还在调音。", 1.6),
  ("Wait for it.", "等一等。", 14.5)], .2),
 ('scherzo', 6.5, [
  ("The second movement is a joke, with a drum in it.", "第二乐章是个玩笑，里面有一只鼓。", .6),
  ("The strings say something. The strings say it again. | Then the drum says it, all by itself.", "弦乐说了一句。弦乐又说了一遍。 | 然后鼓自己也来说一遍。", 10.5)], .2),
 ('slow', 5.0, [
  ("The third is slow. Two tunes take turns, | and one of them has grown new leaves each time it's back.", "第三乐章很慢。两支曲调轮流出现， | 其中一支，每回来一次，就长出新的叶子。", 5.5),
  ("Nothing goes wrong in it at all. | Try to remember that.", "这里面，什么坏事也没有。 | 请记住这一点。", 2.6)], .1),
 ('crash', 8.5, [], .1),
 ('no', .3, [
  ("Now the cellos and basses begin to talk, like somebody at a meeting. | The orchestra offers them the first movement.", "这时，大提琴和低音提琴开口说话了，像开会时有人发言。 | 乐队把第一乐章拿给它们。", 5.0),
  ("No.", "不要。", 4.2),
  ("The second?", "第二乐章？", 3.6),
  ("No.", "不要。", 4.0),
  ("The third?", "第三乐章？", 5.0),
  ("Lovely. But no.", "很美。可是不要。", 4.0)], .2),
 ('tune', .4, [
  ("And then, very quietly, this.", "然后，很轻很轻，来了这个。", 15.5),
  ("It goes up a step. It goes down a step. | Five notes, nearly all of it, and he tried it many ways to get it this plain.", "上一级，下一级。 | 几乎全在五个音里。他试了许多种写法，才写得这么朴素。", .8),
  ("The violas have it next. Then the violins. | Then everybody.", "接着是中提琴。然后是小提琴。 | 然后是所有人。", 17.0)], .2),
 ('voice', .4, [
  ("Then a man stands up, in the middle of a symphony, and sings. | No famous composer had put a voice in one before.", "这时，在一部交响曲当中，有个男人站起来，唱了。 | 在这之前，没有哪位大作曲家在交响曲里放过人声。", 13.0),
  ("That bit isn't Schiller. It's Beethoven's own. | It means, roughly: friends, not these sounds.", "这几句不是席勒的，是贝多芬自己写的。 | 大意是：朋友们，不要这些声音。", 1.0),
  ("It's a hard thing to sing. | You can imagine the rehearsals.", "这很难唱。 | 排练的情形，可以想象。", 7.0)], .2),
 ('chorus', 21.0, [], .2),
 ('evening', .5, [
  ("So, the seventh of May. There had been two full rehearsals. | The players had been told not to look at Beethoven.", "说回5月7日。完整的排练只有两次。 | 乐手们事先得到吩咐：别看贝多芬。", .8),
  ("He stood in front of them all the same, | and threw himself about, | as though he wanted to play every instrument at once.", "他还是站在他们前面， | 手舞足蹈， | 好像想一个人把所有乐器都演奏了。", .9),
  ("They stopped. He didn't.", "他们停了。他没有。", 2.4)], .1),
 ('turn', .6, [
  ("Caroline Unger was twenty. She'd sung the alto solos. | She walked over, and turned him round.", "卡罗琳·翁格尔二十岁，唱的是女低音独唱。 | 她走过去，把他转了过来。", 3.6),
  ("They knew he couldn't hear it. So they threw up their hats, | and waved their handkerchiefs, | where he could see.", "他们知道他听不见。于是他们把帽子抛起来， | 挥着手帕， | 让他能看见。", 7.0),
  ("Some say that was at the very end. Some say it was after the joke with the drum. | Nobody took notes. They were clapping.", "有人说，那是在全曲结束时。有人说，是在那个有鼓的玩笑之后。 | 没人做记录。他们都在鼓掌。", 1.2)], .2),
 ('since', .5, [
  ("People have used that tune for nearly everything since. | It was played for Hitler's birthday, and when the Berlin Wall came down.", "从那以后，人们几乎什么事都用这支曲子。 | 希特勒过生日时奏过它，柏林墙倒塌时也奏过它。", .9),
  ("It has been the anthem of Rhodesia, and it is the anthem of Europe. | A tune can't choose who sings it.", "它当过罗得西亚的国歌，现在是欧洲的盟歌。 | 一支曲子，没法挑选谁来唱它。", .9),
  ("In Japan they sing it every December. | Sometimes ten thousand people at a time.", "在日本，人们每年十二月都唱它。 | 有时，一万人一起唱。", 1.2)], .2),
 ('inside', .6, [
  ("He may never have heard a note of it, | except in his own head.", "他也许从来没有听见过其中的一个音， | 除了在自己的脑子里。", 1.2),
  ("Somebody could have asked him about that. | We made this one up, too.", "当时该有人问问他的。 | 这一段，也是我们编的。", 9.0)], .2),
 ('credit', 1.0, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 与 Claude 制作。 | 感谢观看！", 1.4)], 14.0),
]
