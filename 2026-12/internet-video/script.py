"""The narration: English, Chinese, and where each caption breaks.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds). " | " marks caption breaks and must
match in both languages. SAY gives the voice a pronunciation for words it would misread.

The joke travels through the film in four packets, numbered as in the header of a real one:
1 Why did the parcel cross the ocean?  2 It only wanted to get next door.  3 (the laugh)  The film delivers 2 first.
"""
SAY = {'Uio': '[Uio](/jˈu ˈI ˈO/)', 'ARPANET': '[ARPANET](/ˈɑɹpənˌɛt/)', 'UCLA': 'U C L A', '"Lo"': 'Lo', '"lo"': 'lo'}

SHOTS = [
 ('hook', 1.2, [
  ("It only wanted to get next door!", "它只是想去隔壁！", 1.6),
  ("I'm sorry. That was the end of the joke. | It got here first.", "抱歉，那是笑话的结尾。 | 它先到了。", 1.0),
  ("That isn't a mistake. | It's how the internet works.", "这不是出错。 | 互联网就是这么工作的。", 1.1)], .2),
 ('title', 5.0, [], .2),
 ('send', .4, [
  ("Mia is in the kitchen. Her brother is in the next room. | She sends him a joke.", "米娅在厨房，她哥哥在隔壁房间。 | 她给他发了一个笑话。", .8),
  ("The phone cuts the message into pieces. | Each piece goes into an envelope, | with an address, a return address, and a number.", "手机把这条消息切成几块。 | 每一块装进一个信封， | 写上收信地址、寄信地址，还有编号。", .8),
  ("They're called packets. | From here on, they don't travel together.", "它们叫数据包。 | 从这里开始，它们各走各的。", 1.1)], .2),
 ('name', .4, [
  ("First, though, a problem. | Mia's phone knows the name of the chat service. | It doesn't know where that is.", "不过，先有个问题。 | 米娅的手机知道聊天服务叫什么名字， | 却不知道它在哪儿。", .7),
  ("So it asks. There are machines that do nothing else | but turn names into numbers.", "所以它去问。有些机器，专门做一件事： | 把名字变成号码。", .8),
  ("It takes a few hundredths of a second. | Nobody has ever said thank you.", "只要百分之几秒。 | 从来没有人说过谢谢。", 1.0)], .2),
 ('street', .4, [
  ("Out of the flat, down the stairs, under the street. | At every crossing sits a router.", "出了门，下了楼，钻到街道底下。 | 每个路口，都坐着一台路由器。", .7),
  ("A router doesn't know the way. | It knows who might be a little closer.", "路由器不认识路。 | 它只知道，谁大概更近一点。", .8),
  ("\"Not here. Try her.\" | That's the whole job, a few billion times a day.", "“不是这儿，问问她。” | 全部的工作就是这个，每天几十亿次。", 1.0)], .2),
 ('forms', .4, [
  ("On the way, the joke keeps changing its clothes. | From the phone to the box on the shelf, it's a radio wave. | Down the old wires, it's electricity. In the glass, it's light.", "一路上，这个笑话不停地换衣服。 | 从手机到架子上的盒子，它是无线电波； | 在老电线里，它是电；在玻璃里，它是光。", .8),
  ("It's still the same joke. | It isn't getting any better.", "笑话还是那个笑话。 | 并没有变得更好笑。", 1.2)], .2),
 ('sea', .5, [
  ("Now, the joke is only going next door. | But the chat service keeps its machines where it likes. | Sometimes that's down the road. | Sometimes it's on the other side of an ocean.", "这个笑话，不过是要去隔壁。 | 可是，聊天服务爱把机器放哪儿就放哪儿。 | 有时候就在附近， | 有时候在大洋对岸。", .8),
  ("And there's no satellite in this story. | Nearly everything between the continents | goes along the bottom of the sea.", "而且，这个故事里没有卫星。 | 大陆之间，几乎所有的数据， | 都走海底。", .9),
  ("The cable is about as thick as a garden hose. | Inside it are glass threads, as thin as a hair, | and light.", "海底电缆，大约和浇花的水管一样粗。 | 里面是细如发丝的玻璃纤维， | 还有光。", 1.2),
  ("The fish are not impressed.", "鱼对此不以为然。", 1.4)], .2),
 ('hall', .5, [
  ("And here's where it was going. A hall the size of a field, | full of machines that belong to somebody else.", "它要去的地方就是这儿：一座跟田地一样大的大厅， | 里面全是别人的机器。", .8),
  ("People call it the cloud. | It's the least cloud-like thing you've ever seen.", "人们管它叫“云”。 | 你从没见过这么不像云的东西。", .9),
  ("One of them looks at the joke, sees who it's for, | and sends it back the way it came. More or less.", "其中一台看了看笑话，看清是给谁的， | 又把它送了回去，差不多原路返回。", 1.1)], .2),
 ('lost', .4, [
  ("On the way, packet three disappears. | Perhaps a router was too busy. Routers may simply drop things. | It's in the rules.", "半路上，三号包不见了。 | 也许是哪台路由器太忙。路由器可以直接把东西丢掉。 | 规则就是这么写的。", .9),
  ("So the other end sends back a note. | \"I have one, two and four.\" | And three is sent again.", "于是，另一头回了张条子： | “一、二、四收到了。” | 三号就再寄一次。", 1.0),
  ("The network promises nothing. | Only the two ends care.", "网络什么都不保证。 | 真正在乎的，只有两头。", 1.1)], .2),
 ('lo', .5, [
  ("The first message on the ARPANET was sent in October 1969, from Los Angeles. | It was supposed to say \"login\".", "阿帕网上的第一条消息，是1969年10月从洛杉矶发出的。 | 它本来应该是“login”。", .8),
  ("They typed L. It arrived. They typed O. It arrived. | They typed G, and the other computer crashed.", "他们输入 L，到了。输入 O，也到了。 | 输入 G，对面的计算机死机了。", 1.1),
  ("So the first word on the network was \"lo\".", "所以，网上第一个词是“lo”：瞧！", 1.4)], .2),
 ('jam', .4, [
  ("Seventeen years later, the network nearly stopped for good. | Whenever something got lost, everybody sent it again. | So there was more traffic. So more got lost.", "十七年后，它差点彻底堵死。 | 只要丢了东西，大家就再发一遍。 | 于是更挤，于是丢得更多。", .8),
  ("In 1986, one busy line slowed down to a thousandth of its speed.", "1986年，一条繁忙的线路，慢到了原来的千分之一。", .8),
  ("The cure was good manners. | If your post gets lost, slow down. | If it gets through, speed up a little.", "药方，是讲礼貌。 | 你的信丢了，就慢一点。 | 寄到了，再稍微快一点。", .9),
  ("Billions of machines still do that, | and no one is in charge.", "几十亿台机器，至今都这么做， | 而且没有人管着它们。", 1.2)], .2),
 ('back', .5, [
  ("Back we come, by other roads. | One of them is cut. Nobody notices. | The routers point the other way.", "回程，走的是别的路。 | 有条路断了，没有人发现。 | 路由器换个方向一指。", .9),
  ("Up the stairs, through the wall, | and into her brother's phone.", "上楼，穿墙， | 进了她哥哥的手机。", .9),
  ("Two. Four. One. Three. | The phone puts them in order.", "二、四、一、三。 | 手机把它们排好。", 1.2)], .2),
 ('joke', .6, [
  ("Why did the parcel cross the ocean?", "包裹为什么要横渡大洋？", 1.8),
  ("It only wanted to get next door.", "它只是想去隔壁。", 2.6),
  ("It took a quarter of a second. | He's in the next room. | He didn't laugh.", "总共用了四分之一秒。 | 他就在隔壁。 | 他没笑。", 2.0),
  ("She'd like to know | whether it arrived.", "她想知道， | 收到了没有。", 1.8)], .2),
 ('credit', 1.0, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由 Uio 与 Claude 制作。 | 感谢观看！", 1.4)], 4.6),
]
