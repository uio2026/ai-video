"""The four covers, each composed for its shape: the eel writes the title. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from scenes import *
def cover(size, lines, zh, scale, body, wide, glow='sea'):
    """lines are (text, size of the letters, x, y); body is the way of the large eel, whose tail has just left the last letter."""
    def d(k):
        for tx, z, x, y in lines: [k.line(P + np.array([x, y]), 1., z * .052) for P, _ in writing(tx, z)[1]]
        k.text('谁也没见过', zh[0], zh[1], zh[2], 1., True, w8=640)
    w = curve(*body); return water(cam=(0, 0, 1, 0), glow=glow, eels=[eel(swim(w, w.L * .97, w.L * .95, 0., .012, 1.2), wide, silver=.0, eye=1.25)], draw=d, time=3.2, net=.26, bubbles=12, size=size)
C = {'16x9': ('out/cover.jpg', (1920, 1080), dict(lines=(('Nobody', 330, -330, -330), ('Has Seen It', 330, -60, 0)), zh=(-560, 405, 128), scale=1, body=((-240, 470), (120, 330), (430, 420), (700, 300), (820, 20), (640, -260), (330, -330)), wide=62)),
     '4x3': ('out/cover-4x3.jpg', (1440, 1080), dict(lines=(('Nobody', 262, -300, -345), ('Has Seen It', 236, -90, -40)), zh=(-390, 385, 104), scale=1, body=((-90, 450), (190, 300), (430, 380), (600, 200), (610, -120), (480, -330), (220, -400)), wide=54)),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), dict(lines=(('Nobody', 178, -110, -400), ('Has Seen', 178, -35, -228), ('It', 178, -270, -55)), zh=(-130, 420, 86), scale=.75, body=((-330, 250), (-120, 130), (60, 230), (280, 150), (330, -20), (210, -110), (70, -30)), wide=40)),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), dict(lines=(('Nobody', 132, -70, -330), ('Has Seen', 132, -22, -195), ('It', 132, -195, -60)), zh=(0, 395, 74), scale=.56, body=((-230, 290), (-60, 200), (90, 270), (230, 160), (220, 20), (110, -40), (0, 40)), wide=30))}
if __name__ == '__main__':
    for k in sys.argv[1:] or C: n, size, v = C[k]; Image.fromarray(cover(size, **v)).save(HERE / n, quality=94, subsampling=0); print(n)
