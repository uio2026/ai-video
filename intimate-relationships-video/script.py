"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)'}

SHOTS = [
 ('hook', .8, [
  ("A toaster comes with a forty-page manual.", "买一台烤面包机，会附一本四十页的说明书。", 1.0),
  ("The person you'll share your life with | comes with nothing.", "而要与你共度一生的那个人， | 什么也不附。", .9),
  ("No drawings. No spare parts. | No number to call.", "没有图纸，没有备件， | 也没有客服电话。", 1.0),
  ("As it happens, though, | somebody did write one.", "不过， | 还真有人写了一本。", 1.0)], .2),
 ('title', 4.6, [], .2),
 ('book', .4, [
  ("It's a textbook. It's called Intimate Relationships, | and it's by Rowland Miller, a psychologist in Texas.", "这是一本教科书，名叫《亲密关系》， | 作者是得克萨斯州的心理学家罗兰·米勒。", .6),
  ("Sharon Brehm wrote the first edition, in 1985. | Miller joined for the third, and by the ninth his is the only name on it.", "1985年的第一版，是莎伦·布雷姆写的。 | 米勒从第三版开始加入，到了第九版，封面上只剩他一个名字。", .7),
  ("He has also written a whole book about embarrassment. | It must have come in useful.", "他还专门写过一本关于尴尬的书。 | 想必很派得上用场。", .8),
  ("There are fourteen chapters.", "全书十四章。", 3.4),
  ("They won't tell you whom to marry. | They tell you what happened when people were asked, and timed, and filmed, | and asked again years later.", "它不会告诉你该跟谁结婚。 | 它告诉你的是：人们被询问、被计时、被拍摄， | 几年后再被询问一次，结果怎样。", .9)], .2),
 ('tools', .4, [
  ("Before we start, check your tools. | How do you measure love?", "动手之前，先清点工具。 | 爱，要怎么量？", .7),
  ("With questionnaires, diaries and cameras, | and each of them is a little bent.", "用问卷、日记和摄像机， | 每一样都有点歪。", .6),
  ("People don't always know why they do things. | Sometimes they know, and they fib.", "人并不总知道自己为什么那样做。 | 有时候知道，却撒个小谎。", .7),
  ("And you can't toss a coin to decide who gets married. | So this is a book about averages.", "而且，总不能抛硬币决定谁跟谁结婚。 | 所以，这是一本讲平均情况的书。", .7),
  ("It knows a great deal about thousands of couples. | It has never met you.", "它很了解成千上万对伴侣。 | 但它没见过你。", 1.2)], .2),
 ('near', .4, [
  ("Step one. Find the other part.", "第一步：找到另一个零件。", .7),
  ("Romance speaks of destiny. | In 1950, researchers drew a map of the friendships in a housing estate for students.", "浪漫故事总说命中注定。 | 1950年，研究者给一个学生住宅区画了一张友谊地图。", .6),
  ("What counted most wasn't charm. | It was how many doors apart people lived.", "最要紧的不是魅力， | 而是两家隔着几扇门。", .8),
  ("Destiny, quite often, is next door.", "所谓命中注定，往往就住在隔壁。", .9),
  ("And opposites do attract. | In films. | In the studies, partners are more alike than chance would make them, in most of the ways anyone has measured.", "至于性格相反的人互相吸引， | 那是在电影里。 | 在研究里，凡是测量过的方面，伴侣大多比随机配对更相像。", 1.0)], .2),
 ('look', .4, [
  ("Step two. Look closely at the other part. | You won't. You'll look kindly.", "第二步：仔细看看对方。 | 你做不到。你会带着偏爱去看。", .7),
  ("In a well-known study, people described their partners | more generously than the partners described themselves.", "在一项有名的研究里，人们对伴侣的描述， | 比伴侣对自己的描述还要好。", .6),
  ("It's a mistake, and it seems to help.", "这是个误差，而且似乎有好处。", .8),
  ("Then somebody is late, and we need a reason. | If it's me, it was the traffic. | If it's you, it's your character.", "后来有人迟到了，总得找个理由。 | 要是我，那是因为堵车。 | 要是你，那是你这个人的问题。", 1.2)], .2),
 ('talk', .4, [
  ("Step three. Connect the parts by talking.", "第三步：用说话把零件连起来。", .7),
  ("Twenty-four married couples sat back to back, | and tried out sentences that can mean more than one thing.", "二十四对夫妻背对背坐着， | 说一些可以有好几种意思的句子。", .6),
  ("It's a bit cold in here.", "这儿有点冷。", 1.4),
  ("The speakers were sure that their husband or wife would understand them better than a stranger. | They didn't. It came out even.", "说话的人都确信，自己的丈夫或妻子比陌生人更懂自己。 | 并没有。双方打了个平手。", .8),
  ("With strangers, we take care. | With the people we love, we assume.", "对陌生人，我们会小心。 | 对所爱的人，我们想当然。", 1.2)], .2),
 ('scale', .4, [
  ("Step four. Find out what's holding it together. | It isn't only happiness.", "第四步：看看是什么在维系它。 | 不只是幸福。", .7),
  ("Three things go on the scales. How good it is. | What you've already put in. | And what else is out there.", "天平上有三样东西：过得好不好， | 已经投入了多少， | 还有外面有没有别的选择。", .7),
  ("That's why some good things end, | and some bad ones don't.", "所以，有些好的关系会结束， | 有些坏的却没有。", .8),
  ("Miller tested the last one himself. | He showed people pictures of attractive strangers.", "最后一样，米勒亲自做过实验。 | 他给人们看迷人的陌生人的照片。", .5),
  ("The ones who were content at home | had less of an eye for them.", "对伴侣满意的人， | 不太有心思看这些。", .6),
  ("The grass isn't greener | if you haven't noticed that there's a fence.", "没注意到有道篱笆， | 那边的草就不会更绿。", 1.0)], .2),
 ('love', .4, [
  ("Step five. Love. | One theory builds it out of three parts: | closeness, desire, and the decision to stay.", "第五步：爱。 | 有一种理论，用三个零件把它搭起来： | 亲近，欲望，以及留下来的决定。", .7),
  ("Leave some out, and you get something else. | A friendship. | A crush. | A very polite marriage.", "少装几个，就成了别的东西。 | 一段友谊。 | 一场迷恋。 | 一桩客客气气的婚姻。", .9),
  ("Desire usually settles down in time. The other two can go on growing. | And friendship gets a chapter of its own, | because this manual isn't only for couples.", "欲望通常会慢慢平静，另外两样却可以继续生长。 | 友谊还有自己单独的一章， | 因为这本说明书，不只是写给情侣的。", 1.0)], .2),
 ('wobble', .4, [
  ("Step six. It wobbles. | Everybody's does.", "第六步：它晃了。 | 谁家的都会晃。", .8),
  ("People who last also quarrel. What matters is how. | Rolling your eyes, for example, | takes out more screws than shouting.", "能长久的人也吵架，要紧的是怎么吵。 | 比方说，翻白眼， | 比大喊大叫更松螺丝。", .8),
  ("And in the marriages that went well, even in the middle of an argument, | there were about five friendly moments for every unfriendly one.", "而在过得好的婚姻里，哪怕正在争吵， | 每出现一个不友好的瞬间，大约就有五个友好的瞬间。", .9),
  ("So can science tell who'll stay together? | A computer went through forty-three studies and eleven thousand couples.", "那么，科学能算出谁会长久吗？ | 有一台计算机，读完了四十三项研究、一万一千对伴侣的数据。", .5),
  ("It could tell quite well who was happy. | It couldn't tell who was about to become happier, or less happy. | Nobody has that chapter yet.", "谁现在幸福，它看得相当准。 | 谁会变得更幸福，或者更不幸福，它看不出来。 | 这一章，还没有人写出来。", 1.2)], .2),
 ('page', 1.0, [
  ("There's one page without any jokes.", "有一页，不开玩笑。", 1.0),
  ("Some people are hurt by the person who says they love them. | Nearly one woman in three has lived through violence from a partner, or sexual violence. | It happens to men too.", "有些人，正被口口声声说爱他们的人伤害。 | 将近三分之一的女性，遭受过伴侣暴力或性暴力。 | 男性也会遇到。", .9),
  ("That isn't a wobble. And it's never a repair job | for the person who's being hurt.", "这不是“有点晃”。 | 修好它，也绝不是受伤害的人的责任。", .9),
  ("If this page is yours, tell someone you trust, | or call a helpline where you live.", "如果这一页说的是你，请告诉你信任的人， | 或者拨打当地的求助热线。", 1.4)], .4),
 ('apart', .4, [
  ("Some things come apart. There's a chapter for that as well.", "有些东西会散开。这也有专门的一章。", .8),
  ("In one study, students guessed how bad a break-up would feel, | and then some of them had one.", "有一项研究，先让学生猜分手会有多难受， | 后来，其中一些人真的分手了。", .6),
  ("It hurt. But it hurt less than they had feared, | and it was over sooner.", "很疼。但没有他们担心的那么疼， | 也过去得更快。", 1.2)], .2),
 ('upkeep', .4, [
  ("The last step is missing. | That isn't a printing error. Nothing stays assembled by itself.", "最后一步不见了。 | 这不是印刷错误。没有什么东西，装好就能一直不散。", .8),
  ("What helps is small. Say thank you, | and mean it.", "有用的都是小事。说声谢谢， | 而且是真心的。", .7),
  ("Do something new together. In one experiment, couples were tied together at the wrist and the ankle, | and sent over an obstacle course. | They liked each other better afterwards.", "一起做点新鲜事。在一个实验里，伴侣的手腕和脚踝被绑在一起， | 去爬一段障碍赛道。 | 爬完之后，他们更喜欢对方了。", .8),
  ("And when somebody comes home with good news, | put down the phone, and ask.", "还有，当谁带着好消息回到家， | 请放下手机，问一问。", 1.2)], .2),
 ('screw', .4, [
  ("Which leaves us with this. | There's always one left over.", "最后，还剩下这个。 | 每次都会多出一颗。", 1.2),
  ("It isn't a mistake. | You keep it in the kitchen drawer, for years, | for the evening when something begins to wobble.", "这不是装错了。 | 你把它收在厨房抽屉里，一放好多年， | 等到哪天晚上，有什么东西开始晃了。", .9),
  ("And then one of you has to say it.", "这时候，你们当中得有一个人开口。", .9),
  ("Have you seen the screwdriver?", "你看见螺丝刀了吗？", 3.2)], .3),
 ('credit', .5, [
  ("That was the leaflet. The manual has fourteen chapters. | This video was created by Uio and Claude. | Thanks for watching!", "这只是一张传单。说明书有整整十四章。 | 本视频由 Uio 与 Claude 共同制作。 | 感谢观看！", 2.6)], .2),
]

if __name__ == '__main__':
    for sid, _, lines, _ in SHOTS:
        for en, zh, _ in lines: assert en.count('|') == zh.count('|'), (sid, en)
    print(sum(len(en.replace('|', '').split()) for _, _, L, _ in SHOTS for en, _, _ in L), 'words')
