"""Decode the Chinese edition and check it: python check.py [name ...]. The checks run side by side.

Borrows the checks of ../verify.py for streams, motion, sound, loudness and picture quality, and adds its own for covers,
captions, for words on the screen that aren't Chinese, for the narration as Whisper hears it in the finished file, and for
the original film, which has to be the file it was.
"""
import hashlib, os, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import edition as E, script
import verify as V                                           # of the parent folder; importing it changes the working folder
import film, matter as I
os.chdir(E.HERE); V.NAME = str(E.HERE.parent / 'out/Dragon-Bones-zh'); V.M = V.NAME + '.mp4'; V.TL = I.timeline()
ORIGINAL = E.HERE.parent / 'build/original.sha256'


def covers():
    from PIL import Image, JpegImagePlugin
    for n, size in (('cover.jpg', (1920, 1080)), ('cover-vertical.jpg', (1080, 1920)), ('cover-4x3.jpg', (1440, 1080)), ('cover-3x4.jpg', (1080, 1440))):
        with Image.open(E.HERE.parent / 'out/zh' / n) as im: im.load(); assert im.size == size and JpegImagePlugin.get_sampling(im) == 0, n
    return 'covers: sizes right, 4:4:4'
def captions():
    caps = [q for s in V.TL['shots'] for l in s['lines'] for q in l['caps']]
    for q in caps: bad = [ch for ch in q['zh'] if not I.face('zh').unicharToGlyph(ord(ch))]; assert not bad, (q['zh'], bad)
    for a, b in zip(caps, caps[1:]): assert a['end'] <= b['start'] + .01 and a['end'] - a['start'] > .35, (a, b)
    assert (E.HERE.parent / 'out/subtitles/Dragon-Bones-zh.srt').read_text('utf8').count('-->') == len(caps); wide = max(I.tw(E.shown(q['zh']), 46, 'zh') for q in caps)
    fast = [q['zh'] for q in caps if len(re.findall(r'\w', q['zh'])) / (q['end'] - q['start']) > 7.5]; return f'captions: {len(caps)}, every character has a glyph, none overlap, the widest is {wide:.0f} px; over 7.5 characters a second: {fast}'
def _drawn(ts):
    """Every string that is drawn at some moments of the film. The letterforms and the shader are left out, so this takes seconds."""
    seen = {}
    def note(q): seen.setdefault(q, round(I.now, 1))
    for m in (I, E.A, E.B, E):
        if m in (I, E): m.text = (lambda f: lambda s, x, y, size, color='black', a=1., *k, **w: (note(s) if a > .05 and size > 1 else None, f(s, x, y, size, color, a, *k, **w))[1])(m.text)
        m.glyph = lambda *k, **w: None
    I.finish = lambda **k: None
    I.begin(0.); [z.getCanvas().clipRect(I.skia.Rect.MakeWH(0, 0)) for z in I.L.values()]      # paper that takes no ink
    for t in ts: film.frame(t, caps=False)
    return seen
def latin():
    caps = [q for s in V.TL['shots'] for l in s['lines'] for q in l['caps']]; ts = sorted([(q['start'] + q['end']) / 2 for q in caps] + [q['end'] - .05 for q in caps] + [s['end'] - .5 for s in V.TL['shots']]); seen = {}
    with ProcessPoolExecutor(2) as ex:
        for d in ex.map(_drawn, [ts[::2], ts[1::2]]): [seen.setdefault(k, v) for k, v in d.items()]
    words = {k: v for k, v in seen.items() if re.search('[A-Za-z]', k)}; fine = {'māo', 'miáo', 'miāo', 'bǔ', 'jīng', 'yáng', 'gōng', 'jiāng', 'm', 'ma', 'mao', '本视频由 Uio 和 Claude 共同制作'}      # pinyin, what is typed, and the names of the makers
    odd = {k: v for k, v in words.items() if k not in fine and len(k) > 1}; assert not odd, odd; return f'words on the screen: {len(seen)} different ones; Latin letters only in {sorted(k for k in words if len(k) > 1)} and single letters (KNIGHT, type, keys)'
def _hear(a):
    import subprocess, numpy as np
    from faster_whisper import WhisperModel
    path, t0, t1 = a; pcm = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return ''.join(x.text for x in WhisperModel('small', compute_type='int8', cpu_threads=3).transcribe(np.frombuffer(pcm, 'f4').copy(), language='zh', beam_size=2, condition_on_previous_text=False, initial_prompt='以下是普通话的句子。')[0])
def heard():
    import difflib
    from voice import sound, spoken, units
    S = I.shots(); S = [s for s in S if s.lines]; cuts = [S[i].start for i in range(0, len(S), 4)] + [S[-1].end]
    with ProcessPoolExecutor(3) as ex: got = [sound(u) for q in ex.map(_hear, [(V.M, a, b) for a, b in zip(cuts, cuts[1:])]) for u in units(q)]
    U = [u for _, _, L, _ in script.SHOTS for q, _ in L for u in units(spoken(q))]; want = [sound(u) for u in U]; m = difflib.SequenceMatcher(None, want, got, autojunk=False); share = sum(b.size for b in m.get_matching_blocks()) / len(want)
    odd = [(''.join(U[max(a - 3, 0):b + 2]), ' '.join(got[c:d])) for op, a, b, c, d in m.get_opcodes() if op != 'equal' and b - a > 2]; assert share > .93, (share, odd); return f'narration in the finished file: {share:.1%} of the syllables recognised; longer differences: {odd}'
def original():
    for q in ORIGINAL.read_text('utf8').splitlines(): h, f = q.split(' *'); assert hashlib.sha256((E.HERE.parent / f).read_bytes()).hexdigest() == h, f
    return 'original: its video, subtitles and covers are byte for byte what they were'


if __name__ == '__main__':
    jobs = dict(covers=(covers,), captions=(captions,), streams=(V.streams, V.M), motion=(V.motion, V.M), sound=(V.sound, V.M), loudness=(V.loudness,), latin=(latin,), heard=(heard,), fidelity=(V.fidelity,))
    if ORIGINAL.exists(): jobs['original'] = (original,)
    ok = True
    with ThreadPoolExecutor(3) as ex:
        for n, f in [(n, ex.submit(*jobs[n])) for n in sys.argv[1:] or jobs]:
            try: print('ok  ', f.result(), flush=True)
            except Exception as e: ok = False; print('FAIL', n, repr(e)[:900], flush=True)
    raise SystemExit(0 if ok else 1)
