"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {
    'macrophage': '[macrophage](/mˈækɹəfˌAʤ/)',
    'macrophages': '[macrophages](/mˈækɹəfˌAʤᵻz/)',
    'Uio': '[Uio](/jˈuː ˈI ˈQ/)',
}

SHOTS = [
 ('cut', 1.6, [
  ("You are opening a letter.", "你正在拆一封信。", 1.18),
  ("Ow.", "哎哟。", 0.93),
  ("It's a paper cut. | You wave your finger about, | say a word you wouldn't say in front of your grandmother, | and forget the whole thing.",
   "纸划了一道口子。 | 你甩甩手指， | 说了句不敢当着奶奶说的话， | 然后就把这事忘了。", 0.8),
  ("Inside, it is the worst day | in the history of the finger.", "而在里面，这是 | 这根手指有史以来最糟糕的一天。", 0.68)], .3),
 ('title', 5.6, [], .4),

 ('wall', .4, [
  ("This is your skin. | It's a wall, and the outside of it is made of cells that are already dead, | which makes them very hard to kill.",
   "这是你的皮肤。 | 它是一堵墙，最外层的细胞早就死了， | 所以很难再被杀死。", 0.61),
  ("Almost nothing gets through. | A sheet of paper just did.", "几乎什么都进不来。 | 刚才，一张纸进来了。", 0.93)], .2),
 ('germs', .3, [
  ("And it brought guests. | These are bacteria. | They were sitting on the outside, minding their own business.",
   "它还带来了客人。 | 这些是细菌。 | 它们本来待在外面，各忙各的。", 0.55),
  ("Now they've found somewhere warm and wet, with free food. | So they do what anyone would. | They invite their relatives.",
   "现在，它们找到了一个温暖湿润、还管饭的地方。 | 于是它们做了谁都会做的事： | 把亲戚全叫来。", 0.93)], .2),

 ('platelets', .3, [
  ("First on the scene are the platelets. | They aren't even whole cells. They're crumbs.",
   "最先赶到现场的是血小板。 | 它们连完整的细胞都不算，只是碎屑。", 0.55),
  ("Their entire plan is to jump into the hole, and stick.", "它们的全部计划就是：跳进洞里，粘住。", 0.68),
  ("It's a very good plan.", "这计划好极了。", 0.8)], .2),
 ('mast', .3, [
  ("Next to the hole sits a mast cell. | It has been waiting for this its whole life. | And it fills in the first form.",
   "洞口旁边坐着一个肥大细胞。 | 它这辈子等的就是这一刻。 | 它填好了第一张表格。", 0.68),
  ("Form one. Notification of a hole.", "一号表：破洞通知单。", 0.68),
  ("Then it hits the alarm.", "然后，它拉响了警报。", 1.05),
  ("The alarm is histamine. | It makes the blood vessels widen, and leak. | So the finger goes red, warm, swollen and sore.",
   "这警报就是组胺。 | 它让血管扩张、渗漏。 | 于是手指变红、发热、肿胀、疼痛。", 0.55),
  ("That isn't the attack. | That's the roadworks.", "那不是敌人在进攻。 | 那是我方在修路。", 0.93)], .2),

 ('neutro', .3, [
  ("Down the widened road come the neutrophils.", "沿着加宽的道路赶来的，是中性粒细胞。", 0.55),
  ("Your bone marrow makes about a hundred billion of them a day. | Training takes a week. | The career is usually a good deal shorter.",
   "你的骨髓每天大约生产一千亿个。 | 培训要一个星期。 | 职业生涯，通常比这短得多。", 0.68),
  ("They swallow bacteria. They poison them. | And when things get desperate, | some of them throw a net made out of their own DNA.",
   "它们吞噬细菌，毒杀细菌。 | 情况危急时， | 有些还会撒出一张用自己的DNA织成的网。", 0.8),
  ("Pus, by the way, is mostly them. | So the next time you see some, | a moment of respect.",
   "顺便说一句，脓液里大部分就是它们。 | 所以下次再见到， | 请致以片刻的敬意。", 1.18)], .2),
 ('macro', .3, [
  ("Then come the big ones. | Macrophage: from the Greek for big eater.", "接着，大个子们来了。 | 巨噬细胞：这名字来自希腊语，意思是“大胃王”。", 0.55),
  ("It eats the bacteria. | It eats the dead neutrophils. | It eats bits of you that didn't make it.",
   "它吃细菌。 | 它吃死去的中性粒细胞。 | 它也吃你身上没能幸存的碎片。", 0.55),
  ("Then it calls in the builders, | and files a report.", "然后，它叫来施工队， | 并提交一份报告。", 0.68),
  ("And for most paper cuts, that's the end of the story.", "对大多数纸划伤来说，故事到这里就结束了。", 0.68)], .1),
 ('theend', 3.4, [
  ("Except that today, a few got away.", "只不过今天，有几个跑掉了。", 0.68),
  ("We're going to need more paperwork.", "看来，我们需要更多的表格。", 0.93)], .2),

 ('courier', .4, [
  ("This is a dendritic cell. | It doesn't fight. It takes samples.", "这是树突状细胞。 | 它不打仗，它取样。", 0.55),
  ("It eats one of the intruders, tears off a piece, | pins the piece to its coat, | and leaves by the drains.",
   "它吃掉一个入侵者，撕下一小块， | 别在自己的外套上， | 然后从下水道离开。", 0.68),
  ("The drains lead to a lymph node. | For a finger, that's up by the elbow, or the armpit. | You've felt them when you were ill.",
   "下水道通向淋巴结。 | 手指对应的淋巴结，在手肘或腋窝附近。 | 你生病时大概摸到过它们。", 0.55),
  ("It's an office.", "那是一间办公室。", 1.05)], .2),
 ('counter', .4, [
  ("Here wait the T cells. | Each one carries a single form, | and can recognise a single shape.",
   "在这里等候的是T细胞。 | 每个T细胞只带一张表格， | 只认得一种形状。", 0.55),
  ("Which shape was decided more or less at random, | long before there was any germ to match it.",
   "认得哪一种，基本是随机决定的， | 那时还根本没有与之对应的病菌。", 0.68),
  ("Out of a million, perhaps a few dozen will fit. | Perhaps one. | So the courier has to ask.",
   "一百万个里，也许有几十个对得上。 | 也许只有一个。 | 所以，信使只能挨个问。", 0.8),
  ("Is this yours?", "这是你的吗？", 0.49),
  ("No.", "不是。", 0.42), ("No.", "不是。", 0.36), ("Sorry, no.", "抱歉，不是。", 0.42), ("No.", "不是。", 0.8),
  ("It can ask five hundred of them an hour. | No tea breaks.", "它一小时能问五百个。 | 中间不喝茶。", 1.18),
  ("Yes.", "是我的。", 1.43)], .2),
 ('hiring', .3, [
  ("And that one T cell starts to divide. | One becomes two. Two become four. | In a few days, there are thousands, | and every one of them is holding the right form.",
   "于是，这一个T细胞开始分裂。 | 一变二，二变四。 | 几天之后，就有了成千上万个， | 每一个手里都拿着正确的表格。", 0.68),
  ("This takes four to seven days, the first time. | It's why you can feel ill for a week.",
   "第一次，这要花四到七天。 | 所以你可能会病上一个星期。", 0.55),
  ("The department isn't being slow. | It's hiring.", "不是这个部门办事慢。 | 是它在招人。", 1.05)], .2),
 ('fever', .3, [
  ("Meanwhile, if things look serious, | somebody writes to the brain, and asks for more heating.",
   "与此同时，如果情况看起来严重， | 就会有人给大脑写信，申请多供一点暖气。", 0.68),
  ("The brain turns up the thermostat. | You shiver, because by the new setting, you're too cold.",
   "大脑把恒温器调高了。 | 你开始发抖，因为按照新的设定，你现在太冷了。", 0.68),
  ("That's a fever. | It isn't the germs doing it. It's the management.", "这就是发烧。 | 干这事的不是病菌，是管理层。", 1.18)], .3),
 ('bcell', .3, [
  ("Down the corridor is a B cell. | It has also found a piece that fits. | It could start work at once.",
   "走廊尽头是一个B细胞。 | 它也找到了对得上的碎片。 | 它本可以立刻开工。", 0.55),
  ("But it needs a second signature.", "但是，它还需要第二个签名。", 0.93),
  ("This is not a joke. | A helper T cell has to come and approve it, | because a mistake here would be very expensive.",
   "这可不是玩笑。 | 必须由一个辅助T细胞来批准， | 因为这里一旦出错，代价极其高昂。", 0.8),
  ("Approved.", "批准。", 1.05)], .2),
 ('factory', .3, [
  ("The B cell turns into a factory, | and the factory makes antibodies. | Thousands of them, every second.",
   "B细胞变成一座工厂， | 工厂生产抗体。 | 每秒钟，成千上万个。", 0.68),
  ("An antibody looks like a letter Y. | Mostly, it doesn't kill anything. It's a label.",
   "抗体的样子像字母Y。 | 多数时候，它并不杀死什么。它是一张标签。", 0.55),
  ("It gums up the enemy, | and it says to every big eater in the area:", "它把敌人粘住， | 并告诉附近所有的大胃王：", 0.42),
  ("This one.", "吃这个。", 1.3)], .2),
 ('victory', .3, [
  ("And that is how you win a war you never noticed.", "一场你从未察觉的战争，就是这样打赢的。", 1.05),
  ("Then, about nine in ten of the new recruits die off. | Peace is expensive, and so are they.",
   "随后，新招的细胞大约有九成会死去。 | 和平很昂贵，养它们也一样。", 0.8),
  ("The rest stay on, as memory cells. | They keep the file.", "剩下的留了下来，成为记忆细胞。 | 由它们保管档案。", 0.8)], .2),
 ('archive', .3, [
  ("How long? | In 2008, researchers tested thirty-two people | who had lived through the influenza of 1918.",
   "保管多久？ | 2008年，研究人员检测了三十二个人， | 他们都经历过1918年的大流感。", 0.55),
  ("They were in their nineties, or past a hundred. | And they still had the antibodies.",
   "他们已经九十多岁，有的过了百岁。 | 而他们体内，仍然有那种抗体。", 0.68),
  ("Ninety years. | The file was still in the drawer.", "九十年。 | 档案还在抽屉里。", 1.3)], .3),

 ('school', .4, [
  ("An army like this has one obvious problem. | It lives inside you.", "这样一支军队，有个明显的问题。 | 它就住在你的身体里。", 0.68),
  ("So before a T cell is let out, | it goes to school, in a small organ behind the breastbone. | There's an exam.",
   "所以T细胞在放出去之前， | 要先上学，学校是胸骨后面的一个小器官。 | 那里有一场考试。", 0.55),
  ("If you can't recognise anything, you fail. | If you attack the examiner, you also fail.",
   "什么都认不出来，不及格。 | 攻击考官，也不及格。", 0.68),
  ("Only a few in every hundred pass.", "每一百个里，只有几个能通过。", 0.93)], .2),
 ('pollen', .3, [
  ("Even so, mistakes get through.", "即便如此，还是会有差错。", 0.68),
  ("Here is a grain of pollen. | It's lost. It was looking for a flower.", "这是一粒花粉。 | 它迷路了。它本来在找一朵花。", 0.8),
  ("In some people, the office opens a file on it, | and arms the mast cells. | And the next grain of pollen gets the full alarm.",
   "在有些人体内，办公室会为它立案， | 并给肥大细胞发放武器。 | 下一粒花粉，迎来的就是全面警报。", 0.8),
  ("That's an allergy: | the right response, to the wrong visitor. | At its worst, it's an emergency.",
   "这就是过敏： | 反应没错，对象错了。 | 最严重的时候，会危及生命。", 1.18)], .3),
 ('self', 1.0, [
  ("And sometimes the mistake is you.", "而有时候，被认错的就是你自己。", 1.18),
  ("The body opens a file on its own cells. | In type 1 diabetes, it's the cells that make insulin. | In multiple sclerosis, the coating of the nerves. | In rheumatoid arthritis, the joints.",
   "身体为自己的细胞立了案。 | 在1型糖尿病里，是制造胰岛素的细胞。 | 在多发性硬化里，是神经外面的包层。 | 在类风湿关节炎里，是关节。", 0.93),
  ("Nobody did anything wrong. | Medicine can often hold it back. It can't yet close the file.",
   "没有人做错什么。 | 医学往往能压制它，却还不能销案。", 1.8)], .5),

 ('drill', .5, [
  ("But once you know that the office keeps files, | you can do something clever. | You can fill in the form before the burglar arrives.",
   "不过，既然知道办公室会存档， | 你就可以做一件聪明事： | 在窃贼上门之前，先把表格填好。", 0.68),
  ("Show the couriers something harmless: | a piece of the germ, or a germ that can't do any damage. | They don't know it's a drill.",
   "给信使看一点无害的东西： | 病菌的一块碎片，或者无力作恶的病菌。 | 它们并不知道这是演习。", 0.68),
  ("They run. They ask. They hire. They file.", "它们奔跑，询问，招人，归档。", 0.68),
  ("That's a vaccine. | It's a fire drill, | and the sore arm is everybody running down the stairs.",
   "这就是疫苗。 | 它是一场消防演习， | 胳膊酸痛，是因为大家都在冲下楼梯。", 1.05)], .3),
 ('again', .5, [
  ("So. Some months later. | The same finger. Another envelope. | The same bacteria.",
   "好，几个月以后。 | 同一根手指，另一个信封。 | 同一种细菌。", 0.93),
  ("They go in. They get comfortable. | They get as far as the counter.", "它们进来了，安顿下来了。 | 一直走到了柜台前。", 1.05),
  ("We have your form already.", "您的表格，我们这里已经有了。", 2.05)], .3),
 ('finger', .4, [
  ("You notice nothing. | You were never going to.", "你什么也没察觉。 | 你本来就不会察觉。", 0.8),
  ("Billions of them, working all night, | and the best thing they will ever hear from you is nothing at all.",
   "几十亿个细胞，通宵工作， | 而它们能从你这里得到的最好消息，就是没有消息。", 1.05),
  ("Oh, and the letter?", "哦，那封信呢？", 0.93),
  ("It's from your doctor. | Your tetanus booster is due.", "是你的医生寄来的。 | 你该打破伤风加强针了。", 1.3),
  ("There's a form.", "需要填一张表。", 2.05)], .3),
 ('credit', .5, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本视频由 Uio 与 Claude 共同制作。 | 感谢观看！", 2.05)], 1.2),
]
