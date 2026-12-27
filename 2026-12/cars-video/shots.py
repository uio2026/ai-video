"""What is seen, tied to what is said. Every shot of script.txt has a list of (caption, picture): the picture that starts with that caption.

T:scene              a toy scene (toys/); the same scene twice in a shot goes on where it was
A:film@second[/y]    archive film from archive.json, from that second; y (0 to 1) is where the 16:9 window sits in the 4:3 frame
P:photo[/x,y,z>x,y,z]  a photograph from photos.json, and a move from one place and zoom to another
C:kind|text|...      type, on a dark ground (dark), as a big number (num), or one of the drawings in cards.py
A note after ' ~ ' names what is on the screen, and '#' puts a number over the picture.
`python shots.py` checks the list and writes build/jobs.json for Blender.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).parent; SF, HP, MH = 'San Francisco, 1906', 'Highland Park, Michigan, 1910s–20s', 'Flint, Michigan, 1936 (Master Hands)'
W = 'C:dark|'
SHOTS = {
 '00.rope': [(0, 'T:rope_hangs')], '00.ask': [(0, 'T:rope_ask')], '00.rule': [(0, 'A:handsall@1742'), (1, 'A:t_line@46'), (2, 'A:handsall@1392')], '00.cast': [(0, 'T:cast')], '00.waiting': [(0, 'T:waiting')], '00.title': [(0, 'T:title')],
 '01.horses': [(0, 'A:market1906@17 ~ ' + SF), (1, 'P:mulberry/.30,.55,1.5>.60,.60,1.35'), (2, 'A:market1906@95'), (3, 'T:horse_exhaust')],
 '01.manure': [(0, 'T:horse_exhaust'), (2, 'A:market1906@128 ~ ' + SF), (4, 'T:horse_exhaust')], '01.cugnot': [(0, 'P:cugnot/.45,.5,1.05>.55,.5,1.25'), (2, 'P:cugnot/.25,.45,1.9>.38,.48,1.7')],
 '01.benz': [(0, 'P:benz_old'), (2, 'P:benz_old/.72,.60,2.3>.55,.60,1.9'), (3, 'T:horsepower')], '01.nocustomer': [(0, 'T:trike_show'), (2, 'P:bertha')], '01.bertha': [(0, 'P:bertha'), (1, 'T:trike_drive')], '01.pharmacy': [(0, 'T:pharmacy'), (2, 'T:exhibits')], '01.roadtest': [(0, 'T:push_hill')],
 '01.france': [(0, 'A:gmworld1@97.5 ~ Paris, 1920s'), (2, 'P:panhard/.5,.5,1.05>.45,.5,1.3'), (4, 'P:panhard/.68,.55,2.1>.60,.55,1.8'), (5, 'P:panhard/.30,.55,2.1>.40,.55,1.8'), (7, 'A:styling@136')], '01.french': [(0, 'C:words|GARAGE|CHASSIS|AUTOMOBILE|CHAUFFEUR')], '01.furniture': [(0, 'T:bench'), (3, 'T:pa_rich')],
 '02.steam': [(0, 'P:steam'), (2, 'P:steam/.62,.60,2.0>.52,.58,1.6')], '02.petrol': [(0, 'T:crank')], '02.electric': [(0, 'T:electric_go')], '02.census': [(0, 'T:census')], '02.jamais': [(0, 'P:jenatzy2/.531,.5,1.36>.53,.52,1.5'), (2, 'P:jenatzy1/.5,.5,1.1>.5,.45,1.4'), (3, 'P:jenatzy1/.45,.40,2.3>.48,.42,2.0')],
 '02.firstask': [(0, 'T:firstask')], '02.spindletop': [(0, 'P:gusher/.5,.80,1.0>.5,.22,1.0')], '02.crank': [(0, 'T:bridge'), (6, 'C:num|1957|the first time anybody seems to have written it down|第一次有人把它写下来')], '02.kettering': [(0, 'P:kettering'), (2, 'T:irony')], '02.irony': [(0, 'T:irony')], '02.clara': [(0, 'P:charging/.5,.5,1.05>.5,.5,1.25'), (2, 'P:detroit17'), (3, 'A:t15m@80 ~ Henry Ford, 1927')],
 '03.henry': [(0, 'A:highland@123 ~ Henry Ford, 1910s')], '03.selden': [(0, 'T:selden'), (3, 'P:selden')], '03.modelt': [(0, 'A:fordcars@123 ~ Ford Model Ts, 1910s–20s'), (1, 'A:fordcars@578'), (2, 'A:fordcars@333'), (3, 'A:highland@28')],
 '03.slaughter': [(0, 'A:t_line@112'), (2, 'T:piglet')], '03.rope1913': [(0, 'P:line1913/.5,.5,1.05>.5,.5,1.3'), (1, 'A:t_line@9 ~ ' + HP)], '03.clock': [(0, 'T:clock')], '03.nut': [(0, 'T:nut')], '03.leave': [(0, 'A:visit@405 ~ Highland Park, 1910s'), (1, 'A:visit@420')],
 '03.fivedollars': [(0, 'A:highland@186'), (1, 'C:num|$5|a day, about twice the usual pay|日薪，约为通常工资的两倍'), (2, 'A:visit@348.8 ~ Workers outside Highland Park, 1910s'), (3, 'A:highland@202')], '03.inspect': [(0, 'C:five'), (2, 'T:inspect')], '03.cheaper': [(0, 'A:fordcars@412'), (1, 'A:fordcars@428 #about $850'), (2, 'A:fordcars@160.7 #less than $300')],
 '03.black': [(0, 'T:black'), (3, 'A:fordcars@144'), (5, 'A:fordcars@350')], '03.flood': [(0, 'A:visit@112 ~ Detroit, 1920s'), (1, 'A:highland@54'), (2, 'A:t_line@56')], '03.ask1914': [(0, 'T:loud')],
 '04.sloan': [(0, 'P:sloan'), (2, 'A:gmworld1@480 ~ 1920s')], '04.durant': [(0, 'P:durant')], '04.ladder': [(0, 'T:ladder')], '04.colour': [(0, 'T:colour')], '04.credit': [(0, 'T:credit'), (3, 'A:gmworld1@396.6 #3 of 4')], '04.lastyear': [(0, 'T:lastyear')], '04.earl': [(0, 'P:earl/.5,.5,1.02>.5,.5,1.2'), (2, 'P:earl/.42,.38,2.2>.45,.40,1.9')],
 '04.fifteen': [(0, 'A:t15m@9 ~ 26 May 1927'), (2, 'A:t15m@15'), (3, 'A:t15m@54 ~ Henry and Edsel Ford, 1927'), (4, 'A:handsall@1466')], '04.silence': [(0, 'T:stopped'), (2, 'A:modela@12 ~ October 1927')], '04.knock': [(0, 'A:handsall@914 ~ 1936'), (1, 'P:midgley'), (4, 'C:ethyl')],
 '04.bayway': [(0, W + 'Bayway, New Jersey|October 1924|1924年10月，新泽西州贝威'), (3, W + 'At least five dead|至少五人死亡'), (4, 'A:freeway@131'), (5, 'A:freeway@288'), (6, W + '2021|the last country stops selling it for cars|最后一个国家停售')],
 '05.crash': [(0, 'T:slump')], '05.hunger': [(0, 'A:modela@362 ~ The River Rouge plant, 1920s'), (2, 'A:modela@396'), (3, W + '7 March 1932'), (5, W + 'Joe York · Joe DeBlasio|Coleman Leny · Joe Bussell|Curtis Williams')], '05.speedup': [(0, 'A:handsall@1366 ~ ' + MH), (1, 'A:handsall@1064'), (2, 'A:handsall@964')], '05.strikeold': [(0, 'A:visit@361'), (1, 'A:fordcars@219'), (2, 'A:visit@378')],
 '05.sitdown': [(0, 'P:flint_window/.5,.5,1.02>.5,.5,1.3'), (3, 'P:flint_seats')], '05.simple': [(0, 'P:flint_seats/.4,.55,1.7>.55,.5,1.5'), (2, 'P:flint_meal'), (3, 'P:flint_sleep')], '05.bulls': [(0, 'P:flint_window/.35,.45,2.2>.55,.45,2.0'), (1, 'P:flint_drill'), (4, 'P:flint_window/.7,.4,2.4>.6,.45,1.8')], '05.genora': [(0, 'T:brigade')], '05.plant4': [(0, 'T:ruse')], '05.guard': [(0, 'P:flint_guard')],
 '05.signed': [(0, 'P:flint_window/.5,.5,1.4>.5,.5,1.05 #44 days'), (2, 'A:handsall@1642')], '05.overpass': [(0, 'A:modela@388 ~ The River Rouge plant'), (2, 'A:rouge@141/.05 ~ Ford workers, 1930s')], '05.nothing': [(0, 'T:seated'), (1, 'A:suburbs@97 ~ 1957'), (2, 'T:seated')],
 '06.notes': [(0, 'T:notebooks'), (2, 'A:gmworld1@195 ~ General Motors film, 1927')], '06.citroen': [(0, 'T:pa_fr')], '06.eiffel': [(0, 'P:eiffel1/.5,.30,1.09>.5,.62,1.09'), (2, 'P:eiffel2'), (3, 'T:toyshop')], '06.traction': [(0, 'P:traction/.5,.5,1.05>.5,.5,1.25'), (1, 'T:tt_traction'), (4, 'P:traction/.35,.55,2.0>.45,.55,1.7'), (6, 'P:traction/.68,.45,2.2>.55,.5,1.6')], '06.lingotto': [(0, 'T:lingotto'), (3, 'P:lingotto')],
 '06.seven': [(0, 'T:tt_seven'), (3, 'T:pa_seven')], '06.fewer': [(0, 'T:fewer')], '06.promise': [(0, 'P:kdf')],
 '07.stamps': [(0, 'P:kdf/.35,.5,1.6>.55,.5,1.4'), (2, 'P:stamps2'), (3, 'P:stamps1')], '07.porsche': [(0, 'P:beetle1946'), (3, W + 'Josef Ganz|1898–1967|约瑟夫·甘茨')],
 '07.factory': [(0, W + 'The Volkswagen factory|1939–1945|大众汽车工厂'), (3, W + 'April 1944|1944年4月'), (4, 'C:twothirds'), (6, W + 'and prisoners of concentration camps|以及集中营囚犯')], '07.ruhen': [(0, W + 'Rühen|吕恩'), (3, W + '365'), (4, W + 'Daimler-Benz · BMW|Ford-Werke · Opel')],
 '07.america': [(0, 'A:handsall@1818'), (1, 'A:wareffort@169'), (2, 'A:wareffort@190 ~ Ford war production, 1940s')], '07.convert': [(0, 'A:wareffort@265'), (1, 'A:wareffort@92')], '07.willow': [(0, 'P:willow1/.5,.5,1.07>.5,.45,1.32'), (1, 'A:willow@83 ~ Willow Run, 1943')], '07.hourly': [(0, 'A:willow@470'), (1, 'A:willow@503'), (2, 'A:willow@528 #8,685')], '07.women': [(0, 'A:willow@306 ~ Lunch at Willow Run, 1943'), (1, 'A:willow@158'), (3, 'A:willow@298')],
 '08.hirst': [(0, 'P:beetle1946/.5,.5,1.05>.5,.45,1.4'), (2, 'P:hirst')], '08.green': [(0, 'T:green')], '08.nobody': [(0, 'T:nobody')], '08.dime': [(0, 'T:dime')], '08.beetle': [(0, 'T:overtakes')], '08.thinksmall': [(0, 'T:think_small')], '08.twocv': [(0, 'T:eggs'), (6, 'P:tpv')], '08.fiat': [(0, 'P:fiat500/.4,.5,1.2>.6,.5,1.05'), (1, 'T:tt_fiat500')],
 '08.trabant': [(0, 'P:trabant'), (2, 'T:queue')], '08.mini': [(0, 'P:mini1/.5,.5,1.02>.5,.5,1.25'), (3, 'T:mini_x')], '08.togliatti': [(0, 'P:lada'), (2, 'T:pa_lada')], '08.asksmall': [(0, 'T:asksmall')],
 '09.big': [(0, 'A:dreaming@96 ~ General Motors show film, 1956'), (2, 'A:dreaming@141'), (3, 'A:dreaming@185')], '09.wilson': [(0, 'A:dreaming@354'), (2, 'A:dreaming@368'), (3, 'A:dreaming@384'), (4, 'A:dreaming@413'), (5, 'A:dreaming@323')], '09.p38': [(0, 'P:earl/.42,.38,1.7>.5,.45,1.3'), (1, 'P:p38'), (3, 'T:tt_sedan48')],
 '09.grow': [(0, 'T:grow'), (5, 'P:fin59')], '09.obsolete': [(0, 'A:styling@357 ~ Ford design studio, 1964'), (1, 'A:styling@384'), (2, 'A:styling@397')], '09.highway': [(0, 'A:freeway@27 ~ Los Angeles, 1959'), (1, 'A:suburbs@1160'), (2, 'A:freeway@98.6'), (3, 'A:freeway@69'), (4, 'A:freeway@89')], '09.edsel': [(0, 'P:edsel/.5,.5,1.05>.5,.5,1.25'), (1, 'P:edsel/.30,.50,2.2>.36,.50,1.8')],
 '09.moore': [(0, 'P:moore'), (1, 'T:poet'), (4, 'T:edsel'), (7, 'T:tt_turtle')],
 '10.number': [(0, 'A:freeway@36'), (1, W + '50,000+|deaths on American roads in 1966|1966年美国道路死亡人数'), (2, 'A:freeway@209 ~ 1959')], '10.stapp': [(0, 'P:stapp/.5,.5,1.02>.5,.5,1.2'), (2, 'P:stapp/.40,.45,1.9>.5,.48,1.6')], '10.twocrash': [(0, 'C:crash')], '10.bohlin': [(0, 'C:belt')], '10.nader': [(0, 'P:nader'), (2, 'A:corvair@87 ~ Chevrolet Corvair, 1960')], '10.detectives': [(0, 'A:corvair@57'), (1, 'T:detectives')],
 '10.apology': [(0, 'P:nader'), (2, 'A:corvair@214'), (3, 'C:num|$425,000|paid to Ralph Nader in 1970|1970年赔给纳德')], '10.law': [(0, 'A:styling@804'), (1, 'A:styling@437'), (3, 'A:freeway@126 #4× safer per mile'), (5, 'A:freeway@311'), (6, W + '1 190 000|deaths on the world’s roads in 2021|2021年全球道路死亡人数')], '10.smog': [(0, 'P:smog/.5,.5,1.02>.5,.5,1.25'), (2, 'T:nose')], '10.nose': [(0, 'T:nose')], '10.cleanair': [(0, 'P:smog/.3,.6,1.8>.6,.6,1.6'), (2, 'A:freeway@292')],
 '10.honda': [(0, 'P:civic'), (3, 'A:dreaming@398'), (4, 'A:corvair@298'), (5, 'T:flown'), (8, 'T:tt_civic')],
 '11.loom': [(0, 'P:loom/.36,.40,1.62>.42,.36,1.9'), (2, 'P:loom2'), (3, 'P:loom/.40,.30,2.5>.34,.46,2.3')], '11.patent': [(0, 'P:loom2/.5,.45,1.7>.5,.5,1.35'), (1, 'P:aa/.5,.5,1.02>.5,.5,1.15')], '11.near': [(0, 'P:aa/.35,.5,2.0>.55,.5,1.8'), (2, 'A:wareffort@221 ~ US Army trucks, 1940s'), (3, W + 'Korea|1950–1953|朝鲜半岛')], '11.eiji': [(0, 'A:modela@527 ~ The River Rouge plant'), (1, 'A:rouge@326/.05'), (2, 'A:rouge@213.6/.05')], '11.waste': [(0, 'T:heaps')], '11.ohno': [(0, 'T:kanban'), (3, 'A:suburbs@806 ~ An American supermarket, 1957'), (5, 'A:suburbs@789')],
 '11.habit': [(0, 'T:andon')], '11.less': [(0, 'T:fewerstops')], '11.lostrope': [(0, 'A:rouge@312.6/.05 ~ Ford’s Rouge plant, 1930s'), (3, 'A:handsall@262')], '11.lordstown': [(0, 'T:lordstown')], '11.embargo': [(0, 'P:gas1/.5,.5,1.02>.5,.5,1.2'), (1, 'P:gas2/.5,.5,1.2>.5,.5,1.02'), (2, 'P:gas3/.35,.5,1.4>.65,.5,1.4')], '11.imports': [(0, 'A:corvair@302'), (1, 'P:civic/.6,.5,1.5>.4,.5,1.3'), (3, 'T:imports')],
 '11.chin': [(0, 'A:visit@472 ~ Highland Park'), (1, 'P:chin1'), (5, 'P:chin2')], '11.fremont': [(0, 'P:nummi/.25,.5,1.0>.45,.5,1.0'), (2, 'P:nummi/.72,.55,1.5>.60,.55,1.3'), (4, W + 'Fremont, California|closed 1982|1982年关闭')], '11.nummi': [(0, 'T:nummi')], '11.okay': [(0, 'T:okay'), (2, 'T:pulls'), (4, 'T:okay')],
 '12.countries': [(0, 'A:gmworld1@1 ~ 1927'), (1, 'T:pa_world')], '12.brazil': [(0, 'A:brazil@34 ~ São Paulo, 1948'), (1, 'A:brazil@555'), (2, 'A:brazil@294'), (3, 'A:brazil@46')], '12.mexico': [(0, 'T:tt_beetle')], '12.india': [(0, 'P:ambassador'), (3, 'P:maruti')], '12.korea': [(0, 'P:pony/.5,.5,1.05>.5,.5,1.25'), (2, 'P:pony/.68,.55,2.0>.55,.55,1.7')], '12.pony': [(0, 'T:pony')], '12.parts': [(0, 'T:longline')],
 '12.merger': [(0, 'T:merger'), (3, 'C:silent'), (5, 'T:merger')], '12.suv': [(0, 'T:taller')], '12.asksuv': [(0, 'T:asksuv')], '12.nano': [(0, 'P:nano/.5,.5,1.02>.5,.5,1.2'), (1, 'T:nano')],
 '13.lehman': [(0, 'T:credit_stops'), (3, 'P:lehman/.5,.45,1.3>.5,.5,1.05')], '13.jets': [(0, 'T:jets'), (4, 'T:bycar')], '13.bankrupt': [(0, 'P:gmhq/.5,.5,1.02>.5,.45,1.3'), (2, 'C:num|–$10 billion|roughly what the state did not get back|政府没能收回的大约数额'), (5, 'P:gmhq/.5,.35,1.7>.5,.4,1.4')], '13.towns': [(0, 'P:packard/.4,.5,1.2>.6,.5,1.1')], '13.lastcorolla': [(0, 'T:rope_still')], '13.sold': [(0, 'P:nummi/.40,.5,1.0>.62,.5,1.0'), (1, 'P:fremont3'), (3, 'T:headlamp')],
 '13.dieselgate': [(0, 'T:twofaced')], '13.software': [(0, 'C:code'), (3, 'C:num|11 000 000|cars that knew when they were being tested|辆车知道自己正在接受检测'), (4, 'T:pa_kin')],
 '14.ev1': [(0, 'P:ev1/.5,.5,1.02>.5,.5,1.2'), (3, 'T:ev1')], '14.funeral': [(0, 'P:funeral1'), (2, 'P:funeral2'), (3, 'T:noask')], '14.battery': [(0, 'T:cells'), (5, 'P:fremont1/.5,.5,1.02>.5,.5,1.2')], '14.underrated': [(0, 'P:robots/.5,.5,1.3>.5,.5,1.05'), (1, 'T:choke')], '14.jiefang': [(0, 'P:jiefang/.5,.5,1.02>.5,.5,1.2'), (3, 'T:pa_truck')], '14.santana': [(0, 'P:santana'), (4, 'T:handshake')], '14.wangang': [(0, 'P:wangang'), (1, 'T:goround')], '14.byd': [(0, 'T:bet')], '14.hundreds': [(0, 'T:hundreds')],
 '14.third': [(0, 'T:pa_china'), (1, 'P:bydship/.5,.5,1.02>.5,.5,1.2'), (2, 'P:xiaomi/.5,.5,1.05>.5,.5,1.2 #34.5 million'), (4, 'T:pa_china')], '14.chips': [(0, 'T:stop20'), (3, 'T:chips'), (7, 'T:longcord')], '14.justincase': [(0, 'T:justincase')], '14.isittime': [(0, 'T:shares')], '14.nearly': [(0, 'T:nearly')],
 '14.honest': [(0, 'P:mine'), (2, 'P:power'), (3, 'P:packard/.72,.45,1.7>.55,.5,1.4'), (4, W + 'Brussels|28 February 2025|2025年2月28日，布鲁塞尔')], '14.dark': [(0, 'T:dark')], '14.humanoid': [(0, 'T:humanoids'), (3, 'T:fired')], '14.driverless': [(0, 'T:driverless'), (1, 'P:waymo')], '14.question': [(0, 'T:question')],
 '14.thanks': [(0, 'A:handsall@1756'), (2, 'A:t15m@20'), (3, 'P:flint_sleep/.5,.55,1.6>.5,.5,1.3'), (4, 'P:stapp/.5,.5,1.5>.5,.5,1.2'), (5, 'T:nose'), (6, 'T:okay')], '14.now': [(0, 'P:fremont2/.5,.5,1.0>.5,.5,1.2'), (3, 'T:aboard')], '14.horse': [(0, 'T:horse_end')], '14.credit': [(0, 'T:goodbye')],
}


def plan():
    """[(t0, t1, picture, note, number, job, offset)] in order, without gaps, and the toy jobs {name: scene, dur, cue}."""
    T = json.loads((HERE / 'build/timeline.json').read_text('utf8')); out, jobs = [], {}
    for s in T['shots']:
        i, a, b = s['id'], s['start'], s['end']
        if i.endswith('.sign'): segs = [(a, 'T:sign_' + i[:2])]; cues = [a]
        else:
            cues = [q['start'] + .05 for l in s['lines'] for q in l['caps']] or [a]; segs = [(a if k == 0 else cues[k] - .12, p) for k, p in SHOTS[i]]
        for n, (t0, p) in enumerate(segs):
            t1 = segs[n + 1][0] if n + 1 < len(segs) else b; p, _, num = p.partition(' #'); p, _, note = p.partition(' ~ ')
            if ' ~ ' in num: num, _, note = num.partition(' ~ ')
            job, off = None, 0.
            if p[0] == 'T':
                job = i + '.' + p[2:]
                if job not in jobs: jobs[job] = dict(scene=p[2:], start=t0, cue=[round(c - t0, 3) for c in cues if c > t0 - .2] if n or not i.endswith('sign') else [0.])
                off = t0 - jobs[job]['start']; jobs[job]['dur'] = round(t1 - jobs[job]['start'] + .12, 3); jobs[job].setdefault('use', []).append([round(max(0, off - .1), 3), jobs[job]['dur']])
            out.append((round(t0, 3), round(t1, 3), p, note, num, job, round(off, 3)))
    return out, jobs, T['duration']


if __name__ == '__main__':
    P, J, D = plan(); T = json.loads((HERE / 'build/timeline.json').read_text('utf8')); ids = {s['id'] for s in T['shots'] if not s['id'].endswith('sign')}; assert ids == set(SHOTS), ids ^ set(SHOTS)
    photos, films = json.loads((HERE / 'photos.json').read_text('utf8')), json.loads((HERE / 'archive.json').read_text('utf8')); kinds = {}
    for t0, t1, p, *_ in P:
        k = p[2:].split('/')[0].split('@')[0]; kinds[p[0]] = kinds.get(p[0], 0) + t1 - t0; assert t1 - t0 > .8, (t0, t1, p)
        if p[0] == 'P' and k not in photos: print('no photograph', k)
        if p[0] == 'A': assert k in films, k
    (HERE / 'build/jobs.json').write_text(json.dumps(J, ensure_ascii=False, indent=1), 'utf8')
    print(len(P), 'pictures;', {k: round(v / 60, 1) for k, v in kinds.items()}, 'min;', len(J), 'toy scenes,', round(sum(j['dur'] for j in J.values()) * 30), 'frames'); print('long:', [(round(t0), p, round(t1 - t0)) for t0, t1, p, *_ in P if t1 - t0 > 16 and p[0] != 'T'])
