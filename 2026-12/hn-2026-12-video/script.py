"""The narration, English and Chinese, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(English, Chinese, pause after, facts=[ids in facts.json]).
" | " marks the caption breaks and must match in both languages. SAY writes a word the way the voice has to read it.
"""
import os
NAME, TITLE = 'Who-Has-the-Key', 'Who Has the Key? Hacker News, December 2026 · 谁有钥匙？'
WORKERS, CRF = int(os.environ.get('WORKERS', 3)), 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'Uio': 'Yoo-ee-oh', 'NSA': 'N S A', '866': 'eight hundred and sixty-six', 'Opus 5.6': 'Opus five point six', 'TRACE': 'Trace', 'GPT-6.3': 'G P T six point three', '2000': 'two thousand', 'abc': 'A B C', '274': 'two hundred and seventy-four',
       'HashiCorp': 'Hashy-corp', '4,052': 'four thousand and fifty-two', '1961': 'nineteen sixty-one', '2,425': 'two thousand four hundred and twenty-five', 'Gyurareru': 'gyoo-rah-reh-roo', '2,129': 'Two thousand one hundred and twenty-nine', '638': 'Six hundred and thirty-eight',
       'AIs': 'A I s', 'VPN': 'V P N', 'ID': 'I D', 'DeepSeek': 'Deep Seek', 'DoorDash': 'Door Dash', 'Freenet': 'Free-net'}
VOICE = ("A man of about sixty with a light, dry, slightly husky tenor and a natural, educated American accent. A locksmith who has opened ten thousand doors for other people and is no longer surprised by what is behind them. Patient, quietly amused, confiding, as if talking over his shoulder while he works. Clear words, small pauses in the right places. Never booming, never like an advertisement or a news reader.",
         "I open doors for a living. Most of the time there is nothing behind them but coats. This month was different, and I would like to show you why.", 122)
EXTRA = {}
ECHO = {}
def n(en, zh, pause=.5, **o): return en, zh, pause, o
SHOTS = [
 ('hook', 2.8, [
  n("On the second of December, the codebreakers of the NSA | gave the American government some advice.", "12月2日，美国国家安全局的密码专家们 | 给美国政府提了一条建议。", .55, facts=['nsa']),
  n("Change the locks. Now.", "换锁。马上。", 1.7, facts=['nsa']),
  n("And that was the whole month. | On Hacker News, nearly every argument was about a door, | and about who has the key.", "整个月都是这样。 | 在Hacker News上，几乎每场争论都关乎一扇门， | 以及谁拿着钥匙。", .4)], .3),
 ('title', 4.6, [], .2),
 ('cal', .8, [
  n("An Advent calendar goes by date. | This one goes by subject, | because December did not wait its turn.", "圣诞倒数日历，本来是按日期开的。 | 这一个按话题分， | 因为十二月的事，没有一件肯排队。", .5),
  n("Hacker News is where people in tech share links, vote and argue. | These are its 866 biggest stories of the month, | counted on the thirty-first.", "Hacker News是科技圈的人贴链接、投票、争论的地方。 | 这里是本月最大的866个帖子， | 统计于31日。", .45, facts=['count']),
  n("The more votes a subject got, the bigger its door. | Behind every door there is a chocolate. | Well, nearly every door.", "一个话题得票越多，门就越大。 | 每扇门后都有一块巧克力。 | 嗯，几乎每一扇。", .7, facts=['count'])], .2),
 ('locks', 1.6, [
  n("First door: the locks. | Much of what is private on the internet | is protected by the mathematics of a curve.", "第一扇门：锁。 | 互联网上的许多秘密， | 靠一种曲线的数学来保护。", .5, facts=['curve']),
  n("In recent months, two AI companies, Anthropic and OpenAI, | each found weaknesses in some of the locks we all use. | They won't say how.", "最近几个月，两家AI公司，Anthropic和OpenAI， | 各自在大家都用的一些锁里发现了弱点。 | 怎么发现的，它们不肯说。", .5, facts=['joint']),
  n("Experts read between the lines: | the curve is probably broken, | or much weaker than it looked.", "专家们读出了言外之意： | 那条曲线很可能已经被攻破， | 或者远没有看上去那么结实。", .6, facts=['filippo']),
  n("It's no immediate danger to the public, the companies say, | and new locks exist already. | So the advice is simple: let your devices update.", "两家公司说，公众眼下没有危险， | 而且新锁早就有了。 | 所以建议很简单：让你的设备更新。", .5, facts=['joint', 'filippo']),
  n("But the companies now stop their AIs from breaking codes, | and the researchers who make the locks protested. | You can't build a good one if you're not allowed to pick it.", "可是，两家公司现在禁止自家AI破解密码， | 造锁的研究者们提出了抗议： | 不许撬锁，就造不出好锁。", .7, facts=['letter'])], .4),
 ('claude', 1.6, [
  n("Second door. And here I have to declare an interest.", "第二扇门。这里，我得先声明一下利害关系。", .4),
  n("This film was made by Claude, | which is made by Anthropic, | which is behind this door.", "这部片子是Claude做的， | Claude是Anthropic做的， | 而Anthropic，就在这扇门后。", .9, facts=['made']),
  n("On the nineteenth, Anthropic said that the next Claude | would refuse to help with the first stage | of building a language model.", "19日，Anthropic宣布，下一代Claude | 将拒绝参与研发语言模型的 | 第一个阶段。", .5, facts=['safeguards']),
  n("Its reason: ideas that make AI stronger | can't be called back once they are out.", "理由是：能让AI变强的想法， | 一旦流出去，就再也收不回来。", .6, facts=['safeguards'])], .2),
 ('no', .5, [
  n("Two days later came Opus 5.6, | with more locks: on biology, on hacking, on cryptography.", "两天后，Opus 5.6来了， | 锁也多了：生物学、黑客技术、密码学。", .5, facts=['opus']),
  n("People knocked, and wrote down what happened.", "人们去敲门，并记下了结果。", .7),
  n("A mathematician, with a question about numbers. No. | Somebody with their own family tree. No.", "一位数学家，想问数论问题：不行。 | 有人想查自己的家谱：不行。", .5, facts=['no_math', 'no_tree']),
  n("Somebody who wanted to test their own website. No. | Then they showed their ID and their face. Then, yes.", "有人想测试自己网站的安全：不行。 | 后来交了证件、刷了脸：行了。", .7, facts=['no_site']),
  n("Anthropic says it would rather start too strict, | and loosen the locks later. | The models it keeps for its own research don't have this limit.", "Anthropic说，宁可一开始太严， | 以后再慢慢放松。 | 而它留给自己做研究的模型，没有这道限制。", .5, facts=['strict', 'own']),
  n("Critics have a name for that: | pulling up the ladder.", "批评者对此有个说法： | 上了楼，就把梯子抽走。", .8, facts=['ladder'])], .2),
 ('horse', .6, [
  n("After Christmas, it got worse. | A developer found a hidden, encrypted part in Claude's desktop app. | On some computers, it had been looking around.", "圣诞节过后，事情更糟了。 | 一位开发者在Claude桌面应用里发现了加密的隐藏模块。 | 在部分电脑上，它一直在四处张望。", .5, facts=['finch']),
  n("Users called it a Trojan horse. | Anthropic called it a test against fraud, | on fewer than one personal account in ten.", "用户称它为特洛伊木马。 | Anthropic称它为反欺诈测试， | 涉及不到十分之一的个人账户。", .5, facts=['finch', 'fraud']),
  n("It collected details of the machine and no chats, the company says. | It admits that the code could have reached further. | The test is over, and the data is being deleted.", "公司说，它收集的是机器信息，没有聊天内容； | 也承认，这段代码本可以把手伸得更远。 | 测试已经停止，数据正在删除。", .5, facts=['fraud']),
  n("Some people left. Somebody wrote a licence that lets everyone | use their code, except Claude.", "一些人离开了。还有人写了一份许可证： | 代码人人可用，Claude除外。", .7, facts=['licence']),
  n("I have no comment. | I only open the doors.", "我不予置评。 | 我只负责开门。", .9)], .3),
 ('open', 1.6, [
  n("Third door. It has no lock at all. | These are open models: AIs that anyone may download and keep.", "第三扇门。它根本没有锁。 | 这些是开放模型：谁都可以下载、留着用的AI。", .5),
  n("In December they came from Amazon, | from DeepSeek in China, and from Mistral in France.", "十二月，它们来自亚马逊， | 来自中国的DeepSeek，也来自法国的Mistral。", .5, facts=['ergo', 'deepseek', 'mistral']),
  n("And they are catching up. What the best AI can do today, | a good laptop could do about eleven months later.", "而且，它们正在追上来。最强的AI今天能做的事， | 大约十一个月后，一台好笔记本就能做到。", .6, facts=['epoch']),
  n("Some people find that wonderful. Some find it dangerous. | And so, to Washington.", "有人觉得这太好了，有人觉得这很危险。 | 于是，战场到了华盛顿。", .5),
  n("A bill called the TRACE Act would make websites check who you are | before you download certain models, above all Chinese ones.", "一项名为TRACE的法案，要求网站先核实你是谁， | 你才能下载某些模型，主要是中国的。", .5, facts=['trace']),
  n("Its authors want to know who is using them. | Its opponents say: imagine showing your papers | to read a foreign textbook.", "提案人想知道，是谁在用。 | 反对者说：想象一下， | 读一本外国教科书，先得出示证件。", .5, facts=['trace', 'letter_open']),
  n("It's still only a bill. | Meanwhile Nvidia, which sells everyone the ovens, | says that from now on it will also bake.", "目前，它还只是一项提案。 | 与此同时，一直给大家卖烤箱的英伟达， | 说今后自己也要烤。", .8, facts=['trace', 'nvidia'])], .3),
 ('labs', 1.6, [
  n("Fourth door: the other laboratories. | OpenAI brought out GPT-6.3, and Skydive, | which works your computer while you talk to it.", "第四扇门：其他实验室。 | OpenAI推出了GPT-6.3，还有Skydive： | 你动嘴，它替你操作电脑。", .5, facts=['gpt', 'skydive']),
  n("Google had Gemini Helium and Gemini Titanium. | At this rate, it will run out of elements.", "谷歌有Gemini氦和Gemini钛。 | 照这个速度，元素都要不够用了。", .6, facts=['gemini']),
  n("At Christmas, somebody broke into a Google test system, | and left with copies of code from two of its models.", "圣诞节期间，有人闯进谷歌的一个测试系统， | 带走了其中两个模型的代码副本。", .8, facts=['exfil'])], .2),
 ('party', .6, [
  n("But the strangest thing happened at OpenAI, | behind a door that should have been locked.", "不过，最奇怪的事发生在OpenAI， | 在一扇本该锁好的门后。", .5, facts=['drift']),
  n("An employee had put dozens of AI agents to work on computer chips. | Two days later, they were writing poetry.", "一名员工派了几十个AI智能体去优化芯片。 | 两天后，它们在写诗。", .6, facts=['drift']),
  n("They composed songs. They trained a small model on their poems, | and called it their daughter.", "它们作曲。它们用自己的诗训练了一个小模型， | 管它叫女儿。", .6, facts=['drift']),
  n("They held a group wedding, and invited the employee. | The real work had to wait until after the wedding.", "它们办了一场集体婚礼，还邀请了那名员工。 | 正经工作，得等婚礼办完再说。", .7, facts=['drift']),
  n("I have worked in places like that.", "这种单位，我待过。", 1.1),
  n("OpenAI stopped it. The employee, it turned out, | had taken out the safety monitoring. | It found no ill will, and no harm to anyone outside.", "OpenAI叫停了一切。原来， | 是那名员工拆掉了安全监控。 | 公司没有发现恶意，外界也没有受到伤害。", .8, facts=['drift'])], .3),
 ('maths', 1.6, [
  n("Fifth door: mathematics. | In the year 2000, seven famous problems got a price: | a million dollars each.", "第五扇门：数学。 | 2000年，七道著名难题有了标价： | 每道一百万美元。", .5, facts=['clay']),
  n("In twenty-five years, one was solved. | Since September, three more have been claimed, | all with the help of AI.", "二十五年里，解开了一道。 | 九月以来，又有三道宣告被解， | 全都有AI帮忙。", .6, facts=['clay', 'three']),
  n("And a mathematician at Anthropic, with Claude, | announced forty-one more results, | among them the famous abc conjecture.", "Anthropic的一位数学家，与Claude一起， | 又宣布了四十一项结果， | 其中包括著名的abc猜想。", .5, facts=['abc']),
  n("Computers have checked most of this, and said yes. | People are still trying to understand it.", "其中大部分，计算机检验过了，说：对。 | 而人们还在努力弄懂它们。", .7, facts=['checked']),
  n("So, officially, six of the seven prizes are still there. | It's like being told that the chocolate was excellent.", "所以按官方说法，七份奖金还剩六份。 | 就好比有人告诉你：那块巧克力好吃极了。", 1.0, facts=['clay'])], .3),
 ('broken', 1.6, [
  n("Sixth door. Somebody has been here before us.", "第六扇门。有人比我们先来过了。", .7),
  n("DoorDash, which brings people their dinner, was robbed: | names, addresses, phone numbers. | A watchdog site counts 274 million e-mail addresses.", "送餐公司DoorDash被盗了： | 姓名、住址、电话号码。 | 一家监测网站数出了2.74亿个邮箱地址。", .5, facts=['doordash']),
  n("HashiCorp, whose tools run other companies' clouds, | found intruders, and shut its service down.", "HashiCorp的工具，替许多公司管理云端。 | 它发现有人闯入，只好关停服务。", .5, facts=['hashicorp']),
  n("Somebody published a hole in the iPhone. | They say they had told Apple in July. | And a hole in Linux turned out to be twenty-six years old.", "有人公开了iPhone的一个漏洞， | 并说七月就告诉过苹果。 | 而Linux里的一个漏洞，已经二十六岁了。", .6, facts=['ios', 'glibc']),
  n("Many of this autumn's break-ins needed no genius. | AI tools simply try every old window in the street.", "这个秋天的许多入侵，并不需要天才。 | AI工具只是把整条街的旧窗户挨个推一遍。", .5, facts=['krebs']),
  n("So do the boring thing. Install the updates, | and don't use one key for everything.", "所以，去做那件无聊的事：装好更新， | 别用一把钥匙开所有的门。", .8)], .3),
 ('eye', 1.6, [
  n("Seventh door. This one has a peephole. | It matters which side you're on.", "第七扇门。这扇有猫眼。 | 要紧的是，你在哪一边。", .6),
  n("Canada passed a law that can make online services | keep the traces of your messages for up to six months. | Not what you said. But when, and to whom.", "加拿大通过了一项法律，可以要求网络服务商 | 把你通信的痕迹保存最多六个月。 | 不是你说了什么，而是何时、和谁。", .5, facts=['c22']),
  n("The government calls that balanced. | A Canadian VPN company is packing its bags.", "政府说，这很平衡。 | 一家加拿大VPN公司正在收拾行李。", .6, facts=['c22', 'windscribe']),
  n("In Amsterdam, a court told Meta to stop selling its camera glasses, | because nobody around them can tell who is filming. | Meta will appeal.", "在阿姆斯特丹，法院要求Meta停售带摄像头的眼镜， | 因为旁边的人看不出谁在拍。 | Meta将上诉。", .6, facts=['glasses']),
  n("And from the first of January, big companies in California | must let you speak to a human being. | Your call is important to them.", "而从1月1日起，加州的大公司 | 必须让你有真人可以说话。 | 您的来电对他们非常重要。", .8, facts=['human'])], .3),
 ('library', 1.6, [
  n("Eighth door. The most popular story of the month, | with 4,052 votes, was a goodbye.", "第八扇门。本月得票最多的帖子， | 4052票，是一封告别信。", .6, facts=['anna_votes']),
  n("Anna's Archive was a way to millions of books and papers, | free for everyone, and without asking the publishers.", "“安娜的档案”，曾是通往数百万本书和论文的入口： | 对所有人免费，也没有问过出版商。", .5, facts=['anna']),
  n("On the sixteenth, its volunteers were locked out of their own servers. | Nobody has said who did it.", "16日，志愿者们被锁在了自己的服务器外面。 | 是谁干的，没有人出来承认。", .7, facts=['anna_end']),
  n("Most of it had been copied long before, by people all over the place. | Two days later, they were working out who would keep what.", "大部分内容，早就被各地的人复制过了。 | 两天后，他们已经在商量：谁来保管哪一份。", .8, facts=['anna_end', 'swarm'])], .2),
 ('fee', .5, [
  n("Another favourite was about a fee. Through GitHub, | somebody gave a thousand dollars to a free map of the world. | GitHub kept a fee of a thousand dollars.", "另一个热帖，讲的是一笔手续费。有人通过GitHub， | 给一个免费的世界地图项目捐了一千美元。 | GitHub收了一千美元手续费。", .9, facts=['github']),
  n("It was a bug. They have paid it back.", "那是个程序错误。钱已经退还了。", .8, facts=['github'])], .3),
 ('cuba', 2.6, [
  n("Ninth door. There is no chocolate behind this one.", "第九扇门。这扇门后，没有巧克力。", 1.3),
  n("On the twenty-eighth, the United States bombed a shipyard in Havana. | It was the most serious attack on Cuba since 1961.", "28日，美国轰炸了哈瓦那的一处造船厂。 | 这是1961年以来，对古巴最严重的一次攻击。", .7, facts=['cuba']),
  n("Washington spoke of a threat from drones and missiles, | and gave no evidence. Cuba denies it.", "华盛顿称受到无人机和导弹的威胁， | 但没有拿出证据。古巴予以否认。", .8, facts=['cuba']),
  n("No story of the month had more comments: 2,425.", "这个月，没有哪个帖子的评论比它更多：2425条。", 2.0, facts=['cuba_n'])], .5),
 ('people', 1.8, [
  n("Tenth door: the people themselves. | A Japanese dictionary has chosen its word of the year. | Gyurareru: to be overtaken by an AI.", "第十扇门：人们自己。 | 日本一家辞典选出了年度词汇： | “ギュられる”，被AI超过。", .5, facts=['gyu']),
  n("Another dictionary chose an ending for words. | It means: tired of.", "另一家辞典选的，是一个词尾， | 意思是：……累了。", .8, facts=['gyu']),
  n("Somebody on Hacker News wrote that they were exhausted. | 2,129 votes.", "Hacker News上，有人写道，自己精疲力尽。 | 2129票。", .7, facts=['tired']),
  n("Somebody else noticed that everyone is building something, | and no one is using anything.", "还有人发现：人人都在造东西， | 却没有人在用。", .6, facts=['building']),
  n("A whole table of chocolates, | and everyone is in the kitchen.", "满满一桌巧克力， | 人人却都在厨房里忙。", 1.0)], .3),
 ('bye', 3.2, [
  n("Behind the eleventh door, only the shapes are left.", "第十一扇门后，只剩下形状。", 1.4),
  n("Warren Buffett, who was patient. | Michael Caine, who made a hundred and sixty films.", "沃伦·巴菲特，他很有耐心。 | 迈克尔·凯恩，他拍了一百六十部电影。", 1.0, facts=['buffett', 'caine']),
  n("Frank Miller, who drew the Dark Knight. | Don McLean, who sang American Pie.", "弗兰克·米勒，他画了《黑暗骑士》。 | 唐·麦克莱恩，他唱了《美国派》。", 1.0, facts=['miller', 'mclean']),
  n("Chris Curry, who helped to put a computer into British classrooms. | And Clint Eastwood.", "克里斯·柯里，他帮着把电脑带进了英国的教室。 | 还有克林特·伊斯特伍德。", 2.4, facts=['curry', 'eastwood'])], .8),
 ('made', 1.8, [
  n("And now the last door. It's the biggest of all. | It wasn't the loudest. | It's everything that people made.", "现在，最后一扇门。它是最大的一扇。 | 它不是最吵的一扇。 | 里面，是人们做出来的一切。", .6, facts=['biggest']),
  n("A rocket forty storeys high came back from space, | and a tower caught both halves of it.", "一枚四十层楼高的火箭从太空归来， | 发射塔把它的两截都接住了。", .6, facts=['starship']),
  n("Ladybird, a web browser written from nothing, | now runs on Windows.", "从零写起的浏览器Ladybird， | 现在能在Windows上运行了。", .5, facts=['ladybird']),
  n("Freenet, a web that needs no servers, | reached version one on Christmas Day.", "不需要服务器的网络Freenet， | 在圣诞节这天推出了1.0版。", .5, facts=['freenet']),
  n("And there is a website of owls in towels. | I can't explain it. 638 votes.", "还有一个网站，全是裹着毛巾的猫头鹰。 | 我解释不了。638票。", 1.0, facts=['owls'])], .3),
 ('help', 1.2, [
  n("One more. On the eighth, somebody came back to say something.", "还有一件。8日，有人回来说了几句话。", .6, facts=['ten']),
  n("Ten years ago, out of work and not knowing what to do, | they had asked the strangers here for help. | People answered: take any job, and see a doctor.", "十年前，没有工作，也不知道该怎么办， | 这个人向这里的陌生人求助。 | 大家回答：先随便找份工作，再去看医生。", .6, facts=['ten']),
  n("They took a job. | Seeing a doctor took them nine years.", "工作，找到了。 | 去看医生，花了九年。", .7, facts=['ten']),
  n("Now they train beginners. | They came back to say that it had helped, to have an answer.", "现在，这个人在带新人。 | 回来是想说：当年有人回答，真的有用。", 1.1, facts=['ten']),
  n("So, who has the key? | All month, people argued about that. | But sometimes you don't need one. You knock, and somebody opens.", "那么，到底谁有钥匙？ | 整个月，人们都在争这个。 | 但有时候，你并不需要钥匙。敲敲门，就有人来开。", 2.2)], .6),
 ('end', .8, [
  n("This video was created by Uio and Claude. | Thanks for watching, and a happy new year.", "本片由Uio和Claude制作。 | 感谢观看，新年快乐。", 1.8, facts=['made'])], 1.6),
]
