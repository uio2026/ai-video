"""One picture from every age, for the fridge door: python portraits.py -> build/portraits/"""
from PIL import Image
from scenes import *
if __name__ == '__main__':
    (HERE / 'build/portraits').mkdir(exist_ok=True, parents=True); T = timeline()['by']
    for k, u in (('lizard', T['lizard'].c(1) + 1.6), ('dinner', T['dinner'].c(0, 1) + .8), ('belgium', T['belgium'].dur - .4), ('swamp', T['swamp'].c(0, 1) + 1.), ('run', T['run'].c(1) + 1.1), ('cinema', T['cinema'].c(0) + 1.2), ('fuzz', T['fuzz'].c(1) + 1.), ('wrong', T['wrong'].c(0) + 1.)): Image.fromarray(picture(T[k].start + u, 1280, 720)).save(HERE / f'build/portraits/{k}.png'); print(k, flush=True)
