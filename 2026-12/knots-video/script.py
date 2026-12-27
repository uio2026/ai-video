"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
import os
NAME, TITLE = 'Left-Over-Right', 'Left Over Right · 左压右'
WORKERS, CRF = int(os.environ.get('WORKERS', 2)), 18
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'rope': ['rope.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'2017': 'twenty seventeen', '2020': 'twenty twenty', 'Uio': 'Yoo-ee-oh', 'MIT': 'M I T', 'bowline': 'bo-lin'}
VOICE = ("A woman of about forty with a clear, warm, lively voice and natural standard English. She teaches sailing to beginners: practical, friendly, quick to smile, plain-spoken, with a dry sense of humour. Relaxed and close, like talking to one person at a kitchen table. Never like an advertisement.",
         "Right, give me the end of that rope. No, the other end. It doesn't matter if it goes wrong, that's what the second try is for.", 195)
EXTRA = {}
def n(en, zh, pause=.5, **o): return en, zh, pause, o
SHOTS = [
 ('cold', 4.2, [
  n("You tied this. You've been tying it since you were about six.", "这是你系的。你从六岁左右起，就一直这么系。", 1.0),
  n("And then you went for a walk.", "然后，你出门走了走。", 2.4),
  n("It isn't the lace, and it isn't the shoe. | It's one crossing.", "不怪鞋带，也不怪鞋。 | 问题出在一个交叉上。", .9)], .2),
 ('title', 3.4, [
  n("There are two ways to do it. Many of us were taught the wrong one, | by somebody we trusted.", "这一步有两种做法。我们很多人学到的是错的那种， | 而且，是我们信得过的人教的。", .8)], .2),
 ('look', .6, [
  n("So look down at your shoes. Go on. I'll wait.", "好，低头看看你的鞋。看吧，我等你。", 2.0),
  n("If the bow lies across the shoe, from side to side, lovely. | You've got a good knot, and you can feel superior for the rest of the film.", "如果蝴蝶结是横的，从这边到那边，很好。 | 你系的是个好结，这部片子剩下的时间，你可以尽管得意。", .7),
  n("If it has turned, so that one loop points at your toes and the other at your ankle, | that's a granny knot. And it's going to come undone.", "如果它转了过来，一个圈指着脚尖，另一个指着脚踝， | 那就是“奶奶结”。它迟早会松开。", .9)], .2),
 ('fix', .6, [
  n("The repair takes one second. Don't touch the bow. Change the beginning.", "修好它只要一秒钟。蝴蝶结别动，改开头。", .6),
  n("If you normally start left over right, start right over left. | If you start right over left, do it left over right.", "平时开头是左压右的，就改成右压左。 | 平时是右压左的，就改成左压右。", .8),
  n("Then tie the bow you've always tied. | The beginning will feel wrong for about a week. That's how you know.", "然后，照老样子系蝴蝶结。 | 开头那一下，大概会别扭一个星期。别扭，就对了。", 1.0)], .3),
 ('two', .8, [
  n("Here's why it works. Under the loops, a bow is only two half knots, one on top of the other.", "为什么管用呢？去掉两个圈，蝴蝶结不过是两个半结，一个叠着一个。", .5),
  n("Tie the same half knot twice, and you have a granny. | Tie one, and then its mirror image, and you have a reef knot.", "同样的半结打两次，就是奶奶结。 | 打一个，再打一个它的镜像，就是平结。", .7),
  n("They differ in a single crossing. Now pull.", "它们只差一个交叉。现在，拉紧。", 2.2),
  n("The reef knot lies flat, with its ends beside the rope. | The granny twists, and sticks its ends out sideways.", "平结平平整整，绳头贴着绳子。 | 奶奶结会扭起来，绳头朝两边支棱着。", .8),
  n("Every half knot puts a little turn into the rope. Two equal turns roll the same way, and the knot rolls with them. | Two opposite turns block each other.", "每打一个半结，绳子就被拧一下。两次拧得一样，就往同一边滚，整个结也跟着滚。 | 两次拧得相反，就互相卡住。", .7),
  n("Mathematicians worked that out in 2020, with fibres that change colour when they're squeezed. | An Egyptian had already worn one on his belt, more than four thousand years ago.", "数学家在2020年弄清了这件事，用的是一受力就变色的纤维。 | 而四千多年前，就有个埃及人，腰带上打着平结。", 1.0)], .3),
 ('walk', .6, [
  n("Then there's the walking. Each time your foot lands, the knot opens a little. | Each time your leg swings, the loose ends are whipped forward, and they pull.", "还有走路这回事。脚每落地一次，结就松开一点。 | 腿每摆一次，绳头就被甩出去，往外扯。", .6),
  n("Engineers in Berkeley filmed it in slow motion. For a long time, nothing happens at all. | Then a little slips, and that makes the ends longer, and longer ends pull harder. | Two strides later, it's over.", "伯克利的工程师用慢镜头拍过。很长时间里，什么事也没有。 | 然后滑了一点点，绳头变长，长了就甩得更狠。 | 再走两步，就全完了。", 1.4)], .3),
 ('grip', .8, [
  n("But why does any knot hold? Nobody has glued anything. | Rope lies on rope, and gets squeezed. That's all.", "可是，结到底为什么能系住？谁也没涂胶水。 | 绳子压着绳子，越压越紧。就这么简单。", .7),
  n("Wind a rope round a post, and every turn multiplies your grip. | After one turn, you can hold about six times your pull. After two, more than forty. | After three, nearly three hundred.", "把绳子绕在柱子上，每多一圈，你的力气就翻上几倍。 | 绕一圈，能拉住大约六倍的力。两圈，四十多倍。 | 三圈，将近三百倍。", .7),
  n("So with one finger, and three turns, you can hold a horse. | A knot is a rope that uses itself as the post.", "所以，一根手指，加三圈绳子，就能拉住一匹马。 | 而绳结，就是拿自己当柱子的绳子。", 1.0)], .3),
 ('bowline', .8, [
  n("Which brings us to the best knot there is. It's called the bowline. | It makes a loop that won't slip, it can hold a boat, and you can open it with your thumb.", "这就要说到最好的那个结了。它叫“称人结”。 | 它打出来的圈不会滑，拴得住一条船，解开却只要一根拇指。", .7),
  n("Make a small loop. That's a rabbit hole. The rope behind it is a tree. | The rabbit comes up out of the hole, runs round behind the tree, and goes back down the hole.", "先绕一个小圈，这是兔子洞。后面那根绳子，是一棵树。 | 兔子从洞里钻出来，绕到树后面，又钻回洞里去。", .8),
  n("Every sailor in the world knows that rabbit. | Nobody has ever asked what it saw.", "全世界的水手都认识这只兔子。 | 却从来没人问过，它到底看见了什么。", .9),
  n("Pull, and the harder you pull, the harder it bites. | When you're done, push the collar back, and it falls open.", "拉吧，你拉得越狠，它咬得越紧。 | 用完了，把那道领子往后一推，它就松了。", .7),
  n("It's for boats and parcels and tarpaulins. If your life hangs on a rope, learn from a teacher, and not from a film.", "它适合拴船、捆包裹、绑油布。要是你的命悬在绳子上，请跟老师学，别跟片子学。", 1.0)], .3),
 ('truck', .8, [
  n("And one for when it has to be tight. A tent, a trailer, a mattress on the roof of a small car.", "还有一个结，专门对付必须绷紧的场合。帐篷，拖车，小汽车顶上的床垫。", .6),
  n("Make a loop in the middle of the rope. Take the end round the hook, | back up through the loop, and pull down.", "在绳子中间打一个圈。绳头绕过钩子， | 往回穿过那个圈，再往下拉。", .8),
  n("Count the ropes that pull on that loop. You've built a pulley, without a wheel. | On paper, it pulls three times as hard as you do.", "数一数，有几股绳子在拉那个圈。你造了一个没有轮子的滑轮。 | 按理论，它的拉力是你的三倍。", .5),
  n("In real life the rope rubs, and you get a good deal less. | It's still better than swearing.", "实际上绳子有摩擦，会打不少折扣。 | 但总比骂人管用。", 1.0)], .3),
 ('care', .6, [
  n("One warning. The reef knot is for shoes, and parcels, and bandages. | Don't use it to join two ropes together. It can roll over, and let go, and people have died of that.", "有一点要当心。平结适合鞋带、包裹和绷带。 | 千万别拿它来接两根绳子。它会翻过去，然后松脱，已经有人因此丧命。", 1.2)], .3),
 ('end', .8, [
  n("So. The beginning, the other way round. | The bow, the way you've always done it.", "好了。开头，反过来。 | 蝴蝶结，照老样子。", 1.6),
  n("And it lies straight.", "看，它平了。", 1.3),
  n("Somebody once knelt down in front of you, and showed you how to do this. | It was one crossing out. The kneeling down was right.", "从前有个人，蹲在你面前，教会了你系鞋带。 | 错了一个交叉。但蹲下来这件事，没有错。", 1.8),
  n("This video was created by Uio and Claude Code. | Thanks for watching. Mind your step.", "本片由 Uio 和 Claude Code 制作。 | 感谢观看。走路当心。", .6)], 3.6),
]
