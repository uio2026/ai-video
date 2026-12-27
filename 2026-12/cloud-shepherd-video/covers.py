"""Both covers. python covers.py"""
from film import *
def draw(name, w, h, camera, items, T=2.4):
    hx, hz = .2, -1.75; cl = []
    for i, x, z, up in ((5, -5.6, 1.4, .0), (3, -3.0, .8, .35), (0, 2.7, 1.2, .25), (4, 5.4, 1.0, -.1), (2, 8.2, 1.6, .3)): cl.append(cloud(i, stand(i, x, z, up), T, turn=i * .7, sway=.2 * math.sin(i)))
    cl.append(cloud(SMALL, V(hx - .02, G(hx, hz) + 1.88, hz), T, squash=.25, bell=False)); q = light('morning') | camera | herder((hx, hz), 4.45, pitch=-.12, yaw=.2) | dict(T=T, clouds=cl)
    im = Stage(w, h, 16).draw(lambda o: q)[..., :3].astype('f4'); import cv2
    m = text(w, h, items)[..., 3]; g = cv2.GaussianBlur(m, (0, 0), 16) / 255; m = m / 255; im *= 1 - (.45 * np.minimum(g * 1.6, 1))[..., None]; im += (np.array([255, 250, 240], 'f4') - im) * m[..., None]
    Image.fromarray(np.clip(im + .5, 0, 255).astype('u1')).save(HERE / name, quality=93, subsampling=0)
draw('cover.jpg', 1920, 1080, cam((-1.2, 1.55, -8.4), (-1.25, 2.12, 0), 34), [('The Cloud Shepherd', 'en', 150, .19, 1), ('牧云人', 'zh', 78, .30, 34)])
draw('cover-vertical.jpg', 1080, 1920, cam((.2, 1.5, -8.6), (.2, 2.85, 0), 48), [('The Cloud', 'en', 170, .15, 0), ('Shepherd', 'en', 170, .235, 0), ('牧云人', 'zh', 92, .305, 40)])
