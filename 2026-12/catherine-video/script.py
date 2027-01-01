"""The narration in Russian, Chinese and English, the description of the voice, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is n(Russian, Chinese, English, pause after). " | " marks the
caption breaks and must match in all three languages. {564|пятьсот шестьдесят четыре} shows the first part and speaks the second.
Russian and Chinese are on the picture; English goes into a subtitle file and into translation.md.
"""
import os
NAME, TITLE = 'The-Dark-Layer', 'Тёмный слой · The Dark Layer · 深色的那一层'
WORKERS, CRF = int(os.environ.get('WORKERS', 3)), 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'art': ['art.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
VOICE = ("A Russian man of about seventy with a low, warm, slightly hoarse voice and clear, educated Petersburg pronunciation. A gem cutter who has worked at the same bench for fifty years and talks while he works, without looking up. Unhurried, dry, observant, with a smile that one hears and doesn't see. Close to the microphone, speaking to one visitor. Never theatrical, never like an announcer or an advertisement.",
         "Садитесь поближе, только свет не загораживайте. Камень торопиться не любит, и я тоже. Сначала смотришь на него неделю, потом режешь один день, а потом ещё неделю жалеешь.", 105)
def n(ru, zh, en, pause=.55, **o): return ru, zh, en, pause, o
SHOTS = [
 ('order', 2.2, [
  n("Заказ такой: камея. Портрет императрицы, в профиль. | И подпись: «Екатерина Великая».", "订单是这样写的：浮雕宝石一枚，女皇侧面像。 | 题字：“叶卡捷琳娜大帝”。", "The order says: one cameo. Portrait of an empress, in profile. | And an inscription: “Catherine the Great”.", .9),
  n("Профиль я вырежу. А вот с подписью трудность. | Сама она этого слова не приняла.", "侧面像我来刻。可这题字，有点难办。 | “大帝”这两个字，她自己没有接受。", "The profile I can cut. The inscription is a difficulty. | She herself did not accept that word.", .9),
  n("Сказала: пусть решает потомство. | То есть, извините, мы с вами.", "她说：让后人去评判吧。 | 也就是说，不好意思，是您和我。", "Let posterity decide, she said. | That is to say, pardon me, you and I.", 1.2)], .2),
 ('title', 4.6, [], .2),
 ('stone', .6, [
  n("Вот камень. Сверху белый слой. Под ним медовый. | А в самом низу тёмный. Запомните его.", "就是这块石头。上面一层是白的，下面一层是蜜色的。 | 最底下，是深色的。请记住它。", "Here is the stone. A white layer on top. Honey under it. | And at the very bottom, a dark one. Remember it.", 1.4)], .2),
 ('sophie', .7, [
  n("Начнём с того, что она не Екатерина. | И не русская.", "先说一件事：她本来不叫叶卡捷琳娜。 | 也不是俄国人。", "To begin with, she isn't Catherine. | And she isn't Russian.", .8),
  n("София Августа Фредерика, принцесса из Штеттина. | В четырнадцать лет её везут в Россию, показать наследнику престола.", "索菲娅·奥古斯塔·弗雷德里卡，斯德丁的一位公主。 | 十四岁时，她被送到俄国，给皇位继承人过目。", "Sophie Auguste Friederike, a princess from Stettin. | At fourteen she is taken to Russia, to be shown to the heir to the throne.", .8),
  n("Ей дают трёх учителей: веры, русского языка и танцев.", "给她请了三位老师：一位教信仰，一位教俄语，一位教跳舞。", "She is given three teachers: for the faith, for Russian and for dancing.", .7),
  n("Русский она учит по ночам, когда все спят. Босиком. | В комнате тепло, а про здешний климат она ещё ничего не знает.", "俄语，她是夜里学的，等大家都睡了，光着脚。 | 屋里很暖和，而这里的气候，她还一无所知。", "Russian she learns at night, when everyone is asleep. Barefoot. | The room is warm, and she knows nothing yet about the climate here.", .9),
  n("На пятнадцатый день она слегла. Плеврит. | Чуть не умерла.", "第十五天，她病倒了。胸膜炎。 | 差一点就没命了。", "On the fifteenth day she fell ill. Pleurisy. | She very nearly died.", 1.0),
  n("Мать хочет позвать лютеранского пастора. | А дочь просит русского священника.", "母亲想请一位路德宗牧师来。 | 女儿却要见那位俄国神父。", "Her mother wants to send for a Lutheran pastor. | The daughter asks for the Russian priest.", .8),
  n("Ей четырнадцать, она еле дышит, | и она уже знает, где будет жить.", "她十四岁，几乎喘不过气来， | 却已经知道自己要在哪里活下去。", "She is fourteen, she can hardly breathe, | and she already knows where she is going to live.", 1.0),
  n("Летом её крестят заново. | Вот теперь она Екатерина.", "那年夏天，她改信了东正教。 | 现在，她才叫叶卡捷琳娜。", "That summer she is received into the Russian church. | And now she is Catherine.", 1.2)], .3),
 ('rat', .7, [
  n("Муж ей достался особенный. | Взрослый человек, играет в солдатиков.", "她的丈夫，有点特别。 | 一个大人，还在玩玩具兵。", "The husband she got was a special one. | A grown man who plays with toy soldiers.", .8),
  n("Однажды она входит к нему, а посреди комнаты | висит крыса. По всем правилам военной казни.", "有一天她走进他的房间，看见屋子正中 | 吊着一只老鼠。完全按军法处决的规矩。", "One day she walks into his room, and in the middle of it | hangs a rat. With all the ceremony of a military execution.", 1.0),
  n("Крыса, объясняет он, забралась в картонную крепость | и съела двух часовых.", "他解释说，这只老鼠爬进了纸板做的要塞， | 吃掉了两名哨兵。", "The rat, he explains, climbed into his cardboard fortress | and ate two sentries.", .9),
  n("Был суд. Был приговор. | Висеть три дня, в назидание остальным.", "审判过了，也宣判了。 | 吊三天，以儆效尤。", "There was a trial. There was a sentence. | To hang for three days, as a lesson to the others.", .9),
  n("Екатерина рассмеялась. Он обиделся. | А крысу, пишет она, даже не выслушали.", "叶卡捷琳娜笑了出来，他生气了。 | 而那只老鼠，她写道，连申辩的机会都没有。", "Catherine laughed. He was offended. | And the rat, she writes, was never even heard.", 1.0),
  n("Правда, всё это мы знаем только с её слов. | А она в этом деле не свидетель. Она сторона.", "不过，这些事我们都只是听她说的。 | 而在这件案子里，她不是证人，是当事人。", "Mind you, we have all this only from her. | And she isn't a witness in this case. She is a party to it.", 1.2)], .3),
 ('uniform', .7, [
  n("{1762-й|Тысяча семьсот шестьдесят второй} год. Муж стал императором. | На полгода.", "1762年，丈夫当上了皇帝。 | 当了半年。", "1762. The husband has become Emperor. | For six months.", .9),
  n("{28|Двадцать восьмого} июня она надевает гвардейский мундир, садится на коня | и ведёт полки против собственного мужа.", "6月28日，她穿上近卫军的军服，骑上马， | 带着军队，去对付自己的丈夫。", "On 28 June she puts on a guardsman's uniform, mounts a horse | and leads the regiments against her own husband.", 1.0),
  n("Он подписал отречение. Через неделю его не стало. | Что случилось в Ропше, до конца не выяснено до сих пор.", "他签字退位。一个星期后，他死了。 | 在罗普沙究竟发生了什么，至今没有完全弄清。", "He signed his abdication. A week later he was dead. | What happened at Ropsha has never been fully established.", 1.5),
  n("Прав на этот престол у неё не было никаких. | Она просидит на нём тридцать четыре года.", "对这个皇位，她没有任何继承权。 | 她却在上面坐了三十四年。", "She had no right to this throne at all. | She will sit on it for thirty-four years.", 1.2)], .3),
 ('law', .7, [
  n("Она берётся за законы. Сама пишет для них наставление. | И собирает в Москве {564|пятьсот шестьдесят четыре} депутата.", "她着手制定法律，亲自写了一部《圣谕》， | 又在莫斯科召集了564名代表。", "She turns to the laws. She writes the instructions for them herself. | And she calls 564 deputies to Moscow.", .8),
  n("Дворяне, горожане, казаки, свободные крестьяне. | Крепостных не позвали.", "有贵族、市民、哥萨克、自由农民。 | 农奴，没有请。", "Nobles, townspeople, Cossacks, free peasants. | The serfs were not invited.", 1.0),
  n("И с чего же начинает это собрание? | С того, как её назвать.", "那么，这个大会先讨论什么呢？ | 先讨论该怎么称呼她。", "And what does this assembly begin with? | With what to call her.", .8),
  n("Великая. Премудрая. Мать Отечества.", "伟大的，英明绝顶的，祖国之母。", "The Great. The Most Wise. Mother of the Fatherland.", 1.0),
  n("Она пишет председателю: «Я им велела сделать Российской империи законы, | а они делают апологии моим качествам».", "她写信给主席：“我叫他们给俄罗斯帝国制定法律， | 他们却在歌颂我的品德。”", "She writes to the chairman: “I told them to make laws for the Russian Empire, | and they make apologies for my qualities.”", 1.0),
  n("Нового свода законов так и не вышло. | А слово, как видите, прижилось.", "新法典最终没有编成。 | 而那个称号，您也看到了，留了下来。", "The new code of laws never appeared. | The word, as you see, has stuck.", 1.2)], .3),
 ('scratch', .7, [
  n("Осень {1768|тысяча семьсот шестьдесят восьмого} года. По стране ходит оспа. | От неё уже умеют прививать, но все боятся.", "1768年秋天，天花正在全国流行。 | 接种的办法已经有了，可是人人都害怕。", "Autumn of 1768. Smallpox is going round the country. | People know how to inoculate against it, but everyone is afraid.", .8),
  n("Она выписывает врача из Англии | и велит начать с неё. Тайно.", "她从英国请来一位医生， | 吩咐从她自己开始。秘密进行。", "She sends for a doctor from England | and tells him to begin with her. In secret.", .9),
  n("Если она умрёт, врачу несдобровать. | Поэтому на дороге стоят быстрые лошади. Для него.", "万一她死了，医生也难逃一劫。 | 所以路上备好了快马。是给他准备的。", "If she dies, the doctor will be in trouble. | So fast horses are waiting along the road. For him.", 1.0),
  n("Лошади не понадобились.", "那些马，没有用上。", "The horses weren't needed.", 1.0),
  n("На медали потом напишут: «Собою подала пример». | Вот эту подпись я вырезал бы без спора.", "后来的纪念章上写着：“她以身作则。” | 这句题字，我会二话不说就刻上去。", "On the medal they later wrote: “She herself set the example.” | That's an inscription I would cut without arguing.", 1.2)], .3),
 ('fever', .7, [
  n("Она открывает школу для девочек. Переписывается с Вольтером. | Покупает картины, сотнями. Так начинается Эрмитаж.", "她开办了女子学校，和伏尔泰通信， | 成百地买画。埃尔米塔日就是这样开始的。", "She opens a school for girls. She corresponds with Voltaire. | She buys pictures by the hundred. That is how the Hermitage begins.", .9),
  n("И наконец, моё любимое. Камеи. | Она называла это камейной болезнью.", "最后，是我最喜欢的：浮雕宝石。 | 她把这叫作“宝石病”。", "And finally, my favourite. Cameos. | She called it cameo fever.", .9),
  n("Вчера, пишет она, четверо мужчин едва подняли две корзины. | И там не было даже половины собрания.", "她写道：昨天，四个男人好不容易才抬起两只筐。 | 里面装的还不到全部收藏的一半。", "Yesterday, she writes, four men could hardly lift two baskets. | And that was less than half of the collection.", .8),
  n("И уточняет: это те самые корзины, | в которых зимой носят дрова.", "她还特意说明：就是那种筐， | 冬天用来搬木柴的。", "And she adds, to be clear: these are the same baskets | in which they carry firewood in winter.", 1.0),
  n("К концу жизни у неё было больше десяти тысяч резных камней. | Для нашего ремесла это лучший больной в истории.", "到她晚年，雕刻宝石已经超过一万枚。 | 对我们这一行来说，她是历史上最好的病人。", "By the end of her life she had more than ten thousand carved stones. | For our trade she is the best patient in history.", 1.4)], .3),
 ('dark', 1.6, [
  n("А теперь посмотрите, почему вы её видите. | Белое видно только потому, что за ним тёмное.", "现在请您看看，为什么您能看见她。 | 白色看得见，只因为后面是深色。", "And now look at why you can see her. | The white shows only because there is dark behind it.", 2.4),
  n("{22|Двадцать второе} августа {1767|тысяча семьсот шестьдесят седьмого} года. Депутаты ещё заседают. | Выходит указ.", "1767年8月22日。代表们还在开会。 | 一道法令颁布了。", "22 August 1767. The deputies are still in session. | A decree is issued.", .9),
  n("Крепостным запрещено жаловаться императрице на своих помещиков. | Ослушникам грозит ссылка в Нерчинск.", "农奴不得向女皇控告自己的主人。 | 违令者，流放涅尔琴斯克。", "Serfs are forbidden to complain to the Empress about their masters. | Those who disobey face exile to Nerchinsk.", 1.1),
  n("А помещик может отправить человека на каторгу. | И срок назначает сам.", "而地主可以把人送去服苦役。 | 刑期，由他自己定。", "A landowner, though, may send a person to hard labour. | And he sets the term himself.", 1.6),
  n("{1773-й|Тысяча семьсот семьдесят третий} год. Казак Емельян Пугачёв говорит: я Пётр Третий, я жив. | И ему верят. Людям очень нужно, чтобы это было правдой.", "1773年，哥萨克叶梅利扬·普加乔夫说：我是彼得三世，我还活着。 | 人们相信他。他们太需要这是真的了。", "1773. A Cossack, Yemelyan Pugachev, says: I am Peter the Third, I am alive. | And they believe him. People badly need it to be true.", 1.0),
  n("Горят усадьбы, горят деревни. Вешают и те, и другие. | В январе {1775-го|тысяча семьсот семьдесят пятого} его казнят в Москве.", "庄园在烧，村庄在烧。两边都在绞死人。 | 1775年1月，他在莫斯科被处决。", "Manors burn, villages burn. Both sides hang people. | In January 1775 he is executed in Moscow.", 1.2),
  n("Указ остаётся в силе.", "那道法令，依然有效。", "The decree remains in force.", 2.2),
  n("Она понимала, что это такое. Она читала Монтескьё. | Но на престол её посадили дворяне.", "她明白这意味着什么。她读过孟德斯鸠。 | 可是，把她扶上皇位的，是贵族。", "She understood what this was. She had read Montesquieu. | But it was nobles who had put her on the throne.", 1.8)], .5),
 ('map', .8, [
  n("Империя растёт. На юг, к Чёрному морю. Крым, новые города, флот. | И на запад.", "帝国在扩张。向南，直到黑海：克里米亚、新的城市、舰队。 | 也向西。", "The empire grows. South, to the Black Sea. Crimea, new cities, a fleet. | And west.", .9),
  n("Польшу делят с соседями трижды. | После третьего раза делить уже нечего.", "她和邻国一起，三次瓜分波兰。 | 第三次之后，已经没有什么可分的了。", "Poland is divided up with the neighbours three times. | After the third, there is nothing left to divide.", 1.4),
  n("В {1787|тысяча семьсот восемьдесят седьмом} году она едет смотреть новые земли. | И тут, говорят, Потёмкин поставил вдоль дороги фальшивые деревни.", "1787年，她去看新得到的土地。 | 据说，波将金沿路搭起了假村庄。", "In 1787 she travels to see the new lands. | And there, they say, Potemkin put up false villages along the road.", .9),
  n("Записал это человек, которого там не было. | Украшать Потёмкин украшал. А деревни из досок, скорее всего, легенда.", "写下这件事的人，当时并不在场。 | 波将金确实装点过门面。至于木板村庄，多半是传说。", "The man who wrote it down wasn't there. | Potemkin did decorate. But villages made of boards are most probably a legend.", .9),
  n("Обидно, правда? Построить настоящие города, | а прославиться картонными.", "挺冤的，是不是？建了真的城市， | 却因为纸板的出了名。", "It's a shame, isn't it? To build real cities | and become famous for cardboard ones.", 1.3)], .3),
 ('posterity', .8, [
  n("В ноябре {1796|тысяча семьсот девяносто шестого} года она умерла. | Сын велел открыть могилу отца и похоронил их вместе.", "1796年11月，她去世了。 | 儿子下令打开父亲的墓，把他们葬在了一起。", "In November 1796 she died. | Her son had his father's grave opened and buried them together.", .9),
  n("Тридцать четыре года врозь, и вот, пожалуйста. | Её, как ту крысу, никто не выслушал.", "分开了三十四年，结果呢，又到了一起。 | 她也像那只老鼠一样，没有人听她申辩。", "Thirty-four years apart, and here they are. | Like that rat, she was never heard.", 1.5),
  n("Ну вот. Камея готова. | Осталась подпись.", "好了，浮雕刻完了。 | 只剩下题字。", "There. The cameo is finished. | Only the inscription is left.", 1.2),
  n("Можно срезать тёмное. Тогда исчезнет и профиль. | Можно срезать белое. Тогда останется одна ночь.", "可以把深色的削掉，那侧面像也就没了。 | 也可以把白色的削掉，那就只剩下黑夜。", "One could cut away the dark. Then the profile goes too. | One could cut away the white. Then only night is left.", 1.5),
  n("Поэтому место для подписи я оставил пустым. | Она ведь просила решать вас.", "所以，题字的地方，我空着。 | 毕竟，她是请您来评判的。", "So I have left the place for the inscription empty. | After all, it was you she asked to decide.", 3.0)], .4),
 ('credit', .6, [
  n("Этот фильм сделали {Uio|Уио} и {Claude Code|Клод Код}. | Спасибо, что смотрели!", "本片由 Uio 和 Claude Code 制作。 | 感谢观看！", "This video was created by Uio and Claude Code. | Thanks for watching!", 1.6)], 1.2),
]
