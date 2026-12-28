"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it. The plate in this film is yours: the narrator broke it.
"""
import os
NAME, TITLE = 'Sorry-But', 'Sorry, But · 对不起，但是'
WORKERS, CRF = int(os.environ.get('WORKERS', 2)), 18
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'plate': ['plate.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': 'Yoo-ee-oh', 'Karina Schumann': 'Kareena Shoe-mun', 'Schumann': 'Shoe-mun', 'Karina': 'Kareena'}
VOICE = ("A man of about thirty-eight with a light, warm, boyish tenor voice and natural standard English. Charming, quick with an excuse, a little guilty, and honest underneath. Relaxed and close, as if he were talking to a friend across a kitchen table. Dry, natural, with small hesitations. Never like an advertisement, never theatrical.",
         "Right. Before you come in here, there's something that I should probably mention. It's not a big thing. Well. It was one thing, this morning, and now it's several.", 138)
EXTRA = {}
def n(en, zh, pause=.55, **o): return en, zh, pause, o
# the six parts of an apology, in the order in which the film puts them in; plate.py makes the third the largest and the last the smallest
PARTS = ['regret', 'what happened', 'my fault', 'not again', 'putting it right', 'forgive me?']
SHOTS = [
 ('cold', 9.6, [
  n("It was like that when I got here.", "我来的时候，它就已经这样了。", 3.2),
  n("Also, there's a cat.", "再说，家里还有只猫。", 2.4),
  n("All right. It was your plate, the one with the blue rim. | And I'm the one who has to say something.", "好吧。那是你的盘子，带蓝边的那只。 | 该说点什么的人，是我。", 1.1)], .2),
 ('title', 1.2, [
  n("I'm sorry.", "对不起。", 1.8),
  n("But plates do break. | That's more or less what they're for.", "但是，盘子嘛，总是会碎的。 | 它们差不多就是干这个的。", 2.7)], .2),
 ('mat', .5, [
  n("I tried five ways of mending it. | The first was to say nothing. Let's not make a thing of it.", "我试过五种补救的办法。 | 第一种，什么也不说。小事一桩，别放在心上。", 0.61),
  n("I thought it was hardly noticeable.", "我觉得，几乎看不出来。", 2.3)], .2),
 ('tape', .5, [
  n("The second. I'm sorry if you feel that way.", "第二种。“如果让你不舒服了，那我道歉。”", 3.2),
  n("That's an apology for your feelings. | It doesn't mention the plate.", "这是在替你的感受道歉。 | 盘子的事，只字未提。", 1.1)], .2),
 ('new', .4, [
  n("The third. Here, have this one. Happy now?", "第三种。“喏，赔你一个。这下行了吧？”", 2),
  n("It's a perfectly good plate. | It just isn't the one that we were talking about.", "盘子倒是个好盘子。 | 只不过，我们说的不是这一只。", 1.1)], .2),
 ('glue', .4, [
  n("The fourth. I feel terrible. | You have no idea how terrible I feel. I haven't slept.", "第四种。“我难受极了。 | 你根本不知道我有多难受。我一夜没合眼。”", 0.98),
  n("There was glue on everything except the plate. | And in the end, you were comforting me.", "到处都是胶水，就盘子上没有。 | 到头来，反倒是你在安慰我。", 1.3)], .2),
 ('but', .5, [
  n("The fifth one nearly works. | I'm sorry. I broke your plate. It was my fault.", "第五种，差一点就成了。 | “对不起。我打碎了你的盘子。是我的错。", 1.6),
  n("But you did leave it very near the edge.", "但是，谁让你把它放得那么靠边呢。”", 3.6),
  n("Everything that I'd said before the but | came off again.", "“但是”前面说的那些， | 全都白说了。", 1.6)], .3),
 ('why', 1.0, [
  n("Why is it so hard? It's a short word. | I can say it in four languages.", "为什么这么难？就这么短一个词。 | 我能用四种语言说出来。", 0.98),
  n("A psychologist, Karina Schumann, went through the research, | and found three things that get in the way.", "心理学家卡琳娜·舒曼梳理了相关研究， | 发现有三样东西挡在中间。", 0.85),
  n("We don't see what it cost the other person.", "我们看不见，对方为此失去了什么。", 1.1),
  n("We're afraid of what it says about us.", "我们害怕，这会说明自己是个什么样的人。", 1.1),
  n("And we think that it won't help.", "我们还觉得，说了也没用。", 1.2),
  n("We also get the price wrong. In experiments, people expected | that saying sorry would feel worse than it then did.", "代价，我们也估错了。实验里，人们以为 | 道歉会很难受，真说出口，却没有那么难受。", 1.2)], .4),
 ('six', .8, [
  n("So. Once more, and properly.", "那好。重来一次，好好说。", 1.1),
  n("The plate broke into six pieces. | And researchers who compared apologies found six parts. That's handy.", "盘子碎成了六块。 | 而比较过各种道歉的研究者，正好找出六个部分。真巧。", 1.2)], .1),
 ('regret', .4, [
  n("The first one is: I'm sorry. | That's the whole sentence.", "第一块：对不起。 | 这一句，到此为止。", 2.2)], .1),
 ('truth', .3, [
  n("The second is what happened.", "第二块：说清楚发生了什么。", 1.2),
  n("I carried everything at once, because I didn't want to walk twice. | I put your plate down on the edge. And I caught it with my elbow.", "我想一趟就把东西全端走，懒得跑两回。 | 我把你的盘子搁在桌边，然后，胳膊肘碰到了它。", 6.2),
  n("I heard it. I knew straight away.", "我听见了。当时我就知道。", 2.1)], .2),
 ('fault', .4, [
  n("The third is the biggest. It was my fault.", "第三块最大：是我的错。", 1.5),
  n("Not the edge. Not the plate. Not the cat. | In that study, nothing counted for more.", "不怪桌边，不怪盘子，也不怪猫。 | 在那项研究里，这一条分量最重。", 1.5)], .1),
 ('again', .3, [
  n("The fourth: it won't happen again. | I walk twice now.", "第四块：不会再有下次了。 | 现在，我都走两趟。", 1.7)], .1),
 ('repair', .3, [
  n("The fifth: let me put it right. That came second in the study. | I can mend it, or I can look for another like it. You choose.", "第五块：让我来弥补。在那项研究里，这一条排第二。 | 我可以把它补好，也可以去找一只一样的。由你来定。", 2)], .1),
 ('forgive', .4, [
  n("And the last piece is the smallest. | Will you forgive me?", "最后一块，也是最小的： | 你能原谅我吗？", 2),
  n("It's the one that you can leave out, the researchers say. And look, it holds. | So I'll put it here. That piece is yours.", "研究者说，这一块可以不放。你看，没有它，盘子也立得住。 | 那我就把它放在这儿。这一块，归你。", 2.4)], .2),
 ('cannot', .7, [
  n("There are things that this can't do. | The cracks stay.", "也有些事，道歉做不到。 | 裂纹会留下来。", 1.3),
  n("The people in that study only read apologies, in made-up stories. A face may change things. | And so may a country. In Japan, sorry is often less about my guilt than about your trouble.", "那项研究里的人，只是在读编出来的故事里的道歉。当面说，也许不一样。 | 换个国家，也许又不一样。在日本，说抱歉往往不是认错，而是在说：让你受累了。", 1.2),
  n("Nobody has to forgive because it was said well. | And if somebody keeps breaking things, and keeps saying sorry, | you may keep your plates somewhere else.", "没有谁因为对方话说得漂亮，就必须原谅。 | 如果有人总在打碎东西，又总在说对不起， | 你可以把盘子收到别处去。", 2.2)], .3),
 ('yours', .6, [
  n("Now you. There's probably somebody.", "轮到你了。你心里，大概有那么一个人。", 1.8),
  n("I'm sorry that I...", "对不起，我不该……", 4),
  n("And it was my fault.", "是我的错。", 2),
  n("Then stop. | The next word would be but.", "说到这里，就停。 | 再往下说，就是“但是”了。", 2.1)], .2),
 ('end', 3.6, [
  n("It isn't what it was. | But it holds.", "它跟从前不一样了。 | 不过，还能用。", 5.2),
  n("That was the cat.", "是猫干的。", 4.2),
  n("No. That was me. | I'm sorry.", "不。是我干的。 | 对不起。", 2.4),
  n("This video was created by Uio and Claude Code. Thanks for watching.", "本片由 Uio 和 Claude Code 制作。感谢观看。", 0.73)], 3.0),
]
