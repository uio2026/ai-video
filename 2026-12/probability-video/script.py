"""The narration: English, Chinese, and where each caption breaks. The host of the show tells it.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
The results of the games come from games.py.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Savant': '[Savant](/səvˈɑnt/)', 'vos': '[vos](/vˈɑs/)'}

SHOTS = [
 ('hook', 2.6, [
  ("Good evening! | And welcome to the only show on television where everybody is wrong.", "晚上好！ | 欢迎收看电视上唯一一个，人人都会答错的节目。", .8)], .2),
 ('title', 4.6, [], .2),
 ('doors', .4, [
  ("Three doors. Behind one of them, a brand-new car. | Behind the other two: goats.", "三扇门。其中一扇后面，是一辆崭新的汽车。 | 另外两扇后面：山羊。", .7),
  ("Our contestant takes door one. | I know where the car is. So I open door three, and there's a goat.", "我们的选手，选了一号门。 | 车在哪儿，我知道。所以我打开三号门，是只山羊。", 1.0),
  ("And now I ask her: | would you like to switch to door two?", "现在，我问她： | 要不要换成二号门？", 1.8),
  ("Most people say it makes no difference. | Two doors left, so it's fifty-fifty.", "大多数人说，换不换都一样。 | 剩下两扇门，一半对一半。", .5),
  ("Switch.", "换。", .9)], .2),
 ('letters', .3, [
  ("In 1990, Marilyn vos Savant gave that answer in a magazine. | Ten thousand people wrote in to tell her she was wrong.", "1990年，玛丽莲·沃斯·莎凡特在杂志上给出了这个答案。 | 一万个人写信告诉她，她错了。", .4),
  ("Nearly a thousand of them had a PhD. | She was right.", "其中将近一千人，是博士。 | 她是对的。", 1.0)], .2),
 ('thousand', .3, [
  ("Don't argue. Play it, a thousand times. | The ones who stayed won three hundred and nineteen cars. | The ones who switched won six hundred and eighty-one.", "别争了。玩一千次看看。 | 不换的，赢了三百一十九辆车。 | 换了的，赢了六百八十一辆。", .7),
  ("When she chose, her door had one chance in three. | The other two had two, between them.", "她选的时候，她那扇门有三分之一的机会。 | 另外两扇加起来，有三分之二。", .5),
  ("Then I opened one of those for her. | And I would never open the one with the car. So its chance moved in next door.", "然后，我替她打开了其中一扇。 | 我绝不会打开有车的那扇。所以，它的机会就搬到了隔壁。", .8),
  ("She stayed. She won a goat.", "她没换。她赢了一只山羊。", 1.8)], .2),
 ('party', .4, [
  ("Round two! Twenty-three people at a party. | What are the chances that two of them share a birthday?", "第二轮！二十三个人的聚会。 | 其中有两个人同一天生日，机会有多大？", .9),
  ("You're thinking: small. | That's because you're thinking about your own birthday.", "你在想：很小。 | 那是因为，你想的是你自己的生日。", .6),
  ("Don't count people. Count pairs. | Twenty-three people make two hundred and fifty-three pairs.", "别数人，要数对。 | 二十三个人，能配成二百五十三对。", .8),
  ("We gave that party a thousand times. | Five hundred and twenty-two of them needed only one cake.", "这样的聚会，我们办了一千次。 | 其中五百二十二次，两个人可以合吃一个蛋糕。", 1.5)], .2),
 ('test', .4, [
  ("Round three. One person in a thousand has a certain disease. | There's a test, and it's right ninety-nine times out of a hundred.", "第三轮。一千个人里，有一个得了某种病。 | 有一种化验，一百次里，九十九次是准的。", .6),
  ("Yours is positive. | How worried should you be?", "你的结果是阳性。 | 你该有多担心？", 1.2),
  ("Most people say ninety-nine percent. | So do a good many doctors.", "大多数人说，百分之九十九。 | 不少医生也这么说。", .6),
  ("Forget percentages. Count people. | Out of a thousand, one is ill, and the test finds them.", "忘掉百分比，数人头。 | 一千个人里，一个有病，化验查出来了。", .5),
  ("But it's also wrong about one healthy person in a hundred. | That makes ten.", "可是，每一百个健康人，它也会弄错一个。 | 那就是十个。", .6),
  ("Eleven people with bad news, and one of them is ill. | So take a deep breath, and take a second test.", "十一个人收到了坏消息，其中一个真的有病。 | 所以，深呼吸，再验一次。", 1.0)], .2),
 ('wheel', .4, [
  ("And the final. It has come up black | ten times in a row. So now it must be red. Mustn't it?", "最后一轮。已经连着十次， | 开出黑色了。那这回该是红色了吧，对不对？", 1.0),
  ("In August 1913, in Monte Carlo, it went on. | Twenty-six times. All that time, people were putting more on red.", "1913年8月，在蒙特卡洛，它一直黑了下去。 | 连着二十六次。人们一直在红色上加注。", .7),
  ("The wheel didn't owe them anything. | It didn't even know that they were there.", "轮盘并不欠他们什么。 | 它甚至不知道，他们在那儿。", 1.2)], .2),
 ('end', .4, [
  ("So remember what the host knows. Count pairs. Count people. | And never expect a wheel to feel sorry for you.", "所以记住：主持人知道什么。数对子。数人头。 | 还有，别指望轮盘会可怜你。", .8),
  ("That's all we have time for. | Nobody won anything tonight.", "今天的时间到了。 | 今晚，谁也没赢。", 1.1),
  ("Except the goat.", "除了那只山羊。", 2.4)], .2),
 ('credit', .8, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 和 Claude 制作。 | 谢谢观看！", 1.6)], 1.2)]
