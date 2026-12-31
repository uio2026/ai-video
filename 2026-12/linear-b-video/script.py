"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after). " | " marks the caption
breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
import os
NAME, TITLE = 'A-Hundred-Thousand-Sheep', 'A Hundred Thousand Sheep · 十万只羊'
WORKERS, CRF = int(os.environ.get('WORKERS', 3)), 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'art': ['art.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': 'Yoo-ee-oh', '1900': 'nineteen hundred', '1948': 'nineteen forty-eight', '1950': 'nineteen fifty', '1952': 'nineteen fifty-two', '1906': 'nineteen-oh-six', 'Knossos': 'Knossoss', 'Ko-no-so': 'Koh, noh, soh', 'Pa-i-to': 'Pah, ee, toh', 'Da-wo': 'Dah, woh', 'Ra-ja': 'Rah, yah', 'A-mi-ni-so': 'Ah. Mee. Knee. Soh', 'buono': 'bwoh-no', 'buona': 'bwoh-na', 'NO': 'noh', 'NA': 'nah', 'NI': 'nee', 'SO': 'soh', 'SI': 'see', 'AH': 'ah'}
VOICE = ("A woman of about seventy with a dry, bright, slightly cracked voice and a natural educated New York accent. An archivist who has looked after other people's papers for forty years and has opinions about them, which she keeps to one raised eyebrow. Exact, quick, amused, fond of her subject, with small pauses in the right places. Close to the microphone, speaking to one visitor across a desk. Never sentimental, never like an advertisement.",
         "You may look at everything on this desk, and you may touch most of it. All I ask is that you put it back where you found it. People never do.", 185)
EXTRA = {}
ECHO = {}
def n(en, zh, pause=.55, **o): return en, zh, pause, o
SHOTS = [
 ('hook', 2.4, [
  n("Here are three signs. | For more than three thousand years, nobody could read them.", "这里有三个符号。 | 三千多年里，没有人读得懂。", .9),
  n("In about four minutes, you will. | I should warn you, though. It isn't a love letter.", "大约四分钟后，你就能读懂。 | 不过我得提醒你：这不是情书。", 1.3)], .2),
 ('title', 4.6, [], .2),
 ('fire', .8, [
  n("They were scratched into wet clay, in a palace on Crete. | Nobody baked the clay. It only had to last for a year.", "它们刻在湿泥上，在克里特岛的一座王宫里。 | 没有人去烧制这些泥板。它们只需要用一年。", .9),
  n("Then the palace burned down. | The building was lost, and the paperwork was saved.", "后来，王宫失火了。 | 房子没了，账本却留了下来。", 1.3),
  n("In 1900, Arthur Evans dug it up. | He published a few of the tablets. When he died, forty-one years later, | everybody was still waiting for the rest.", "1900年，阿瑟·伊文思把它们挖了出来。 | 他只发表了一小部分。四十一年后他去世时， | 大家还在等剩下的那些。", 1.2)], .3),
 ('desk', .7, [
  n("Now imagine a desk in Brooklyn. | Alice Kober teaches Latin and Greek all day. At night, she counts.", "现在，想象布鲁克林的一张书桌。 | 艾丽斯·科伯白天教拉丁文和希腊文。到了晚上，她数数。", .8),
  n("Which sign comes first, which one comes last, | and which one likes to sit beside which.", "哪个符号在开头，哪个在结尾， | 哪个又爱挨着哪个。", .8),
  n("There's a war on, and paper is hard to get. So she cuts up whatever she can find. | Envelopes, lecture announcements, greeting cards.", "正在打仗，纸很难弄到。于是她找到什么就剪什么。 | 信封、讲座通知、贺卡。", 1.0),
  n("A hundred and eighty thousand slips of paper, | filed in empty cigarette cartons.", "十八万张小纸片， | 分类放在空的香烟盒里。", .9),
  n("Other people were guessing what language it was. | She didn't guess. First, she said, let's find out what the signs do.", "别人都在猜这是什么语言。 | 她不猜。她认为，应当先弄清这些符号是怎么用的。", 1.2)], .3),
 ('turn', .7, [
  n("And now it's your turn. This is one word, written three times. | Don't try to read it. Just look.", "现在轮到你了。这是同一个词，写了三遍。 | 别去读它。只要看。", 2.6),
  n("It always begins the same way. | And it has three different endings.", "它的开头总是一样。 | 结尾却有三种。", 1.0),
  n("Here's another word. | It does exactly the same thing.", "再来一个词。 | 它的变化一模一样。", 1.6),
  n("Latin does that. A word changes its ending when it changes its job. | So whatever this language is, it bends its words.", "拉丁文就是这样。词的作用变了，词尾也跟着变。 | 所以，不管这是什么语言，它的词是会变形的。", 1.0)], .3),
 ('pair', .6, [
  n("Italian does it too. Buono, buona. | If every sign is one syllable, the ends are NO, and NA. | Two different signs, and they both begin with an N.", "意大利语也这样：buono，buona。 | 如果一个符号是一个音节，结尾就是 no 和 na。 | 符号不同，开头却都是 n。", 1.1),
  n("So look at these two. The word is the same, only the ending has moved. | They must begin with the same consonant.", "那么看这两个。词是同一个，只是词尾变了。 | 它们开头的辅音一定相同。", 1.2),
  n("And so must these two. | Which consonant? We've no idea.", "这两个也一样。 | 是哪个辅音？完全不知道。", 1.1),
  n("But the ones side by side end in the same vowel. | We can't read a thing, and we're already making a table.", "而左右并排的，元音相同。 | 我们一个字也读不出，却已经在做一张表了。", 1.4)], .3),
 ('grid', .5, [
  n("In 1948 she printed it, with ten signs. | Not a single sound. It's a crossword without any letters.", "1948年，她发表了这张表，有十个符号。 | 没有一个读音。像一个没有字母的填字游戏。", 1.0),
  n("Every one of the ten was in the right place.", "而这十个，个个都放对了位置。", 1.8),
  n("She died in 1950. | She was forty-three.", "她于1950年去世。 | 那年她四十三岁。", 3.2)], .3),
 ('guess', .7, [
  n("Michael Ventris was an architect. | He'd been after these signs since he was fourteen, | and he was quite sure that the language was Etruscan.", "迈克尔·文特里斯是一位建筑师。 | 他从十四岁起就迷上了这些符号， | 而且一直认定，这是伊特鲁里亚语。", .9),
  n("He made the table much bigger. | And then he did what she had refused to do. He guessed.", "他把这张表扩大了许多。 | 然后，他做了她不肯做的事：他猜了。", 1.1),
  n("This sign keeps turning up at the beginning of words. | So perhaps it's only a vowel. AH.", "这个符号老是出现在词的开头。 | 也许它只是一个元音：a。", .9),
  n("And this one looks like a sign from Cyprus that people could read. | NI.", "这一个，像塞浦路斯文字里一个已经能读的符号。 | ni。", 1.0),
  n("There was a harbour on Crete that was called Amnisos. | A-mi-ni-so.", "克里特岛上有个海港，叫安尼索斯。 | a-mi-ni-so。", 1.4),
  n("And now watch the table. If this one is NI, then the one below it is NO. | If this one is SO, then that one is SI.", "现在看那张表。如果这个是 ni，下面那个就是 no。 | 如果这个是 so，那个就是 si。", 1.0),
  n("One good guess, and her table does the rest.", "猜中一个词，剩下的，她的表自己就答了。", 1.4)], .3),
 ('read', .6, [
  n("So here are your three signs again. | You already know the last two.", "那么，你的三个符号又来了。 | 后两个，你已经会了。", 2.2),
  n("Something, NO, SO. It's a place. | It's the place where the palace was.", "什么，no，so。这是个地名。 | 就是那座王宫所在的地方。", 2.8),
  n("Ko-no-so. Knossos. | I told you that you would.", "ko-no-so。克诺索斯。 | 我说过，你能读懂。", 1.5),
  n("And when he read on, the words in between were Greek. | Greek, five hundred years older than Homer.", "他接着读下去，地名之间的那些词，竟是希腊语。 | 比荷马还要早五百年的希腊语。", .9),
  n("Nobody was more surprised than he was. | On the first of July, 1952, he said so on the radio.", "最吃惊的，就是他自己。 | 1952年7月1日，他在广播里宣布了这件事。", 1.2)], .3),
 ('sheep', .6, [
  n("So what did they write down, at the very beginning of Greek? | I was hoping for poetry.", "那么，在希腊语最初的时候，人们写下了什么？ | 我本来盼着是诗。", 1.0),
  n("Pa-i-to. That's Phaistos. And then there's this sign. | It's a sheep.", "pa-i-to，是费斯托斯。后面还有这个符号。 | 是羊。", 1.2),
  n("One thousand five hundred and nine sheep.", "一千五百零九只羊。", 1.3),
  n("Let's try the next line. | Da-wo. Two thousand four hundred and forty sheep.", "看看下一行。 | da-wo。两千四百四十只羊。", 1.2),
  n("Perhaps this one is about love. | Ra-ja. Nine hundred and four sheep.", "也许这一块讲的是爱情。 | ra-ja。九百零四只羊。", 1.4),
  n("This one is broken. It says, nineteen thousand two hundred. | I think we know what.", "这一块断了。上面写着：一万九千二百。 | 是什么，我想大家都知道了。", 1.4),
  n("About a hundred thousand of them, counted by careful people, | in an office that burned down.", "大约十万只，由一群细心的人数过， | 在一间后来烧掉的办公室里。", .9),
  n("It's the oldest Greek that we can read. | And it's a spreadsheet.", "这是我们能读到的最古老的希腊语。 | 而它，是一张电子表格。", 1.8)], .3),
 ('back', .6, [
  n("There's one more thing. Those ten slips were cut from a greeting card. | Let's turn them over.", "还有一件事。这十张纸片，是用一张贺卡剪成的。 | 我们把它们翻过来看看。", 4.6),
  n("All right, I made that up. | The greeting cards are true, though.", "好吧，这是我编的。 | 不过用贺卡这件事，是真的。", 1.6)], .3),
 ('end', .7, [
  n("And this slip goes into the box with the others. | She never heard a single one of those sounds.", "这一张，和其他的一起放进盒子里。 | 那些读音，她一个也没有听到过。", 1.0),
  n("But she knew where they belonged.", "但她知道，它们该在什么位置。", 2.6),
  n("This video was created by Uio and Claude Code. Thanks for watching.", "本片由 Uio 和 Claude Code 制作。感谢观看。", 1.4),
  n("I've been through all the boxes again. | Still no poetry.", "我又把所有的盒子翻了一遍。 | 还是没有诗。", 3.0)], .6),
]
