"""Reads script.txt. `python script.py` checks it: phrases that match, caption lengths, word count.

script.txt: `# number | title | Chinese title | years` starts a chapter, `@ name` starts a shot; then come pairs of lines,
English and Chinese, cut into captions at ` | `. A number in brackets is a silence in seconds.
"""
import re
from pathlib import Path
HERE = Path(__file__).parent

# What the voice reads differently from what the caption shows. Phonemes are for Kokoro.
SAY = {
 'Fremont': '[Fremont](/fɹˈiːmɒnt/)',
 'Nicolas Cugnot': '[Nicolas](/nˈɪkəlɑː/) [Cugnot](/kˈuːnjQ/)',
 'Karl': '[Karl](/kˈɑːl/)',
 'Benz': '[Benz](/bˈɛnts/)',
 'Pforzheim': '[Pforzheim](/fˈɔːtshIm/)',
 'Wiesloch': '[Wiesloch](/vˈiːslɒk/)',
 'Panhard': '[Panhard](/pˈanɑːd/)',
 'Levassor': '[Levassor](/ləvˈasɔː/)',
 'Gottlieb': '[Gottlieb](/ɡˈɒtliːb/)',
 'DaimlerChrysler': '[Daimler](/dˈImlə/) [Chrysler](/kɹˈIzlə/)',
 'Daimler': '[Daimler](/dˈImlə/)',
 'Chrysler': '[Chrysler](/kɹˈIzlə/)',
 'Camille Jenatzy': '[Camille](/kamˈiːl/) [Jenatzy](/ʒənatsˈiː/)',
 'Byron': '[Byron](/bˈIɹən/)',
 'Leland': '[Leland](/lˈiːlənd/)',
 'Kettering': '[Kettering](/kˈɛtəɹɪŋ/)',
 'Model Ts': '[Model](/mˈɒdᵊl/) [Ts](/tˈiːz/)',
 'Chevrolet': '[Chevrolet](/ʃˈɛvɹəlA/)',
 'Harley': '[Harley](/hˈɑːli/)',
 'Midgley': '[Midgley](/mˈɪʤli/)',
 'Dearborn': '[Dearborn](/dˈɪəbɔːn/)',
 'Genora': '[Genora](/ʤənˈɔːɹə/)',
 'André': '[André](/ˈɒndɹA/)',
 'Citroën': '[Citroën](/sˈɪtɹQən/)',
 'Eiffel': '[Eiffel](/ˈIfᵊl/)',
 'Traction Avant': '[Traction](/tɹˈaksjɒn/) [Avant](/avˈɒn/)',
 'Birmingham': '[Birmingham](/bˈɜːmɪŋəm/)',
 'Porsche': '[Porsche](/pˈɔːʃə/)',
 'Tatra': '[Tatra](/tˈatɹə/)',
 'Josef Ganz': '[Josef](/jˈQzɛf/) [Ganz](/ɡˈants/)',
 'Rühen': '[Rühen](/ɹˈuːən/)',
 'Volkswagen': '[Volkswagen](/vˈɒlksvɑːɡən/)',
 'Hirst': '[Hirst](/hˈɜːst/)',
 'Deux Chevaux': '[Deux](/dˈɜː/) [Chevaux](/ʃəvˈQ/)',
 'Trabant': '[Trabant](/tɹəbˈant/)',
 'Issigonis': '[Issigonis](/ˌɪsɪɡˈQnɪs/)',
 'Los Angeles': '[Los](/lˌɒs/) [Angeles](/ˈanʤəliːz/)',
 'Lada': '[Lada](/lˈɑːdə/)',
 'Marianne Moore': '[Marianne](/mˌaɹiˈan/) [Moore](/mˈɔː/)',
 'Pastelogram': '[Pastelogram](/pastˈɛləɡɹam/)',
 'Civique': '[Civique](/sɪvˈiːk/)',
 'Turtletop': '[Turtletop](/tˈɜːtᵊltɒp/)',
 'Edsel': '[Edsel](/ˈɛdsᵊl/)',
 'Stapp': '[Stapp](/stˈap/)',
 'Bohlin': '[Bohlin](/buːlˈiːn/)',
 'Volvo': '[Volvo](/vˈɒlvQ/)',
 'Nader': '[Nader](/nˈAdə/)',
 'Arie Haagen-Smit': '[Arie](/ˈɑːɹi/) [Haagen](/hˈɑːɡən/) [Smit](/smˈɪt/)',
 'Honda': '[Honda](/hˈɒndə/)',
 'Sakichi': '[Sakichi](/sakˈiːʧi/)',
 'Toyoda': '[Toyoda](/tɔːjˈQdə/)',
 'Kiichiro': '[Kiichiro](/kˈiːʧɪɹQ/)',
 'Toyota': '[Toyota](/tɔːjˈQtə/)',
 'Eiji': '[Eiji](/ˈAʤi/)',
 'Taiichi Ohno': '[Taiichi](/tˈIiːʧi/) [Ohno](/ˈQnQ/)',
 'Lordstown': '[Lordstown](/lˈɔːdztWn/)',
 'Indira Gandhi': '[Indira](/ˈɪndɪɹə/) [Gandhi](/ɡˈandi/)',
 'Chung Ju-yung': '[Chung](/ʧˈʌŋ/) [Ju](/ʤˈuː/) [yung](/jˈʌŋ/)',
 'Hyundai': '[Hyundai](/hˈʌndA/)',
 'Tata': '[Tata](/tˈɑːtə/)',
 'Jiefang': '[Jiefang](/ʤiːˈɛfaŋ/)',
 'Santana': '[Santana](/santˈɑːnə/)',
 'Audi': '[Audi](/ˈWdi/)',
 'Wang Chuanfu': '[Wang](/wˈaŋ/) [Chuanfu](/ʧwˈanfˈuː/)',
 'Wan Gang': '[Wan](/wˈan/) [Gang](/ɡˈaŋ/)',
 'Uio': '[Uio](/wˈiːQ/)',
 'Changchun': '[Changchun](/ʧˈaŋʧˈʊn/)',
 'Spindletop': '[Spindletop](/spˈɪndᵊltɒp/)',
 'mariachi': '[mariachi](/mˌaɹiˈɑːʧi/)',
 'little lead compound': 'little [lead](/lˈɛd/) compound',
 'word lead': 'word [lead](/lˈɛd/)',
 'that lead was': 'that [lead](/lˈɛd/) was',
 'Lead stayed': '[Lead](/lˈɛd/) stayed',
 'EV1': 'E V One',
 'BMW': 'B M W',
 'Selden': '[Selden](/sˈɛldən/)',
 'Ralph': '[Ralph](/ɹˈalf/)',
 'which he had read about': 'which he had [read](/ɹˈɛd/) about',
}


def load():
    """[(chapter, title, zh, years, [(shot, [(en, zh, pauses)], tail)])]; en and zh are lists of captions, pauses the silence after each."""
    out, en = [], None
    for n, raw in enumerate((HERE / 'script.txt').read_text('utf8').splitlines(), 1):
        s = raw.strip()
        if not s: continue
        if s[0] == '#': c, t, z, y = (x.strip() for x in s[1:].split(' | ')); out.append((c, t, z, y, [])); continue
        if s[0] == '@': out[-1][4].append([s[1:].strip(), [], 0.]); continue
        if m := re.fullmatch(r'\(([\d.]+)\)', s): out[-1][4][-1][2] = float(m[1]); continue
        if en is None: en = s; continue
        E, P = [], []
        for p in en.split(' | '):
            m = re.fullmatch(r'(.*?)(?: \(([\d.]+)\))?', p.strip()); E.append(m[1]); P.append(float(m[2] or 0))
        Z = [z.strip() for z in s.split(' | ')]
        assert len(E) == len(Z), f'line {n}: {len(E)} English and {len(Z)} Chinese captions\n{en}\n{s}'
        assert re.search('[\u4e00-\u9fff]', s), f'line {n}: no Chinese: {s}'
        out[-1][4][-1][1].append((E, Z, P)); en = None
    return out


if __name__ == '__main__':
    S = load(); E = [e for c in S for sh in c[4] for l in sh[1] for e in l[0]]; Z = [z for c in S for sh in c[4] for l in sh[1] for z in l[1]]
    names = [c[0] + '.' + sh[0] for c in S for sh in c[4]]; assert len(set(names)) == len(names)
    for c in S: print(c[0], c[1], len(c[4]), 'shots', sum(len(' '.join(l[0]).split()) for sh in c[4] for l in sh[1]), 'words')
    print(sum(len(e.split()) for e in E), 'words,', len(E), 'captions,', len(names), 'shots')
    print('long English:', [(len(e), e) for e in E if len(e) > 90]); print('long Chinese:', [(len(z), z) for z in Z if len(z) > 34])
