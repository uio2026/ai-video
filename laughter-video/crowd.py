"""An audience, one person at a time: python crowd.py -> build/voice/crowd/

Kokoro's voices laugh, giggle, cough and call "Next!". score.py puts them together, once as an old tape and once as a room."""
import pathlib, sys
import numpy as np, soundfile as sf
OUT = pathlib.Path(__file__).resolve().parent / 'build/voice/crowd'
VOICES = ('af_heart', 'af_bella', 'af_nova', 'af_sarah', 'af_kore', 'af_aoede', 'bf_emma', 'bf_isabella', 'bf_alice', 'bf_lily', 'am_echo', 'am_eric', 'am_fenrir', 'am_liam', 'am_michael', 'am_onyx', 'am_puck', 'bm_george', 'bm_fable', 'bm_lewis')
LAUGHS = ('Ha ha ha ha ha!', 'Hahaha! Haha!', 'Hee hee hee hee.', 'Ha! Ha ha ha.', 'Heh heh heh.')
def make():
    from kokoro import KPipeline; import torch; torch.set_num_threads(6); OUT.mkdir(parents=True, exist_ok=True); pipe = {}
    for i, v in enumerate(VOICES):
        for name, text, speed in [(f'next-{v}', 'Next!', 1.05)] + [(f'laugh-{v}-{j}', LAUGHS[(i + j) % 5], (1.25, 1.45, 1.1)[j]) for j in range(3)]:
            f = OUT / f'{name}.wav'
            if f.exists(): continue
            if v[0] not in pipe: pipe[v[0]] = KPipeline(lang_code=v[0], repo_id='hexgrad/Kokoro-82M')
            a = np.concatenate([r.audio.numpy() for r in pipe[v[0]](text, voice=v, speed=speed)]); l = np.abs(a) > .01; sf.write(f, a[max(np.argmax(l) - 200, 0):len(a) - max(np.argmax(l[::-1]) - 800, 0)], 24000)
        print(v, end=' ', flush=True)
if __name__ == '__main__': make()
