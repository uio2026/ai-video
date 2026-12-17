"""The film's script: chapters, narration (English and Chinese) and the music examples between the lines.

Steps in each scene run one after another:
  L(en, zh)   a narration line; " | " marks the caption phrase breaks, which must line up in en and zh.
              say=[...] gives respellings for the voice, one item per phrase.
              music="name" starts an example together with the line (the voice speaks over it).
  P("name")   a music example from music.py, played with no narration.
  C(en, zh)   a chapter card with its chime.
Each step may carry k="cue", a name the picture uses to find the step's time.
"""

def L(en, zh, k=None, say=None, music=None, gap=None):
    return dict(type="line", en=en, zh=zh, k=k, say=say, music=music, gap=gap)

def P(name, k=None, pre=0.25, post=0.45):
    return dict(type="play", name=name, k=k, pre=pre, post=post)

def C(en, zh, num):
    return dict(type="card", en=en, zh=zh, num=num, name="chime_" + str(num))


TITLE_EN = "Music Theory, Heard"
TITLE_ZH = "听见乐理"
VOICE = "en-US-AndrewMultilingualNeural"   # male, chosen by coin flip; keep it on rebuilds

SCENES = [
    dict(id="open", steps=[
        P("open_motif", k="motif", pre=0.6, post=0.3),
        L("Every song you have ever loved | is built from a handful of simple ideas.",
          "你爱过的每一首歌 | 都由几个简单的想法搭建而成。"),
        L("Music theory is the name we give them. | It is not a book of rules, | but a description of what our ears already know.",
          "乐理就是我们给这些想法起的名字。 | 它不是一本规则手册， | 而是对耳朵早已知道的事情的描述。"),
        L("So in this film, | every idea you see, | you will also hear.",
          "所以在这部影片里， | 你看到的每一个概念， | 也都会亲耳听到。"),
        dict(type="title", name="title_chord", dur=5.2),
    ]),

    dict(id="sound", steps=[
        C("Sound and pitch", "声音与音高", 1),
        L("Sound is vibration. | A string, a reed or a voice pushes the air back and forth, | and those ripples of pressure reach your ear.",
          "声音是振动。 | 琴弦、簧片或人声推动空气来回运动， | 这些压力的涟漪传到你的耳朵。", k="air"),
        L("How fast it vibrates is its frequency, | counted in hertz, | cycles per second.",
          "振动的快慢叫作频率， | 单位是赫兹， | 也就是每秒振动的次数。"),
        L("This is two hundred and twenty.", "这是二百二十赫兹。", k="f220"),
        P("sine_220"),
        L("Double the speed, and the pitch rises.", "速度加倍，音高就升高了。", k="f440"),
        P("sine_440"),
        L("A bigger swing makes a louder sound, | but the same note.",
          "振幅更大，声音更响， | 但还是同一个音。", k="loud"),
        P("sine_loud"),
        L("And the same note on different instruments | has a different colour, | which we call timbre.",
          "同一个音在不同乐器上 | 有不同的色彩， | 我们称之为音色。", k="timbre"),
        P("timbre_three", k="timbre_play"),
        L("The difference is in the overtones, | fainter, faster vibrations | riding on top of the main one.",
          "区别在于泛音， | 那些更弱、更快的振动， | 叠加在主振动之上。", k="overtones"),
    ]),

    dict(id="harmonic", steps=[
        C("The octave and the harmonic series", "八度与泛音列", 2),
        L("Listen to two notes, | one vibrating exactly twice as fast as the other.",
          "听两个音， | 其中一个的振动速度恰好是另一个的两倍。", k="oct_intro"),
        P("octave_pair", k="oct_play"),
        L("They sound so alike that we give them the same name. | This doubling is the octave, | and most musical cultures hear it.",
          "它们听起来如此相似，我们给它们起了同一个名字。 | 这种加倍就是八度， | 大多数音乐文化都能听出它。"),
        L("Now watch a single string. | It vibrates as a whole, | and at the same time in halves, thirds, quarters and more.",
          "现在看一根弦。 | 它整体振动， | 同时也分成二分之一、三分之一、四分之一乃至更小的段振动。", k="string"),
        L("Each part adds a higher note, | at two, three, four, five times the frequency. | This ladder is the harmonic series.",
          "每一段都加上一个更高的音， | 频率是原来的二倍、三倍、四倍、五倍。 | 这架梯子就是泛音列。", k="ladder"),
        P("harmonic_series", k="ladder_play", post=0.7),
        L("Its rungs give us the intervals music is made of. | Three to two is a perfect fifth.",
          "梯子的横档给了我们构成音乐的音程。 | 三比二是纯五度。", k="r32"),
        P("ratio_fifth"),
        L("Four to three, a perfect fourth.", "四比三，纯四度。", k="r43"),
        P("ratio_fourth"),
        L("Five to four, a major third.", "五比四，大三度。", k="r54"),
        P("ratio_third"),
        L("Simple ratios like these sound smooth and stable. | We call them consonant.",
          "这样简单的比例听起来平滑而稳定。 | 我们称之为协和。"),
    ]),

    dict(id="keys", steps=[
        C("Notes and the keyboard", "音名与键盘", 3),
        L("Western music divides the octave into twelve steps. | On a keyboard, they are the white and black keys | of one repeating pattern.",
          "西方音乐把一个八度分成十二步。 | 在键盘上，它们就是 | 一组不断重复的黑白键。", k="twelve"),
        P("chromatic", k="chromatic"),
        L("Each step is a semitone. | Two semitones make a whole tone.",
          "每一步是一个半音。 | 两个半音构成一个全音。", k="semitone"),
        L("The white keys take seven letters, | A to G.",
          "白键用七个字母命名， | 从 A 到 G。", k="letters"),
        L("A black key borrows a neighbour's name, | with a sharp to raise it | or a flat to lower it.",
          "黑键借用邻居的名字， | 用升号表示升高， | 或用降号表示降低。", k="sharps"),
        L("So the same key is both C sharp and D flat.",
          "所以同一个键既是升 C，也是降 D。", k="enh"),
    ]),

    dict(id="staff", steps=[
        C("Writing it down", "记谱", 4),
        L("To write pitch down, | we use a staff of five lines. | Higher notes sit higher.",
          "要把音高写下来， | 我们用五条线组成的五线谱。 | 音越高，位置越高。", k="staff"),
        L("A clef fixes the names. | The treble clef curls around the line for G, | and middle C sits on a short line of its own.",
          "谱号确定音名。 | 高音谱号盘绕在 G 所在的线上， | 中央 C 则坐在自己的一条短加线上。", k="clef"),
        L("Here is a melody you may know, | from Beethoven's Ninth Symphony: | the Ode to Joy.",
          "这是一段你可能熟悉的旋律， | 出自贝多芬的第九交响曲： | 《欢乐颂》。", k="ode_intro"),
        P("ode_to_joy", k="ode", post=0.6),
        L("Read it left to right. | The height of each note gives its pitch, | and its shape gives its length.",
          "从左往右读。 | 每个音符的高低表示音高， | 它的形状表示时值。", k="ode_read"),
    ]),

    dict(id="intervals", steps=[
        C("Intervals", "音程", 5),
        L("The distance between two notes is an interval, | counted in semitones.",
          "两个音之间的距离叫音程， | 以半音来计算。", k="iv_intro"),
        L("Here are the main ones, all from C, | played one after the other, | then together.",
          "下面是主要的几种，都从 C 开始， | 先依次弹奏， | 再同时弹奏。"),
        P("intervals", k="iv_play", post=0.6),
        L("Some sound open and calm, | like the fifth and the octave. | Others clash and want to move, | like the minor second and the tritone.",
          "有些听起来开阔平静， | 比如五度和八度。 | 另一些则互相冲突、想要移动， | 比如小二度和三全音。", k="iv_feel"),
        L("That wish to move | is where musical motion begins.",
          "这种想要移动的愿望， | 正是音乐运动的起点。"),
    ]),

    dict(id="scales", steps=[
        C("Scales and keys", "音阶与调", 6),
        L("A scale picks seven of the twelve notes. | The major scale follows one pattern of steps: | whole, whole, half, whole, whole, whole, half.",
          "音阶从十二个音中选出七个。 | 大调音阶遵循一种步伐模式： | 全、全、半、全、全、全、半。", k="major_intro"),
        P("c_major_scale", k="c_major"),
        L("Start the same pattern on G, | and one note must change. | F becomes F sharp.",
          "从 G 开始同样的模式， | 就必须改动一个音。 | F 变成了升 F。", k="g_major_intro"),
        P("g_major_scale", k="g_major"),
        L("A scale defines a key: | a family of notes around a home note, | the tonic.",
          "音阶确定了一个调： | 围绕一个“家”音的一组音， | 这个家音叫主音。", k="tonic"),
        L("Climb the scale and stop on the seventh note.",
          "沿音阶往上走，停在第七个音上。", k="lead_intro"),
        P("scale_to_seven", k="lead_play", post=1.0),
        L("It feels unfinished. | It wants to go home.", "感觉没有结束。 | 它想回家。", k="lead_wait"),
        P("scale_home", k="home_play"),
        L("The natural minor scale uses a different pattern, | whole, half, whole, whole, half, whole, whole, | and it often sounds darker.",
          "自然小调音阶用另一种模式： | 全、半、全、全、半、全、全， | 听起来往往更暗。", k="minor_intro"),
        P("a_minor_scale", k="a_minor"),
        L("Here is one tune, first in major,", "同一首曲子，先用大调，", k="twinkle_intro"),
        P("twinkle_major", k="tw_major"),
        L("then in minor.", "再用小调。", k="tw_minor_intro"),
        P("twinkle_minor", k="tw_minor"),
        L("Same rhythm, same shape. | Only the third and sixth notes of the scale changed.",
          "节奏相同，轮廓相同。 | 只有音阶的第三音和第六音变了。", k="tw_diff"),
        L("Five-note scales are older still. | Play only the black keys, | and you have a pentatonic scale.",
          "五声音阶的历史还要更久。 | 只弹黑键， | 你就得到一个五声音阶。", k="penta"),
        L("It is heard in folk music around the world. | In China its notes are called | gong, shang, jue, zhi and yu.",
          "世界各地的民间音乐里都能听到它。 | 在中国，这五个音叫作 | 宫、商、角、徵、羽。",
          say=["It is heard in folk music around the world.", "In China its notes are called",
               "gong, shahng, jweh, jir, and yoo."], k="penta_names"),
        P("pentatonic_tune", k="penta_play", post=0.6),
    ]),

    dict(id="circle", steps=[
        C("The circle of fifths", "五度圈", 7),
        L("Climb by perfect fifths from C, | and you visit all twelve notes | before you come home.",
          "从 C 开始按纯五度往上爬， | 你会走遍全部十二个音， | 然后回到起点。", k="climb"),
        P("fifths_climb", k="climb_play", post=0.6),
        L("Laid out in a circle, | they map every key. | Each step clockwise adds a sharp, | each step the other way adds a flat.",
          "把它们排成一个圆， | 就是所有调的地图。 | 顺时针每走一步多一个升号， | 逆时针每走一步多一个降号。", k="sig"),
        L("Neighbours on the circle share six of their seven notes, | so moving between them feels natural. | Keys across the circle are distant.",
          "圆上相邻的调共享七个音中的六个， | 所以在它们之间转换很自然。 | 圆上相对的调则相距遥远。", k="neigh"),
        L("Every major key also has a relative minor | that uses the same notes: | A minor for C major.",
          "每个大调还有一个关系小调， | 用的是同样的音： | C 大调的关系小调是 A 小调。", k="relative"),
    ]),

    dict(id="chords", steps=[
        C("Chords", "和弦", 8),
        L("Stack one third on top of another, | play the three notes together, | and you have a triad, the basic chord.",
          "把一个三度叠在另一个三度上， | 三个音同时弹奏， | 就得到三和弦，最基本的和弦。", k="triad"),
        P("triad_c", k="triad_play"),
        L("A major third with a minor third on top | makes a major chord, bright and settled.",
          "大三度上面叠一个小三度， | 构成大三和弦，明亮而安定。", k="maj"),
        P("chord_major"),
        L("Swap them, and it becomes minor.", "把它们对调，就成了小三和弦。", k="min"),
        P("chord_minor"),
        L("Two minor thirds make a diminished chord, tense and narrow.",
          "两个小三度构成减三和弦，紧张而狭窄。", k="dim"),
        P("chord_dim"),
        L("Two major thirds make an augmented chord, | which seems to hang in the air.",
          "两个大三度构成增三和弦， | 仿佛悬在半空。", k="aug"),
        P("chord_aug"),
        L("Build a triad on every note of the scale, | and a key gives you seven chords, | numbered in Roman numerals.",
          "在音阶的每个音上搭一个三和弦， | 一个调就给你七个和弦， | 用罗马数字编号。", k="diatonic"),
        P("diatonic_chords", k="diatonic_play", post=0.6),
        L("Capitals mark the major chords, | small letters the minor ones.",
          "大写表示大三和弦， | 小写表示小三和弦。", k="caps"),
    ]),

    dict(id="harmony", steps=[
        C("Harmony and cadences", "和声与终止式", 9),
        L("Three chords do most of the work.", "三个和弦承担了大部分工作。", k="func"),
        L("The tonic, one, is home. | The subdominant, four, moves away. | The dominant, five, builds tension that wants to resolve.",
          "主和弦，一级，是家。 | 下属和弦，四级，向外走。 | 属和弦，五级，积累起想要解决的张力。", k="func_names"),
        P("i_iv_v_i", k="func_play", post=0.6),
        L("Add a seventh to the dominant, | and the pull grows stronger.",
          "给属和弦加上七音， | 拉力变得更强。", k="v7"),
        L("Inside it, a tritone squeezes inward | onto the notes of the tonic chord.",
          "它内部的三全音向内收拢， | 落到主和弦的音上。", k="tritone"),
        P("v7_i", k="v7_play", post=0.7),
        L("A cadence is where a phrase comes to rest, | like punctuation.",
          "终止式是乐句停下来的地方， | 就像标点符号。", k="cad"),
        L("Five to one is the authentic cadence, a full stop.",
          "五级到一级是正格终止，一个句号。", k="cad_auth"),
        P("cad_authentic", k="cad_auth_play"),
        L("Four to one is the plagal cadence, the Amen.",
          "四级到一级是变格终止，也就是“阿们”终止。", k="cad_plag"),
        P("cad_plagal", k="cad_plag_play"),
        L("Stopping on five is a half cadence, a comma.",
          "停在五级上是半终止，一个逗号。", k="cad_half"),
        P("cad_half", k="cad_half_play"),
        L("And five to six is the deceptive cadence: | a door that opens onto a different room.",
          "五级到六级是阻碍终止： | 一扇门打开，却通向另一个房间。", k="cad_dec"),
        P("cad_deceptive", k="cad_dec_play", post=0.6),
        L("Some progressions are used so often | they have become part of the air we breathe.",
          "有些和弦进行用得如此频繁， | 已经成了我们呼吸的空气。", k="prog"),
        L("One, five, six, four drives countless pop songs.",
          "一、五、六、四推动着无数流行歌曲。", k="pop_intro"),
        P("pop_progression", k="pop_play", post=0.5),
        L("Two, five, one is the backbone of jazz.", "二、五、一是爵士乐的骨架。", k="jazz_intro"),
        P("ii_v_i_jazz", k="jazz_play", post=0.7),
    ]),

    dict(id="rhythm", steps=[
        C("Rhythm, meter and tempo", "节奏、节拍与速度", 10),
        L("Music happens in time. | Under it runs a steady pulse: the beat.",
          "音乐在时间中展开。 | 它的底下流动着稳定的脉搏：拍子。", k="beat"),
        L("Tempo is the speed of that beat, | in beats per minute. | Sixty,",
          "速度就是拍子的快慢， | 以每分钟多少拍计算。 | 六十，", k="tempo"),
        P("tempo_60", k="t60", pre=0.1, post=0.2),
        L("and a hundred and twenty.", "和一百二十。", k="t120_say"),
        P("tempo_120", k="t120", pre=0.1),
        L("Beats fall into groups, | with a stronger beat at the start of each. | This is meter.",
          "拍子会分组， | 每组开头的一拍更强。 | 这就是节拍。", k="meter"),
        L("Count in fours, | and you have the four-four time of most rock and pop.",
          "按四拍来数， | 就是大多数摇滚和流行音乐的四四拍。", k="m44"),
        P("beat_44", k="m44_play"),
        L("Count in threes, and it becomes a waltz.", "按三拍来数，就成了华尔兹。", k="m34"),
        P("waltz_34", k="m34_play"),
        L("Note values divide the beat. | A whole note splits into two halves, | four quarters, | eight eighths.",
          "音符时值把拍子再细分。 | 一个全音符分成两个二分音符、 | 四个四分音符、 | 八个八分音符。", k="values"),
        P("note_values", k="values_play"),
        L("A time signature tells you how to count. | The top number is the beats in each bar, | the bottom number is which note gets the beat.",
          "拍号告诉你怎么数。 | 上面的数字是每小节的拍数， | 下面的数字表示以哪种音符为一拍。", k="timesig"),
        L("Rhythm comes alive when it plays against the beat. | Here is a plain pattern,",
          "当节奏与拍子相互较劲时，它就活了起来。 | 这是一个平直的节奏型，", k="straight_intro"),
        P("rhythm_straight", k="straight_play"),
        L("and here it is syncopated, | with accents falling between the beats.",
          "这是切分后的版本， | 重音落在拍子之间。", k="sync_intro"),
        P("rhythm_syncopated", k="sync_play", post=0.6),
    ]),

    dict(id="melody", steps=[
        C("Melody and form", "旋律与曲式", 11),
        L("A melody is pitch and rhythm moving together: | a line with a shape.",
          "旋律是音高与节奏的共同运动： | 一条有形状的线。", k="contour"),
        L("Good melodies mix small steps with a few leaps, | and they repeat themselves.",
          "好的旋律把小步进行与少量跳进结合起来， | 并且不断重复自己。", k="steps"),
        L("Four notes open Beethoven's Fifth Symphony.", "四个音开启了贝多芬的第五交响曲。", k="motif_intro"),
        P("beethoven5", k="motif_play", post=0.6),
        L("That tiny idea, a motif, | grows into an entire movement.",
          "这个小小的想法，即动机， | 发展成了整个乐章。", k="motif_grow"),
        L("Melodies often come in pairs of phrases: | a question that ends open,",
          "旋律的乐句常常成对出现： | 一个以开放结尾的问句，", k="question"),
        P("phrase_question", k="q_play", post=0.3),
        L("and an answer that comes home.", "和一个回到家的答句。", k="answer"),
        P("phrase_answer", k="a_play", post=0.5),
        L("Phrases join into sections, | and sections into a form, | labelled with letters.",
          "乐句组成段落， | 段落组成曲式， | 用字母来标记。", k="form"),
        L("A B A is a journey out and home again. | A A B A is the shape of many jazz standards. | And most songs alternate verse and chorus.",
          "ABA 是一次出发又回家的旅程。 | AABA 是许多爵士标准曲的形状。 | 而大多数歌曲在主歌与副歌之间交替。",
          say=["A, B, A, is a journey out and home again.", "A, A, B, A, is the shape of many jazz standards.",
               "And most songs alternate verse and chorus."], k="forms"),
    ]),

    dict(id="modes", steps=[
        C("Modes", "调式", 12),
        L("Play the white keys from C to C, | and you hear the major scale. | Start on a different white key, | and the same notes make a new mode.",
          "从 C 弹到 C 的白键， | 你听到的是大调音阶。 | 从另一个白键开始， | 同样的音就组成了新的调式。", k="modes_intro"),
        L("Dorian, starting on D, | is minor with a brighter sixth.", "多利亚调式，从 D 开始， | 是带有明亮六级音的小调。", k="dorian"),
        P("mode_dorian", k="dorian_play"),
        L("Phrygian, on E, | opens with a dark half step.", "弗里几亚调式，从 E 开始， | 以一个暗淡的半音开头。", k="phrygian"),
        P("mode_phrygian", k="phrygian_play"),
        L("Lydian, on F, | raises the fourth and seems to float.", "利底亚调式，从 F 开始， | 升高了四级音，仿佛在飘浮。", k="lydian"),
        P("mode_lydian", k="lydian_play"),
        L("Mixolydian, on G, | lowers the seventh: | the sound of many rock and folk tunes.",
          "混合利底亚调式，从 G 开始， | 降低了七级音： | 许多摇滚和民谣曲调的声音。", k="mixo"),
        P("mode_mixolydian", k="mixo_play"),
        L("Aeolian, on A, is our natural minor. | Locrian, on B, | is so unstable that it is rarely used.",
          "爱奥利亚调式，从 A 开始，就是自然小调。 | 洛克里亚调式，从 B 开始， | 极不稳定，很少使用。", k="aeol"),
    ]),

    dict(id="tension", steps=[
        C("Tension and resolution", "张力与解决", 13),
        L("Underneath all of this is one idea: | tension, then release.",
          "这一切的底下是同一个想法： | 先紧张，再释放。", k="idea"),
        L("A suspended chord holds a note | that wants to fall.", "挂留和弦保持着一个 | 想要下落的音。", k="sus"),
        P("sus4", k="sus_play", post=0.6),
        L("The leading tone wants to rise. | The dominant wants to fall to the tonic. | Composers delay those wishes, | and the waiting is what we feel.",
          "导音想要上升。 | 属和弦想要落到主和弦。 | 作曲家推迟这些愿望， | 而这份等待，正是我们感受到的东西。", k="delay"),
        L("Here is a short piece that uses everything so far. | Watch its chords, its phrases and its form as it plays.",
          "下面是一首用上了前面所有内容的小曲。 | 听的时候，留意它的和弦、乐句与曲式。", k="piece_intro"),
        P("piece", k="piece", pre=0.4, post=0.8),
    ]),

    dict(id="beyond", steps=[
        C("Beyond twelve equal notes", "十二平均律之外", 14),
        L("One last secret. | The twelve notes of the modern piano are a compromise.",
          "最后一个秘密。 | 现代钢琴的十二个音是一种妥协。", k="secret"),
        L("Stack twelve pure fifths, | and you overshoot seven octaves | by almost a quarter of a semitone. | The circle never quite closes.",
          "叠加十二个纯五度， | 你会比七个八度高出 | 将近四分之一个半音。 | 这个圆永远合不拢。", k="comma"),
        L("Equal temperament fixes this | by making every semitone the same size, | a ratio of the twelfth root of two.",
          "十二平均律的办法是 | 让每个半音都一样大， | 比例是二的十二次方根。", k="et"),
        L("Now every key works, | but every interval except the octave | is slightly off its pure ratio.",
          "这样每个调都能用了， | 但除了八度以外，每个音程 | 都略微偏离纯粹的比例。", k="et_cost"),
        L("Here is a pure major third,", "这是一个纯律大三度，", k="pure_intro"),
        P("third_pure", k="pure_play"),
        L("and the tempered one, | which shimmers as it beats.", "这是平均律的大三度， | 它在拍音中微微颤动。", k="et_intro"),
        P("third_et", k="et_play", post=0.6),
        L("Other traditions divide the octave in other ways.", "其他传统用别的方式划分八度。", k="others"),
        L("Arabic maqam uses notes between the piano's keys. | Maqam Rast has a third | that is neither major nor minor.",
          "阿拉伯木卡姆使用钢琴琴键之间的音。 | 拉斯特木卡姆的三度音 | 既不是大三度，也不是小三度。",
          say=["Arabic makaam uses notes between the piano's keys.", "Makaam Rast has a third",
               "that is neither major nor minor."], k="maqam"),
        P("maqam_rast", k="maqam_play", post=0.6),
        L("Javanese gamelan tunes slendro: | five steps to the octave, of roughly equal size, | and each ensemble has its own tuning.",
          "爪哇甘美兰的斯连德罗音阶： | 一个八度分成五步，大小大致相等， | 每套乐团都有自己的调音。",
          say=["Javanese gamelan tunes slendro:", "five steps to the octave, of roughly equal size,",
               "and each ensemble has its own tuning."], k="slendro"),
        P("slendro", k="slendro_play", post=0.8),
        L("Indian classical music sets each raga over a constant drone, | and musicians tune their notes by ear against it.",
          "印度古典音乐让每一首拉格都在一个不变的持续音上展开， | 乐手凭耳朵对着它校准自己的音。", k="raga"),
        P("raga", k="raga_play", post=0.8),
        L("Twelve equal notes are one answer, | not the only one.", "十二个等分的音是一种答案， | 但不是唯一的答案。", k="one_answer"),
    ]),

    dict(id="close", steps=[
        L("Theory gives names to what you already feel: | the pull of the dominant, | the brightness of major, | the lift of a syncopated beat.",
          "乐理为你早已感受到的东西命名： | 属和弦的拉力、 | 大调的明亮、 | 切分节奏的轻盈。", k="names"),
        L("Learn the names, | and you will start to hear | how the music you love is made.",
          "学会这些名字， | 你就会开始听见 | 你所爱的音乐是怎样构成的。", k="learn"),
        P("finale", k="finale", pre=0.4, post=0.4),
        L("This video was created by Uio and Claude Code. | Thanks for watching!",
          "本视频由 Uio 与 Claude Code 制作。 | 感谢观看！", k="credit", gap=3.0),
    ]),
]


def phrases(line, lang):
    return [p.strip() for p in line[lang].split("|")]


def check():
    n = 0
    for sc in SCENES:
        for st in sc["steps"]:
            if st["type"] != "line":
                continue
            e, z = phrases(st, "en"), phrases(st, "zh")
            assert len(e) == len(z), (st["en"], st["zh"])
            if st["say"]:
                assert len(st["say"]) == len(e), st["en"]
            n += len(" ".join(e).split())
    return n


if __name__ == "__main__":
    print("words:", check())
