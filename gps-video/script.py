"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'microseconds': '[microseconds](/mˈIkɹəsˌɛkəndz/)'}

SHOTS = [
 ('hook', 1.4, [
  ("Your pizza is four minutes away. | Your phone knows that, because it has asked Einstein. Twice.", "你的披萨，还有四分钟就到。 | 手机能知道，是因为它问过爱因斯坦。问了两次。", .9)], .2),
 ('title', 4.4, [], .2),
 ('clocks', .4, [
  ("Twenty thousand kilometres up, about thirty satellites go round the Earth. | Each of them carries a very good clock, and all it does is shout the time.", "两万公里的高空，有三十来颗卫星绕着地球转。 | 每颗都带着一只极准的钟，而它们做的，就是大声报时。", .6),
  ("When your phone hears it, the time is already old. | Light goes thirty centimetres in a billionth of a second. So, late means far.", "等手机听见，这个时间已经旧了。 | 光走三十厘米，要十亿分之一秒。所以，晚了，就是远了。", .8)], .2),
 ('spheres', .4, [
  ("One clock says: you are somewhere on this sphere. | Two clocks, and you're on a circle.", "一只钟说：你在这个球面上的某处。 | 两只钟，你就在一个圆上。", .6),
  ("Three clocks leave you two places to be, | and one of them is out in space. Nobody delivers there.", "三只钟，只剩下两个位置， | 其中一个在太空里。那儿不送外卖。", .7),
  ("The fourth one is there because of the clock in your phone, | which is rubbish.", "还要第四只，是因为你手机里的钟， | 实在太差了。", 1.0)], .2),
 ('slow', .4, [
  ("Now for Einstein. In 1905, he worked out | that a moving clock runs slow.", "该爱因斯坦了。1905年，他算出： | 运动的钟，走得慢。", .6),
  ("The satellites do fourteen thousand kilometres an hour. | So every day, they lose seven microseconds.", "卫星每小时跑一万四千公里。 | 所以每天，它们会慢七微秒。", .9)], .2),
 ('fast', .4, [
  ("Ten years later, he noticed something else. | Gravity slows a clock as well. So a clock that's higher up runs fast.", "十年以后，他又发现了一件事。 | 引力也会让钟变慢。所以，放得越高，钟走得越快。", .6),
  ("Up there, gravity is weak. | Every day, they gain forty-five.", "在上面，引力很弱。 | 每天，它们会快四十五微秒。", .9)], .2),
 ('sum', .4, [
  ("Forty-five, minus seven, is thirty-eight. | Thirty-eight millionths of a second a day. You wouldn't miss it.", "四十五减七，等于三十八。 | 一天，百万分之三十八秒。丢了你也不会发觉。", .7),
  ("But light doesn't hang about. In that time, it goes eleven kilometres. | So after one day, your pizza is eleven kilometres out. After a week, it's in the sea.", "可是光不等人。这点时间，它能走十一公里。 | 所以过一天，你的披萨就差出十一公里。过一个星期，它已经在海里了。", 1.1)], .2),
 ('wrong', .4, [
  ("So they build the clocks wrong. | They should tick at ten point two three megahertz.", "所以，他们故意把钟造错。 | 本来，它该走十点二三兆赫。", .4),
  ("On the ground, they're set to ten point two two nine, | nine nine nine nine nine, five four three.", "在地面上，却调成十点二二九， | 九九九九九，五四三。", .6),
  ("Then they go up, and they're right.", "等它们上了天，就准了。", 1.0)], .2),
 ('switch', .4, [
  ("In 1977, not every engineer believed it. | So the first of these clocks was launched with a switch: Einstein, or no Einstein.", "1977年，不是每个工程师都信。 | 所以，第一只这样的钟，是带着开关上天的：要爱因斯坦，还是不要。", .6),
  ("They let it run for twenty days without him. | It gained thirty-eight microseconds a day.", "他们先不要他，让它走了二十天。 | 每天，快三十八微秒。", .5),
  ("They switched him on.", "他们把他打开了。", 1.3)], .2),
 ('head', .4, [
  ("It isn't only up there. In 2010, somebody lifted a clock | by about a foot, and it ran faster.", "不光是天上。2010年，有人把一只钟抬高了 | 三十三厘米，它就走快了。", .6),
  ("Your head is older than your feet. | If you'd like to stay young, live in the cellar, and keep running.", "你的头，比你的脚老。 | 想保持年轻，就住在地下室，而且一直跑。", 1.1)], .2),
 ('end', .5, [
  ("So there's no such thing as the time. | There's your time, and everybody else's, and a good deal of arithmetic.", "所以，并没有唯一的时间。 | 只有你的时间，别人的时间，和一大堆算术。", .8),
  ("And there's the door.", "哦，门铃响了。", 1.0),
  ("It came by scooter. So by its own clock, | it's a little fresher than you think.", "它是骑车送来的。所以按它自己的钟， | 它比你以为的，还要新鲜一点点。", 1.8)], .2),
 ('credit', .8, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 和 Claude 制作。 | 谢谢观看！", 1.6)], 1.2)]
