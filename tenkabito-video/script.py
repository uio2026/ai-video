"""The narration: every line in Japanese, Chinese and English, in running order.

chapter(key)               starts a chapter; the picture turns before its first word
say(key, ja, zh, en, gap)  one spoken line and the silence after it. A bar marks where the
                           caption changes within the line.
"""

LINES, CHAPTERS, KEYS = [], [], {}

# Words the voice misreads, spelled out in kana for it. Found by listening with a speech
# recogniser restricted to kana (see readings.py).
READ = {
    "大うつけ": "おおうつけ",
    "信長公記": "しんちょうこうき",
    "三千挺": "さんぜんちょう",
    "千挺": "せんちょう",
    "町を歩き": "まちを歩き",
    "町の人": "まちの人",
    "天下布武": "てんかふぶ",
    "都から": "みやこから",
    "名場面": "めいばめん",
    "三方ヶ原": "みかたがはら",
    "三条河原": "さんじょうがわら",
    "天下人": "てんかびと",
    "戦へ": "いくさへ",
    "この戦": "このいくさ",
    "戦は、": "いくさは、",
    "戦に追われ": "いくさに追われ",
    "Uio": "ウイオ",
    "Claude": "クロード",
}


def chapter(key):
    CHAPTERS.append((len(LINES), key))


def say(key, ja, zh, en, gap=0.55):
    read = ja
    for word, kana in READ.items():
        read = read.replace(word, kana)
    KEYS[key] = len(LINES)
    LINES.append({"key": key, "ja": ja, "zh": zh, "en": en, "gap": gap, "read": read})


# ---------------------------------------------------------------- 序 the three poems
chapter("poems")
say("p1", "鳴かぬなら、殺してしまえ、ほととぎす。",
    "杜鹃不啼，则杀之。",
    "If the cuckoo will not sing, kill it.", 1.5)
say("p2", "鳴かぬなら、鳴かせてみせよう、ほととぎす。",
    "杜鹃不啼，则诱其啼。",
    "If the cuckoo will not sing, I will make it sing.", 1.5)
say("p3", "鳴かぬなら、鳴くまで待とう、ほととぎす。",
    "杜鹃不啼，则待其啼。",
    "If the cuckoo will not sing, I will wait until it does.", 1.7)
say("three", "織田信長、豊臣秀吉、徳川家康。",
    "织田信长、丰臣秀吉、德川家康。",
    "Oda Nobunaga, Toyotomi Hideyoshi, Tokugawa Ieyasu.", 0.4)
say("temper", "三人の天下人の気性を、鳴かない鳥への態度で言い分けた、名高い句です。",
    "三句名诗，借一只不肯啼叫的鸟，道出三位天下霸主的性情。",
    "Three famous verses, which sum up the temper of three rulers by how each would treat a silent bird.", 0.55)
say("yawa", "けれども、本人たちが詠んだものではありません。|三人の時代からおよそ二百年あと、江戸後期の随筆に書きとめられたものです。",
    "但它们并非本人所作，|而是约两百年后，记录在江户后期的一部随笔里。",
    "But they did not write them. The verses were set down some two hundred years later, in a book of essays from the late Edo period.", 0.6)
say("ask", "では、史料の中の三人は、鳴かない鳥を前に、どうしたのでしょうか。",
    "那么，史料中的三个人，面对不啼的鸟，究竟是怎么做的？",
    "So what did the three men of the records do, faced with a bird that would not sing?", 5.4)

# ---------------------------------------------------------------- 一 the age
chapter("age")
say("onin", "十五世紀の後半、京の都を焼いた応仁の乱のあと、将軍の力は衰え、|各地の大名が、領国を争うようになります。",
    "十五世纪后半，应仁之乱烧毁京都，将军权威衰落，|各地大名开始争夺领国。",
    "In the late fifteenth century the Onin War burned Kyoto. The shogun's power faded, and lords across the country fought over their domains.", 0.5)
say("sengoku", "戦国時代です。",
    "这就是战国时代。",
    "This was the Sengoku period, the age of warring states.", 0.7)
say("nobody", "幕府も、朝廷も、残ってはいました。|しかし、国じゅうの争いを止められる者は、いませんでした。",
    "幕府与朝廷仍在，|却没有人能平息全国的战乱。",
    "The shogunate and the imperial court were still there, but no one could stop the fighting.", 0.7)
say("born", "十六世紀のなかば、東海の小さな一角に、のちに天下を動かす三人が、|そろって生まれます。",
    "十六世纪中叶，日后左右天下的三个人，|都出生在东海地区的一隅。",
    "Around the middle of the sixteenth century, the three men who would move the realm were born in one small corner of the Pacific coast.", 0.55)
say("near", "尾張に、信長と秀吉。となりの三河に、家康。歩いて二日とかからない近さです。",
    "信长与秀吉生于尾张，家康生于邻国三河，相距步行不到两天。",
    "Nobunaga and Hideyoshi in Owari; Ieyasu in Mikawa, next door. The distance is less than two days on foot.", 0.8)

# ---------------------------------------------------------------- 二 Nobunaga
chapter("nobunaga")
say("n_birth", "織田信長。一五三四年、尾張の生まれ。",
    "织田信长，1534年生于尾张。",
    "Oda Nobunaga, born in Owari in 1534.", 0.5)
say("n_fool", "若いころは奇抜な身なりで町を歩き、「大うつけ」、大ばか者と呼ばれた。|そう書き残したのは、家臣だった太田牛一です。",
    "年轻时他奇装异服招摇过市，人称“大傻瓜”。|记下此事的，是旧臣太田牛一。",
    "As a youth he walked the town in outlandish dress and was called a great fool. The man who wrote that down was his own retainer, Ota Gyuichi.", 0.6)
say("n_imagawa", "一五六〇年、駿河の大名、今川義元が、大軍で尾張に攻め入ります。|二万五千ともいわれる軍勢に、信長の手勢は、二千ほど。",
    "1560年，骏河大名今川义元率大军攻入尾张，|号称两万五千；信长手下不过两千。",
    "In 1560 Imagawa Yoshimoto, lord of Suruga, marched into Owari with an army put at 25,000. Nobunaga had about two thousand.", 0.6)
say("n_okehazama", "信長は、桶狭間で義元を討ちとりました。",
    "信长在桶狭间斩杀了义元。",
    "At Okehazama, Nobunaga struck Yoshimoto down.", 0.6)
say("n_detour", "山を大きく回りこんだ奇襲、という話が有名ですが、これは後の時代に広まった筋書きです。",
    "“绕山奇袭”的说法广为人知，其实是后世流传的情节。",
    "The famous story has him circling the hills for a surprise attack, but that version spread in later times.", 0.4)
say("n_front", "牛一の『信長公記』では、激しい雨が上がると、正面から突き進んでいます。",
    "据牛一的《信长公记》，骤雨一停，他便从正面突进。",
    "In Gyuichi's Chronicle of Lord Nobunaga, he waits for a violent rain to pass and then drives straight ahead.", 0.8)
say("n_gifu", "七年後、美濃を奪い、城下を岐阜と名づけます。|このころから使いはじめた印が、「天下布武」。",
    "七年后，他夺取美浓，改城下之名为岐阜，|并开始使用“天下布武”之印。",
    "Seven years later he took Mino and named its castle town Gifu. From about this time his seal read Tenka Fubu, the realm under arms.", 0.6)
say("n_tenka", "ただし当時の「天下」は、日本全国というより、|京の都を中心とする畿内を指すことが多かった、と考えられています。",
    "不过，当时所说的“天下”，|多指以京都为中心的畿内，而非整个日本。",
    "Yet historians think that tenka, the realm, often meant not all Japan but the region around Kyoto.", 0.6)
say("n_shogun", "翌年、足利義昭を将軍に立てて京に入り、|五年後にはその義昭を都から追放。室町幕府は、事実上、終わります。",
    "翌年他拥立足利义昭为将军入京，|五年后又将其逐出，室町幕府名存实亡。",
    "The next year he entered Kyoto and made Ashikaga Yoshiaki shogun. Five years later he drove him out, and the Muromachi shogunate was in effect over.", 0.7)
say("n_hiei", "逆らう者には、容赦がありませんでした。一五七一年、比叡山延暦寺を焼き討ち。",
    "他对反抗者毫不留情。1571年，火烧比叡山延历寺。",
    "To those who opposed him he showed no mercy. In 1571 he attacked and burned the temples of Mount Hiei.", 0.45)
say("n_ikko", "長島や越前の一向一揆との戦いでは、|女性や子どもをふくむ、多くの人を殺しています。",
    "镇压长岛与越前的一向一揆时，|他杀死了包括妇孺在内的许多人。",
    "Fighting the Ikko leagues of Nagashima and Echizen, he killed great numbers of people, women and children among them.", 0.9)
say("n_nagashino", "一五七五年、長篠。武田の軍勢を、柵と大量の鉄砲で破ります。",
    "1575年，长篠。他以木栅和大量铁炮击败武田军。",
    "Nagashino, 1575. With palisades and massed guns he broke the army of the Takeda.", 0.5)
say("n_volley", "「三千挺の三段撃ち」は、のちの本が広めた話。|『信長公記』の鉄砲の数は、写本によって、千挺とも、三千挺とも書かれています。",
    "“三千铁炮三段击”出自后世书籍；|《信长公记》的抄本中，有的作一千，有的作三千。",
    "Three thousand guns firing in three ranks is a tale spread by a later book. In the manuscripts of the Chronicle, the number is sometimes one thousand and sometimes three.", 0.8)
say("n_trade", "いっぽうで信長は、城下町に自由な商いを認め、|関所を取りはらい、宣教師を迎え、南蛮の品を好みました。",
    "另一方面，他准许城下自由经商，|撤除关卡，接待传教士，喜爱南蛮器物。",
    "He also opened his castle towns to free trade, did away with toll barriers, received missionaries and loved goods from overseas.", 0.5)
say("n_azuchi", "琵琶湖のほとりに築いた安土城。|きらびやかな高層の天主がそびえましたが、完成からわずか三年で焼け落ちます。",
    "他在琵琶湖畔筑起安土城，|天主高耸华丽，落成仅三年便毁于火中。",
    "Beside Lake Biwa he built Azuchi Castle, with a tall and dazzling keep. Three years after it was finished, it burned down.", 0.9)
say("n_honnoji", "一五八二年、六月二日。京の本能寺。泊まっていた信長の供は、わずかでした。",
    "1582年六月初二，京都本能寺。信长身边随从寥寥。",
    "The second day of the sixth month, 1582. Nobunaga was staying at Honnoji in Kyoto, with only a few attendants.", 0.6)
say("n_akechi", "夜明け、寺を囲んだのは、家臣、明智光秀の軍勢。",
    "拂晓，包围寺院的，是家臣明智光秀的军队。",
    "At daybreak the temple was surrounded by the troops of his own general, Akechi Mitsuhide.", 0.5)
say("n_zehi", "信長は、「是非に及ばず」と言ったと伝わります。もはや、やむをえない、と。",
    "相传信长只说了一句：“是非已无可论。”——事已至此，别无他法。",
    "Nobunaga is said to have answered: there is nothing to be done.", 0.7)
say("n_death", "炎のなかで自害。四十九歳。遺体は見つからず、|光秀がなぜ背いたのか、いまも確かな答えはありません。",
    "他在烈焰中自尽，终年四十九岁。遗体未见，|光秀为何谋反，至今没有定论。",
    "He took his own life in the flames, aged forty-nine by the old count. No body was found, and why Mitsuhide rebelled is still not known.", 1.6)

# ---------------------------------------------------------------- 三 Hideyoshi
chapter("hideyoshi")
say("h_flood", "その知らせが届いたとき、羽柴秀吉は、備中の高松城を、水攻めにしていました。",
    "消息传来时，羽柴秀吉正以水攻围困备中高松城。",
    "When the news came, Hashiba Hideyoshi was besieging Takamatsu Castle in Bitchu by flooding it.", 0.5)
say("h_return", "すぐさま敵の毛利と和を結び、およそ二百キロの道を引き返します。",
    "他立即与敌方毛利氏议和，回师约两百公里。",
    "He made peace with his enemy, the Mori, at once, and turned back along some two hundred kilometres of road.", 0.4)
say("h_yamazaki", "本能寺の変から十一日後、山崎で光秀を破りました。",
    "本能寺之变后第十一天，他在山崎击败光秀。",
    "Eleven days after Honnoji, he defeated Mitsuhide at Yamazaki.", 0.9)
say("h_birth", "のちの豊臣秀吉。尾張の、身分の低い家に生まれたといわれます。|確かな記録に名が現れるのは、三十歳に近いころからです。",
    "他就是后来的丰臣秀吉，据说出身尾张的低微人家，|年近三十才见于可靠记录。",
    "This was the future Toyotomi Hideyoshi. He is said to have been born to a humble family in Owari, and his name first appears in reliable records when he was almost thirty.", 0.5)
say("h_sandals", "信長の草履をふところで温めた話も、墨俣の一夜城も、同時代の史料には見当たりません。",
    "怀里暖草鞋也好，墨俣一夜筑城也好，同时代的史料中都找不到。",
    "Warming Nobunaga's sandals in his robe, building a castle at Sunomata overnight: neither story is found in records of the time.", 0.5)
say("h_talk", "はっきりしているのは、戦うだけでなく、|交渉で相手を味方に変えていく、そのうまさです。",
    "可以确定的是：他不只会打仗，|更善于用谈判化敌为友。",
    "What is clear is his skill: not only fighting, but turning opponents into allies by negotiation.", 0.6)
say("h_komaki", "一五八四年、小牧・長久手の戦いでは、家康に手痛い敗北を喫しますが、|家康が味方していた織田信雄と、先に和を結んでしまいます。",
    "1584年小牧长久手之战，他惨败于家康，|却抢先与家康所助的织田信雄讲和。",
    "In the Komaki and Nagakute campaign of 1584 Ieyasu dealt him a painful defeat. So he made peace first with Oda Nobukatsu, the man Ieyasu was fighting for.", 0.6)
say("h_kampaku", "翌年、関白に。四国、九州を従え、|一五九〇年、小田原の北条氏をくだし、奥羽までを従えます。",
    "翌年就任关白，平定四国、九州；|1590年降服小田原北条氏，并收服奥羽。",
    "The next year he became imperial regent. Shikoku and Kyushu submitted; in 1590 the Hojo of Odawara fell, and then the far north.", 0.4)
say("h_one", "信長の死から、八年。戦国の国々は、一人の天下人のもとに、まとまりました。",
    "信长死后八年，战国列国归于一位天下人之下。",
    "Eight years after Nobunaga's death, the warring provinces were gathered under one ruler.", 0.9)
say("h_kenchi", "秀吉は、田畑を測り、土地の値打ちを、米の量で表しました。|太閤検地です。",
    "秀吉丈量田地，以稻米产量衡量土地价值，|史称“太阁检地”。",
    "Hideyoshi had the fields surveyed, and stated the worth of land as an amount of rice. This was the Taiko land survey.", 0.4)
say("h_katana", "百姓からは刀を集め、武士との境をはっきりさせていきます。|まるで、自分がのぼってきた道を、閉ざすように。",
    "他收缴百姓的刀剑，划清与武士的界限，|仿佛封死了自己走上来的那条路。",
    "He collected the farmers' swords and drew a firm line between them and the warriors, as if closing the road he himself had climbed.", 1.1)
say("h_korea", "その力は、海の向こうへ向かいます。一五九二年、秀吉は、明の征服をかかげ、|朝鮮に十五万をこえる兵を送りました。",
    "这股力量转向海外。1592年，秀吉扬言征服明朝，|派出超过十五万大军侵入朝鲜。",
    "Then that power turned across the sea. In 1592, declaring that he would conquer Ming China, Hideyoshi sent more than 150,000 men into Korea.", 0.5)
say("h_resist", "李舜臣の率いる水軍、各地の義兵、そして明の援軍が、これに立ち向かいます。",
    "李舜臣率领的水军、各地义兵以及明朝援军奋起抵抗。",
    "The navy led by Yi Sun-sin, volunteer armies across the land and reinforcements from the Ming stood against them.", 0.5)
say("h_ruin", "二度の出兵で、朝鮮の国土は荒れ果て、数えきれない人が命を落とし、|数万ともいわれる人びとが、日本へ連れ去られました。",
    "两次侵略使朝鲜山河残破，无数人丧生，|据称数万人被掳往日本。",
    "Two invasions laid Korea waste. Countless people died, and tens of thousands, it is said, were carried off to Japan.", 0.5)
say("h_mimizuka", "手柄の証しに、日本軍は人の鼻をそぎ、送りました。|残された受取状だけで、二万九千を超えます。|京都の耳塚は、その人びとを葬った塚です。",
    "日军割鼻请功。|仅现存收据所记就超过两万九千。|京都的耳冢，埋葬的就是这些人。",
    "As proof of their deeds, Japanese soldiers cut off noses and sent them back. The receipts that survive count more than 29,000. The Mimizuka mound in Kyoto is where those people's remains were buried.", 1.1)
say("h_hidetsugu", "国内でも、いったん跡継ぎに定めた甥の秀次が切腹に追いこまれ、|その幼い子や妻、侍女たち、三十人あまりが、三条河原で処刑されます。",
    "在国内，曾被立为继承人的外甥秀次被迫切腹，|其幼子、妻妾、侍女三十余人在三条河原被处死。",
    "At home, his nephew Hidetsugu, once his chosen heir, was driven to suicide. His small children, wives and serving women, more than thirty people, were executed on the riverbank at Sanjo.", 0.9)
say("h_fushimi", "一五九八年、伏見城。六歳の秀頼を残して、秀吉は世を去ります。",
    "1598年，伏见城。秀吉留下年仅六岁的秀赖，撒手人寰。",
    "Fushimi Castle, 1598. Hideyoshi died, leaving his son Hideyori, six years old by the old count.", 0.7)
say("h_dew", "露と落ち、露と消えにし、わが身かな。なにわのことも、夢のまた夢。",
    "如露而落，如露而逝，此身矣。难波往事，皆为梦中之梦。",
    "As dew I fell, as dew I vanish. All that was Naniwa is a dream within a dream.", 0.8)
say("h_poem", "辞世と伝わる歌です。",
    "相传，这是他的绝命诗。",
    "It has come down to us as his farewell poem.", 1.6)

# ---------------------------------------------------------------- 四 Ieyasu
chapter("ieyasu")
say("i_trust", "幼い秀頼を頼む、と託された大名たち。|その筆頭が、徳川家康でした。",
    "受托辅佐幼主秀赖的大名之中，|居首者便是德川家康。",
    "Great lords were entrusted with the care of young Hideyori. First among them was Tokugawa Ieyasu.", 0.6)
say("i_birth", "一五四二年の暮れ、三河の生まれ。|幼くして人質に出され、織田、そして今川のもとで育ちます。",
    "他1542年岁末生于三河，|幼年沦为人质，先后在织田、今川家长大。",
    "Born in Mikawa at the end of 1542, he was given up as a hostage while small, and grew up in the hands of the Oda and then the Imagawa.", 0.5)
say("i_ally", "桶狭間で義元が倒れると、独り立ちし、やがて信長と手を結びます。|この同盟は、信長が死ぬまで、二十年続きました。",
    "义元战死桶狭间后，他独立自主，继而与信长结盟。|这一同盟维持二十年，直到信长去世。",
    "When Yoshimoto fell at Okehazama he became his own master, and before long allied with Nobunaga. The alliance held for twenty years, until Nobunaga's death.", 0.7)
say("i_mikata", "三十一歳のとき、三方ヶ原で、武田信玄に大敗します。",
    "三十一岁时，他在三方原惨败于武田信玄。",
    "At thirty-one he suffered a crushing defeat by Takeda Shingen at Mikatagahara.", 0.5)
say("i_shikami", "負けた姿を絵師に描かせ、生涯の戒めにした、という話も有名です。|しかし研究によれば、その絵と敗戦を結びつける話がさかのぼれるのは、昭和のはじめまでです。",
    "相传他命画师画下败相，终身自警。|但据研究，把那幅画与战败相连的说法，最早只能追溯到昭和初年。",
    "It is often told that he had a painter record him in defeat, as a lifelong warning. But research traces the story linking that picture to the battle back no further than the 1930s.", 0.8)
say("i_edo", "秀吉に従うと、先祖の地を離れ、関東へ移されました。|家康は、江戸という新しい土地で、力を蓄えていきます。",
    "臣服秀吉后，他离开祖地，被移封关东，|在江户这片新土地上积蓄力量。",
    "After he submitted to Hideyoshi he was moved from his ancestral lands to the Kanto. There, in a new place called Edo, he gathered strength.", 0.8)
say("i_seki", "一六〇〇年、九月十五日。関ヶ原。|東西あわせて十五万ともいわれる軍勢が、向かい合います。",
    "1600年九月十五日，关原。|东西两军对阵，据称共有十五万人。",
    "The fifteenth day of the ninth month, 1600. At Sekigahara two armies faced each other, 150,000 men in all by some counts.", 0.6)
say("i_kobayakawa", "勝敗は、その日のうちに決まりました。西軍の小早川秀秋が、家康の側についたのです。",
    "胜负当日便已分晓：西军的小早川秀秋倒向了家康。",
    "It was decided within the day. Kobayakawa Hideaki, of the western army, had gone over to Ieyasu.", 0.4)
say("i_gun", "家康が鉄砲を撃ちかけて決断を迫った、という名場面は、|同時代の史料では確かめられません。",
    "家康命人开枪逼他决断的著名场面，|无法从同时代史料中得到证实。",
    "The famous scene in which Ieyasu has guns fired at him to force his hand cannot be confirmed in records of the time.", 0.8)
say("i_shogun", "三年後、家康は征夷大将軍となり、江戸に幕府を開きます。|わずか二年で、その座を子の秀忠に譲り、徳川が継いでいくことを示しました。",
    "三年后家康就任征夷大将军，开幕府于江户；|仅两年便让位给儿子秀忠，昭示将军之位由德川世袭。",
    "Three years later Ieyasu became shogun and opened his government in Edo. After only two years he passed the title to his son Hidetada, to show that it would stay with the Tokugawa.", 0.6)
say("i_envoy", "途絶えていた朝鮮との国交も、結びなおします。|一六〇七年に来た使節は、連れ去られた人びとの一部を、ともなって帰りました。",
    "他也恢复了与朝鲜的邦交。|1607年来访的使节，带回了一部分被掳的同胞。",
    "Relations with Korea, broken off by the war, were restored. The embassy of 1607 took home some of the people who had been carried away.", 0.8)
say("i_bell", "残ったのは、大坂城の豊臣秀頼。|寺の鐘に刻まれた、「国家安康」の四文字を、家康の名を裂くものだととがめたことから、|対立は戦へと進みます。",
    "剩下的是大坂城的丰臣秀赖。|德川方指责寺钟铭文“国家安康”割裂了家康之名，|对立终成战争。",
    "That left Toyotomi Hideyori in Osaka Castle. The Tokugawa objected to four characters on a temple bell, saying they cut Ieyasu's name in two, and the quarrel led on to war.", 0.7)
say("i_osaka", "一六一五年、夏。大坂城は炎に包まれ、秀頼は、母の淀殿とともに自害しました。",
    "1615年夏，大坂城陷入火海，秀赖与母亲淀殿一同自尽。",
    "Summer, 1615. Osaka Castle went up in flames, and Hideyori and his mother, Yodo-dono, took their own lives.", 0.7)
say("i_flee", "この戦を描いた屏風の、左の半分。そこにいるのは、武者だけではありません。|逃げまどう、町の人びとです。",
    "描绘此战的屏风，左半幅上不只有武士，|还有四散奔逃的城中百姓。",
    "Look at the left half of the screen that records the battle. It is not only warriors. It is the people of the town, running for their lives.", 1.0)
say("i_death", "翌年、家康も世を去ります。七十五歳。",
    "翌年家康也离世，终年七十五岁。",
    "The next year Ieyasu died too, aged seventy-five by the old count.", 0.6)
say("i_peace", "そののち二百五十年あまり、日本の国じゅうを巻きこむような戦は、起こりませんでした。",
    "此后两百五十余年，日本再没有发生席卷全国的战争。",
    "For some two hundred and fifty years after that, no war engulfed the whole of Japan.", 1.6)

# ---------------------------------------------------------------- 結 the rice cake and the bird
chapter("after")
say("a_print", "江戸の終わりごろ、一枚の錦絵が売り出されます。|信長と光秀が餅をつき、秀吉がのばし、家康が、座って食べている。",
    "江户末期，一幅锦绘上市：|信长与光秀捣年糕，秀吉擀平，家康坐着享用。",
    "Near the end of the Edo period a colour print went on sale. Nobunaga and Mitsuhide pound the rice cake, Hideyoshi rolls it out, and Ieyasu sits and eats.", 0.5)
say("a_ban", "幕府をひらいた人をからかう絵だと、評判が立ち、半日ほどで回収されたといいます。",
    "传言说它在嘲讽幕府的开创者，据说仅半天就被收回。",
    "Word spread that it mocked the founder of the shogunate, and it is said to have been recalled within half a day.", 0.8)
say("a_simple", "わかりやすい絵です。わかりやすい句です。|でも、史料の中の三人は、もう少し複雑でした。",
    "画简单明了，诗也简单明了。|但史料中的三个人，要复杂一些。",
    "It is an easy picture to understand, and they are easy verses. But the three men in the records were a little more complicated.", 0.9)
say("a_nobu", "殺してしまえ、の信長は、弟をかついで自分に背いた柴田勝家を許し、|のちに、大軍を任せています。",
    "“则杀之”的信长，赦免了拥其弟反叛自己的柴田胜家，|后来还委以大军。",
    "Nobunaga, of kill it, pardoned Shibata Katsuie, who had backed his brother against him, and later put a great army in his hands.", 0.7)
say("a_hide", "鳴かせてみせよう、の秀吉は、晩年、幼い子どもたちの命まで奪いました。",
    "“则诱其啼”的秀吉，晚年连年幼的孩子也夺去了性命。",
    "Hideyoshi, of make it sing, in his last years took the lives even of small children.", 0.7)
say("a_ieyasu", "鳴くまで待とう、の家康は、七十を過ぎて、待つことをやめ、大坂城を攻め落としました。",
    "“则待其啼”的家康，年过七十不再等待，攻陷了大坂城。",
    "Ieyasu, of wait until it sings, stopped waiting when he was past seventy, and took Osaka Castle by force.", 1.0)
say("a_people", "そして天下統一は、三人だけで成しとげたものでもありません。|田を耕した人。石垣を積んだ人。|戦に追われ、海を越えて連れ去られた人。",
    "天下统一，也不是三个人完成的。|还有耕田的人，垒石墙的人，|被战火驱赶、被掳过海的人。",
    "Nor was the unification of Japan the work of three men alone. There were those who tilled the fields, those who raised the stone walls, those driven out by war and carried off across the sea.", 0.6)
say("a_names", "その名の多くは、句にも、絵にも、残っていません。",
    "他们的名字，大多既没有留在诗里，也没有留在画里。",
    "Most of their names are in no verse and no picture.", 1.5)
say("a_bird", "三つの句は、三人の答えではありません。|後の世の人が、鳥の声に耳をすませながら、三人に問いかけたことばです。",
    "那三句诗，并不是三个人的回答，|而是后人倾听着鸟鸣，向他们提出的问题。",
    "The three verses are not the three men's answers. They are questions put to them by people of a later age, listening for the voice of a bird.", 0.8)
say("a_you", "鳴かない鳥を前に、あなたなら、どうしますか。",
    "面对一只不啼的鸟，你会怎么做？",
    "Faced with a bird that will not sing, what would you do?", 8.3)
say("a_credit", "この動画は、UioとClaudeが制作しました。|ご覧いただき、ありがとうございました。",
    "本片由 Uio 与 Claude 制作。|感谢观看！",
    "This video was created by Uio and Claude. Thanks for watching!", 2.6)
