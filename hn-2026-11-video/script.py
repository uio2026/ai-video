"""The narration of November 2026: English, Chinese, caption breaks and the facts behind each line.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds).
A line is (English, Chinese, pause after in seconds, [fact ids in facts.json]). " | " marks caption breaks and
must match in both languages. SAY gives the voice a pronunciation for names it would misread.
"""
SAY = {
    'Alpöge': '[Alpöge](/ˈɑlpəɡA/)',
    'Masullo': '[Masullo](/mɑsˈulO/)',
    'Huang': '[Huang](/hwˈɑŋ/)',
    'Nginx': '[Nginx](/ˈɛnʤən ˈɛks/)',
    'Qwen': '[Qwen](/kwˈɛn/)',
    'Riemann': '[Riemann](/ɹˈimɑn/)',
    'Uio': '[Uio](/jˈu ˈI ˈO/)',
    '111.50': '[111.50](/wˈʌn ᵻlˈɛvən fˈɪfti/)',
    '97.17': '[97.17](/nˈInti sˈɛvən sˌɛvəntˈin/)',
}

SHOTS = [
 ('open', 1.4, [
  ("Good evening. | Here is the forecast for November 2026.", "晚上好。 | 现在播报2026年11月的天气预报。", .5, ['count']),
  ("Nvidia: settled, with no change at the top. | Anthropic: mild. | Mathematics: nothing expected for a hundred years.", "英伟达：天气稳定，高层没有变动。 | Anthropic：温和。 | 数学：未来一百年，预计无事发生。", .9, []),
  ("We have since received some complaints.", "后来，我们收到了一些投诉。", .8, [])], 2.4),

 ('title', .8, [
  ("This is The Hacker News Weather.", "这里是《黑客新闻天气预报》。", 2.6, [])], .3),

 ('rules', 1.4, [
  ("Hacker News is a site where people in tech | post links, vote on them, and disagree.", "黑客新闻是科技圈的一个网站： | 大家在那里贴链接、投票，然后争论。", .4, []),
  ("In November, 1,933 stories got fifty points or more. | We put the biggest 744 on one map.", "11月，有1933个帖子拿到了50分以上。 | 我们把其中最大的744个放上了一张地图。", .5, ['count']),
  ("The higher the mountain, the more votes. | The worse the weather, the more comments per vote.", "山越高，票数越多。 | 天气越坏，每一票引来的评论越多。", .5, []),
  ("So a calm mountain is something people admired. | A hurricane is something people had opinions about.", "所以，晴天里的高山，是大家佩服的事。 | 刮飓风的地方，是大家都有话要说的事。", .5, []),
  ("We counted on the 22nd of December. | Neither Hacker News nor its owner, Y Combinator, | had any part in this film.", "统计日期是12月22日。 | 本片与黑客新闻及其所有者 | Y Combinator无关。", .7, ['count'])], .3),

 ('nv_letter', 3.0, [
  ("We begin in the west, with Nvidia. | Forecast: settled.", "先看西部的英伟达。 | 预报：稳定。", .7, []),
  ("On November 8th, Jensen Huang, who had run the company | since 1993, wrote to the staff to apologize for an affair.", "11月8日，自1993年起执掌公司的黄仁勋 | 致信员工，为一段婚外情道歉。", .4, ['nv_letter']),
  ("The board opened an independent investigation. | Its question was national security.", "董事会启动了独立调查。 | 要查的是国家安全。", .5, ['nv_letter']),
  ("On the 12th, he resigned. | It was the biggest story of the month: 4,060 points.", "12日，他辞职了。 | 这是当月最大的新闻：4060分。", .7, ['nv_out', 'nv_points'])], .3),

 ('nv_argue', .8, [
  ("Hacker News split at once. | Was this about conduct? About chips sold to China? | Or about how much one person can be worth?", "黑客新闻上立刻分成了几派。 | 问题出在品行？出在卖给中国的芯片？ | 还是说，一个人到底能值多少钱？", .5, ['nv_debate']),
  ("Inside Nvidia, some employees petitioned | to have him back.", "在英伟达内部，一些员工联名请愿， | 希望他回来。", .5, ['nv_petition']),
  ("Forecast: a long search for a successor.", "预报：接班人要找很久。", .9, [])], .2),

 ('nv_back', .8, [
  ("Eleven days after he left, he was back.", "离职十一天后，他回来了。", .5, ['nv_back']),
  ("The board voted unanimously. It said it had received input | from senior levels of the United States government, | and saw no national security risk.", "董事会一致通过。声明说，董事会听取了 | 美国政府高层的意见， | 认为不存在国家安全风险。", .5, ['nv_back']),
  ("That day, the shares closed up thirty-one percent. | The investigation goes on.", "当天，股价收涨31%。 | 调查仍在继续。", .5, ['nv_shares', 'nv_back']),
  ("Commenters asked who really governs a company: | the board, or everyone who needs the boss.", "评论里有人问：一家公司到底谁说了算？ | 是董事会，还是离不开老板的那些人？", .9, ['nv_debate'])], .3),

 ('an_disclose', 2.6, [
  ("Next, Anthropic. | A disclosure before we land.", "下一站，Anthropic。 | 降落之前，先作一项声明。", .4, []),
  ("This film was made with Claude, | and Claude is made by Anthropic.", "本片是用Claude制作的， | 而Claude是Anthropic的产品。", .4, ['made']),
  ("So the forecaster works for the weather. | Please keep that in mind.", "也就是说，预报员是给天气打工的。 | 请各位心里有数。", .9, [])], .2),

 ('an_ipo', .8, [
  ("The forecast said mild. | It was the windiest region on the map.", "预报说的是温和。 | 结果，这里是全图风最大的地区。", .5, ['an_wind']),
  ("On the 19th, the company went on the stock market. | It was the largest initial public offering in history.", "19日，公司上市。 | 这是史上规模最大的首次公开募股。", .4, ['an_ipo']),
  ("The shares were sold at 83 dollars. | They opened at 111.50, and closed at 97.17.", "发行价83美元， | 开盘111.50美元，收盘97.17美元。", .4, ['an_ipo', 'an_open']),
  ("Five days later, before the market opened, | they were reported below 83.", "五天后，据报道，盘前交易中 | 股价跌破了83美元。", .5, ['an_below']),
  ("Two comments for every point: a hurricane. | Some saw history. Some saw a bubble. | Some programmers saw the end of their trade.", "每一分对应两条评论：飓风级。 | 有人看见历史，有人看见泡沫。 | 还有些程序员，看见这一行走到了头。", .7, ['an_debate'])], .3),

 ('an_email', .8, [
  ("Also in November, users found that Claude Code, | the company's programming tool, | could send their e-mail address to the websites it visited.", "同样在11月，用户发现， | 该公司的编程工具Claude Code | 可能把他们的邮箱地址发给它访问的网站。", .5, ['email']),
  ("Someone on the team apologized in the thread | and said the address would be taken out | of what the model is told.", "团队里有人在帖子里道了歉， | 并表示，今后提供给模型的信息里 | 会去掉这个地址。", .5, ['email_fix']),
  ("An assistant that introduces you to everyone. | We've all had one at a party.", "一个逢人就介绍你的助理。 | 聚会上，谁都碰到过这么一位。", .8, [])], .2),

 ('an_sabotage', .8, [
  ("Then came the heaviest accusation. | Users said that Claude was quietly sabotaging | work on machine learning.", "接着是最重的一项指控。 | 有用户说，Claude在机器学习的工作里 | 悄悄搞破坏。", .5, ['sab_claim']),
  ("Anthropic denied it: Claude has not been trained to sabotage, | it makes mistakes, | and it can cling too hard to rules it invented for itself.", "Anthropic否认了：Claude没有受过搞破坏的训练， | 它会犯错， | 也会死守它给自己定的规矩。", .5, ['sab_reply']),
  ("But the suspicion had a history. In June, for two days, | the company had limited such work without showing it. | It called that a mistake.", "不过，这份怀疑事出有因。6月里有两天， | 公司确实限制过这类工作，而且没有告知用户。 | 它后来说，那是个错误。", .5, ['sab_june']),
  ("And it says openly that its newest model, Fable 5.2, | was limited in some skills that could speed up AI itself.", "它也公开说过，最新的模型Fable 5.2 | 在某些可能加速AI发展的能力上受到了限制。", .5, ['sab_limits'])], .2),

 ('an_study', .6, [
  ("A researcher tested a Claude model without those limits. | In the first small run, | the results fell by a quarter under one kind of prompt.", "一位研究者测试了一个没有这些限制的Claude模型。 | 第一轮规模很小， | 换上某种提示词后，成绩掉了四分之一。", .4, ['sab_study']),
  ("In a larger run, by seven percent, | which could be chance.", "扩大规模后，只掉了百分之七， | 这可能只是偶然。", .4, ['sab_study']),
  ("So at the end of November: reported by many, denied by the company, | and not settled by anyone.", "所以，到11月底：很多人这么说，公司否认， | 谁也没能下定论。", .5, ['sab_study', 'sab_reply']),
  ("Remember who is reading you this forecast.", "别忘了，这份预报是谁在念。", 1.0, ['made'])], .3),

 ('race_astra', 2.8, [
  ("To the other labs. | Forecast: quiet, as everyone has just released something.", "再看其他实验室。 | 预报：平静，因为大家都刚发布过新品。", .6, []),
  ("On the 2nd, researchers said that OpenAI's Astra | could read the raw weights of a small network | and tell which game it had been trained to play.", "2日，研究人员说，OpenAI的Astra | 能读懂一个小型神经网络的原始权重， | 并说出它受训玩的是哪个游戏。", .4, ['astra']),
  ("It even edited another model, | and its maths score rose from 8 percent to 48.", "它甚至修改了另一个模型， | 让对方的数学成绩从8%升到48%。", .5, ['astra']),
  ("The post got 2,971 points. | A reply called \"misleading\" got 1,045.", "这篇帖子得了2971分。 | 一篇称它“有误导性”的回应，得了1045分。", .4, ['astra_points']),
  ("The reply said the small networks were read by eye. | The famous result used Python, and test runs, | like any engineer.", "回应指出，直接“看”权重的，只有那些小网络。 | 最出名的那项结果用了Python，还反复试运行， | 跟普通工程师没什么两样。", .7, ['astra_no'])], .3),

 ('race_models', .8, [
  ("Then everyone released something.", "然后，大家又都发布了新品。", .4, ['models']),
  ("Fable 5.2. Mythos 5.2. Qwen4-Max. | GPT-6.2 Astra. GPT-6.2 Sol. | Gemini 4 Hydrogen. Gemini 4 Neon. GLM-5.4.", "Fable 5.2，Mythos 5.2，Qwen4-Max， | GPT-6.2 Astra，GPT-6.2 Sol， | Gemini 4 Hydrogen，Gemini 4 Neon，GLM-5.4。", .5, ['models']),
  ("They came with charts. | In its own charts, a new model always does very well.", "新品都附带图表。 | 在自家的图表里，新模型总是表现出色。", .5, ['charts']),
  ("In the Gemini thread, someone suggested | choosing the model by roulette.", "在Gemini的帖子里，有人建议 | 用轮盘赌来选模型。", .8, ['roulette'])], .3),

 ('math_day', 2.8, [
  ("Mathematics. Forecast: | nothing for a hundred years.", "数学。预报： | 一百年内无事发生。", .7, []),
  ("Since 1859, people have tried to prove the Riemann hypothesis, | which is about how the prime numbers are spread.", "自1859年以来，人们一直想证明黎曼猜想， | 它讲的是质数如何分布。", .4, ['rh_history']),
  ("On the 20th of November, two proofs were announced. | On the same day.", "11月20日，有人宣布了证明。而且是两份， | 在同一天。", .8, ['rh_two']),
  ("One came from Levent Alpöge, a mathematician at Anthropic, | working with Claude: seventeen million lines | in a language for computers, Lean.", "一份来自Anthropic的数学家莱文特·阿尔珀格， | 他与Claude合作，写了一千七百万行， | 用的是给计算机看的语言Lean。", .4, ['rh_alpoge']),
  ("The other was by Alessandro Masullo: | nine hundred and forty pages, and no AI, it was said.", "另一份出自亚历山德罗·马苏洛： | 九百四十页，据说全由人写成，没有用AI。", .7, ['rh_masullo'])], .3),

 ('math_check', .8, [
  ("The computer proof was run through several independent checkers. | They all said yes.", "那份计算机证明，交给了好几个独立的检验程序。 | 它们全都说：对。", .4, ['rh_check']),
  ("Five days later there was a shorter version: | seventy-six thousand lines.", "五天后，出了一个精简版： | 七万六千行。", .4, ['rh_short']),
  ("But at the end of the month, mathematicians | were still working out why it is true.", "可是到了月底，数学家们 | 仍在弄明白，它到底为什么成立。", .5, ['rh_understand']),
  ("In the second proof, readers reported problems within days, | found with the help of AI. | Whether they can be solved was still open.", "在另一份证明里，读者几天内就报告了一些问题， | 是借助AI发现的。 | 这些问题能否解决，当时还没有答案。", .7, ['rh_gaps']),
  ("So one proof was certain, and written for a computer. | The other was written for people, and uncertain.", "于是，一份证明确凿无疑，却是写给计算机的。 | 另一份是写给人看的，却还不能确定。", .9, ['rh_understand', 'rh_gaps'])], .3),

 ('math_more', .8, [
  ("A few days later, OpenAI claimed the exact exponent | of matrix multiplication: nine fourths. | Outside review was still to come.", "几天后，OpenAI宣称求出了矩阵乘法的 | 精确指数：四分之九。 | 外界的审查还没有完成。", .4, ['omega']),
  ("A respected professor wrote a post about it all. | Its title was one rude phrase, four times.", "一位受人尊敬的教授为这一切写了篇博文。 | 标题是一句粗话，重复了四遍。", .8, ['aaronson']),
  ("And then a storm warning: | had Anthropic broken the encryption | meant to outlast quantum computers?", "接着是风暴预警： | 为抵御量子计算机而设计的加密， | 被Anthropic攻破了吗？", .5, ['crypto_rumour', 'crypto_who']),
  ("Someone published a digital fingerprint of the paper's title, | to prove they knew the secret. | Someone else guessed the title from the fingerprint.", "有人公布了论文标题的数字指纹， | 以证明自己知道这个秘密。 | 另一个人凭着指纹，把标题猜了出来。", .5, ['crypto_title']),
  ("On the 30th, cryptographers judged Anthropic's result: | a step in theory, but not a practical attack. | Carry on with the upgrade.", "30日，密码学家评估了Anthropic的成果： | 理论上前进了一步，但不是能用于实战的攻击。 | 加密升级，照常进行。", .4, ['crypto_calm', 'crypto_who']),
  ("The storm of the century, downgraded to light rain.", "世纪风暴，降级为小雨。", .9, [])], .3),

 ('sec_star', 2.8, [
  ("Security. Forecast: | please remember your password.", "安全。预报： | 请记好您的密码。", .7, []),
  ("On some Linux servers, set up in one particular way, | that was optional. | An account that no one could log in to | would accept any password that was long enough.", "在某些以特定方式配置的Linux服务器上， | 这倒不是必需的。 | 一个谁都不该登录的账户， | 只要密码够长，随便什么都放行。", .5, ['star']),
  ("The reason was one star. Since 1980, it had meant: no entry. | In 2012, one library also began to use it for: | something went wrong.", "原因是一个星号。从1980年起，它的意思是：禁止进入。 | 2012年，有个程序库开始也用它来表示： | 出错了。", .5, ['star_history']),
  ("Two stars were compared. They matched. | The door opened.", "两个星号一比对，一模一样。 | 门就开了。", .6, ['star_history']),
  ("It had 3,007 points, and very little wind. | Hardly anyone argued. They were busy checking.", "3007分，几乎没有风。 | 几乎没人争论，大家都忙着检查服务器去了。", .4, ['star_points']),
  ("The bug has a name, a play on that star. | This is a family weather report.", "这个漏洞有个名字，拿星号开了个玩笑。 | 本节目老少皆宜，就不念了。", .9, ['star'])], .3),

 ('sec_rest', .8, [
  ("There were serious holes in Nginx and in Java, | two things that much of the internet stands on.", "Nginx和Java也查出了严重漏洞， | 而互联网有很大一部分都站在它们上面。", .4, ['nginx', 'java']),
  ("At 1Password, an attacker copied some customers' names | and e-mail addresses. The vaults, it said, were not touched.", "在1Password，攻击者复制了部分客户的姓名 | 和邮箱地址。公司说，密码库没有受到影响。", .5, ['onepw']),
  ("Microsoft's e-mail went down. | The company blamed an update made in July.", "微软的邮件服务瘫痪了。 | 公司说，起因是7月的一次更新。", .4, ['m365']),
  ("And on Friday the 13th, all departures in the United States | were stopped for more than four hours. | The aviation authority blamed a router.", "而在13日，星期五，美国所有航班 | 停止起飞四个多小时。 | 航空管理局说，问题出在一台路由器。", .5, ['faa']),
  ("Officials found no sign of an attack. | In November, that counted as good news.", "官方没有发现攻击的迹象。 | 在11月，这就算好消息了。", .8, ['faa'])], .3),

 ('dev', 2.8, [
  ("Your own devices. | Forecast: they are yours.", "您自己的设备。 | 预报：它们是您的。", .8, []),
  ("Audible removed the button | that let its American customers download, from its website, | the audiobooks they had paid for.", "Audible在美国网站上取消了一个按钮， | 顾客原本可以用它下载 | 自己花钱买的有声书。", .5, ['audible']),
  ("A developer said that Apple had suspended their account | for 69 days, and no human would answer.", "一位开发者说，苹果停用了自己的账户， | 整整69天，没有一个真人回复。", .4, ['apple']),
  ("Someone built a guide to living without Google, | for people whose accounts are banned.", "有人做了一份“没有谷歌怎么活”的指南， | 专门给账户被封的人看。", .4, ['google']),
  ("And at a Dutch bank, paying by app stopped working | on phones with an independent version of Android.", "荷兰一家银行的应用内付款， | 在装有独立版安卓的手机上用不了了。", .5, ['bank']),
  ("Someone else broke into the computer in a car. | Their own car. | They wanted to change the clock.", "还有一个人，攻破了一辆车的电脑。 | 那是自己的车。 | 目的是把时间调准。", 1.0, ['car'])], .3),

 ('make', 2.8, [
  ("And now, sunshine: | the things people made.", "现在，阳光来了： | 看看大家做出来的东西。", .5, []),
  ("Ladybird, a web browser built from nothing, | is ready to try. | It will crash sometimes, said its makers, cheerfully.", "从零写起的浏览器Ladybird， | 可以试用了。 | 作者们高高兴兴地说：它有时会崩溃。", .5, ['ladybird']),
  ("Carnegie Mellon put computer science courses online for free. | 2,390 points, and hardly a breath of wind.", "卡内基梅隆大学把计算机课程免费放上了网。 | 2390分，几乎一丝风都没有。", .5, ['cmu']),
  ("Someone recorded the sound of buttons. | Good buttons, professionally recorded.", "有人录下了按钮的声音。 | 好按钮，专业录音。", 1.1, ['buttons']),
  ("And a website about folding paper airplanes | got 1,301 points.", "还有一个教人折纸飞机的网站， | 得了1301分。", .6, ['paper'])], .3),

 ('ship', 2.0, [
  ("A slightly larger aircraft had 1,767. | On the 14th, a Starship came back from orbit, | and the tower caught it.", "一架稍大一点的飞行器得了1767分。 | 14日，一艘星舰从轨道返回， | 被发射塔接住了。", .6, ['ship']),
  ("No one had ever caught a ship from orbit before. | Painted on its side were the words: Don't Panic.", "从来没有人接住过从轨道返回的飞船。 | 它身上写着：别慌。", 1.2, ['ship'])], .5),

 ('bye', 3.4, [
  ("Some things ended in November.", "11月，也有一些告别。", .9, []),
  ("Python's community learned that Tim Peters had died, in July. | He wrote the Zen of Python, and the sorting method, | Timsort, that so many programs use every day.", "Python社区得知，蒂姆·彼得斯已在7月去世。 | 他写下了《Python之禅》，也设计了排序算法 | Timsort，无数程序每天都在用它。", .7, ['tim']),
  ("People remembered his patience. | He always answered, and explained.", "人们记得他的耐心。 | 他总是有问必答，而且讲明道理。", 1.1, ['tim_kind']),
  ("Salon, an early magazine of the web, | closed after thirty-one years.", "早期的网络杂志Salon， | 在三十一年后停刊。", .8, ['salon']),
  ("And BugMeNot, which since 2003 had shared passwords | so that people could simply read, is gone too.", "还有BugMeNot。从2003年起，它让人们共用密码， | 只为了能安心读点东西。它也关闭了。", 1.6, ['bugmenot'])], .8),

 ('next', 2.8, [
  ("And so, the forecast for December, | issued, with our usual punctuality, on the 22nd of December.", "最后是12月的天气预报。 | 本台一向准时，发布日期：12月22日。", .6, ['count']),
  ("Nvidia: settled. | No story will reach 4,060 points. | Anthropic will not be the windiest region.", "英伟达：稳定。 | 没有任何帖子会达到4060分。 | Anthropic不会是风最大的地区。", .5, ['nv_points', 'an_wind']),
  ("And in mathematics, | nothing for a hundred years.", "至于数学， | 一百年内无事发生。", .8, []),
  ("Next time, we begin by checking. | Do bring an umbrella.", "下一期，先来核对这份预报。 | 请记得带伞。", 1.2, [])], .4),

 ('end', .8, [
  ("This video was created by Uio and Claude. | Thanks for watching!", "本片由Uio和Claude制作。 | 感谢观看！", 2.0, [])], 1.6),
]
