"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.
"""
SAY = {
    'Yap': '[Yap](/jˈæp/)', 'Palau': '[Palau](/pəlˈW/)', 'Kushim': '[Kushim](/kˈuʃɪm/)', 'Lydia': '[Lydia](/lˈɪdiə/)', 'Sichuan': '[Sichuan](/sˈɪʧwˈɑn/)', 'shekel': '[shekel](/ʃˈɛkəl/)', 'Uio': '[Uio](/jˈu ˈI ˈO/)',
}

SHOTS = [
 ('storm', 2.2, [
  ("Some generations ago, a crew was sailing home to the island of Yap, | towing a very large sum of money.", "好几代人以前，一队水手正驶回雅浦岛， | 船后拖着一大笔钱。", 0.6),
  ("The money was one stone, on a raft. | A storm came up, and to save their lives they cut the rope.", "这笔钱是一块石头，放在木筏上。 | 风暴来了。为了保命，他们砍断了绳子。", 1.6),
  ("Back home, the whole crew told the same story. | It was a splendid stone, and nobody was to blame.", "回到家，全体船员说法一致： | 那是块极好的石头，丢了它，谁也没有错。", 0.6),
  ("So the island talked it over, and agreed | that a little water made no difference.", "于是岛上的人商量了一番，一致认为： | 隔着一点海水，不碍事。", 0.7),
  ("The family still owned the stone. | They were still rich. They went on spending it.", "这块石头仍然属于那家人。 | 他们依然富有，照样拿它来花。", 1.2),
  ("You may find that ridiculous. | In that case, please don't look at your bank balance.", "你也许觉得这很荒唐。 | 那样的话，请千万别去看你的银行余额。", 1.3)], .2),
 ('title', 5.4, [], .3),
 ('yap', .4, [
  ("The stones came from Palau, four hundred kilometres away, | cut out of the rock by hand, and brought home by canoe.", "石币来自四百公里外的帕劳， | 靠人手从岩石里凿出来，再用独木舟运回家。", 0.6),
  ("The biggest are taller than you are. | So when a stone changes owners, it doesn't move.", "最大的比你还高。 | 所以石币换了主人，自己却不动。", 0.6),
  ("Everybody is simply told: | that one's hers now.", "只要告诉大家一声： | 那块现在归她了。", 0.7),
  ("The money isn't really the stone. | The money is that everybody knows.", "真正的钱，并不是石头。 | 真正的钱，是大家都知道。", 1.0),
  ("It's also very hard to steal. | You'd need twenty friends, and an extremely quiet evening.", "它还特别难偷。 | 你得有二十个朋友，外加一个极其安静的夜晚。", 1.1)], .2),
 ('barter', .3, [
  ("Now, you may have heard another story. | Before money, there was barter.", "你可能听过另一个故事。 | 在有钱之前，人们以物易物。", 0.6),
  ("I have a chicken, and I want shoes. | The shoemaker has shoes, and wants a haircut. | The barber is a vegetarian.", "我有一只鸡，想换双鞋。 | 鞋匠有鞋，却想理个发。 | 理发师吃素。", 0.8),
  ("It's a lovely story. Anthropologists went to look for the place where it happened. | They're still looking.", "故事很动听。人类学家去找这样的地方。 | 到现在还在找。", 0.8),
  ("People have always swapped things. | But nobody has found a whole economy that ran on it before there was money.", "人们一直都会交换东西。 | 但在有钱之前，谁也没找到过完全靠它运转的经济。", 0.6),
  ("What neighbours mostly did was simpler. | Take the shoes. You owe me one.", "邻居之间的办法多半更简单： | 鞋你拿去吧。你欠我一次。", 1.0)], .2),
 ('clay', .4, [
  ("And when there are too many neighbours to remember, | you write it down.", "等邻居多得记不过来了， | 就把它写下来。", 0.7),
  ("This is one of the oldest names in all of writing. | Not a king. Not a poet. | Kushim, who was in charge of the barley.", "这是人类文字里最古老的名字之一。 | 不是国王，也不是诗人。 | 是库辛，一位管大麦的。", 0.6),
  ("The barley was for beer. | Civilization had its priorities.", "大麦是用来酿啤酒的。 | 文明懂得轻重缓急。", 0.8),
  ("Later, the accounts were kept in silver. | One shekel was three hundred litres of barley.", "后来，账目以白银计算。 | 一舍客勒，等于三百升大麦。", 0.6),
  ("But you could pay in barley. | The silver was a way of counting what you owed.", "可你照样能用大麦来付。 | 白银只是用来计算欠账的。", 0.6),
  ("For two thousand years they had prices, loans and interest, | and not a single coin.", "整整两千年，他们有价格，有贷款，有利息， | 却没有一枚硬币。", 1.1)], .2),
 ('coin', .4, [
  ("A list of debts works among people who know each other. | It's no use to a stranger with somewhere to be.", "欠账单在熟人之间很好用。 | 对一个急着赶路的陌生人，就没用了。", 0.7),
  ("So, in Lydia, about twenty-six hundred years ago, | somebody took a lump of gold and silver, and hit it with a lion.", "于是，大约两千六百年前，在吕底亚， | 有人拿来一小块金银，用一头狮子砸了上去。", 0.8),
  ("The lion says: somebody powerful has checked this. | You don't have to know me. | You only have to know the lion.", "狮子的意思是：有权势的人已经验过了。 | 你不必认识我。 | 你只要认识这头狮子。", 1.0)], .2),
 ('tally', .3, [
  ("In England, a debt could be a piece of wood. | You cut notches for the amount, and split it down the middle. | Each side keeps half, and the grain never lies.", "在英国，一笔债可以是一根木头。 | 刻上代表数目的缺口，再从中间劈开。 | 双方各拿一半，木纹骗不了人。", 0.7),
  ("It worked for some seven hundred years. | Then, in 1834, Parliament decided to burn the old sticks, | in the stoves underneath Parliament.", "这办法用了大约七百年。 | 1834年，议会决定把旧木签烧掉， | 就用议会大厦下面的炉子。", 1.0),
  ("Never destroy the records.", "千万别销毁账本。", 1.2)], .3),
 ('paper', .4, [
  ("In Sichuan, a thousand years ago, the coins were made of iron. | Going shopping was a form of exercise.", "一千年前的四川，用的是铁钱。 | 逛街等于健身。", 0.7),
  ("So people left the iron with a merchant, and took a receipt. | And then they noticed that nobody wanted the iron. | They only wanted the receipt.", "于是人们把铁钱存在商铺，换一张收据。 | 后来他们发现，没有人想要铁钱。 | 大家只想要那张收据。", 0.7),
  ("In 1024, the government took over the printing.", "1024年，官府接管了印制。", 0.6),
  ("When Marco Polo saw paper money, two and a half centuries later, | he wrote that the emperor had mastered alchemy.", "两个半世纪后，马可·波罗见到了纸币， | 他写道：皇帝精通炼金术。", 0.6),
  ("He had. The secret of alchemy | is knowing when to stop. | Not everybody learned that part.", "确实如此。炼金术的秘诀， | 在于知道什么时候该停手。 | 这一条，并不是人人都学会了。", 1.1)], .2),
 ('bank', .4, [
  ("London, about 1650. People leave their gold with goldsmiths, | and the receipts go round as money.", "1650年前后的伦敦。人们把黄金存在金匠那里， | 收据则当作钱来流通。", 0.6),
  ("And the goldsmiths notice something. | The owners never all come back on the same day.", "金匠们发现了一件事： | 主人们从来不会在同一天全来取。", 0.7),
  ("So they write a few more receipts than they have gold, | and lend them out. | That's a bank.", "于是他们写的收据，比黄金多了一些， | 再把它们借出去。 | 这就是银行。", 1.0),
  ("It still is. Suppose you borrow a thousand. | Nobody goes to a drawer and takes out somebody's savings.", "现在依然如此。假设你借一千块。 | 没有人去抽屉里，拿出别人的存款。", 0.7),
  ("The bank types two lines. | You owe the bank a thousand. | The bank owes you a thousand.", "银行敲下两行字。 | 你欠银行一千。 | 银行欠你一千。", 0.9),
  ("That second line is money. You can spend it. | A moment ago it didn't exist.", "那第二行就是钱。你可以拿去花。 | 而它刚才还不存在。", 0.7),
  ("When you pay the loan back, both lines are crossed out, | and the money is gone again.", "等你还清贷款，两行一起划掉， | 这笔钱也就消失了。", 0.7),
  ("There are limits: rules, interest rates, | and the awkward need to find people who'll pay you back. | But most of the money there is was made like this.", "限制也是有的：监管，利率， | 还有个难处：得找到会还钱的人。 | 但世上大部分的钱，就是这样造出来的。", 1.2)], .2),
 ('hungary', .6, [
  ("It can go wrong.", "它也会出错。", 0.8),
  ("Hungary, 1946. The country is in ruins, | and the state pays its bills by printing.", "1946年的匈牙利。国家满目疮痍， | 政府靠印钞来付账。", 0.7),
  ("In July, prices double about every fifteen hours. | A lifetime of savings won't buy a stamp.", "七月，物价大约每十五小时翻一倍。 | 一辈子的积蓄，买不了一张邮票。", 0.8),
  ("The largest note had twenty zeros. | They were printed in words, | not in figures.", "面额最大的钞票有二十个零。 | 票面上印的是文字， | 不是数字。", 0.9),
  ("The paper was still there. The ink was still there. | What had gone was the agreement.", "纸还在，墨也还在。 | 消失的，是大家的共识。", 1.8)], .3),
 ('crosses', .5, [
  ("Back to Yap, around 1900. | The island now belongs to Germany, which hadn't asked it.", "回到雅浦，1900年前后。 | 这座岛如今归了德国，却没人问过岛民。", 0.7),
  ("The government wants the paths mended. | The islanders, who walk on them barefoot, think they're fine.", "政府要大家修路。 | 岛民光着脚走惯了，觉得挺好。", 0.7),
  ("So it sends a man with a pot of black paint, | who puts a small cross on the best stones. | It means: this belongs to the government.", "于是政府派来一个人，提着一罐黑漆， | 在最好的石头上，画了个小小的十字。 | 意思是：这块归政府了。", 0.9),
  ("Nothing has moved. But everybody knows, | and the island is poor. | They mend the paths.", "什么都没有动过。可人人都知道， | 全岛一下子穷了。 | 他们只好去修路。", 0.7),
  ("The man comes back, and wipes off the crosses. | And everybody is rich again.", "那个人又回来，把十字擦掉。 | 大家又都富有了。", 1.0),
  ("Of course, sensible countries would never behave like that.", "当然，理智的国家是绝不会这样的。", 1.0)], .2),
 ('gold', .4, [
  ("In 1932, the Bank of France was worried about its dollars, | and asked New York to change them into gold.", "1932年，法兰西银行担心手里的美元， | 请纽约把它们换成黄金。", 0.6),
  ("Shipping gold is a nuisance. So in a vault, deep under Manhattan, | somebody moved the bars to another drawer, | and put a label on it.", "运黄金太麻烦。于是在曼哈顿地下深处的金库里， | 有人把金条挪进另一个抽屉， | 贴上了一张标签。", 0.8),
  ("The newspapers reported that America was losing its gold. | Markets shook. | The gold had moved a few metres.", "报纸纷纷报道：美国的黄金正在流失。 | 市场为之震动。 | 那些黄金，只挪了几米。", 1.0),
  ("It was a black cross on a stone.", "这就是石头上的黑十字。", 1.2)], .2),
 ('nixon', .3, [
  ("After the war, a foreign government could still swap | thirty-five dollars for an ounce of gold.", "战后，外国政府仍然可以 | 用三十五美元换一盎司黄金。", 0.7),
  ("Then came a Sunday evening in August, 1971. | The President wanted to end that, on television. | He was worried about interrupting a popular Western.", "直到1971年8月，一个星期天的晚上。 | 总统打算在电视上宣布，到此为止。 | 他担心的是，会打断一部热门的西部片。", 0.7),
  ("He did it anyway. | The gold stayed where it was. | The dollar carried on without it.", "他还是宣布了。 | 黄金留在原处。 | 美元没有了它，照样往前走。", 1.1)], .2),
 ('now', .4, [
  ("And today? You hold your phone near a small machine, and it beeps.", "今天呢？你把手机靠近一台小机器，它“嘀”一声。", 0.6),
  ("Nothing has crossed the shop. | Somewhere, one number went down, and another went up.", "店里没有任何东西递过去。 | 只是在某个地方，一个数变小，另一个数变大。", 0.7),
  ("Cryptocurrencies leave out the bank. | Thousands of computers keep the same list, | and have to agree on who owns what.", "加密货币不用银行。 | 成千上万台计算机保存着同一份清单， | 必须就谁拥有什么达成一致。", 0.7),
  ("It's a clever idea. | There's an island where they did it with neighbours.", "这主意很聪明。 | 有座岛上，他们用邻居就办到了。", 1.2)], .2),
 ('agree', .4, [
  ("Clay, lions, sticks, iron, paper, gold, a beep. | They look like different things.", "泥板，狮子，木签，铁钱，纸，黄金，“嘀”一声。 | 看上去各不相同。", 0.7),
  ("They're all the same thing. | A way for people to remember | what they have done for each other.", "其实是同一样东西： | 是人们用来记住， | 自己为彼此做过什么。", 0.9),
  ("It works as long as we all believe that it works. | Which sounds terribly fragile. | It has lasted five thousand years.", "只要大家都相信它管用，它就管用。 | 听上去脆弱得很。 | 可它已经延续了五千年。", 1.4)], .3),
 ('end', .8, [
  ("The stone is still down there.", "那块石头还在海底。", 1.0),
  ("Nobody has seen it since the storm. | Nobody has gone to check.", "风暴过后，再没有人见过它。 | 也没有人下去查看。", 1.0),
  ("It's perfectly good money.", "它依然是响当当的钱。", 2.8)], .4),
 ('credit', .5, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本视频由 Uio 与 Claude 共同制作。 | 感谢观看！", 2.4)], 1.4),
]
