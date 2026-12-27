"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'al-Kindi': '[al-Kindi](/ælkˈɪndi/)', 'Diffie': '[Diffie](/dˈɪfi/)', 'Merkle': '[Merkle](/mˈɜːkəl/)', '8,051': 'eight thousand and fifty-one'}

SHOTS = [
 ('hook', 1.4, [
  ("Two strangers meet on a night train, | and agree on a secret.", "夜行列车上，两个陌生人相遇， | 约定了一个秘密。", .9),
  ("The carriage is full. | Everybody hears every word.", "车厢里坐满了人。 | 他们说的每个字，所有人都听见了。", .9),
  ("And nobody else learns the secret.", "可是，没有别人知道那个秘密。", 1.2),
  ("It isn't magic. | Your phone does it every day.", "这不是魔术。 | 你的手机每天都在这么做。", 1.0)], .2),
 ('title', 4.8, [], .2),
 ('eve', .4, [
  ("This is Eve. Eve is a professional. | She hears everything, and she writes it all down.", "这是伊芙，专业人士。 | 她什么都听得见，而且全都记下来。", .9),
  ("You'd expect her to win. | And for most of history, she did.", "你会以为赢的是她。 | 在历史上的大部分时间里，确实如此。", 1.0)], .2),
 ('caesar', .4, [
  ("The old ciphers moved the letters along. A turns into D, and B into E. | Julius Caesar did it.", "古老的密码，是把字母往后挪：A 变成 D，B 变成 E。 | 尤利乌斯·凯撒就这么干。", .7),
  ("There are only twenty-five ways to do that. | Eve was done before the soup.", "这样的挪法，一共只有二十五种。 | 汤还没上，伊芙就试完了。", .9),
  ("So people shuffled the whole alphabet. | Now there are four hundred million billion billion ways.", "于是，人们把整个字母表打乱。 | 现在有四百亿亿亿种排法。", .8),
  ("Eve didn't try them. | She counted.", "伊芙没有一种一种地试。 | 她数数。", 1.0)], .2),
 ('count', .4, [
  ("In the ninth century, a scholar called al-Kindi wrote down how it's done. | In every language, some letters work harder than others.", "九世纪，学者肯迪写下了方法。 | 在任何一种语言里，总有些字母比别的更忙。", .7),
  ("In English, it's E. | So look for the busiest sign on the page. | It's probably E, in a false moustache.", "英语里最忙的是 E。 | 所以，去找那一页上最忙的符号。 | 它多半就是贴了假胡子的 E。", 1.1),
  ("The cipher had changed their faces. | It hadn't changed their habits.", "密码换掉了它们的脸， | 却没换掉它们的习惯。", 1.0)], .2),
 ('pad', .4, [
  ("There is a cipher that can't be broken. | Not by anyone. Not ever.", "有一种密码是破解不了的。 | 谁都不行，永远不行。", .8),
  ("You add a random number to each letter, | and you never use those numbers again.", "给每个字母加上一个随机数， | 而且这些数字永不再用。", .8),
  ("It has one drawback. | The key is as long as the message, | and first you have to deliver it, in secret.", "它有一个缺点： | 钥匙和信一样长， | 而且你得先把钥匙秘密地送过去。", .9),
  ("If you can do that, | why not deliver the message?", "既然你能做到这个， | 干吗不直接送信呢？", 1.2)], .2),
 ('problem', .3, [
  ("And that was the trouble, for thousands of years. | Before two people could share a secret, | they had to share a secret.", "几千年来，麻烦就在这里： | 两个人要想共有一个秘密， | 就得先共有一个秘密。", .9),
  ("Kings had couriers. Banks had briefcases. | You would like to buy socks, from a stranger.", "国王有信使，银行有手提箱。 | 而你，只想跟陌生人买双袜子。", 1.1)], .2),
 ('paint', .5, [
  ("So, back to the train. | Alice and Bob agree on a colour, out loud. Yellow. | Eve writes it down.", "好，回到火车上。 | 爱丽丝和鲍勃大声商定了一种颜色：黄色。 | 伊芙记了下来。", .8),
  ("Then each of them picks another colour, | and tells nobody.", "然后，两人各选一种颜色， | 谁也不告诉。", .9),
  ("They stir it into the yellow, | and swap tins across the table. | Eve sees both.", "他们把它搅进黄色里， | 隔着桌子交换罐子。 | 两罐伊芙都看见了。", .9),
  ("Now each of them adds their own colour once more. | Yellow, and his, and hers. | Yellow, and hers, and his.", "现在，两人各自再加一次自己的颜色。 | 黄色，加他的，加她的。 | 黄色，加她的，加他的。", .8),
  ("It's the same colour. | And it has never crossed the table.", "颜色一模一样。 | 而且，它从没经过那张桌子。", 1.3),
  ("Eve has the yellow, and both of the mixtures. | But you can't take paint out of paint. | Not even if you've written it down.", "伊芙手里有黄色，也有那两罐混合色。 | 可是，颜料倒进颜料，就再也取不出来了。 | 记在本子上也没用。", 1.2)], .2),
 ('clock', .5, [
  ("A good laboratory could take the paint apart, | so computers do it with numbers.", "好的实验室，还是能把颜料分析出来的， | 所以计算机用的是数字。", .7),
  ("Here's a clock with nineteen hours. | Start at one, and keep doubling. | When you run past nineteen, go round again.", "这是一只有十九个小时的钟。 | 从一开始，不断翻倍。 | 超过十九，就接着转圈。", .9),
  ("Alice doubles seven times, and lands on fourteen. | Bob doubles eleven times, and lands on fifteen. | They call that out, across the carriage.", "爱丽丝翻倍七次，停在十四。 | 鲍勃翻倍十一次，停在十五。 | 他们隔着车厢，把这两个数喊了出来。", .9),
  ("Now Alice goes back to one. This time she multiplies by his fifteen, | seven times.", "现在爱丽丝回到一。这次她乘的是他的十五， | 乘七次。", .6),
  ("And Bob multiplies by her fourteen, | eleven times.", "鲍勃乘的是她的十四， | 乘十一次。", .7),
  ("Thirteen. | And thirteen.", "十三。 | 也是十三。", 1.3),
  ("To catch up, Eve has to find out how many times they doubled. | On this clock, she would simply try. | A real one has more hours than there are atoms in the universe you can see.", "要追上他们，伊芙得查出他们翻倍了几次。 | 在这只钟上，试一试就行。 | 真正用的钟，小时数比你能看到的宇宙里的原子还多。", 1.1)], .2),
 ('history', .4, [
  ("Whitfield Diffie and Martin Hellman published this in 1976, | with an idea of Ralph Merkle's behind it. | It was a sensation.", "1976年，惠特菲尔德·迪菲和马丁·赫尔曼发表了这个方法， | 背后还有拉尔夫·默克尔的想法。 | 它引起了轰动。", .8),
  ("They weren't the first. | At the British listening agency, three men had already worked it out.", "他们并不是最早的。 | 在英国的监听机构里，有三个人早就想出来了。", .8),
  ("But it was classified. | So the men who invented a way to share secrets in public | kept it secret, for more than twenty years.", "但那是机密。 | 于是，发明了公开分享秘密的人， | 把这件事保密了二十多年。", 1.2)], .2),
 ('locks', .4, [
  ("There's a second trick. | Hand out open padlocks, to everyone. | Anybody can snap one shut. Only you have the key.", "还有第二个办法： | 把打开的挂锁发给所有人。 | 谁都能把它扣上，只有你有钥匙。", .9),
  ("The lock is a number. You get it by multiplying two primes. | Multiplying is easy. Going back isn't.", "这把锁是一个数，由两个质数相乘得来。 | 乘起来容易，倒回去难。", .8),
  ("Try it. Which two numbers make 8,051?", "试试看：哪两个数相乘，等于 8,051？", 3.6),
  ("Eighty-three, and ninety-seven. | Real ones have hundreds of digits.", "83 和 97。 | 真正的锁，有好几百位数。", 1.0)], .2),
 ('who', .4, [
  ("One thing is still missing. | Alice now shares a secret with somebody. | With whom?", "还差一件事。 | 爱丽丝现在跟某个人有了共同的秘密。 | 跟谁？", 1.0),
  ("It might be Eve, in a hat.", "说不定是戴了帽子的伊芙。", 1.3),
  ("So there are signatures: | a stamp that only Bob can make, and that anybody can check. | Your browser looks for one before it shows you the little padlock.", "所以要有签名： | 只有鲍勃盖得出，而谁都能查验的章。 | 你的浏览器要先查验它，才会显示那把小锁。", 1.0)], .2),
 ('quantum', .4, [
  ("One day, a big quantum computer could count those doublings, and find those primes. | Nobody has built one that's big enough.", "总有一天，一台大型量子计算机能数出那些翻倍，也能找到那些质数。 | 现在还没有人造出足够大的。", .7),
  ("Eve is keeping her notebooks, just in case.", "伊芙把笔记本都留着，以防万一。", 1.2),
  ("So the locks are being changed already. | The first new standards came out in 2024. | They rest on other problems, which nobody knows how to solve.", "所以，锁已经在换了。 | 第一批新标准是2024年公布的。 | 它们依靠另一些难题，还没有人知道怎么解。", .9),
  ("As far as we know.", "至少，据我们所知。", 1.4)], .2),
 ('end', .6, [
  ("The train pulls in. | Alice and Bob have a secret.", "列车进站了。 | 爱丽丝和鲍勃，有了一个秘密。", 1.0),
  ("Eve has eleven notebooks, | with every word that was said.", "伊芙有十一本笔记， | 记下了他们说过的每一个字。", 1.0),
  ("She would like it known | that she heard perfectly.", "她希望大家知道： | 她听得清清楚楚。", 1.8)], .2),
 ('credit', 1.0, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 与 Claude 制作。 | 感谢观看！", 1.4)], 4.6),
]
