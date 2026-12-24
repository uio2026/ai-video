"""The play, in German and Chinese, with an English translation, and the settings of the film.

SHOTS is a list of (shot id, lead-in seconds, lines, tail seconds). A line is (German, Chinese, pause after in seconds, options);
who = the voice, en = English. " | " marks the caption breaks and must match in all three languages.
Words in the inner quotation marks are the Grimms' own, from the edition that is named; the rest is ours.
"""
NAME, TITLE, LANG = 'Once-Upon-a-Correction', 'Es war einmal (verbessert)', 'de'
CAPTIONS = dict(en=('OldStandard', None, 39, 976, 'fff3d9'), zh=('NotoSerifSC', 600, 31, 1028, 'f2c27a'), shade=.72)
WORKERS, CRF = 4, 20
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}
SAY = {'1812': 'achtzehnhundertzwölf', '1819': 'achtzehnhundertneunzehn', '1825': 'achtzehnhundertfünfundzwanzig', '1840': 'achtzehnhundertvierzig', '1857': 'achtzehnhundertsiebenundfünfzig', '‚bratsch‘': 'bratsch', 'Dortchen': 'Dortchen', 'So…': 'So.'}
# name: (how the voice is described, the words of its first take, its pitch in hertz)
CAST = {
 'erz': ('A German woman of about fifty who tells stories in a theatre: a warm, low, clear voice, standard German, calm and dry, with quiet irony and a smile she tries to hide. Unhurried, close to the microphone, every word distinct.', 'Guten Abend. Nehmen Sie bitte Platz. Das Stück ist sehr alt, und es ist mehrmals verbessert worden. Wir fangen trotzdem an.', 185),
 'diva': ('An old German stage actress, a grande dame of the theatre: a deep, dark alto, rich vibrato, rolled R, imperious and dramatic, drawing out her vowels, deeply offended by everything. Standard German.', 'Ich spiele die Königin. Ich spiele immer die Königin. Und jedes Mal, meine Herrschaften, jedes Mal streicht man mich!', 175),
 'kind': ('A young German woman of about eighteen, bright, clear and high voice, naive, cheerful and a little too honest, standard German, light and quick.', 'Ich wohne in einem Turm. Es ist sehr hoch hier, und es kommt fast nie Besuch. Na ja. Fast nie.', 260),
 'frosch': ('A small, fat, elderly gentleman with a croaking, nasal, wet voice, like a polite frog. German, comic, hopeful, slightly hoarse.', 'Entschuldigen Sie bitte. Ich bin nass, ich bin grün, aber ich habe ausgezeichnete Manieren. Quak.', 130)}
def n(de, zh, en, pause=.6): return de, zh, pause, dict(who='erz', en=en)
def d(de, zh, en, pause=.5): return de, zh, pause, dict(who='diva', en=en)
def k(de, zh, en, pause=.5): return de, zh, pause, dict(who='kind', en=en)
def f(de, zh, en, pause=.5): return de, zh, pause, dict(who='frosch', en=en)
SHOTS = [
 ('mother', 3.2, [
  d("Zum Wahrzeichen bring mir seine Lunge | und seine Leber mit!", "把它的肺和肝带来， | 给我作凭证！", "As a token, bring me its lungs | and its liver!", .7),
  n("Das ist Schneewittchens Mutter. | Die eigene. So steht es 1812 im Buch.", "这是白雪公主的母亲。 | 亲生的。1812年的书里就是这么写的。", "That is Snow White's mother. | Her own. That's how the book has it in 1812.", 2.6),
  n("1819 stirbt sie gleich nach der Geburt.", "到了1819年，孩子一生下来，她就死了。", "In 1819 she dies as soon as the child is born.", 2.2),
  d("Guten Abend. Ich bin die Stiefmutter.", "晚上好。我是继母。", "Good evening. I am the stepmother.", 1.0)], .3),
 ('title', 6.2, [], 0.),
 ('brothers', .8, [
  n("Zwei Brüder in Kassel, Jacob und Wilhelm Grimm, sammeln Märchen. | Für Gelehrte, mit Anmerkungen. | Gekauft wird das Buch von Familien.", "卡塞尔有兄弟俩，雅各布·格林和威廉·格林，在收集童话。 | 是给学者看的，带注释。 | 可是来买书的，是一家一家的人。", "Two brothers in Kassel, Jacob and Wilhelm Grimm, collect fairy tales. | For scholars, with notes. | The people who buy the book are families.", .6),
  n("Und bald heißt es: Für Kinder ist das nichts. | Also verspricht das Vorwort von 1819, man habe | ‚jeden für das Kinderalter nicht passenden Ausdruck in dieser neuen Auflage sorgfältig gelöscht‘.", "很快就有人说：这不是给孩子看的。 | 于是1819年的序言保证说： | “凡不适合童年的说法，已在新版中仔细删去”。", "And soon people say: this is not for children. | So the preface of 1819 promises that they have | \"carefully deleted in this new edition every expression not suitable for childhood\".", .7),
  n("Wilhelm nimmt den Stift. | Er wird ihn achtunddreißig Jahre lang nicht mehr weglegen.", "威廉拿起了笔。 | 这一拿，三十八年没有放下。", "Wilhelm picks up the pen. | He won't put it down again for thirty-eight years.", 1.0)], .3),
 ('rapunzel', .8, [
  n("Rapunzel, 1812. | Ein Prinz war da. Er kam ‚alle Tage‘.", "长发姑娘，1812年。 | 有位王子来过。他“天天”都来。", "Rapunzel, 1812. | A prince has been here. He came \"every day\".", .7),
  k("Sag’ Sie mir doch, Frau Gothel, | meine Kleiderchen werden mir so eng | und wollen nicht mehr passen.", "您说说看，戈特尔太太， | 我的小裙子怎么越来越紧， | 都穿不下了呢？", "Tell me, Mother Gothel, | why are my little clothes getting so tight? | They don't want to fit me any more.", .7),
  d("Ach du gottloses Kind!", "哎呀，你这个不敬神的孩子！", "Oh, you godless child!", 1.6),
  n("Das hat nun wirklich jeder verstanden. | Noch einmal, bitte. 1819.", "这一下，谁都听懂了。 | 请再来一遍。1819年。", "Now everybody understood that. | Once more, please. 1819.", .8),
  k("Sag’ Sie mir doch, Frau Gothel, | Sie wird mir viel schwerer heraufzuziehen | als der junge König.", "您说说看，戈特尔太太， | 拉您上来，怎么比拉那位年轻的国王 | 要重得多呢？", "Tell me, Mother Gothel, | you are so much heavier to pull up | than the young king.", .6),
  d("Schwerer?", "重？", "Heavier?", 1.0),
  n("Viel anständiger. | Nur ist Rapunzel jetzt ein wenig dumm.", "体面多了。 | 只是这么一改，长发姑娘有点儿傻了。", "Much more decent. | Only now Rapunzel is a little stupid.", .9)], .3),
 ('frog', .8, [
  n("Der Froschkönig. | Den küsst man, das weiß doch jeder.", "青蛙王子。 | 要亲他一下，这个谁都知道。", "The Frog King. | You kiss him. Everybody knows that.", .5),
  f("Quak! Bitte sehr. | Ich wäre so weit.", "呱！请吧。 | 我准备好了。", "Ribbit! Please do. | I'm ready.", 1.1),
  n("Bei den Grimms nie. In keiner Ausgabe. | 1812 heißt es: Da ‚warf sie ihn bratsch! an die Wand‘.", "格林兄弟的书里从来没有。哪一版都没有。 | 1812年写的是：她把他“啪叽！扔到了墙上”。", "Not in the Grimms. Not in any edition. | In 1812 it says: \"she threw him, splat! against the wall\".", 2.0),
  f("Quak. Au.", "呱。哎哟。", "Ribbit. Ow.", .9),
  n("1857 ist das ‚bratsch‘ gestrichen. | Die Wand ist geblieben.", "到1857年，“啪叽”删掉了。 | 墙，还在。", "By 1857 the \"splat\" has been struck out. | The wall is still there.", 1.0)], .3),
 ('hansel', .8, [
  n("Hänsel und Gretel. Zwei Kinder, kein Brot, | und eine Mutter, die sie in den Wald schickt. | Achtundzwanzig Jahre lang bleibt sie die Mutter.", "汉塞尔和格蕾特尔。两个孩子，没有面包， | 还有一位打发他们进森林的母亲。 | 整整二十八年，她一直是母亲。", "Hansel and Gretel. Two children, no bread, | and a mother who sends them into the forest. | For twenty-eight years she remains the mother.", .5),
  n("Dann kommt die Ausgabe von 1840.", "然后，1840年的版本来了。", "Then comes the edition of 1840.", 1.0),
  d("Ich hole den Hut.", "我去拿帽子。", "I'll get the hat.", 1.6),
  n("Eine Mutter, fand man wohl, tut so etwas nicht. | Eine Stiefmutter schon. | Das hängt den Stiefmüttern bis heute nach.", "大概有人觉得，母亲做不出这种事， | 继母就做得出。 | 这笔账，继母们一直背到今天。", "A mother, it was felt, does not do such things. | A stepmother does. | Stepmothers are still paying for that.", 1.0)], .3),
 ('tellers', .8, [
  n("Und wer hat das alles erzählt? | Das Volk, denkt man, alte Bäuerinnen am Ofen.", "这些故事，都是谁讲的？ | 大家以为是老百姓，是炉子边的老农妇。", "And who told all this? | The people, one imagines, old peasant women by the stove.", .5),
  n("Sehr oft aber: junge, gebildete Frauen aus der Nachbarschaft. | Die Töchter Hassenpflug. | Und Dortchen Wild, die Tochter des Apothekers.", "其实很多时候，是邻居家受过教育的年轻女子。 | 哈森普夫卢格家的女儿们， | 还有药剂师的女儿，多特欣·维尔德。", "But very often: young, educated women from the neighbourhood. | The Hassenpflug daughters. | And Dortchen Wild, the chemist's daughter.", .5),
  n("Sie erzählt ihm Märchen, da ist sie noch ein Mädchen. | 1825 heiratet sie den Herausgeber.", "给他讲童话的时候，她还是个姑娘。 | 1825年，她嫁给了编者。", "She tells him tales when she is still a girl. | In 1825 she marries the editor.", .4),
  k("Einer muss ja auf ihn aufpassen.", "总得有个人看着他吧。", "Somebody has to keep an eye on him.", 1.1)], .3),
 ('stayed', 1.0, [
  n("Ein Märchen verschwindet ganz. | Es heißt: ‚Wie Kinder Schlachtens mit einander gespielt haben‘. | Der Titel genügt.", "有一篇童话整个不见了。 | 题目是《孩子们怎样一起玩杀猪》。 | 看题目就够了。", "One tale disappears altogether. | It is called \"How Some Children Played at Slaughtering\". | The title will do.", 1.2),
  n("Anderes blieb stehen. | Die Königin tanzt in glühenden Schuhen, bis sie tot ist. | In jeder Ausgabe.", "别的，就留下了。 | 王后穿着烧红的鞋跳舞，直到死去。 | 每一版都是。", "Other things were left standing. | The queen dances in red-hot shoes until she is dead. | In every edition.", 1.4),
  n("Und bis zuletzt steht im zweiten Band ein Märchen, | in dem ein Jude gequält und gehängt wird, und man soll lachen. | Das hat niemand gestrichen.", "而且直到最后一版，第二卷里都有一篇童话， | 里面一个犹太人受尽折磨，被吊死，还要读者发笑。 | 这一篇，没有人删。", "And to the very last, the second volume has a tale | in which a Jew is tormented and hanged, and we are meant to laugh. | Nobody struck that out.", 2.6)], .4),
 ('end', 1.0, [
  n("1857 erscheint die siebte Auflage, die letzte. | Fünfundvierzig Jahre Arbeit. Der Ton, den wir für uralt halten, | ist zu einem guten Teil seiner.", "1857年，第七版，也是最后一版，出版了。 | 四十五年的功夫。我们以为古老无比的那种腔调， | 有一大半是他的。", "In 1857 the seventh edition appears, the last. | Forty-five years of work. The tone we take to be age-old | is to a good part his.", .7),
  n("Und das war die wahre Geschichte der Brüder Grimm.", "这就是格林兄弟的真实故事。", "And that was the true story of the Brothers Grimm.", 2.6),
  n("Die verbesserte Geschichte der Brüder Grimm.", "格林兄弟的修订故事。", "The corrected story of the Brothers Grimm.", 1.0),
  d("Kann ich jetzt den Hut abnehmen?", "我现在能把帽子摘下来了吗？", "May I take off the hat now?", 1.6)], .3),
 ('credit', 7.2, [], 0.),
]
