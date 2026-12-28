"""Braille as it is: the letters, the sizes, and what is pressed into the sheet. verify.py reads every line back into letters.

Dots are numbered 1 2 3 down the left side and 4 5 6 down the right. Millimetres.
"""
PITCH, CELL, LINE, BASE, HIGH = 2.34, 6.2, 10.0, 1.44, .48          # from dot to dot, from letter to letter, from line to line, width and height of a dot
TEN = dict(a='1', b='12', c='14', d='145', e='15', f='124', g='1245', h='125', i='24', j='245')
def _alphabet():
    """Ten letters, the same ten with dot 3, the first five with dots 3 and 6; and w, which came later."""
    A = dict(TEN); A.update({n: A[o] + '3' for n, o in zip('klmnopqrst', 'abcdefghij')}); A.update({n: A[o] + '36' for n, o in zip('uvxyz', 'abcde')}); A['w'] = '2456'; return A
LETTERS = _alphabet(); MARKS = {',': '2', '.': '256', "'": '3', '-': '36', '#': '3456', 'é': '123456', ' ': ''}
CODE = {k: ''.join(sorted(v)) for k, v in {**LETTERS, **MARKS}.items()}; BACK = {}
for k, v in CODE.items(): BACK.setdefault(v, k)
CHINESE = [('n', '1345'), ('i', '24'), ('', ''), ('h', '125'), ('ao', '235')]                 # the two syllables of nǐ hǎo, without the tones
LAST = 'turn off the light'                                          # nobody says it
def cells(text):
    """The dots of every letter; digits are the first ten letters behind a sign."""
    out, num = [], False
    for ch in text.lower():
        if ch.isdigit():
            if not num: out.append(CODE['#'])
            out.append(CODE['jabcdefghi'[int(ch)]]); num = True
        else: num = False; out.append(CODE[ch])
    return out
def places(code, x, y, k=1.):
    """Where the dots of one letter lie; (x, y) is dot 1."""
    return [(x + (PITCH * k if int(d) > 3 else 0), y - ((int(d) - 1) % 3) * PITCH * k) for d in code]
def line(text, x, y, k=1., given=None):
    """[(x, y, number of the letter), ...] for a whole line."""
    return [(a, b, i) for i, c in enumerate(given or cells(text)) for a, b in places(c, x + i * CELL * k, y, k)]
def width(text, k=1., given=None): return ((len(given or cells(text)) - 1) * CELL + PITCH) * k
def read(points, x, y, k=1.):
    """Dots back into letters."""
    got = {}
    for a, b, *_ in points:
        i = int((a - x) / (CELL * k) + .1); col = round((a - x - i * CELL * k) / (PITCH * k)); row = round((y - b) / (PITCH * k)); got.setdefault(i, []).append(str(1 + row + 3 * col))
    s, num = '', False
    for i in range(max(got) + 1):
        ch = BACK[''.join(sorted(got.get(i, [])))]
        if ch == '#': num = True; continue
        num = num and ch in 'abcdefghij'; s += str('jabcdefghi'.index(ch)) if num else ch
    return s
GRID = ['abcde', 'fghij', 'klmno', 'pqrst', 'uvxyz']                  # Barbier's table of 1815 for the ordinary alphabet
def barbier(ch):
    """Two columns of dots: the row in the table, and the place in the row."""
    r = next(i for i, g in enumerate(GRID) if ch in g); return r + 1, GRID[r].index(ch) + 1
def barbier_at(ch, x, y, k=1.): r, p = barbier(ch); return [(x, y - i * PITCH * k) for i in range(r)] + [(x + PITCH * k, y - i * PITCH * k) for i in range(p)]
