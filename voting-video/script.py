"""The narration, English and Chinese, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is (English, Chinese, pause after in seconds);
" | " marks the caption breaks and must match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
NAME, TITLE, LANG = 'Five-Winners', 'Five Winners', 'en'
VOICE, SPEED = 'af_sarah', .95
CAPTIONS = dict(en=('Alegreya', 620, 42, 980, '2a170c'), zh=('NotoSerifSC', 700, 31, 1030, '7a1f14'), shadow=0, halo='efe0bd')
WORKERS, CRF = 4, 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Ramon Llull': '[Ramon](/ɹəmˈOn/) [Llull](/jˈul/)', 'Cusa': '[Cusa](/kˈuzə/)'}
SHOTS = [
 ('hook', 2.6, [
  ("Nobody cheats. Nobody changes a vote. | And all five of them win.", "没有人作弊，没有人改票。 | 可他们五个全都赢了。", 1.2)], .3),
 ('title', 5.2, [], 0.),
 ('ballots', .6, [
  ("The village needs somebody to ring the bell. | Five would like to: the Snail, the Rabbit, the Cat, the Goose, and the Fox.", "村里要选一个敲钟的。 | 有五位愿意：蜗牛，兔子，猫，鹅，还有狐狸。", .7),
  ("Fifty-five animals come to vote. | Each of them writes down all five, from the best to the worst.", "五十五只动物来投票。 | 每一只都把五位从最好排到最差。", .8),
  ("These are the ballots. They won't change. | Only the counting will.", "这就是选票。它们不会再变。 | 会变的，只是数法。", 1.0)], .3),
 ('knight', .5, [
  ("Please don't mind the knight. He's fighting the Snail. | Old books are full of this, | and nobody is certain why.", "别理那个骑士，他在跟蜗牛打仗。 | 古书的页边上到处是这个， | 谁也说不准是为什么。", 1.2)], .2),
 ('first', .5, [
  ("The first way: whoever is put first most often, wins. | That's the Snail, with eighteen. The bell is his.", "第一种数法：谁得第一的次数最多，谁赢。 | 蜗牛，十八票。钟归它了。", .9),
  ("All the others had put him last.", "其余的动物，全都把它排在最后。", .9),
  ("He sets off for the tower.", "它动身去钟楼了。", 1.2)], .3),
 ('second', .5, [
  ("The second way: let the best two meet again. | The Snail against the Rabbit. | Eighteen to thirty-seven. The Rabbit wins.", "第二种数法：让前两名再比一次。 | 蜗牛对兔子。 | 十八比三十七，兔子赢。", 1.3)], .3),
 ('third', .5, [
  ("The third way: why only two? | Send the weakest home, and count again, and again. | The Fox goes. The Goose goes. The Rabbit goes.", "第三种数法：为什么只比两个？ | 让票最少的回家，再数，再数。 | 狐狸走了，鹅走了，兔子走了。", .7),
  ("The Cat is still there. The Cat wins. | Cats expect this.", "猫还在。猫赢了。 | 猫觉得理应如此。", 1.3)], .3),
 ('fourth', .5, [
  ("The fourth way: a ballot has five places, so use them all. | Four points for the best, then three, two, one, and nothing.", "第四种数法：选票上有五个名次，那就都用上。 | 第一名四分，然后是三分、两分、一分、零分。", .7),
  ("The Fox has a hundred and thirty-four. | The Goose has a hundred and thirty-six. | The Goose is unbearable about it.", "狐狸，一百三十四分。 | 鹅，一百三十六分。 | 鹅得意得让人受不了。", 1.2)], .3),
 ('fifth', .5, [
  ("The fifth way: let everybody meet everybody, one against one. | The Fox beats the Snail. And the Rabbit. And the Cat. | And the Goose, by twenty-eight to twenty-seven.", "第五种数法：让每一个跟每一个，一对一地比。 | 狐狸胜了蜗牛，胜了兔子，胜了猫。 | 也胜了鹅，二十八比二十七。", .9),
  ("The Fox beats every one of them. | And only six out of fifty-five had put the Fox first.", "狐狸把它们全赢了。 | 而五十五只动物里，只有六只把狐狸排第一。", 1.3)], .3),
 ('old', .5, [
  ("It's an old quarrel. | In 1299 Ramon Llull wrote down how to elect somebody by matching every two, | and told a story in which nuns choose their abbess that way.", "这场争论很老了。 | 1299年，拉蒙·柳利写下了两两相比的选举办法， | 还讲过一个修女们这样选院长的故事。", .7),
  ("A hundred and thirty years later, Nicholas of Cusa preferred points. | They are still arguing.", "一百三十年后，库萨的尼古拉更喜欢打分。 | 到现在还在争。", 1.1)], .3),
 ('arrow', .5, [
  ("So who really won? | In 1951 Kenneth Arrow asked for three small things.", "那么，到底是谁赢了？ | 1951年，肯尼斯·阿罗只提了三个小小的要求。", .6),
  ("If everybody likes one better than another, so should the result. | Between two, it shouldn't matter what anybody thinks of a third. | And nobody decides alone.", "如果大家都更喜欢这个，结果也该如此。 | 两个之间谁胜，不该取决于对第三个的看法。 | 而且，不能由一个人说了算。", .8),
  ("Then he proved it. With three candidates or more, | no way of counting such ballots can always keep all three.", "然后他证明了：只要有三个以上的候选人， | 对这样的选票，没有哪种数法总能三条都守住。", 1.3)], .3),
 ('moral', .5, [
  ("That doesn't make voting useless. | It means that the counting is part of the vote.", "这不是说投票没有用。 | 这是说，怎么数，也是投票的一部分。", .8),
  ("So choose how you'll count | before you know what is in the box.", "所以，先选好怎么数， | 再打开票箱。", 1.2)], .3),
 ('tower', .6, [
  ("The village did choose. They took the first way. | It was the shortest.", "村里后来选定了，用第一种。 | 因为它最省事。", 1.0),
  ("The Snail reached the tower | on the last evening of his term.", "蜗牛爬到钟楼的时候， | 正是它任期的最后一个傍晚。", 1.2),
  ("He rang it once.", "它敲了一下。", 3.6)], .2),
 ('credit', 6.4, [], 0.),
]
