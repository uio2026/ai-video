"""The dialogue. Each line: id, speaker, English, Chinese, how it is said.
' | ' splits a line into captions, at the same places in both languages. SAY holds other spellings for the voice."""

LINES = [
    # 1 the hall
    ('pa',      'booth',  'Elsewhere. | Be there already.', '别处传送。 | 说到就到。', 'a calm, smiling station announcement'),
    ('prac1',   'otis',   'Happy birthday, Mina.', '生日快乐，米娜。', 'practising to himself, too formal, unsure'),
    ('prac2',   'otis',   'Happy BIRTHDAY, Mina!', '生日快乐，米娜！', 'practising again, far too loud and jolly'),
    ('prac3',   'otis',   'Too much.', '过头了。', 'embarrassed, small, to himself'),
    ('ready',   'booth',  'Booth seven is ready for you!', '七号舱已为您准备好！', 'bright and delighted'),
    ('where',   'booth',  'Good evening! Where would you like to be?', '晚上好！您想在哪儿？', 'bright and delighted'),
    ('moon',    'otis',   "The Moon, please. | It's my daughter's birthday.", '去月球，谢谢。 | 今天是我女儿的生日。', 'polite, then proud and happy'),
    ('lovely',  'booth',  "How lovely! | You won't feel a thing.", '真好！ | 您不会有任何感觉。', 'bright and delighted'),
    ('arr1',    'booth',  'You have arrived!', '您已到达！', 'triumphant, like a game show'),
    ('birthd',  'otis',   'Happy birthd...', '生日快……', 'bursting out with joy, breaking off in confusion'),
    # 2 the receipt
    ('isnt',    'otis',   "This isn't the Moon.", '这不是月球。', 'puzzled, quiet'),
    ('nosir',   'maud',   'No, sir.', '不是，先生。', 'flat, not looking up'),
    ('said',    'otis',   "It said I'd arrived.", '它说我已经到了。', 'puzzled, a little hurt'),
    ('youhave', 'maud',   'You have. | There you are.', '您到了。 | 您在这儿呢。', 'patient, matter of fact'),
    ('thatsme', 'otis',   "That's me.", '那是我。', 'slowly, astonished'),
    ('yessir',  'maud',   'Yes, sir.', '是的，先生。', 'flat'),
    ('whoami',  'otis',   'Then who am I?', '那我是谁？', 'small, frightened'),
    ('receipt', 'maud',   "You're the receipt.", '您是存根。', 'reading it off a page, dry as dust'),
    # 3 how it works
    ('how1',    'booth',  "Did you know? | We never actually send you. You're far too heavy!", '您知道吗？ | 其实我们从不传送您本人。您太重了！', 'jolly presenter of an old company film'),
    ('how2',    'booth',  'Lamp One reads you, | down to the last eyebrow.', '一号灯读取您， | 精确到最后一根眉毛。', 'jolly presenter of an old company film'),
    ('how3',    'booth',  'We send the list, and over there they make you again. | Fresh!', '我们把清单发过去，那边照着再做一个。 | 新鲜出炉！', 'jolly presenter of an old company film'),
    ('how4',    'booth',  'And over here, | Lamp Two tidies up.', '而这边呢， | 二号灯负责收拾干净。', 'jolly presenter, very slightly careful'),
    ('how5',    'booth',  'It takes a third of a second, | and nobody has ever complained!', '只要三分之一秒， | 而且从来没有人投诉过！', 'jolly presenter, proud'),
    # 4 the form
    ('gone',    'maud',   "Lamp Two's gone.", '二号灯坏了。', 'flat, tired'),
    ('tidies',  'otis',   'Tidies up.', '收拾干净。', 'repeating a word he has just understood'),
    ('terms',   'maud',   "It's in the terms, sir. Page forty-one. | Nobody reads the terms.", '条款里写着呢，先生。第四十一页。 | 没有人看条款。', 'patient, not unkind'),
    ('sign',    'maud',   "If you'd sign here, | it'll be as if you never stayed.", '请在这儿签字， | 就当您从没留下过。', 'polite office routine'),
    ('again',   'otis',   'Send me again.', '再传我一次。', 'a sudden idea, urgent'),
    ('icould',  'maud',   "I could. He'd arrive. | And you'd be here, with two forms.", '可以。他会到达。 | 而您会在这儿，手里两张表。', 'reasonable, dry'),
    ('home',    'otis',   "Then I'll go home.", '那我回家。', 'trying to sound firm'),
    ('tooth',   'maud',   "One flat. One job. One toothbrush. | He's back on Sunday.", '一套房子，一份工作，一把牙刷。 | 他星期天就回来。', 'listing, gently merciless'),
    ('tall',    'otis',   "That's a very tall cake.", '那蛋糕可真高。', 'quiet, watching a screen, lost'),
    ('gravity', 'maud',   "It's the gravity.", '引力的缘故。', 'kindly, dry'),
    ('wish',    'otis',   'What did she wish for?', '她许了什么愿？', 'very quiet, tender'),
    ('nosound', 'maud',   "There's no sound on it, sir.", '这个没有声音，先生。', 'softer than before'),
    ('sign2',   'otis',   'Does anybody ever sign this?', '有人签过这个吗？', 'after reading a long form, thoughtful'),
    ('once',    'maud',   "Not once they've read it.", '看完的，一个都没有。', 'dry, with a trace of approval'),
    # 5 the staff
    ('seaside', 'maud',   'The seaside. | Two weeks.', '去海边。 | 两个星期。', 'plain, looking ahead'),
    ('thirty',  'maud',   "Thirty-one years ago. | I'm told I had a lovely time.", '三十一年前。 | 听说我玩得很开心。', 'plain, no self-pity'),
    ('polite',  'maud',   "She wasn't to know. | She was only being polite.", '她又不知道。 | 她只是客气一句。', 'plain, a little fond'),
    ('evening', 'staff',  'Evening.', '晚上好。', 'several tired people at once'),
    ('getstaff','maud',   'Where did you think they get the staff?', '您以为员工都是哪儿来的？', 'dry'),
    ('fancy',   'lobster','Fancy dress party. | Eleven years.', '化装舞会。 | 十一年了。', 'very deep, weary, dignified'),
    ('lamps',   'otis',   "That's a lot of broken lamps.", '坏掉的灯可真不少。', 'slowly working something out'),
    ('million', 'maud',   'Eleven million passengers a day. | I do what I can.', '每天一千一百万乘客。 | 我能做多少，就做多少。', 'low, plain, the most serious line she has'),
    ('warm',    'otis',   "This one's still warm.", '这个还是热的。', 'hushed'),
    ('whyme',   'otis',   'Why me?', '为什么是我？', 'hushed'),
    ('pract',   'maud',   'You were practising.', '因为您在练习。', 'simple, gentle, almost embarrassed'),
    # 6 the weekend
    ('arr2',    'booth',  'You have arrived!', '您已到达！', 'triumphant, like a game show'),
    ('vegas',   'magician', "This isn't Las Vegas.", '这不是拉斯维加斯。', 'a grand showman, deflated'),
    ('arr3',    'booth',  'You have arrived!', '您已到达！', 'triumphant, like a game show'),
    ('sauna',   'sauna',  "This isn't the sauna.", '这不是桑拿房。', 'a cold, wet, polite man'),
    ('arr4',    'booth',  'You have arrived!', '您已到达！', 'triumphant, like a game show'),
    ('church',  'groom',  "This isn't the church.", '这不是教堂。', 'a nervous young groom'),
    # 7 Sunday
    ('arr5',    'booth',  'You have arrived!', '您已到达！', 'triumphant, like a game show'),
    ('taller',  'otis2',  'It was taller.', '它本来更高的。', 'apologetic, looking at a collapsed cake'),
    ('gravity2','otis',   "It's the gravity.", '引力的缘故。', 'kind, a little wry'),
    ('how_a',   'otis2',  'How... Sorry. You go.', '你…… 抱歉。你先说。', 'awkward, starting to speak and stopping'),
    ('how_b',   'otis',   'How... Sorry. You go.', '你…… 抱歉。你先说。', 'awkward, starting to speak and stopping'),
    ('trip',    'otis',   'How was the trip?', '路上怎么样？', 'polite small talk'),
    ('nothing', 'otis2',  "Didn't feel a thing.", '一点感觉都没有。', 'cheerful, innocent'),
    ('reads',   'otis2',  "She's eight. She reads everything. | She read the terms.", '她八岁了，见什么读什么。 | 她读了条款。', 'proud, then grave'),
    ('allof',   'maud',   'All of them?', '全部？', 'truly impressed, for the first time'),
    ('page41',  'otis2',  "Page forty-one. | I said nobody gets left behind. She said, Daddy, read it.", '第四十一页。 | 我说没有人会被留下。她说："爸爸，你自己看。"', 'quiet, telling it as it was'),
    ('slice',   'otis2',  'She cut a slice for the one who stayed.', '她给留下来的那个人切了一块。', 'gentle, holding something out'),
    ('wish2',   'otis',   'What did she wish for?', '她许了什么愿？', 'very quiet, tender'),
    ('two',     'otis2',  'That I could be in two places at once.', '希望我能同时在两个地方。', 'rueful, half laughing'),
    ('which',   'otis2',  'So which of us is really...', '那我们俩到底谁才是……', 'hesitant, afraid of the answer'),
    ('yes2',    'maud',   'Yes, sir.', '都是，先生。', 'flat, final, kind'),
    ('turn',    'otis2',  "She says next year it's your turn.", '她说，明年轮到你。', 'warm, passing on a message'),
    ('ferry',   'otis',   "I'll take the ferry.", '我坐渡船去。', 'quietly decided'),
    ('three',   'otis2',  'That takes three days.', '那要三天。', 'surprised'),
    ('takesme', 'otis',   'It takes ME.', '可去的是我。', 'gentle, smiling, stress on the last word'),
    ('oh',      'otis2',  'Oh.', '……哦。', 'a horrible thought arriving'),
    # 8 the cake
    ('good',    'maud',   "That's very good.", '真好吃。', 'mouth half full, sincere'),
    ('taller2', 'otis',   'It was taller.', '它本来更高的。', 'content, deadpan'),
    ('myturn',  'otis',   'When is it your turn?', '什么时候轮到你？', 'simple, as if it were obvious'),
    ('atwhat',  'maud',   'My turn at what, Otis?', '轮到我干什么，奥蒂斯？', 'mildly puzzled'),
    ('theSea',  'otis',   'The seaside.', '去海边。', 'gentle'),
    ('arr6',    'booth',  'You have arrived!', '您已到达！', 'triumphant, like a game show'),
    ('lisbon',  'lisbon', "Surprise! | This isn't Lisbon.", '惊喜！ | 这不是里斯本。', 'bursting out with joy, breaking off, puzzled'),
    ('cake',    'otis',   'No. | Come and sit down. Do you like cake?', '不是。 | 来，坐下吧。您喜欢蛋糕吗？', 'very kind, unhurried'),
    # 9 a year later
    ('ages',    'mina',   'You took ages.', '你怎么才来呀。', 'a nine-year-old, indignant and delighted'),
    ('iknow',   'otis',   'I know. | Happy birthday, Mina.', '我知道。 | 生日快乐，米娜。', 'almost no voice, then warm and simple'),
    # after the credits
    ('arr7',    'booth',  'You have arrived!', '您已到达！', 'triumphant, like a game show'),
    ('evening2','lobster','Fancy dress party?', '化装舞会？', 'very deep, weary, dignified, with sudden hope'),
]

# Writing in the picture that needs a caption: shot, from, to (seconds in the shot), English, Chinese
NOTES = [('read', 1.7, 5.3, '"I, the receipt, agree not to have stayed."', '"本人，即存根，同意自己从未留下。"'),
         ('back', 1.5, 2.55, '"Wish you were here."', '"真希望你也在这里。"'),
         ('desk', 1.4, 5.2, 'Maud: at the seaside. Otis: on the Moon. Back in a week.', '莫德：去海边了。奥蒂斯：去月球了。一周后回来。')]
CREDIT = ('This video was created by Uio and Claude Code. Thanks for watching!', '本片由 Uio 与 Claude Code 制作。感谢观看！')
TITLE = ('You Have Arrived', '您已到达')

SAY = {'prac2': 'Happy birthday, Mina!', 'birthd': 'Happy birth-', 'takesme': 'It takes me.',
       'page41': 'Page forty-one. I said nobody gets left behind. She said, "Daddy. Read it."'}

BY = {l[0]: dict(id=l[0], who=l[1], en=l[2], zh=l[3], how=l[4], say=SAY.get(l[0], l[2].replace(' | ', ' '))) for l in LINES}


def captions(i):
    l = BY[i]; return list(zip(l['en'].split(' | '), l['zh'].split(' | ')))


if __name__ == '__main__':
    assert len(BY) == len(LINES), 'an id is used twice'
    for l in LINES:
        assert l[2].count(' | ') == l[3].count(' | '), l[0]
    print(len(LINES), 'lines,', sum(len(b['say'].split()) for b in BY.values()), 'words')
