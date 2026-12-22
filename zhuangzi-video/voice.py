"""Speak every line with Microsoft's online Mandarin voice (edge-tts) and lay the film out in time.

Writes build/voice.wav (48 kHz mono) and build/timeline.json. Lines are cached in build/voice by their text.
"""
import asyncio, hashlib, json, pathlib, re, subprocess
import numpy as np, soundfile as sf
from script import SHOTS, SAY
HERE = pathlib.Path(__file__).parent; CACHE = HERE / 'build/voice'; VOICE, RATE, PITCH, SR = 'zh-CN-XiaoxiaoNeural', '-14%', '-3Hz', 48000
clean = lambda s: s.replace('※', ''); han = lambda s: re.sub(r'[^\w]', '', s)
def say(zh):
    s = clean(zh).replace(' | ', '')
    for k, v in SAY.items(): s = s.replace(k, v)
    return s
key = lambda zh: hashlib.sha1(f'{VOICE}{RATE}{PITCH}{say(zh)}'.encode()).hexdigest()[:16]
async def speak(zh, gate):
    import edge_tts
    f = CACHE / key(zh)
    if f.with_suffix('.json').exists(): return
    async with gate:
        for k in range(5):
            try:
                words, data = [], b''
                async for c in edge_tts.Communicate(say(zh), VOICE, rate=RATE, pitch=PITCH, boundary='WordBoundary').stream():
                    if c['type'] == 'audio': data += c['data']
                    elif c['type'] == 'WordBoundary': words.append((c['text'], c['offset'] / 1e7, (c['offset'] + c['duration']) / 1e7))
                assert len(data) > 1000 and words; break
            except Exception as e:
                if k == 4: raise
                await asyncio.sleep(3 + 3 * k)
        f.with_suffix('.mp3').write_bytes(data); f.with_suffix('.json').write_text(json.dumps(words, ensure_ascii=False), 'utf8')
async def all_(): gate = asyncio.Semaphore(4); await asyncio.gather(*(speak(zh, gate) for _, _, L, _ in SHOTS for zh, _, _ in L))
def main():
    CACHE.mkdir(parents=True, exist_ok=True); asyncio.run(all_()); t = 0.; shots, clips = [], []
    for sid, lead, lines, tail in SHOTS:
        s = dict(id=sid, start=t, lines=[]); t += lead
        for zh, en, pause in lines:
            f = CACHE / key(zh); a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f.with_suffix('.mp3')), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4'); W = json.loads(f.with_suffix('.json').read_text('utf8'))
            env = np.abs(a) > .006; i = max(0, np.argmax(env) - 1400); j = len(a) - max(0, np.argmax(env[::-1]) - 3800); a = a[i:j]; cut = i / SR; dur = len(a) / SR; Z, E = clean(zh).split(' | '), en.split(' | '); assert len(Z) == len(E), zh
            ends = np.cumsum([len(han(say(z))) for z in Z]); st, n = [0.], 0      # find each caption's first word by counting characters
            for w, x, y in W:
                k = int(np.searchsorted(ends, n, side='right'))
                if k == len(st) and k < len(Z): st.append(max(x - cut, 0))
                n += len(han(w))
            assert len(st) == len(Z), (zh, st, W); st.append(dur); old = [z.strip().startswith('※') for z in zh.split(' | ')]; clips.append((t, a))
            s['lines'].append(dict(start=t, end=t + dur, words=[(w, t + x - cut, t + y - cut) for w, x, y in W], caps=[dict(zh=Z[i], en=E[i], old=old[i] or old[0], start=t + st[i] - (.06 if i else .1), end=t + st[i + 1] - (.06 if i < len(Z) - 1 else -.3)) for i in range(len(Z))])); t += dur + pause
        caps = [q for l in s['lines'] for q in l['caps']]
        for q, r in zip(caps, caps[1:]): q['end'] = min(q['end'], r['start'])
        t += tail; s['end'] = t; shots.append(s)
    out = np.zeros(int((t + 1) * SR), 'f4')
    for st, a in clips: i = int(st * SR); out[i:i + len(a)] += a
    sf.write(HERE / 'build/voice.wav', out, SR, subtype='PCM_24'); (HERE / 'build/timeline.json').write_text(json.dumps(dict(duration=t, shots=shots), ensure_ascii=False, indent=1), 'utf8'); print(f'{t:.1f} s'); [print(f"{s['id']:10}{s['start']:7.1f}{s['end'] - s['start']:6.1f}") for s in shots]
if __name__ == '__main__': main()
