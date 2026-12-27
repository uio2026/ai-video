"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Hubel': '[Hubel](/hjˈubəl/)', 'Wiesel': '[Wiesel](/vˈizəl/)', 'L.M.': 'L M', 'raed tihs': 'read this'}

SHOTS = [
 ('hook', 1.8, [
  ("Your brain has never seen light.", "你的大脑，从来没有见过光。", 1.1),
  ("It sits in the dark, in a box made of bone. | There's no window.", "它坐在黑暗里，在一个骨头做的盒子里。 | 没有窗。", 1.0),
  ("All it ever gets | is ticks.", "它能收到的， | 只有滴答声。", 2.0),
  ("And yet, here you are, | watching a film.", "可是，你现在， | 正在看电影。", 1.2)], .2),
 ('title', 5.2, [], .2),
 ('office', .5, [
  ("Think of a detective in a sealed office. | No door, no window, and a great many pipes.", "想象一个侦探，坐在封死的办公室里。 | 没有门，没有窗，只有很多管子。", .7),
  ("Every pipe ticks. | From that, the detective has to say what's going on outside.", "每根管子都在滴答响。 | 侦探得凭这个，说出外面发生了什么。", .8),
  ("\"There's a dog. It's brown. | It likes me.\"", "“有一条狗，棕色的。 | 它喜欢我。”", 1.0),
  ("The detective has never met a dog. | The detective is always certain.", "这位侦探从没见过狗。 | 这位侦探永远很有把握。", 1.2)], .2),
 ('eye', .4, [
  ("The ticks come from the eyes. | Light goes in. What comes out is pulses, all the same size, | down about a million fibres each.", "滴答声来自眼睛。 | 进去的是光，出来的是脉冲，个个一样大， | 每只眼睛大约有一百万根纤维。", .8),
  ("There is no picture in the nerve. | There's nobody inside, looking at a screen.", "神经里没有图像。 | 脑子里也没有谁在看屏幕。", .9),
  ("So the brain does what a detective does. | It takes the clues, and makes a guess.", "所以大脑做的，跟侦探一样： | 拿起线索，猜。", 1.0)], .2),
 ('edge', .4, [
  ("In the late nineteen fifties, David Hubel and Torsten Wiesel were listening to one single cell | in the brain of a cat. | They showed the cat dots. The cell didn't care.", "二十世纪五十年代末，大卫·休伯尔和托斯滕·威塞尔在听猫脑里的一个细胞， | 就一个。 | 他们给猫看圆点，细胞没有反应。", .7),
  ("Then the glass slide got pushed into the projector, | and the cell went off like a machine gun.", "后来，他们把玻璃片推进投影仪， | 细胞突然像机关枪一样响起来。", 1.0),
  ("It didn't want the dot. | It wanted the edge of the glass, tilted just so.", "它要的不是圆点。 | 它要的是玻璃片的边，还得斜得刚刚好。", .8),
  ("So that's how a case begins: | one witness for each little line.", "案子就是这样开始的： | 每一小段线条，都有一个证人。", 1.0)], .2),
 ('hole', .5, [
  ("Now let's catch your detective at it.", "现在，来抓你自己的侦探一个现行。", .7),
  ("Close your left eye. Look at the cross, with your right. | Keep looking at the cross, | and move slowly towards the screen, or away.", "闭上左眼，用右眼看十字。 | 一直看着十字， | 慢慢靠近屏幕，或者远离。", 5.5),
  ("At some distance, the suspect disappears.", "在某个距离上，嫌疑人不见了。", 3.4),
  ("Each eye has a hole in it, where the nerve goes out. | It's big enough to swallow nine full moons.", "每只眼睛里都有一个洞，神经从那儿出去。 | 它大得能吞下九个满月。", .9),
  ("You've had it all your life. | Did anybody tell you? | The detective knew. The detective papered it over.", "你一辈子都带着它。 | 有人告诉过你吗？ | 侦探早就知道，侦探用墙纸把它糊上了。", 1.2)], .2),
 ('shadow', .5, [
  ("Exhibit two. | Two grey squares, A and B.", "二号证物： | 两个灰色方块，A 和 B。", .8),
  ("Which one is darker?", "哪一个更暗？", 2.6),
  ("Neither.", "一样。", 2.6),
  ("Your eye reported the same grey twice. | Your brain said, but that one is lying in a shadow, so it must be paler. | And it changed what you saw.", "你的眼睛，两次报告的是同一种灰。 | 你的大脑说：可那一块在阴影里，所以它本来应该更浅。 | 于是，它改了你看到的东西。", .8),
  ("It isn't a mistake. | It's very good work, on the wrong case.", "这不是出错。 | 这活儿干得很漂亮，只是用错了案子。", 1.1)], .2),
 ('motion', .5, [
  ("Exhibit three. | Look at the lamp in the middle. | What are the two dots doing?", "三号证物： | 看着中间的灯。 | 那两个点在做什么？", 3.4),
  ("Nothing. | They've never moved. They only change their brightness, and their edges.", "什么也没做。 | 它们从没动过，只是在改变明暗和边缘。", 1.0),
  ("Movement is something the brain adds. | A woman known as L.M. lost it, when part of her brain was damaged. | She could see a cup of tea. She couldn't see it filling.", "运动，是大脑加上去的。 | 有位女士，人们叫她 L.M.，大脑受损以后失去了它。 | 她看得见茶杯，却看不见茶水在上涨。", 1.2)], .2),
 ('guess', .4, [
  ("So how does the detective work so fast? | By not waiting for the ticks.", "那侦探为什么这么快？ | 因为它不等滴答声。", .8),
  ("Many scientists think the brain guesses first, | and uses the senses to find out how wrong it was.", "许多科学家认为，大脑是先猜， | 再用感官去查，自己错了多少。", .8),
  ("That's how you can raed tihs, | and why you jumped at the coat on the door.", "所以，字序乱颠你也懂， | 也所以，你会被门后挂着的大衣吓一跳。", 1.2)], .2),
 ('file', .4, [
  ("And the old files? | You'd think a memory was a photograph. | It's more like a report, and it may be typed again each time you ask for it.", "那么旧档案呢？ | 你会以为，记忆是一张照片。 | 它更像一份报告，你每调阅一次，它就可能重打一遍。", .8),
  ("With small corrections.", "顺手改几个字。", 1.2)], .2),
 ('colour', .5, [
  ("One last test, and it's the best one. | Look at the dot. Only at the dot, and keep still.", "最后一个实验，也是最好的一个。 | 看着这个点，只看这个点，别动。", 1.0),
  ("The colours are wrong. Never mind. | Keep looking at the dot.", "颜色不对，别管它。 | 继续看着这个点。", 1.0),
  ("The cells in your eyes are getting tired. | They're still reporting, but not as loudly. | Your brain hasn't been told.", "你眼睛里的细胞，正在变累。 | 它们还在报告，只是声音小了。 | 没有人通知你的大脑。", 1.2),
  ("Five more seconds. | Stay on the dot.", "再坚持五秒。 | 看着点。", 5.0),
  ("Now.", "现在。", 5.6),
  ("That's a black-and-white picture.", "这是一张黑白照片。", 2.4),
  ("If you saw a blue sky, | you were the one who painted it. | If you didn't, look away, and try again.", "如果你看见了蓝天， | 那是你自己画上去的。 | 如果没看见，移开目光，再试一次。", 1.4)], .3),
 ('inside', .5, [
  ("So is it all made up? No. | The guesses are checked against the world, all day long. | The bad ones walk into the furniture.", "那么，一切都是编的吗？不是。 | 这些猜测，整天都在跟世界对质。 | 错得离谱的，会撞上家具。", .9),
  ("But why it feels like anything at all, | to be the one in that dark room, | nobody knows.", "可是，为什么待在那间黑屋子里， | 会“有感觉”， | 没有人知道。", 1.1),
  ("That case is still open.", "这个案子，还没有结。", 1.4)], .2),
 ('end', .4, [
  ("The detective has a theory.", "侦探有一个推测。", 1.2),
  ("The detective is certain.", "侦探很有把握。", 2.2)], .2),
 ('credit', 1.0, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 与 Claude 制作。 | 感谢观看！", 1.4)], 4.6),
]
