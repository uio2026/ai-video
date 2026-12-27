"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Onesimus': '[Onesimus](/Onˈɛsɪməs/)', 'Nelmes': '[Nelmes](/nˈɛlmz/)', 'Phipps': '[Phipps](/fˈɪps/)', 'Zendal': '[Zendal](/sɛndˈɑl/)', 'Bilkisunnessa': '[Bilkisunnessa](/bˌɪlkɪsunˈɛsə/)', 'Rahima': '[Rahima](/rˈɑhimə/)', 'Banu': '[Banu](/bˈɑnu/)', 'Maalin': '[Maalin](/mˈɑlɪn/)', 'Maow': '[Maow](/mˈW/)', 'Ali': '[Ali](/ˈɑli/)', 'Foege': '[Foege](/fˈAɡi/)', 'Merca': '[Merca](/mˈɛrkə/)'}

SHOTS = [
 ('hook', 2.0, [
  ("This thread goes from arm to arm, right round the world. | It ends with a hospital cook in Somalia, in 1977.", "这根线，从一条手臂到另一条手臂，绕了整个世界。 | 它的尽头，是1977年，索马里一家医院的厨师。", 1.2)], .3),
 ('title', 5.0, [], .3),
 ('monster', .6, [
  ("Smallpox killed about three people in ten. | It scarred the others, and it blinded some of them.", "天花，十个人里，要死去大约三个。 | 其余的人留下疤痕，有些人瞎了。", .8),
  ("In the twentieth century alone, it killed three hundred million.", "仅仅在二十世纪，它就杀死了三亿人。", 1.6)], .3),
 ('before', .5, [
  ("But whoever had lived through it never caught it again. | So in China, in India, in Africa, in the Ottoman Empire,", "可是，活下来的人，再也不会染上。 | 于是在中国，在印度，在非洲，在奥斯曼帝国，", .2),
  ("people gave it to each other on purpose, a little, and with care. | One or two in a hundred died of that. It was a terrible bargain, and a good one.", "人们有意把它传给彼此，一点点，小心翼翼。 | 一百人里，会有一两个因此死去。这是一笔可怕的买卖，却也划算。", 1.2)], .3),
 ('onesimus', .5, [
  ("In 1721, it came to Boston. | One man there knew what to do. It had been done to him as a child, in West Africa.", "1721年，它来到波士顿。 | 那里有一个人，知道该怎么办。他小时候，在西非，就种过。", .5),
  ("He was a slave. His owner called him Onesimus. | His own name was not written down.", "他是奴隶。主人叫他“奥尼西姆斯”。 | 他自己的名字，没有人记下来。", .9),
  ("Of those who took his advice, one in fifty died. | Of those who caught it, one in seven.", "听了他的话的人，五十个里死了一个。 | 染上的人，七个里死了一个。", 1.2)], .3),
 ('jenner', .5, [
  ("In 1796, an English milkmaid, Sarah Nelmes, had a sore on her hand. | It was cowpox. It came from a cow, and it was harmless.", "1796年，英国的挤奶女工萨拉·内尔姆斯，手上长了一个疮。 | 那是牛痘，从奶牛身上来的，不要紧。", .5),
  ("Edward Jenner put a little of it into the arm of a labourer's son. | James Phipps was eight. Nobody asked him.", "爱德华·詹纳取了一点，种进一个雇工儿子的手臂。 | 詹姆斯·菲普斯八岁。没有人问过他。", .8),
  ("Smallpox could not touch him after that. | Twenty-seven years later, he walked behind Jenner's coffin.", "从那以后，天花伤不了他。 | 二十七年后，他走在詹纳的灵柩后面。", 1.3)], .3),
 ('children', .5, [
  ("But the vaccine only kept for days. How do you send it across an ocean?", "可是，疫苗只能保存几天。怎么送它过大海？", .9),
  ("In children. In 1803, Spain took twenty-two orphans on board, | and it was passed from one boy to the next, to keep it alive.", "用孩子。1803年，西班牙带着二十二个孤儿上了船， | 疫苗从一个男孩传给下一个，好让它活着。", .8),
  ("These are their names. One of them died on the way, | and his was lost.", "这是他们的名字。其中一个死在路上， | 他的名字，失传了。", 1.6),
  ("Isabel Zendal looked after them. Smallpox had killed her mother. | She brought her own son, Benito.", "照顾他们的，是伊莎贝尔·森达尔。她的母亲，死于天花。 | 她带上了自己的儿子，贝尼托。", .8),
  ("From Cuba, three enslaved girls were made to carry it on. | I could not find what they were called.", "到了古巴，又让三个女奴，接着把它带下去。 | 我没能找到，她们叫什么。", 1.6)], .4),
 ('ring', .5, [
  ("In the nineteen sixties, the world set out to finish it. | There was never enough vaccine for everyone.", "二十世纪六十年代，全世界决心把它了结。 | 疫苗，从来都不够所有人用。", .5),
  ("In Nigeria, William Foege had almost none left. So he drew a ring. | Find the one who is ill, and protect everybody around them.", "在尼日利亚，威廉·费吉手里几乎没剩多少。于是，他画了一个圈。 | 找到那个病人，保护好周围的每一个人。", .7),
  ("It cannot get out. And it dies.", "它出不来。然后，它就死了。", 1.4)], .3),
 ('rahima', .5, [
  ("In October 1975, on an island in Bangladesh, | a girl of eight told them that a child was ill. Her name is Bilkisunnessa.", "1975年10月，在孟加拉国的一座岛上， | 一个八岁的女孩告诉他们，有个孩子病了。她叫比尔基苏内萨。", .6),
  ("The child was Rahima Banu. She was three. | The worst kind of smallpox ended with her. She got well.", "那个孩子，是拉希玛·巴努，三岁。 | 最凶的那种天花，到她为止。她好了。", 1.4)], .3),
 ('ali', .5, [
  ("Two years later, in Somalia, two sick children were being driven to an isolation camp. | A cook got in, to show the driver the way.", "两年后，在索马里，有人开车，送两个病孩去隔离营。 | 医院的一个厨师上了车，给司机指路。", .5),
  ("It took a few minutes. Ali Maow Maalin had never been vaccinated. | He was afraid of the needle. So he used to hold his arm, as if it had been done.", "只有几分钟。阿里·马奥·马林没有种过疫苗。 | 他怕针。所以，他总是捂着胳膊，装作已经打过了。", .7),
  ("He was the last. And he got well.", "他是最后一个。他也好了。", 1.3),
  ("After that, he went from door to door against polio, and told people about his arm. | He died doing it, in 2013.", "后来，他挨家挨户，去防小儿麻痹症，给人讲他那条胳膊的事。 | 2013年，他死在这份工作上。", 1.2)], .3),
 ('janet', .5, [
  ("One more name. In 1978, it got out of a laboratory in Birmingham. | Janet Parker took photographs on the floor above.", "还有一个名字。1978年，它从伯明翰的一间实验室里跑了出来。 | 珍妮特·帕克，在楼上做摄影师。", .4),
  ("She was the last person it killed.", "她是最后一个死于天花的人。", 1.6)], .3),
 ('end', .6, [
  ("In May 1980, it was over. | It is the only human disease that people have ever ended.", "1980年5月，结束了。 | 这是人类唯一彻底消灭过的，人类自己的疾病。", 1.0),
  ("It took a cow, a man whose name we don't know, twenty-two orphans, | three girls, a ring, and a child who told somebody.", "靠的是一头牛，一个不知道名字的人，二十二个孤儿， | 三个女孩，一个圈，和一个把话说出来的孩子。", 1.2),
  ("If you were born after that, nobody ever had to pass it on to you. | This is where the thread stops.", "如果你是在那之后出生的，就再也不必有人，把它传给你。 | 线，到这里为止。", 2.6)], .4),
 ('credit', .8, [
  ("This video was created by Uio and Claude. | Thanks for watching.", "本片由 Uio 和 Claude 制作。 | 谢谢观看。", 1.8)], 1.4)]
