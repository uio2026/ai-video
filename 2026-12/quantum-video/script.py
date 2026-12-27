"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'Schrödinger': '[Schrödinger](/ʃɹˈOdɪŋəɹ/)', 'Planck': '[Planck](/plˈæŋk/)', 'Delft': '[Delft](/dˈɛlft/)'}

SHOTS = [
 ('hook', 1.6, [
  ("Drop some wet paint on paper, and ask where it is. | It's everywhere that's wet.", "往纸上滴一点湿颜料，问它在哪儿。 | 凡是湿的地方，都是它。", 1.0),
  ("An electron is a bit like that, until you look. | Then it's a dot.", "电子有点像这样，直到你去看它。 | 那时，它是一个点。", 1.1),
  ("That's the mystery. | There's also a cat, who has something to say.", "谜就在这里。 | 还有一只猫，它有话要说。", 1.4)], .2),
 ('title', 4.8, [], .2),
 ('lumps', .4, [
  ("It began in 1900, with light. | It came in lumps, and nobody wanted lumps.", "事情从1900年的光开始。 | 光是一份一份的，可谁也不想要一份一份的。", .8),
  ("Max Planck put them in to make a sum come out right, | and spent years trying to take them out again.", "马克斯·普朗克为了让算式成立，把它们放了进去， | 然后花了好多年，想再把它们拿出来。", 1.2)], .2),
 ('wave', .4, [
  ("Small things turned out to travel like waves. | We can work out the wave exactly. | What you're watching is the real equation, being solved.", "原来，微小的东西走起来像波。 | 这个波，我们能算得清清楚楚。 | 你现在看到的，就是真正的方程正在求解。", .9),
  ("It doesn't say where the thing is. | It says where you might find it, and how likely that is.", "它不告诉你东西在哪儿。 | 它告诉你可能在哪儿找到，可能性有多大。", 1.2)], .2),
 ('dots', .4, [
  ("When you measure, you get one dot, in one place. | Do it again, exactly the same way, and it's somewhere else.", "你去测量，就得到一个点，在一个地方。 | 一模一样地再做一次，它又在别处了。", .9),
  ("Do it ten thousand times, | and the dots paint the wave.", "做上一万次， | 这些点就画出了那个波。", 1.0),
  ("The theory is never wrong about the picture. | It just won't tell you about the dot.", "整幅画，理论从来没有说错。 | 只是那一个点，它不肯告诉你。", 1.3)], .2),
 ('squeeze', .4, [
  ("Squeeze the paint into a small space, | and it spreads out faster. That's uncertainty.", "把颜料挤在很小的地方， | 它就散得更快。这就是不确定性。", .8),
  ("It isn't that our instruments are clumsy. | The wave can't have one exact place and one exact speed.", "不是我们的仪器笨。 | 是这个波，不可能同时有确切的位置和确切的速度。", 1.2)], .2),
 ('box', .5, [
  ("In 1935, Erwin Schrödinger had had enough.", "1935年，埃尔温·薛定谔受够了。", .7),
  ("Suppose you shut a cat in a box, he wrote, | with one atom that may decay or may not, and a nasty device. | By the rules, until somebody looks, the cat is both.", "他写道：假如把一只猫关进箱子， | 里面有一个可能衰变、也可能不衰变的原子，和一个歹毒的装置。 | 按照规则，在有人去看之前，这只猫两样都是。", 1.0),
  ("He didn't mean it was true. | He called it ridiculous. It was a complaint.", "他并不是说这是真的。 | 他说这很荒唐。这是一封投诉信。", .9),
  ("It became the most famous cat in physics. | Nobody asked the cat.", "它成了物理学里最有名的猫。 | 没人问过那只猫。", 1.6)], .2),
 ('warm', .4, [
  ("Real cats don't do this, as far as anyone has seen. | A cat is warm, and air and light bump into it all day.", "真的猫不会这样，至少没人见过。 | 猫是暖的，空气和光整天都在碰它。", .8),
  ("It's as if the whole room keeps looking. | The paint dries at once.", "就好像整个房间一直在看。 | 颜料马上就干了。", 1.2)], .2),
 ('pocket', .4, [
  ("So maybe it's simpler. Maybe the electron was somewhere all along, | with the answer in its pocket, and we just didn't know.", "那么也许没这么复杂。也许电子一直就在某个地方， | 答案就揣在口袋里，只是我们不知道。", .9),
  ("That's the comfortable answer. Einstein liked it. | For thirty years, it was a matter of taste.", "这是让人安心的答案。爱因斯坦喜欢它。 | 三十年里，信不信全凭口味。", .8),
  ("Then, in 1964, John Bell found a way to test it. | You can play it as a game.", "到了1964年，约翰·贝尔找到了检验它的办法。 | 可以把它当成一个游戏来玩。", 1.1)], .2),
 ('game', .4, [
  ("Two friends sit in two rooms, and can't talk. | Each gets a card, red or blue, by the toss of a coin. | Each has to say yes or no.", "两个朋友坐在两个房间里，不能说话。 | 各拿到一张牌，红或蓝，由抛硬币决定。 | 各自要说“是”或“不”。", .8),
  ("They win if their answers match. | Except when both cards are red. Then they have to differ.", "答案一样，就赢。 | 除非两张牌都是红的，那就必须不一样。", 1.0),
  ("They can plan as much as they like beforehand. | The best plan there is wins three times out of four.", "事先怎么商量都行。 | 最好的办法，四次里也只能赢三次。", 1.1)], .2),
 ('pair', .4, [
  ("Now give each of them one particle, from a pair made together. | They measure it, and say what they see.", "现在，给他们每人一个粒子，是一起造出来的一对。 | 他们各自测量，看到什么就说什么。", .9),
  ("And they win eighty-five times out of a hundred.", "他们一百次里能赢八十五次。", 1.6)], .2),
 ('bell', .4, [
  ("No plan can do that. So it wasn't a plan. | The answers weren't sitting in their pockets.", "没有哪个计划能做到。所以，那不是计划。 | 答案并没有揣在口袋里。", .9),
  ("And nobody phoned. In Delft, in 2015, | the rooms were more than a kilometre apart, | and it was all over before light could get across.", "也没人打电话。2015年，在代尔夫特， | 两个房间相距一公里多， | 光还没来得及跑过去，一切就结束了。", .9),
  ("Can you send a message with it? No. | Each room, on its own, just sees coins being tossed.", "能用它传消息吗？不能。 | 单看任何一个房间，都只像是在抛硬币。", 1.2)], .2),
 ('means', .4, [
  ("So what does it all mean? In 2025, the journal Nature | asked more than eleven hundred researchers.", "那这一切到底是什么意思？2025年，《自然》杂志 | 问了一千一百多位研究者。", .8),
  ("The most popular answer got thirty-six per cent. | It says, roughly, don't ask what happens in between.", "最受欢迎的答案，得了百分之三十六。 | 大意是：中间发生了什么，别问。", .9),
  ("Some say the wave is only what we know. | Some say everything happens, | and each of it gets a world of its own.", "有人说，波只是我们所知道的东西。 | 有人说，什么都会发生， | 而且每一种都有一个自己的世界。", .8),
  ("Only about a quarter thought their own favourite was right.", "只有大约四分之一的人，觉得自己选的那个是对的。", 1.2)], .2),
 ('works', .4, [
  ("And all the while, it works. | It's in the chip in your phone, and the scanner in the hospital.", "可它一直都管用。 | 你手机的芯片里有它，医院的扫描仪里也有它。", .8),
  ("The Sun shines because small things | sometimes leak through walls. Like this.", "太阳会发光，是因为微小的东西 | 有时会从墙里渗过去。就像这样。", 1.8)], .2),
 ('ask', .5, [
  ("So we have a theory that has never been caught out, | and we can't agree on what it's telling us.", "所以，我们有一个从没出过错的理论， | 却说不拢它在告诉我们什么。", 1.0),
  ("There's still one witness we haven't heard.", "还有一位证人，我们没问过。", 1.8),
  ("What was it like in there?", "里面是什么样的？", 4.6)], .2),
 ('credit', 1.0, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 与 Claude 制作。 | 感谢观看！", 1.4)], 4.6),
]
