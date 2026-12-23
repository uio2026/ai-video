"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Frisch': '[Frisch](/fɹˈɪʃ/)', 'Lindauer': '[Lindauer](/lˈɪndWə/)', 'Seeley': '[Seeley](/sˈiːli/)'}

SHOTS = [
 ('hook', 1.2, [
  ("Ten thousand sisters are hanging from a branch. | They have no roof, and food for about three days.", "一万个姐妹，挂在一根树枝上。 | 没有房子住，吃的只够三天左右。", .5),
  ("They have to choose a house. Nobody is in charge. | And they usually pick the best one on the market.", "她们得挑一处新家。没有谁说了算。 | 而她们通常会挑中最好的那一处。", .8),
  ("When did your last meeting do that?", "你上次开会，做到了吗？", 1.0)], .2),
 ('title', 4.6, [], .2),
 ('leave', .4, [
  ("It happens in early summer, when a hive is full. | The old queen moves out with more than half of the bees, and leaves the house to a daughter.", "事情发生在初夏，蜂巢住满了的时候。 | 老蜂王带着一多半蜜蜂搬出去，把房子留给女儿。", .5),
  ("They get as far as the first good branch, settle on it in a ball, | and hold a meeting.", "她们飞到头一根像样的树枝，抱成一团， | 开起会来。", .6),
  ("The queen is in the middle. Nobody asks her.", "蜂王就在正中间。没有谁问她。", 1.0)], .2),
 ('scout', .4, [
  ("A few hundred of the oldest bees go house-hunting, and they know what they want. | About forty litres. A small front door, high up, facing south.", "几百只最年长的蜜蜂出去看房，她们很清楚自己要什么。 | 四十升左右。大门要小，要高，要朝南。", .5),
  ("A scout spends the best part of an hour walking about inside, in the dark, | measuring the place with her feet.", "侦察蜂在黑乎乎的屋里走来走去，花上大半个小时， | 用脚，把房子量一遍。", 1.0)], .2),
 ('dance', .4, [
  ("Then she flies back and dances, on top of her sisters. | And the dance is a map.", "然后她飞回来，在姐妹们背上跳舞。 | 这支舞，是一张地图。", .5),
  ("Straight up means towards the sun. | A little to the right of up means a little to the right of the sun.", "笔直向上，意思是朝着太阳飞。 | 往右偏一点，就是在太阳右边一点。", .5),
  ("And every second that she waggles | means roughly another kilometre.", "她每多抖一秒， | 就是大约再远一公里。", .7),
  ("So. Two seconds, and well to the left. | Where's the house?", "那么：两秒，往左偏很多。 | 房子在哪儿？", 2.6),
  ("There. You speak bee.", "在那儿。你会说蜜蜂话了。", 1.0)], .2),
 ('dirty', .4, [
  ("Karl von Frisch got a Nobel Prize for working that out. | His student Martin Lindauer noticed that some of the dancers were filthy.", "卡尔·冯·弗里施破解了它，得了诺贝尔奖。 | 他的学生马丁·林道尔却发现，有些跳舞的蜜蜂，浑身是脏的。", .4),
  ("Covered in soot, or brick dust. They hadn't been to any flowers. | It was Munich, just after the war, and they'd been viewing ruins.", "沾着煤灰，或者砖灰。她们根本没去采花。 | 那是战后不久的慕尼黑，她们是去看废墟里的房子。", 1.1)], .2),
 ('rules', .4, [
  ("Soon there are several houses in the running, | and everybody who has found one dances for it. The better the house, the longer the dance.", "很快，就有好几处房子在竞争， | 谁找到了，谁就为它跳舞。房子越好，跳得越久。", .5),
  ("But each time she comes back, she dances a little less. | Nobody goes on about it for ever.", "但每回来一次，她就少跳一会儿。 | 没有谁会没完没了。", .5),
  ("And nobody votes on hearsay. | A bee who likes what she sees goes and looks at the house herself.", "也没有谁道听途说就投票。 | 看中了这支舞的蜜蜂，会自己飞去看房。", .5),
  ("Dance for the wrong house, and a colleague may butt you with her head, and beep.", "要是你为别家跳舞，同事可能会拿头撞你一下，还“嘀”一声。", 1.0)], .2),
 ('debate', .5, [
  ("Here is such a meeting, played by a computer. Five houses. | The first to be found is only the second best. For hours, it leads.", "这是电脑模拟的一场会。五处房子。 | 最先找到的，只是第二好的。它领先了好几个小时。", 4.2),
  ("Then somebody finds a better one.", "后来，有谁找到了更好的。", 5.6),
  ("We held that meeting a thousand times. | The best house won eight hundred and twenty-one of them.", "这样的会，我们开了一千次。 | 最好的房子，赢了八百二十一次。", 1.0)], .2),
 ('quorum', .4, [
  ("They don't count votes. They count heads, at the house. | When twenty or thirty scouts are standing there at the same time, that's enough.", "她们不数票。她们在房子那儿，数脑袋。 | 等二三十只侦察蜂同时站在那里，就够了。", .5),
  ("They fly back and make a noise like a very small racing car. | It means: warm up.", "她们飞回来，发出像小赛车一样的声音。 | 意思是：热身。", 1.0),
  ("Everybody shivers until she's as warm as you are. | And then the ball falls apart, and they're all in the air.", "大家一起发抖，直到身上和你一样暖。 | 然后，这个球一下子散开，所有的蜜蜂都飞了起来。", 1.4)], .2),
 ('fly', .4, [
  ("Hardly any of them know the way. | The scouts shoot through the crowd, over and over, pointing.", "几乎没有几只认得路。 | 侦察蜂一遍又一遍，从蜂群里箭一般穿过，指着方向。", .7),
  ("And the whole meeting arrives.", "整场会，就这样到家了。", 1.4)], .2),
 ('lesson', .4, [
  ("Thomas Seeley watched them do this for decades, | and then ran his own department meetings the same way.", "托马斯·西利看她们开会，看了几十年， | 后来，他主持系里的会，也照这个办法。", .5),
  ("Say how good your idea really is. Then stop talking. | And don't take anybody's word for it. Go and see.", "你的主意有多好，就说多好。说完，就停下。 | 别人的话，不要照单全收。自己去看。", .7),
  ("It works because they all want the same thing. | Somewhere to live.", "这办法管用，是因为她们想要的，是同一样东西。 | 一个可以住的地方。", 1.2),
  ("The queen found out when they got there.", "蜂王，到了才知道。", 1.6)], .2),
 ('credit', .8, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 和 Claude 制作。 | 谢谢观看！", 1.6)], 1.0)]
