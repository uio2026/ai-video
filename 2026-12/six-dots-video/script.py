"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it.
The last line of the film is not in this list. It is in dots.py, and nobody says it.
"""
import os
NAME, TITLE = 'Six-Dots', 'Six Dots · 六个点'
WORKERS, CRF = int(os.environ.get('WORKERS', 2)), 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': 'Yoo-ee-oh', 'Coupvray': 'Coo-vray', 'Louis Braille': 'Loo-ee Brayl', 'Louis': 'Loo-ee', 'Barbier': 'Bar-bee-ay', 'Charles Barbier': 'Sharl Bar-bee-ay', '1812': 'eighteen twelve', '1821': 'eighteen twenty-one', '1815': 'eighteen fifteen',
       '1840': 'eighteen forty', '1844': 'eighteen forty-four', '1852': 'eighteen fifty-two', 'ni hao': 'nee how',
       'The letter a becomes k. b becomes l': 'The letter A becomes K. B becomes L', 'and the letter a becomes u, b becomes v': 'and the letter A becomes U, B becomes V'}
VOICE = ("A man of about sixty-five with a deep, calm, resonant baritone voice and natural standard British English. A retired music teacher: patient, exact, dry and quietly amused by people who need to see everything. Warm, close to the microphone, unhurried. Never solemn, never theatrical.",
         "Give me your hand. No, not like that, flat, and don't press. You'll find that it's quite small, and quite clear, and that it has been waiting there for you all along.", 100)
EXTRA = {}
ECHO = {}
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('cold', 1.6, [
  n("This is a sheet of paper. There's nothing on it. | At least, that's how it looks from up here.", "这是一张纸。上面什么也没有。 | 至少，从上面看是这样。", 3.4),
  n("Now the light comes from the side.", "现在，光从侧面照过来。", 3.4),
  n("You've been looking at a sentence. | You can't read it yet.", "你刚才一直在看一句话。 | 你现在还读不懂。", 1.2),
  n("Fingers would have had it long ago. | Sighted people need a light on for everything.", "手指早就读出来了。 | 看得见的人，干什么都得开着灯。", 1.6)], .3),
 ('title', 5.0, [], .4),
 ('awl', .8, [
  n("Coupvray, near Paris, around 1812. A harness maker's workshop. | Leather, thread, and a point for making holes.", "库普夫赖，巴黎附近，1812年前后。一间马具作坊。 | 皮革，线，还有一件用来扎孔的尖锥。", .9),
  n("His youngest is three, and wants to do what his father does.", "他最小的孩子三岁，想学着父亲的样子做。", 1.2),
  n("The point slips.", "锥子一滑。", 3.4, take=1),
  n("When he's five, Louis Braille can't see any more. | His father cuts him a cane, and he learns the village on foot.", "五岁时，路易·布莱叶完全看不见了。 | 父亲给他削了一根手杖，他用脚走熟了整个村子。", 1.2)], .3),
 ('letters', .8, [
  n("At ten, he goes to a school in Paris, the first in the world for blind children. | It has books for the fingers. They look like this.", "十岁时，他去了巴黎的一所学校，世界上第一所盲童学校。 | 那里有给手指读的书。就是这个样子。", 1.6),
  n("It's ordinary print, pressed into the paper from behind, and made very big. | You follow every letter round all its corners, and then you try to remember the word.", "就是普通的印刷字母，从背面压进纸里，做得很大。 | 你得沿着每个字母的边边角角摸一遍，再努力想起整个词。", 1.2),
  n("Whoever invented this was kind, and clever, | and thinking with his eyes.", "发明它的人，心地善良，头脑聪明， | 只是，他是在用眼睛想问题。", 1.2),
  n("And you can't write with it. | You can be written to, but you can't answer.", "而且，这种字没法用来写。 | 别人能写给你，你却没法回信。", 1.4)], .3),
 ('twelve', .8, [
  n("Then, in 1821, the school tries something else. | It comes from a man called Charles Barbier, and it's made of dots.", "1821年，学校开始尝试另一种东西。 | 发明者叫夏尔·巴比耶，它是由点组成的。", .9),
  n("You'll often hear that he made it for soldiers, to read in the dark. | His own book of 1815 says that he made it for people who can't see.", "你常会听说，那是他为士兵发明的，好在黑夜里读。 | 可他自己1815年的书里写的是：为看不见的人。", 1.2),
  n("The letters stand in rows of five. One column of dots is the row, | and the other is the place. Fourth row, second place. That's a q.", "字母每行排五个。一列点表示第几行， | 另一列表示第几个。第四行，第二个。这是q。", 1.4),
  n("Now they can write, all by themselves, and read it again. | Nobody at that school had been able to do that before.", "从此，他们能自己写，还能自己读。 | 在那所学校里，以前谁也做不到。", 1.0),
  n("But this is a z. It takes ten dots. | And this is how much of it a fingertip can feel.", "不过，这是z。它要用十个点。 | 而一个指尖能摸到的，只有这么多。", 2.4)], .3),
 ('six', .8, [
  n("One of the pupils is twelve, and he thinks | that a letter should fit under one finger.", "学生里有一个十二岁的孩子，他认为， | 一个字母，应该刚好放在一个指尖下面。", 1.0),
  n("He needs three years. | Then he has it. Six dots.", "他花了三年。 | 然后，成了。六个点。", 3.6),
  n("Now pay attention, please. There'll be a test.", "现在请注意听。待会儿要考试的。", 1.2)], .2),
 ('learn', .6, [
  n("One dot is a. | Two, one under the other, b. | Two side by side, c.", "一个点，是a。 | 上下两个，是b。 | 左右两个，是c。", 1.4),
  n("And d, e, f, g, h, i, j. | Ten letters, and they only use the upper four places.", "然后是d、e、f、g、h、i、j。 | 十个字母，只用了上面四个位置。", 1.6),
  n("Now the trick. Take the same ten again, and add one dot at the bottom left. | The letter a becomes k. b becomes l. And so on, as far as t.", "诀窍来了。还是这十个，在左下角各加一个点。 | a变成k，b变成l，以此类推，一直到t。", 1.6),
  n("Add the other one as well, and the letter a becomes u, b becomes v. | You learn ten letters, and you get the rest almost for nothing.", "再把旁边那个点也加上，a变成u，b变成v。 | 只学十个字母，剩下的几乎白送。", 1.4),
  n("Where's the w? In French, hardly anybody used it. | It was added later, and it doesn't obey.", "w在哪儿？法语里几乎没人用它。 | 它是后来补上的，不守规矩。", 1.6)], .3),
 ('try', .8, [
  n("Let's try. | This one is a j, with one more dot. So it's a t.", "我们来试试。 | 这个是j，多了一个点。所以是t。", 1.6),
  n("Then h. Then e.", "然后是h。再然后是e。", 1.6),
  n("The.", "The，“这”。", 2.0, take=1),
  n("And now a longer one. I'll wait.", "再来一个长一点的。我等你。", 9.5),
  n("Light. | You've just read a word that you can't see at noon.", "Light，光。 | 你刚读出了一个词，一个正午时分看不见的词。", 1.8)], .3),
 ('no', .8, [
  n("The pupils don't need to be persuaded. | They take notes. They keep secrets. They write down music.", "学生们用不着劝。 | 他们记笔记，藏秘密，写乐谱。", 1.0),
  n("The people who can see have their doubts. | You see, they can't read it.", "看得见的人却有疑虑。 | 你看，他们读不懂。", 1.2),
  n("In 1840 there's a new director, and he forbids the dots. | I haven't found the order itself. But it would've been written in ink.", "1840年，新校长上任，禁用了这些点。 | 那道命令的原件，我没有找到。不过，应该是用墨水写的。", 1.6),
  n("And for a finger, ink is an empty page.", "而对手指来说，墨水写的，是一张白纸。", 2.2),
  n("So the pupils carried on in secret.", "于是，学生们悄悄地继续用。", 1.4),
  n("In 1844, they were allowed to show it to guests. | One child had to leave the room. Another took down a poem, in dots. | Then the first one came back, and read it aloud.", "1844年，他们获准向来宾展示。 | 一个孩子先离开房间，另一个用点记下一首诗。 | 然后，第一个孩子回来，把它朗读了出来。", 1.6),
  n("Louis Braille died in 1852. He was 43. | Two years later, the school made his dots official.", "1852年，路易·布莱叶去世，年仅43岁。 | 两年后，学校正式采用了他的点字。", 1.8)], .4),
 ('now', .8, [
  n("Today they're on medicine boxes, and on the buttons in lifts. | And they speak languages that he never heard.", "今天，它们在药盒上，在电梯按钮上。 | 它们还会说他从没听过的语言。", 1.2),
  n("In Chinese, they write down the sound. | This says ni hao. You know the first two already: n, i.", "在中文里，它们记的是读音。 | 这是“你好”。前两个你已经认识了：n，i。", 1.8),
  n("There are lines of pins that go up and down, | so a whole library can pass under one finger.", "还有一排排会升降的小针， | 让一整座图书馆，从一个指尖下流过。", 1.6),
  n("Nobody knows how many people read this way. Many prefer to listen. | But a voice won't tell you how a word is spelled, or let you be alone with it.", "没人知道有多少人这样阅读。许多人更喜欢听。 | 但声音不会告诉你一个词怎么拼，也不会让你和它单独待一会儿。", 1.6)], .3),
 ('fault', .8, [
  n("I should admit that this film has a fault. | It's about touching, and all that it can give you is light.", "我得承认，这部片子有个毛病。 | 它讲的是触摸，能给你的，却只有光。", 1.4),
  n("So here's the sheet from the beginning. | You know enough now. I won't read it to you.", "所以，这是开头的那张纸。 | 你现在学得够多了。我就不念给你听了。", 1.4),
  n("This video was created by Uio and Claude Code. Thanks for watching. | The last line is yours.", "本片由 Uio 和 Claude Code 制作。感谢观看。 | 最后一句，归你。", 1.0)], .2),
 ('last', 34.0, [], 0),
]
