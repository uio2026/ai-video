"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {
    'Wang Yirong': '[Wang Yirong](/wˈɑŋ jˈiɹˈʊŋ/)', 'Shang': '[Shang](/ʃˈɑŋ/)', 'Lady Hao': 'Lady [Hao](/hˈW/)', 'pok': '[pok](/pˈɒk/)',
    'mǎ': '[mǎ](/mˈɑː/)', 'mā': '[mā](/mˈɑː/)', 'ma,': '[ma](/mˈɑː/),', 'jīng': '[jīng](/ʤˈɪŋ/)', 'yáng': '[yáng](/jˈɑŋ/)', 'yóu': '[yóu](/jˈQ/)', 'gōng': '[gōng](/ɡˈʊŋ/)', 'jiāng': '[jiāng](/ʤjˈɑŋ/)',
    'Xu Shen': '[Xu Shen](/ʃˈuː ʃˈʌn/)', 'Anyang': '[Anyang](/ˌɑnjˈɑŋ/)', 'Lin Yutang': '[Lin Yutang](/lˈɪn jˌuːtˈɑŋ/)', 'k-nicht': '[k-nicht](/kənˈɪkt/)', 'Uio': '[Uio](/jˈuː ˈI ˈQ/)',
}

SHOTS = [
 ('packet', 1.8, [
  ("Beijing, 1899. | A man has a fever, | and his doctor has prescribed dragon.", "北京，1899年。 | 有个人发烧了， | 大夫给他开的药是龙。", 0.6),
  ("You could buy dragon at the chemist's. | It came as old bone. You ground it up, and drank it.", "当时药铺里就有龙卖。 | 其实是古老的骨头，磨成粉，冲着喝。", 0.6),
  ("But this packet hasn't been ground yet. | And there is something odd about the dragon.", "可这一包还没有磨。 | 而且，这条龙有点奇怪。", 0.7),
  ("It could write.", "它会写字。", 1.6)], .2),
 ('title', 5.0, [], .3),
 ('legend', .4, [
  ("The man was Wang Yirong, who ran the Imperial Academy, | and collected ancient writing. | He had very nearly swallowed some.", "这个人叫王懿荣，是国子监祭酒， | 专门收藏古代文字。 | 他差一点就吞下去一些。", 0.7),
  ("At least, that's the story. | It's told in several versions, and they can't all be true.", "至少，故事是这么说的。 | 它有好几个版本，不可能全是真的。", 0.6),
  ("But the bones are real. | They aren't dragon. They're mostly ox. | And turtle.", "但骨头是真的。 | 不是龙骨，大多是牛骨。 | 还有龟甲。", 0.9)], .2),
 ('turtle', .3, [
  ("This is the turtle. | Please remember the turtle.", "这就是那只龟。 | 请记住这只龟。", 0.6),
  ("It gave its shell to the oldest Chinese writing we can read, | and in return, it was given a character of its own.", "它把自己的壳，献给了我们能读懂的最古老的汉字， | 作为回报，它得到了一个属于自己的字。", 0.8),
  ("Head. Shell. Legs. Tail. | It's rather a good likeness. | Nothing could possibly go wrong.", "头、壳、腿、尾巴。 | 画得挺像。 | 应该不会出什么问题。", 1.1)], .2),

 ('ask', .4, [
  ("Three thousand two hundred years ago, | the kings of Shang had questions.", "三千二百年前， | 商朝的王有很多问题。", 0.5),
  ("Will it rain? Will we win? | Which of my ancestors is giving me this toothache?", "会下雨吗？会打赢吗？ | 我牙疼，是哪位祖先在作怪？", 0.7),
  ("So a diviner took a shell, | touched the back of it with something very hot, | and waited.", "于是占卜者取来一片龟甲， | 用滚烫的东西灼它的背面， | 然后等着。", 1.3),
  ("The crack was the answer.", "那道裂纹，就是答案。", 0.6),
  ("And this is the character for divining. | It's a drawing of a crack. | It may even have sounded like one: pok.", "这是“占卜”的“卜”字。 | 它画的就是一道裂纹。 | 连读音，可能也像裂开的声音：噗。", 1.0)], .2),
 ('hao', .3, [
  ("Then they carved the question beside it, | and sometimes, how it turned out.", "然后，他们把问题刻在旁边， | 有时候，还会刻上结果。", 0.6),
  ("Lady Hao is going to have a baby. Will it be good? | The king reads the crack, and names some lucky days.", "妇好要生孩子了，会是好事吗？ | 王看了裂纹，说出几个吉利的日子。", 0.6),
  ("Thirty-one days later: | It was not good. | It was a girl.", "三十一天以后： | 不好。 | 是个女孩。", 1.2),
  ("Lady Hao, by the way, commanded the king's armies.", "顺便说一句，妇好是替王统率军队的人。", 1.2)], .2),

 ('pictures', .4, [
  ("So the characters are little pictures. | That's what everybody tells you, and look:", "所以，汉字就是一幅幅小画。 | 人人都这么说。你看：", 0.4),
  ("Sun. Moon. Mountain. Horse.", "日。月。山。马。", 0.5),
  ("A tree. | Two trees, a wood. | Three trees, a forest.", "一棵树，木。 | 两棵树，林。 | 三棵树，森。", 0.5),
  ("A person, leaning on a tree: | rest.", "一个人，靠着一棵树： | 休。", 0.7),
  ("It's delightful. | Ten minutes, and you know a dozen. | You could do the whole language like this.", "真有意思。 | 十分钟就学会了一打。 | 整个语言都可以这么学。", 0.7),
  ("You couldn't.", "学不了。", 1.0)], .2),
 ('stuck', .3, [
  ("Draw me because. | Draw me perhaps. | Draw me the day after tomorrow.", "请画一个“因为”。 | 画一个“也许”。 | 画一个“后天”。", 0.9),
  ("Pictures run out almost at once. | Of all the characters ever made, only a few in a hundred are pictures.", "图画很快就不够用了。 | 古往今来的汉字里，一百个当中只有几个是图画。", 0.8)], .2),
 ('wheat', .3, [
  ("So how do you write come?", "那么，“来”字怎么写？", 0.6),
  ("Well, in the language of the Shang, | come sounded like a kind of wheat. | And wheat, you can draw.", "在商朝人的语言里， | “来”听起来像一种麦子。 | 而麦子，是画得出来的。", 0.7),
  ("So they wrote wheat, and meant come.", "于是他们写的是“麦子”，意思是“来”。", 0.6),
  ("It's a pun. | One of the great inventions of the human race is a pun.", "这是个谐音梗。 | 人类最伟大的发明之一，是个谐音梗。", 0.7),
  ("And not only here. | In Egypt, in Mesopotamia, among the Maya, | writing took off when somebody made a bad joke.", "而且不只是这里。 | 在埃及，在美索不达米亚，在玛雅， | 文字真正起飞，都是因为有人讲了个冷笑话。", 1.0),
  ("But puns pile up. | You see the wheat, and you have to ask: | is it coming, or is it lunch?", "可是谐音一多，麻烦就来了。 | 你看见这棵麦子，就得琢磨： | 它是要来，还是要吃？", 1.1)], .2),

 ('machine', .4, [
  ("The answer was a little machine | with two parts.", "解决的办法是一台小机器， | 由两个零件组成。", 0.5),
  ("One part whispers what it's about. | The other tells you how it sounds.", "一个零件悄悄告诉你它跟什么有关。 | 另一个告诉你它怎么读。", 0.7),
  ("This is mǎ, a horse. | This is a woman. | Together: mā. Mother.", "这是“馬”，一匹马。 | 这是“女”，一个女人。 | 合起来：“媽”，妈妈。", 0.6),
  ("It does not mean horse woman. | Please don't tell your mother it means horse woman.", "它的意思不是“马女人”。 | 请千万别跟你妈妈说它是“马女人”。", 0.9)], .2),
 ('voice', .3, [
  ("Put a mouth beside the horse, and it asks a question. | A stone beside it is a number. | An insect, and it's half of the word for ant.", "马旁边放一张口，就能提问：“嗎”。 | 放一块石头，是数字：“碼”。 | 放一条虫，是“螞蟻”的“螞”。", 0.7),
  ("Not one of these has anything to do with horses. | The horse has been hired for its voice.", "这些字，没有一个跟马有关系。 | 这匹马，是被请来配音的。", 0.9),
  ("More than eight characters in ten are built like this. | They aren't pictures. | They're half a sound, and half a hint.", "十个汉字里，有八个以上是这样造出来的。 | 它们不是图画。 | 它们一半是声音，一半是提示。", 1.0)], .2),
 ('whale', .4, [
  ("So take one apart. | Here's a character you may never have seen.", "那就来拆一个试试。 | 这个字，你可能从来没见过。", 0.8),
  ("On the left, a fish. | On the right, jīng, as in Beijing. | So it's something fishy, and it's called jīng.", "左边是一条鱼。 | 右边是“京”，北京的京。 | 所以，它跟鱼有关，读作“京”。", 1.6),
  ("It's a whale.", "是鲸。", 0.7),
  ("Yes, a whale isn't a fish. | Nobody had told the character.", "没错，鲸不是鱼。 | 只是没人通知过这个字。", 1.0),
  ("Once more. | On top, a gas. Underneath, yáng, a sheep. | A gas that sounds like a sheep.", "再来一个。 | 上面是“气”，下面是“羊”。 | 一种读起来像羊的气体。", 1.6),
  ("Oxygen. | The kit still works. When chemists found new elements, they were built the same way.", "氧。 | 这套零件到现在还管用。化学家发现新元素，也是这么造字的。", 1.0)], .2),

 ('drift', .4, [
  ("There is a catch. | The sounds were fitted two or three thousand years ago, | and people have gone on talking.", "不过，有个问题。 | 这些读音是两三千年前配上的， | 而人们一直没有停止说话。", 0.7),
  ("Water, and gōng, makes river: jiāng. | They used to rhyme beautifully. | They have since drifted apart.", "“水”加“工”，就是“江”。 | 这两个音，从前很像。 | 后来渐行渐远了。", 0.8),
  ("English did exactly the same. | Every letter in the word knight was once pronounced.", "英语也干过一模一样的事。 | knight 这个词，每个字母从前都是要发音的。", 0.6),
  ("The knight has moved on. | The spelling is still waiting for him.", "骑士早就走远了。 | 拼写还在原地等他。", 0.9),
  ("So a sound part isn't an instruction. | It's a tip from a very old friend.", "所以，声旁不是说明书。 | 它是一位老朋友给你的提示。", 1.0)], .2),

 ('bronze', .4, [
  ("Meanwhile, the look kept changing, | because the tools did.", "与此同时，字的样子一直在变， | 因为工具在变。", 0.5),
  ("On bone, you scratch. | So everything is thin and straight, and even the sun has corners.", "在骨头上，只能刻。 | 所以笔画又细又直，连太阳都有棱角。", 0.6),
  ("In bronze, you carve soft clay, and pour. | Now the lines are fat and round, | and the sun is the sun again.", "铸青铜，先在软泥上刻，再浇铸。 | 线条变得圆润饱满， | 太阳又变回了太阳。", 0.9)], .2),
 ('qin', .3, [
  ("Then the kingdoms fell apart, and so did the spelling. | Seven states, and every one had its own horse.", "后来天下分裂，写法也跟着分裂。 | 七个国家，各有各的“马”。", 0.6),
  ("In 221 BC, the First Emperor won. | He standardised the weights, the axles, | and the horse.", "公元前221年，秦始皇赢了。 | 他统一了度量衡，统一了车轨， | 也统一了“马”。", 0.8),
  ("Seal script. It's beautiful. | It takes all day.", "小篆，真美。 | 写一个字，要半天。", 1.0)], .2),
 ('clerk', .3, [
  ("And an empire runs on clerks, | and the clerks wanted to go home.", "可帝国是靠小吏运转的， | 而小吏们想下班回家。", 0.7),
  ("They had a brush, and strips of bamboo, and no patience at all. | They broke the curves into strokes.", "他们有毛笔，有竹简，就是没有耐心。 | 他们把弯弯的线条，拆成了一笔一画。", 0.7),
  ("This is the moment when the pictures die. | The sun becomes a box. | The horse's legs become four dots.", "就在这一刻，图画死去了。 | 太阳成了一个方框。 | 马的腿，成了四个点。", 0.8),
  ("Everybody got simpler. | Well. Nearly everybody.", "所有的字都变简单了。 | 嗯，几乎所有的。", 1.2),
  ("There had been a meeting. | Nobody told the turtle.", "大家开过会了。 | 没有人通知龟。", 1.6)], .2),
 ('book', .3, [
  ("Around the year 100, a scholar called Xu Shen | sat down to explain them all: | nine thousand three hundred and fifty-three.", "大约公元100年，一位叫许慎的学者 | 坐下来，要把它们全部解释清楚： | 一共九千三百五十三个。", 0.6),
  ("He had never seen an oracle bone. | They were under a field, and would be for another eighteen hundred years.", "他从来没见过甲骨文。 | 它们埋在一片田地下面，还要再埋一千八百年。", 0.6),
  ("Considering that, he did remarkably well.", "考虑到这一点，他做得相当出色。", 1.0)], .2),

 ('press', .4, [
  ("Then came machines. | And machines like an alphabet.", "后来，机器来了。 | 而机器喜欢字母。", 0.6),
  ("An English printer needs a box of letters. | A Chinese printer needs a room.", "英文排字工需要一盒铅字。 | 中文排字工，需要一间屋子。", 0.8),
  ("The telegraph has dots and dashes for twenty-six letters. | So every character was given a number, | and you telegraphed the numbers.", "电报的点和划，是给二十六个字母用的。 | 于是每个汉字都编了号， | 发电报，就是发号码。", 0.7),
  ("The turtle is seven eight nine eight. | At last: something about it that's easy to write.", "龟是 7898。 | 它总算有一样东西是好写的了。", 1.1)], .2),
 ('typewriter', .3, [
  ("The Chinese typewriter had no keys. | It had a tray of about two and a half thousand little metal characters, | and a typist who knew where they all lived.", "中文打字机没有键盘。 | 它有一个字盘，装着大约两千五百个小铅字， | 还有一位知道它们都住在哪儿的打字员。", 0.7),
  ("In the 1940s, the writer Lin Yutang built one that did have a keyboard. | He made exactly one. | It vanished for decades, and turned up in a basement in New York.", "二十世纪四十年代，作家林语堂造出了一台有键盘的。 | 全世界只此一台。 | 它失踪了几十年，后来在纽约州的一个地下室里被找到。", 1.0)], .2),
 ('simple', .4, [
  ("By then, people were blaming the characters themselves. | Most of the country couldn't read, | and some reformers wanted to throw them all away.", "那时候，人们开始责怪汉字本身。 | 全国大多数人不识字， | 有些改革者想把汉字全部废掉。", 0.7),
  ("In 1956, the mainland chose to simplify them instead. | Many of the new forms were old ones: | shortcuts that people had been scribbling for centuries.", "1956年，大陆选择了简化汉字。 | 许多新字形其实很老： | 是人们随手写了几百年的俗字和草书。", 0.7),
  ("Taiwan and Hong Kong kept the full forms, | and people still argue about it. | Easier to learn, says one side. Something was lost, says the other. | They both have a point.", "台湾和香港保留了繁体， | 人们至今还在争论。 | 一方说：更好学了。另一方说：丢了些东西。 | 双方都有道理。", 0.9)], .2),
 ('break', .5, [
  ("But one resident had been waiting for three thousand years.", "但有一位，已经等了三千年。", 1.4),
  ("From sixteen strokes, to seven.", "从十六画，到七画。", 1.0),
  ("The turtle has finally had its meeting.", "龟终于等到了它的会议。", 1.6)], .3),

 ('typing', .4, [
  ("Computers were supposed to finish characters off. | How do you fit all this on a keyboard?", "人们以为，电脑会给汉字致命一击。 | 这么多字，怎么塞进一个键盘？", 0.7),
  ("You don't. You type the sound, | the machine shows you everything that sounds like that, | and you choose the meaning.", "不用塞。你打出读音， | 机器把读这个音的字都列出来， | 你来挑意思。", 0.7),
  ("Half a sound, and half a hint. | It's the same machine. It's just got faster.", "一半是声音，一半是提示。 | 还是那台机器，只是变快了。", 1.0)], .2),
 ('emoji', .3, [
  ("And now, they say, we've gone back to pictures.", "现在有人说，我们又回到了图画时代。", 0.6),
  ("All right. In emoji, please: | I might come the day after tomorrow, because of my mother.", "好啊。请用表情符号写： | 因为我妈妈，我后天也许会来。", 1.8),
  ("Pictures run out almost at once.", "图画很快就不够用了。", 0.8),
  ("But if you ever write I with an eye, | well done. | You've just made the bad joke. Give it three thousand years.", "不过，要是哪天你用一只眼睛来写英语的“我”， | 恭喜你。 | 那个冷笑话你已经讲出来了。再等三千年吧。", 1.2)], .2),

 ('rain', .6, [
  ("Most of the signs on the oracle bones have never been read. | A museum in Anyang has offered a hundred thousand yuan | for each one that you can explain.", "甲骨上的字，大多数至今没有人认得。 | 安阳的一家博物馆悬赏十万元， | 每破译一个字，就给一份。", 0.8),
  ("But this one, | scratched by somebody worried about the harvest, | any child in China can read today.", "但是这一个字， | 刻它的人，正为收成发愁， | 而今天，中国的每个孩子都认得。", 1.0),
  ("Rain.", "雨。", 2.4)], .3),
 ('end', .5, [
  ("So. Look after your turtles. | And before you take your medicine, | read it.", "所以，请善待你的龟。 | 还有，吃药之前， | 先读一读。", 2.2)], .3),
 ('credit', .5, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本视频由 Uio 与 Claude 共同制作。 | 感谢观看！", 2.4)], 1.4),
]
