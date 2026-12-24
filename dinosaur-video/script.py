"""The narration, English and Chinese, and the settings of the film. A cockerel tells it.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is (English, Chinese, pause after in seconds);
" | " marks the caption breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
NAME, TITLE, LANG = 'The-Dinosaur-in-the-Fridge', 'The Dinosaur in the Fridge', 'en'
CAPTIONS = dict(en=('Fraunces', 480, 38, 978, 'fff6e6'), zh=('NotoSansSC', 460, 31, 1028, 'ffd48a'), shade=.75)
WORKERS, CRF = 4, 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'portraits': ['portraits.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'1820s': 'eighteen-twenties', '1853': 'eighteen fifty-three', '1878': 'Eighteen seventy-eight', '1964': 'nineteen sixty-four', '1996': 'Nineteen ninety-six', 'Liaoning': 'Lyow-ning', 'say—': 'say...'}
# name: (how the voice is described, the words of its first take, its pitch in hertz)
CAST = {'cockerel': ('A pompous old cockerel who speaks: a man in his sixties with a rich, nasal, slightly rasping baritone and a grand, old-fashioned English stage accent. Vain, dry, easily offended, speaking slowly with great dignity. Comic understatement, close to the microphone.', "We are a very old family, madam, and I must say that nobody has ever drawn my nose correctly. I do not complain. I merely mention it, every morning, at five.", 135)}
SHOTS = [
 ('fridge', 3.4, [
  ("That is my cousin. | I would ask you not to make a scene.", "那是我表弟。 | 请您不要大惊小怪。", 1.2),
  ("He is also a dinosaur. | So am I. So is every bird there is.", "他也是恐龙。 | 我也是。世上的鸟，都是。", 1.2)], .4),
 ('title', 5.2, [], 0.),
 ('family', .6, [
  ("We are an old family, and we've had our portrait done many times. | And each time, the artist stepped back, and said the same thing.", "我们家历史悠久，画像画过很多回。 | 每一回，画师都退后一步，说同一句话。", .8)], .3),
 ('lizard', .6, [
  ("England, in the 1820s. Somebody had a few teeth, a few bones, and a spike. | So: a giant lizard. And the spike went on the nose.", "1820年代的英国。有人找到几颗牙、几根骨头，还有一根尖刺。 | 那么：一条巨大的蜥蜴。刺，安在鼻子上。", .6),
  ("This time, they said, we've got it right.", "他们说：这一回，总算画对了。", .9)], .3),
 ('dinner', .5, [
  ("On New Year's Eve 1853, a party of gentlemen had dinner inside it. | They sang. Nobody mentioned the nose.", "1853年除夕，一群绅士在它肚子里吃了一顿饭。 | 他们还唱了歌。没有人提鼻子的事。", 1.2)], .3),
 ('belgium', .5, [
  ("1878. Some miners in Belgium hit bones, three hundred metres down. | Whole skeletons. About thirty of them.", "1878年。比利时的几个矿工，在地下三百多米挖到了骨头。 | 是完整的骨架，大约三十具。", .7),
  ("The spike was a thumb.", "那根刺，是大拇指。", 1.4),
  ("So they stood us up like kangaroos, with our tails on the floor. | This time, they said, we've got it right.", "于是他们让我们像袋鼠那样站起来，尾巴拖在地上。 | 他们说：这一回，总算画对了。", 1.0)], .3),
 ('swamp', .6, [
  ("Then came the swamp. We stood in it for fifty years. | Much too heavy for the land, they said. | Slow. Cold. And grey.", "接着就是沼泽。我们在里面站了五十年。 | 他们说，太重了，上不了岸。 | 又慢，又冷，又灰。", .7),
  ("It was not a good time for the family.", "那段日子，我们家过得不怎么样。", 1.0)], .3),
 ('run', .5, [
  ("In 1964, John Ostrom found a claw in Montana, and thought: | that one could run.", "1964年，约翰·奥斯特罗姆在蒙大拿找到一只爪子，心想： | 这一位，会跑。", .8),
  ("Up went the tails. Out went the swamp. | Overnight, we were athletes.", "尾巴抬起来了，沼泽排干了。 | 一夜之间，我们成了运动员。", 1.0)], .3),
 ('cinema', .5, [
  ("Then the cinema wanted us. Taller than a man, | and able to open doors.", "后来，电影看中了我们。比人还高， | 而且会开门。", 1.0),
  ("The real Velociraptor was about the size of a turkey. | I know some turkeys.", "真正的伶盗龙，也就火鸡那么大。 | 我认识几只火鸡。", 1.3)], .3),
 ('fuzz', .5, [
  ("1996. In Liaoning, a farmer splits a stone. | There is a small one in it, with fuzz all down its back.", "1996年，在辽宁，一位农民劈开一块石头。 | 里面有一只小的，整条背上都是绒毛。", .8),
  ("Not scales. Fuzz.", "不是鳞片，是绒毛。", 1.0),
  ("Later they looked so closely that they could say | what colour the tail had been. Ginger stripes, most likely.", "后来他们看得那么细，细到能说出 | 尾巴是什么颜色。多半是姜黄的条纹。", 1.0)], .3),
 ('small', .4, [
  ("We do not come from the big one with the little arms. People like to think so. | We come from small ones, who had feathers long before anybody flew.", "我们不是那位小短手大个子的后代。大家爱这么想。 | 我们来自一些小个子，它们早就长了羽毛，那时还没有谁会飞。", 1.0)], .3),
 ('wrong', .5, [
  ("And this is today's portrait. | This time, they say—", "这就是今天的画像。 | 他们说：这一回——", 1.6),
  ("Something in it is wrong. Nobody knows yet what. | That is no disgrace. | It means that somebody is still looking.", "里面总有什么地方不对。是哪里，还没有人知道。 | 这不丢人。 | 这说明，还有人在看。", 1.2)], .3),
 ('group', .8, [
  ("The whole family, please. Closer together. | And do try not to look at each other.", "全家都来，请靠近一点。 | 还有，尽量不要互相看。", 3.0)], .3),
 ('end', .6, [
  ("Thank you. | Now, if you don't mind, I'd rather you had the cheese.", "谢谢。 | 那么，如果您不介意，还是吃奶酪吧。", 3.0)], .3),
 ('credit', 6.4, [], 0.),
]
