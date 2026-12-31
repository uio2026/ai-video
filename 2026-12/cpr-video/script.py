"""The narration, English and Chinese, the descriptions of the two voices, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it. who='medic' is the second voice.
"""
import os
NAME, TITLE = 'Until-Somebody-Comes', 'Until Somebody Comes · 直到有人来'
WORKERS, CRF = int(os.environ.get('WORKERS', 3)), 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'things': ['things.py'], 'light': ['light.py'], 'cloth': ['cloth.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': 'Yoo-ee-oh'}
BPM = 110.
VOICE = ("A woman of about forty-eight with a warm, steady, slightly low voice and natural standard British English. She has taught first aid in village halls for twenty years, and nothing makes her nervous. Practical, kind, unhurried, very clear, with dry humour that comes and goes in half a second. She speaks to one person who is kneeling on the floor beside her. Never dramatic, never like an advertisement.",
         "Good. You're doing that very well, and I'm not only saying it to be nice. Keep your arms straight, and don't look at me, look at what you're doing.", 190)
CAST = {'medic': ("A man of about thirty-five with a calm, friendly, medium-low voice and natural standard English. A paramedic who has just come through the door, a little out of breath, quick but very reassuring. He speaks across a room to somebody who is kneeling on the floor.",
                  "All right, we're here. You've done really well. We'll take it from here, just stay where you are for a moment.", 120)}
EXTRA = {}
ECHO = {}
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('fetch', 2.6, [
  n("Please fetch a cushion. I'll wait.", "请去拿一个靠垫来。我等你。", 7.4),
  n("Thank you. Put it on the floor, and kneel down beside it.", "谢谢。把它放在地上，跪到它旁边。", .9),
  n("In about five minutes you'll be tired, | and you'll know how to do this.", "大约五分钟后，你会很累， | 但你会知道该怎么做。", 1.0)], .2),
 ('title', 4.4, [], .2),
 ('call', .8, [
  n("Somebody has fallen down. | You speak to them, you shake them by the shoulder, and they don't answer.", "有人倒下了。 | 你叫他，摇他的肩膀，他没有回应。", .8),
  n("Call for an ambulance. Now, before you find out anything else. | Switch on the loudspeaker, and put the phone down beside you.", "叫救护车。现在就叫，先别急着弄清别的。 | 打开免提，把手机放在身边。", .8),
  n("If there's anybody else about, | send them to look for a defibrillator.", "如果旁边还有别人， | 让他去找一台除颤器。", 1.0),
  n("While it rings, watch the chest. | Is this person breathing the way you are now?", "等接通的时候，看着他的胸口。 | 他的呼吸，和你现在一样吗？", 1.0),
  n("There may be a gasp, or a snore, and then nothing for a while. | That fools a lot of people. It isn't breathing.", "他可能会猛抽一口气，或像打鼾，然后好一阵没有动静。 | 很多人被它骗了。那不是呼吸。", .9),
  n("No answer, and no normal breathing. That's all you need to know. | And if you aren't sure, begin.", "没有回应，也没有正常呼吸。知道这两点就够了。 | 拿不准的时候，也要开始。", 1.0)], .3),
 ('hands', .6, [
  n("The heel of one hand, in the middle of the chest. | The other hand on top.", "一只手的掌根，放在胸部正中。 | 另一只手叠在上面。", .9),
  n("Arms straight, and your shoulders right above your hands. | Then lean.", "手臂伸直，肩膀在双手的正上方。 | 然后，把体重压下去。", 1.0),
  n("Five centimetres down. Six at the most. | That's deeper than you'd like. It's meant to be.", "压下去五厘米，最多六厘米。 | 比你愿意压的要深。就该这么深。", .9),
  n("And then let it come all the way up again.", "然后，让它完全弹回来。", 1.0),
  n("This is the calmest patient there has ever been. | Please practise on cushions, and never on somebody who is well.", "这是有史以来最镇定的病人。 | 请只在靠垫上练，千万别拿健康的人练。", 1.0)], .3),
 ('beat', .5, [
  n("Now the speed. You've been listening to it since the film began. | A hundred and ten a minute.", "再说速度。从影片开始，你就一直在听它。 | 一分钟一百一十次。", .8),
  n("Are you ready? Press on the beat, | and don't stop until I tell you to.", "准备好了吗？跟着节拍按， | 我不说停，就别停。", 5.6),
  n("The ribbon is there to show you something that you can't see. | It's the blood.", "这条丝带，是让你看见一样看不见的东西。 | 它是血液。", .8),
  n("The heart isn't moving it any more. So now you are the heart. | And the brain is at the far end of the room.", "心脏已经推不动它了。所以现在，你就是心脏。 | 而大脑，在房间的另一头。", .9),
  n("The first few didn't do very much, did they? | It had to get going. It's getting there now.", "头几下好像没什么用，对吧？ | 它得先动起来。现在，它快到了。", 1.6)], .1),
 ('stop', .2, [
  n("Keep going. Keep going. | And now, stop.", "继续。继续。 | 现在，停。", 4.2),
  n("That was four seconds.", "刚才，是四秒钟。", 1.6),
  n("Start again, please.", "请重新开始。", 4.4),
  n("You see, it doesn't carry on from where it was. | You have to build it up again, one press after the other.", "你看，它不会从刚才的地方接着来。 | 你得一下一下，重新把它推起来。", .8),
  n("That has been measured, in animals. | And it's the reason for the simplest rule of all. Don't stop.", "这是在动物身上测量过的。 | 也因此有了那条最简单的规则：别停。", 1.2)], .3),
 ('fears', .5, [
  n("Go on pressing. I'll tell you what you're thinking.", "接着按。我来说说你在想什么。", .9),
  n("You're thinking, I'm going to break something. | Perhaps a rib. Ribs heal.", "你在想：我会不会压坏什么？ | 也许会断一根肋骨。肋骨会长好。", 1.0),
  n("You're thinking, what if the heart hasn't stopped at all? | Then somebody will complain, and that'll be the best news of the day. | Real harm is rare.", "你在想：万一他的心脏根本没停呢？ | 那他会抱怨，而那将是今天最好的消息。 | 真正受伤的，很少。", 1.0),
  n("And you're thinking, please, not mouth to mouth. | Then don't. If you've never learned it, just press.", "你还在想：千万别让我做人工呼吸。 | 那就别做。没学过的话，只管按。", .9),
  n("It's different with children, and with people who nearly drowned. | They need breaths first, and the voice on the phone will help you.", "孩子和溺水的人不一样。 | 他们需要先吹气，电话里的人会教你。", 1.0)], .3),
 ('tired', .5, [
  n("You're getting tired.", "你累了。", 1.5),
  n("No, you say. | But look at the ribbon.", "你说：没有啊。 | 可你看看丝带。", 1.8),
  n("In one test, eleven nursing assistants pressed for five minutes. | After the first minute, their pressing was already getting worse. | They noticed after four.", "有一项测试，请十一位护理员连续按压五分钟。 | 一分钟过后，他们就已经越按越差。 | 而他们自己发觉，是在四分钟之后。", 1.0),
  n("So if there are two of you, change over before anybody has to ask. | Every two minutes, or sooner. Ready? And change.", "所以如果有两个人，不等谁开口就换手。 | 两分钟换一次，或者更早。准备好了吗？换。", 3.6),
  n("There. It didn't even notice.", "好了。它连察觉都没察觉。", 1.2)], .3),
 ('box', .5, [
  n("And here's the box that somebody went to look for. | Open it, and it talks to you.", "这就是有人跑去找的那个盒子。 | 打开它，它会跟你说话。", .8),
  n("It tells you where the two pads go, on bare skin. | One of you sticks them on, and the other one goes on pressing.", "它会告诉你两片电极贴在哪儿，要贴在皮肤上。 | 一个人贴，另一个人继续按。", .9),
  n("Then it asks everybody to let go, and it listens. | It only gives a shock if a shock will help. You can't get that wrong.", "然后它请所有人松手，自己来听。 | 只有电击有用时，它才会放电。这一步你不会弄错。", 1.0),
  n("And then you press again. At once.", "然后，接着按。马上。", 2.0)], .3),
 ('truth', .5, [
  n("I have to be honest with you. | Most people don't survive this, even when everything is done right.", "我得跟你说实话。 | 即使一切都做对了，大多数人也没能活下来。", 1.0),
  n("But when somebody begins at once, and there's a defibrillator, | the chances are two to four times as good.", "但如果有人马上开始，又有除颤器， | 活下来的机会是原来的两到四倍。", 1.0),
  n("So if you ever do this, and it isn't enough, | then you still did the one thing that could have helped.", "所以，如果有一天你这样做了，却没能救回来， | 你仍然做了那件唯一可能有用的事。", 1.2),
  n("And now I'll be quiet. | You know what to do.", "现在，我不说话了。 | 你知道该怎么做。", 10.6)], .1),
 ('door', .2, [
  n("All right, we're here. We'll take it from here.", "好了，我们到了。接下来交给我们。", 1.3, who='medic'),
  n("You can stop now.", "你可以停下了。", 6.0)], .4),
 ('end', .8, [
  n("The cushion is feeling much better.", "靠垫感觉好多了。", 1.2),
  n("A film isn't a course. A course takes an afternoon, | and somebody shows you whether you're pressing deep enough. | There's one near you.", "看影片代替不了上课。一堂课只要一个下午， | 有人会告诉你，按得够不够深。 | 你家附近就有。", 1.2),
  n("This video was created by Uio and Claude Code. Thanks for watching.", "本片由 Uio 和 Claude Code 制作。感谢观看。", 1.2),
  n("You can put it back on the sofa now. | It's been very brave.", "你可以把它放回沙发上了。 | 它很勇敢。", 3.2)], .6),
]
