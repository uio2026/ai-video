"""The narration, in English and Chinese.

"|" marks where one caption gives way to the next; English and Chinese break at the same places.
say(..., spec=True) marks a line as speculation: the picture shows a SPECULATION tag while it is spoken.
read= gives the voice a respelling where the written form misleads it (the captions keep the written form).
"""

LINES, CHAPTERS = [], []


def chapter(key, num, en, zh):
    CHAPTERS.append((len(LINES), key, num, en, zh))


def say(key, en, zh, gap=0.6, read=None, spec=False):
    assert en.count("|") == zh.count("|"), key
    if read:
        assert read.count("|") == en.count("|"), key
    LINES.append({"key": key, "en": en, "zh": zh, "gap": gap, "read": read or en, "spec": spec})


# ---------------------------------------------------------------- cold open
chapter("open", "", "", "")
say("o_week",
    "Every week, hundreds of millions of people ask a machine a question,| and it answers in their own language.",
    "每周都有数亿人向一台机器提问，|而它用提问者自己的语言回答。", 0.5)
say("o_does",
    "It writes code, drafts letters, reads medical scans and paints pictures from a sentence.| Fifteen years ago, almost none of this worked.",
    "它会写代码、起草信件、读医学影像，还能凭一句话画出图来。|十五年前，这些几乎都做不到。", 0.7)
say("o_ask",
    "How did we get here?| What is really happening now?| And what might it mean for how we work, learn and live together?",
    "我们是怎么走到这一步的？|眼下真正发生着什么？|它又可能怎样改变我们的工作、学习和共同生活？", 1.0)

chapter("title", "", "", "")
say("t_name",
    "The age of AI.| Seventy years of ideas,| four years of boom,| and the questions they leave us.",
    "智能时代。|七十年的思想，|四年的热潮，|以及它们留给我们的问题。", 1.4)

# ---------------------------------------------------------------- part one: history
chapter("ideas", "I", "Two ideas", "两种思路")
say("h_loom",
    "In 1843, Ada Lovelace wrote that Charles Babbage's Analytical Engine could weave algebraic patterns,| the way a loom weaves flowers and leaves.",
    "1843年，阿达·洛芙莱斯写道：查尔斯·巴贝奇的分析机能编织代数的图案，|就像织布机织出花朵和叶子。")
say("h_order",
    "But it could not originate anything, she added.| It could only do what we know how to order it to perform.",
    "但她补充说，它不能创造任何东西，|只能执行我们知道如何命令它去做的事。", 0.8)
say("h_turing",
    "A century later, Alan Turing called this Lady Lovelace's objection, and argued with it.| In 1950 he asked whether machines can think.",
    "一个世纪后，艾伦·图灵把这称为“洛芙莱斯夫人的异议”，并与之争辩。|1950年，他提出了一个问题：机器能思考吗？")
say("h_child",
    "Instead of programming an adult mind, he suggested,| why not build a child's mind,| and teach it?",
    "他建议，与其编写一个成年人的头脑，|何不造一个孩子的头脑，|再去教它？", 0.8)
say("h_two",
    "Those two thoughts hold the whole story.| Tell the machine the rules,| or let it learn them from experience.",
    "这两种想法贯穿了整个故事：|把规则告诉机器，|还是让它从经验中自己学会。", 1.2)

chapter("rules", "II", "Rules", "规则")
say("r_dart",
    "In the summer of 1956, a small group met at Dartmouth College.| Their proposal, by John McCarthy, Marvin Minsky, Nathaniel Rochester and Claude Shannon,| gave the field its name:| artificial intelligence.",
    "1956年夏天，一小群人聚在达特茅斯学院。|他们的提案出自约翰·麦卡锡、马文·明斯基、纳撒尼尔·罗切斯特和克劳德·香农之手，|为这个领域起了名字：|人工智能。")
say("r_symbols",
    "For thirty years the leading approach was symbolic.| Describe the world in symbols,| and thinking as rules for combining them.",
    "此后三十年，主流方法是“符号主义”：|用符号描述世界，|把思考看作组合这些符号的规则。")
say("r_promise",
    "Programs proved theorems, played checkers and solved algebra problems.| In 1965, Herbert Simon predicted that within twenty years,| machines would be able to do any work a man can do.",
    "程序证明了定理，下了跳棋，解出了代数题。|1965年，赫伯特·西蒙预言：二十年内，|机器将能做人能做的任何工作。", 0.8)
say("r_winter",
    "They could not.| The real world was too large and too messy for hand-written rules.| In the 1970s, funding was cut in Britain and the United States.| The cold years became known as an AI winter.",
    "它们做不到。|真实世界太大、太杂乱，手写的规则应付不来。|20世纪70年代，英国和美国削减了经费。|那段寒冷的岁月后来被称为“AI 寒冬”。", 0.8)
say("r_expert",
    "In the 1980s, AI came back as expert systems:| thousands of if-then rules collected from specialists.| One, at Digital Equipment Corporation, configured computer orders,| and was reported to save the company tens of millions of dollars a year.",
    "20世纪80年代，AI 以“专家系统”的面目回归：|成千上万条从专家那里收集来的“如果……就……”规则。|数字设备公司的一个系统负责配置计算机订单，|据报道每年为公司节省数千万美元。")
say("r_break",
    "But rules break at their edges, and people have to write every one.| When the market for specialised AI computers collapsed in 1987,| a second winter set in.",
    "可是规则一到边界就会失灵，而且每一条都得有人来写。|1987年，专用 AI 计算机的市场崩溃，|第二次寒冬随之到来。", 1.2)

chapter("learning", "III", "Learning", "学习")
say("l_percept",
    "The other idea never quite disappeared.| In 1958, Frank Rosenblatt's perceptron learned to tell simple shapes apart| by adjusting the strengths of connections between artificial neurons.",
    "另一种思路从未真正消失。|1958年，弗兰克·罗森布拉特的感知机学会了区分简单的图形，|靠的是调整人工神经元之间连接的强弱。")
say("l_backprop",
    "In 1986, David Rumelhart, Geoffrey Hinton and Ronald Williams showed how networks with several layers could learn:| pass the error backwards,| and nudge every connection a little.",
    "1986年，戴维·鲁梅尔哈特、杰弗里·辛顿和罗纳德·威廉姆斯展示了多层网络如何学习：|把误差向后传递，|再把每一个连接都微调一点点。")
say("l_cheque",
    "By the late 1990s, networks built by Yann LeCun and his colleagues were reading handwritten numbers on bank cheques.",
    "到20世纪90年代末，杨立昆和同事们打造的网络已经在识别银行支票上的手写数字。")
say("l_missing",
    "What was missing was data,| and the computing power to learn from it.",
    "缺的是数据，|以及从数据中学习所需的算力。", 0.8)
say("l_imagenet",
    "Fei-Fei Li's ImageNet project gathered more than fourteen million labelled photographs.| In 2012, a network called AlexNet, trained on two graphics cards,| won the ImageNet challenge by a wide margin.",
    "李飞飞的 ImageNet 项目收集了一千四百多万张标注好的照片。|2012年，一个名为 AlexNet 的网络在两块显卡上训练，|以巨大的优势赢得了 ImageNet 挑战赛。")
say("l_deep",
    "Within a few years, deep learning took over speech recognition, translation and vision.| In 2016, AlphaGo defeated Lee Sedol, one of the strongest Go players in the world.",
    "短短几年内，深度学习接管了语音识别、翻译和视觉。|2016年，AlphaGo 战胜了世界顶尖围棋棋手之一李世石。", 0.8)
say("l_attention",
    "Then, in 2017, eight researchers at Google published a paper called Attention Is All You Need.| Their Transformer lets every word in a passage look at every other word at once,| and it can be trained in parallel on enormous amounts of text.",
    "接着在2017年，谷歌的八位研究者发表了论文《Attention Is All You Need》。|他们提出的 Transformer 让一段文字里的每个词同时关注其他所有词，|还能在海量文本上并行训练。")
say("l_scale",
    "And researchers noticed something surprising.| As models, data and computing grew together, performance improved along smooth, predictable curves.| Scale itself became a strategy.",
    "研究者们还注意到一件出人意料的事：|当模型、数据和算力一起增长时，性能沿着平滑、可预测的曲线提升。|“规模”本身成了一种策略。", 1.4)

# ---------------------------------------------------------------- part two: the boom
chapter("talk", "IV", "The conversation", "对话")
say("b_gpt3",
    "In 2020, GPT-3, with a hundred and seventy-five billion parameters, wrote fluent paragraphs| and picked up new tasks from a few examples.| Outside the field, few people noticed.",
    "2020年，拥有1750亿个参数的 GPT-3 能写出流畅的段落，|还能从几个例子中学会新任务。|但在圈子之外，很少有人注意到。",
    read="In 2020, GPT-3, with a hundred and seventy-five billion parameters, wrote fluent paragraphs| and picked up new tasks from a few examples.| Outside the field, few people noticed.")
say("b_chat",
    "On the thirtieth of November 2022, OpenAI released ChatGPT as a free research preview.| Within about two months it was estimated to have a hundred million users,| then the fastest start of any consumer app.",
    "2022年11月30日，OpenAI 把 ChatGPT 作为免费的研究预览版发布。|大约两个月后，它的用户估计已达一亿，|是当时增长最快的消费类应用。")
say("b_weekly",
    "By October 2025, OpenAI reported eight hundred million weekly users.| Rivals came quickly:| Google's Gemini, Anthropic's Claude, Meta's open Llama models,| and from China, DeepSeek and Alibaba's Qwen.",
    "到2025年10月，OpenAI 公布的周用户数达到八亿。|竞争者接踵而至：|谷歌的 Gemini、Anthropic 的 Claude、Meta 开放的 Llama 模型，|还有来自中国的 DeepSeek 和阿里巴巴的通义千问。",
    read="By October 2025, OpenAI reported eight hundred million weekly users.| Rivals came quickly:| Google's Gemini, Anthropic's Claude, Meta's open Llama models,| and from China, DeepSeek and Alibaba's Chwen.", gap=1.2)

chapter("scale", "V", "Scale", "规模")
say("s_compute",
    "Behind the chatbots is a race for computing power.| Since 2010, the computation used to train the largest models has grown four to five times every year.| That is roughly ten thousand times in six years.",
    "聊天机器人背后，是一场算力竞赛。|自2010年以来，训练最大模型所用的计算量每年增长四到五倍，|六年下来大约是一万倍。")
say("s_cost",
    "At the same time, using AI became far cheaper.| The price of answers at the level of GPT-3.5 fell more than two hundred and eighty times| between late 2022 and late 2024.",
    "与此同时，使用 AI 变得便宜得多。|达到 GPT-3.5 水平的回答，价格下降了两百八十多倍，|时间仅在2022年底到2024年底之间。",
    read="At the same time, using AI became far cheaper.| The price of answers at the level of GPT-three-point-five fell more than two hundred and eighty times| between late 2022 and late 2024.")
say("s_deepseek",
    "In January 2025, the Chinese lab DeepSeek released R1, a reasoning model with open weights,| said to match leading American systems at a fraction of the cost.| In a single day, Nvidia lost nearly six hundred billion dollars in market value.",
    "2025年1月，中国实验室 DeepSeek 发布了开放权重的推理模型 R1，|据称以一小部分成本达到了美国领先系统的水平。|英伟达的市值一天之内蒸发了近六千亿美元。")
say("s_reason",
    "Models also learned to think before they answer.| Reasoning models, trained with reinforcement learning, work through a problem step by step.| In July 2025, systems from Google DeepMind and OpenAI reached gold-medal level at the International Mathematical Olympiad.",
    "模型还学会了先思考、再回答。|经过强化学习训练的推理模型，会一步一步地解决问题。|2025年7月，谷歌 DeepMind 和 OpenAI 的系统在国际数学奥林匹克竞赛中达到了金牌水平。", 1.2)

chapter("media", "VI", "Beyond words", "不止文字")
say("w_noise",
    "The same methods learned pictures, sound and video.| A diffusion model starts from pure noise, and removes it step by step until an image appears.| Every picture in this film settles out of noise in the same spirit.",
    "同样的方法也学会了图像、声音和视频。|扩散模型从纯粹的噪声出发，一步步去掉噪声，直到图像浮现。|这部影片里的每一幅画面，也都以同样的方式从噪声中沉淀成形。")
say("w_video",
    "In 2024, video models made a minute of moving scenes from a sentence.| In 2025, Google's Veo 3 generated video with matching dialogue and sound.",
    "2024年，视频模型能凭一句话生成一分钟的动态画面。|2025年，谷歌的 Veo 3 生成的视频已经带有同步的对白和声音。",
    read="In 2024, video models made a minute of moving scenes from a sentence.| In 2025, Google's Vay-oh 3 generated video with matching dialogue and sound.", gap=1.2)

chapter("agents", "VII", "Agents", "智能体")
say("a_tools",
    "The next step was action.| An AI agent is a model that uses tools:| it can search the web, run code, operate a computer,| and keep working towards a goal.",
    "下一步是行动。|AI 智能体就是会使用工具的模型：|它能搜索网络、运行代码、操作电脑，|并朝着目标持续工作。")
say("a_code",
    "Software changed first.| Coding agents write, test and fix large parts of programs.| In Stack Overflow's 2025 survey, eighty-four percent of developers used or planned to use AI tools.",
    "软件业最先改变。|编程智能体能编写、测试和修复程序的大部分内容。|在 Stack Overflow 2025年的调查中，84%的开发者正在或打算使用 AI 工具。")
say("a_metr",
    "The research group METR measures how long a task, in human working time, an agent can complete half the time.| From 2019 to 2025, that length doubled about every seven months, and lately faster.| Yet agents still make mistakes that a careful person would not.",
    "研究机构 METR 衡量的是：智能体有一半把握完成的任务，换成人来做需要多长时间。|从2019年到2025年，这个时长大约每七个月翻一番，最近还更快。|然而，智能体仍会犯一些细心的人不会犯的错误。",
    read="The research group Meter measures how long a task, in human working time, an agent can complete half the time.| From 2019 to 2025, that length doubled about every seven months, and lately faster.| Yet agents still make mistakes that a careful person would not.", gap=1.2)

chapter("money", "VIII", "Money and power", "资本与电力")
say("m_invest",
    "Money followed.| Stanford's AI Index counts three hundred and forty-five billion dollars of private investment in AI in 2025,| more than double the year before.| Eighty-three percent of it went to companies in the United States.",
    "资本随之涌入。|据斯坦福《AI 指数》统计，2025年全球 AI 私人投资达3450亿美元，|是前一年的两倍多，|其中83%流向了美国公司。")
say("m_capex",
    "The largest firms are building on an industrial scale.| From July to September 2026, Microsoft alone spent thirty-nine billion dollars on data centres and equipment,| twice as much as a year earlier.| In October 2025, Nvidia became the first company valued at five trillion dollars.",
    "大公司正以工业规模大兴土木。|2026年7月到9月，仅微软一家就在数据中心和设备上花了390亿美元，|是一年前的两倍。|2025年10月，英伟达成为第一家市值达到五万亿美元的公司。")
say("m_energy",
    "In 2024, data centres used about one and a half percent of the world's electricity.| The International Energy Agency expects their demand to more than double by 2030,| driven mostly by AI.",
    "2024年，数据中心消耗了全球约1.5%的电力。|国际能源署预计，到2030年这一需求将增长一倍以上，|主要由 AI 推动。")
say("m_bubble",
    "Some investors warn of a bubble, like the railway mania of the 1840s or the dot-com years.| Others say the demand is real.| Both can be true:| a technology can change the world and still be overvalued for a while.",
    "有投资者警告这是泡沫，就像19世纪40年代的铁路狂热或互联网泡沫时期。|也有人说需求是真实的。|两者可能都对：|一项技术可以改变世界，同时在一段时间里被高估。", 1.2)

chapter("everyday", "IX", "Everyday use", "日常")
say("d_use",
    "In 2025, eighty-eight percent of organisations surveyed said they used AI somewhere in their work,| up from fifty-five percent two years earlier.",
    "2025年，88%的受访机构表示在工作中的某个环节使用了 AI，|两年前这一比例是55%。")
say("d_uneven",
    "But use is uneven.| Rich countries and younger, more educated workers adopted first,| and many companies are still looking for a clear return.",
    "但普及并不均衡。|富裕国家，以及更年轻、受教育程度更高的劳动者率先采用，|许多公司仍在寻找明确的回报。")
say("d_strange",
    "And the systems remain strange.| They can solve olympiad problems and still miscount the letters in a word.| They can sound certain while being wrong.",
    "而且这些系统依然古怪。|它们能解奥数题，却可能数错一个单词里有几个字母。|它们可能一本正经地说错话。", 1.4)

# ---------------------------------------------------------------- part three: what comes next
chapter("next", "X", "What comes next", "接下来")
say("n_mark",
    "What happens next is not yet written.| From here on, we separate what has been measured from what is forecast,| and mark speculation as speculation.",
    "接下来会发生什么，尚无定论。|从这里开始，我们会把已经测量到的和预测的分开，|并把推测明确标注为推测。", 1.0)
say("j_exposed",
    "Start with work.| In 2024, the International Monetary Fund estimated that almost forty percent of jobs worldwide are exposed to AI,| and about sixty percent in advanced economies.| Exposed does not mean replaced:| some jobs will be helped, others partly automated.",
    "先说工作。|2024年，国际货币基金组织估计，全球近40%的工作岗位会受到 AI 影响，|在发达经济体中约为60%。|受影响不等于被取代：|有些工作会得到助力，有些则会被部分自动化。")
say("j_evidence",
    "The early evidence is mixed.| In one study, an AI assistant raised the productivity of customer-support agents by fourteen percent, and most for newer workers.| But by mid-2026, employment of 22 to 25 year olds in the most exposed jobs, such as software development,| was nineteen percent behind that of their peers in other jobs.",
    "早期证据好坏参半。|一项研究发现，AI 助手让客服人员的效率提高了14%，新手提高得最多。|但到2026年年中，在软件开发等受影响最大的职业中，22到25岁年轻人的就业|比其他职业的同龄人落后了19%。",
    read="The early evidence is mixed.| In one study, an AI assistant raised the productivity of customer-support agents by fourteen percent, and most for newer workers.| But by mid-2026, employment of twenty-two to twenty-five year olds in the most exposed jobs, such as software development,| was nineteen percent behind that of their peers in other jobs.")
say("j_future",
    "Economists disagree about what comes next.| Some expect a slow change, like electricity, which took decades to reshape factories.| Others think AI able to do most office work could arrive within years,| and that societies should prepare now.",
    "经济学家对接下来的走向看法不一。|有人预计变化会很缓慢，就像电力花了几十年才改造了工厂。|也有人认为，能胜任大部分办公室工作的 AI 可能几年内就会出现，|社会应当现在就做好准备。", 1.2, spec=True)

chapter("science", "XI", "Science and medicine", "科学与医学")
say("x_fold",
    "In science, AI has already changed one field.| AlphaFold predicts the shape of a protein from its sequence,| and its public database holds more than two hundred million predicted structures.",
    "在科学领域，AI 已经改变了一门学科。|AlphaFold 能根据蛋白质的序列预测它的形状，|它的公共数据库收录了两亿多个预测结构。")
say("x_nobel",
    "In 2024, Demis Hassabis and John Jumper shared the Nobel Prize in Chemistry for it, with David Baker.| The same year, John Hopfield and Geoffrey Hinton won the Nobel Prize in Physics,| for the foundations of neural networks.",
    "2024年，德米斯·哈萨比斯和约翰·江珀因此与戴维·贝克分享了诺贝尔化学奖。|同一年，约翰·霍普菲尔德和杰弗里·辛顿获得诺贝尔物理学奖，|以表彰他们为神经网络奠定的基础。")
say("x_med",
    "In medicine, the US Food and Drug Administration has authorised more than a thousand AI-enabled devices,| most of them for reading medical images.",
    "在医学领域，美国食品药品监督管理局已批准了一千多种 AI 医疗器械，|其中大多数用于解读医学影像。")
say("x_hope",
    "Optimists imagine AI that designs drugs, runs experiments and compresses decades of research into years.| That is a hope, not yet a result.| Discoveries still need laboratories, trials and time.",
    "乐观者设想，AI 将设计药物、开展实验，把几十年的研究压缩到几年。|这是一种希望，还不是成果。|发现仍然离不开实验室、临床试验和时间。", 1.2, spec=True)

chapter("school", "XII", "Learning and creating", "学习与创作")
say("e_tutor",
    "A patient tutor is now within reach of anyone with a phone.| In a World Bank pilot in Nigeria, six weeks of after-school tutoring with an AI model| produced gains the researchers compared to up to two years of typical schooling.",
    "如今，任何有手机的人都能找到一位耐心的家教。|在世界银行于尼日利亚开展的一项试点中，六周的课后 AI 辅导|带来的进步，被研究者比作最多两年的常规学习。")
say("e_risk",
    "But a tutor that gives answers can also replace thinking.| The 2026 International AI Safety Report notes early evidence that relying on AI can weaken critical thinking.",
    "可是，直接给出答案的家教也可能取代思考。|2026年《国际 AI 安全报告》指出，已有初步证据表明，依赖 AI 可能削弱批判性思维。")
say("c_tools",
    "For artists, AI is both a new instrument and a new competitor.| This film was written, drawn and scored in code by an AI,| directed by a person.",
    "对艺术家来说，AI 既是新乐器，也是新对手。|这部影片的文字、画面和配乐都由 AI 用代码完成，|导演则是一个人。")
say("c_rights",
    "Writers, artists and news organisations have gone to court over the use of their work for training without permission.| Judges in several countries are still deciding what the law allows a machine to learn from.",
    "作家、艺术家和新闻机构因作品未经许可被用于训练而诉诸法庭。|多个国家的法官仍在裁定：法律允许机器从什么中学习。", 1.2)

chapter("risk", "XIII", "Risks", "风险")
say("k_now",
    "Some harms are already here.| Cloned voices and fake images are used for fraud and harassment.| Models can repeat the biases in their data, and spread confident mistakes.",
    "有些危害已经出现。|克隆的声音和伪造的图像被用于诈骗和骚扰。|模型可能复制数据中的偏见，并传播自信满满的错误。")
say("k_misuse",
    "The International AI Safety Report, written with more than a hundred experts, also finds AI being used in real cyberattacks,| and concern that it could help someone develop biological weapons,| while stressing deep uncertainty about how much these risks have grown.",
    "由一百多位专家参与撰写的《国际 AI 安全报告》还发现，AI 已被用于真实的网络攻击，|并担忧它可能帮助有人研制生物武器，|同时强调，这些风险究竟增加了多少，仍有很大的不确定性。")
say("k_power",
    "There are quieter risks too:| power and wealth gathered in a few companies and countries,| and the energy and water that data centres consume.",
    "还有一些不那么显眼的风险：|权力和财富集中到少数公司和国家手中，|以及数据中心消耗的能源和水。")
say("k_control",
    "Further out lies a deeper question.| If AI systems come to surpass people at most tasks, will we still be able to understand and control them?| Some leading researchers count this among the most serious risks we face.| Others think it is distant, or overstated.",
    "更远处，还有一个更深的问题：|如果 AI 系统在大多数任务上超过了人，我们还能理解并控制它们吗？|一些顶尖研究者认为这是人类面临的最严重风险之一。|也有人认为它还很遥远，或者被夸大了。", 1.2, spec=True)

chapter("rulesai", "XIV", "Rules for AI", "治理")
say("g_safety",
    "Safety research tries to make systems honest, robust and controllable:| testing them for dangerous abilities,| looking inside the network to see how it works,| and training models to follow clear principles.",
    "安全研究致力于让系统诚实、可靠、可控：|测试它们是否具备危险能力，|深入网络内部看它如何运作，|并训练模型遵循清晰的原则。")
say("g_eu",
    "Governments have begun to act.| The European Union's AI Act came into force in 2024, banning some uses and setting duties for general-purpose models.| In 2026, its rules for high-risk uses were postponed to the end of 2027.",
    "各国政府已开始行动。|欧盟《人工智能法》于2024年生效，禁止了某些用途，并为通用模型规定了义务。|2026年，其中针对高风险用途的规则被推迟到2027年底。")
say("g_world",
    "Since September 2025, China has required AI-generated content to be labelled.| In the United States, federal policy has favoured speed and voluntary standards, while some states write their own laws.| Summits from Bletchley Park in 2023 to New Delhi in 2026 keep governments talking,| but there is no global agreement.",
    "自2025年9月起，中国要求对 AI 生成的内容进行标识。|在美国，联邦政策偏重速度和自愿标准，一些州则自行立法。|从2023年的布莱奇利园到2026年的新德里，一次次峰会让各国保持对话，|但全球性的协议仍未达成。", 1.4)

chapter("futures", "XV", "Futures", "未来")
say("f_paths",
    "So where does this go?| Picture three paths.| In one, progress slows, and AI becomes an ordinary, useful technology, like the spreadsheet.| In another, it keeps accelerating, and transforms science and the economy within a decade.| In a third, accidents, misuse or a backlash force a pause.",
    "那么，这一切会走向哪里？|设想三条路。|第一条：进步放缓，AI 成为一项普通而有用的技术，就像电子表格。|第二条：它持续加速，在十年内改变科学和经济。|第三条：事故、滥用或强烈反弹迫使它暂停。", 0.8, spec=True)
say("f_choice",
    "Experts disagree about which is most likely, and honest forecasts are wide.| What is clear is that the outcome depends on choices:| what we build, how we test it,| who benefits, and who gets a say.",
    "哪条路最有可能，专家们意见不一，诚实的预测区间都很宽。|清楚的是，结局取决于选择：|我们造什么，怎样检验它，|谁从中受益，谁有发言权。", 1.6)

chapter("close", "", "", "")
say("z_turing",
    "At the end of his 1950 paper, Alan Turing wrote:| We can only see a short distance ahead,| but we can see plenty there that needs to be done.",
    "在1950年那篇论文的结尾，艾伦·图灵写道：|“我们只能看到前方不远的地方，|但已能看到那里有许多事情需要去做。”", 2.2)
say("z_credit",
    "This video was created by Uio and Claude Code.| Thanks for watching!",
    "本视频由 Uio 和 Claude Code 制作。|感谢观看！", 0.5)

KEYS = {x["key"]: i for i, x in enumerate(LINES)}
assert len(KEYS) == len(LINES)

if __name__ == "__main__":
    words = sum(len(x["en"].replace("|", " ").split()) for x in LINES)
    print(len(LINES), "lines,", words, "words, about", round(words / 150, 1), "minutes of speech")
