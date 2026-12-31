"""The four covers. python covers.py"""
import sys
from film import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def made(p): p.parent.mkdir(exist_ok=True); return p
def draw(name, w, h, camera, items, T=2.4):
    hx, hz = .2, -1.75; cl = []
    for i, x, z, up in ((5, -5.6, 1.4, .0), (3, -3.0, .8, .35), (0, 2.7, 1.2, .25), (4, 5.4, 1.0, -.1), (2, 8.2, 1.6, .3)): cl.append(cloud(i, stand(i, x, z, up), T, turn=i * .7, sway=.2 * math.sin(i)))
    cl.append(cloud(SMALL, V(hx - .02, G(hx, hz) + 1.88, hz), T, squash=.25, bell=False)); q = light('morning') | camera | herder((hx, hz), 4.45, pitch=-.12, yaw=.2) | dict(T=T, clouds=cl)
    im = Stage(w, h, 16).draw(lambda o: q)[..., :3].astype('f4'); import cv2
    m = text(w, h, items)[..., 3]; g = cv2.GaussianBlur(m, (0, 0), 16) / 255; m = m / 255; im *= 1 - (.45 * np.minimum(g * 1.6, 1))[..., None]; im += (np.array([255, 250, 240], 'f4') - im) * m[..., None]
    Image.fromarray(np.clip(im + .5, 0, 255).astype('u1')).save(made(HERE / name), quality=93, subsampling=0)
if WANT('16x9'): draw('out/cover.jpg', 1920, 1080, cam((-1.2, 1.55, -8.4), (-1.25, 2.12, 0), 34), [('The Cloud Shepherd', 'en', 150, .19, 1), ('牧云人', 'zh', 78, .30, 34)])
if WANT('9x16'): draw('out/cover-vertical.jpg', 1080, 1920, cam((.2, 1.5, -8.6), (.2, 2.85, 0), 48), [('The Cloud', 'en', 170, .15, 0), ('Shepherd', 'en', 170, .235, 0), ('牧云人', 'zh', 92, .305, 40)])
if WANT('4x3'): draw('out/cover-4x3.jpg', 1440, 1080, cam((-.9, 1.55, -8.4), (-.95, 2.16, 0), 35), [('The Cloud Shepherd', 'en', 128, .185, 1), ('牧云人', 'zh', 74, .29, 32)])
if WANT('3x4'): draw('out/cover-3x4.jpg', 1080, 1440, cam((.2, 1.5, -8.6), (.2, 2.62, 0), 42), [('The Cloud', 'en', 164, .155, 0), ('Shepherd', 'en', 164, .262, 0), ('牧云人', 'zh', 86, .35, 38)])
