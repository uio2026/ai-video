"""Five Petals. Piano, plucked harmonics, soft strings and synthesized location cues."""
import json
from pathlib import Path
from functools import lru_cache
import numpy as np
import soundfile as sf
from scipy import signal

R = 48000
T, _, speech = json.loads(Path('build/timeline.json').read_text())
N = int(T['end']*R)
music = np.zeros((N, 2), 'f')
rng = np.random.default_rng(21)
pi = np.pi


def rms(x):
    return np.mean(np.square(x))**.5 + 1e-8


def place(sec, wave, amp=1., pan=0.):
    a = int(sec*R)
    n = min(len(wave), N-a)
    if n <= 0:
        return
    sig = wave[:n]
    if sig.ndim == 1:
        sig = sig[:, None]
    music[a:a+n] += sig * (amp*np.sqrt([1-pan, 1+pan]))


@lru_cache(None)
def piano(midi, v):
    root = 3*round(midi/3)
    name = ['C','D#','F#','A'][root//3 % 4]+str(root//12-1)
    a, rate = sf.read('assets/piano/'+name+'v'+str(v)+'.wav', dtype='float32', frames=300000)
    start = np.flatnonzero(np.max(abs(a), axis=1) > .00055)[0]
    a = a[max(0,start-350):]
    idx = np.arange(0, len(a)-1, rate/R*2**((midi-root)/12))
    b = np.stack([np.interp(idx, np.arange(len(a)), c) for c in a.T],1).astype('f')
    return b/rms(b[:R])


def key(t,m,d,g,plucked=False):
    if plucked:
        x = np.arange(int((d+1.4)*R))/R
        phase = x*2*pi*440*2**((m-69)/12)
        y = (np.sin(phase)+.32*np.sin(phase*2.003)*np.exp(-4*x)+.13*np.cos(phase*4.02)*np.exp(-9*x))
        y *= (1-np.exp(-240*x))*np.exp(-2.7*x)
        place(t,y,g*2.0,.36*np.sin(t))
    else:
        a = piano(m, 4 if g < .64 else 6)
        y = a[:int(R*(d+.74))].copy()
        y[-int(.74*R):] *= np.cos(np.linspace(0,pi/2,int(.74*R)))[:,None]**2
        place(t,y,g)


def bow(t,m,d,amp,pan):
    x = np.arange(int(R*d))/R
    a = 2*pi*440*2**((m-69)/12)
    vib = .09*np.sin(29*x+.1*m)
    p = a*x + vib
    wave = np.sin(p)+.6*np.sin(p*1.002)+.24*np.sin(2*p)+.11*np.sin(3*p)
    place(t,wave*np.sin(pi*x/d)**1.75,amp,pan)


# Bass, inside voices, melody. Six quavers to a bar, elastic to meet scene changes.
D=(38,45,54,61,66,69)
G=(43,50,59,62,66,71)
Bm=(35,42,54,57,62,66)
Em=(40,47,55,59,62,66)
A=(33,45,52,57,61,64)
F=(42,49,57,61,64,69)
C=(36,43,52,55,62,67)
Gs=(31,43,50,57,59,62)
program=[
 ('tulip','winter',[D,G,Em,A,Bm,F,G,A],0),
 ('winter','market',[G,D],1),
 ('market','bulbs',[G,A,F,Bm,Em,A,D],1),
 ('bulbs','warm',[Bm,F,G,D,Em,Bm,G,A],0),
 ('warm','growth',[D,G,F,Bm,G,D,Em,A,D],1),
 ('growth','mum',[G,A,D],0),
 ('mum','flowers',[Bm,Em,F,Bm,G,C,Em,A],2),
 ('flowers','silk',[G,A,D,F,G],1),
 ('silk','bridge',[C,G,Em,G,C,Em,Gs,D],2),
 ('bridge','field',[G,D,Em,C,G,A,D],1),
 ('field','altar',[Bm,G,D,A,Bm,Em,G],0),
 ('altar','return',[Em,A,Bm],3),
 ('return','credit',[G,D,Em,A,G,D],0)]
for start,end,chords,mode in program:
    beat = (T[end]-T[start])/(6*len(chords))
    for i,(bass,a,b,c,e,h) in enumerate(chords):
        s = max(.1, T[start]-.4+6*i*beat)
        level = 1.25 if start=='winter' else (.66 if mode==3 else .95)
        key(s,bass,beat*5,.40*level)
        if mode!=3:
            for j,m in enumerate([a,b,c,b,e]):
                if mode==0 and j in (1,3,4): continue
                if mode==2 and j==3: continue
                key(s+(j+1)*beat+rng.uniform(-.021,.021),m,beat*2.3,(.21+j*.018)*level,mode==2)
        if mode!=2 or i%2==0:
            bow(s-.05,c-12,beat*8,.33*level,-.35)
            bow(s,e,beat*6.8,.17*level,.5)
        fig = [[(0,e),(2,h),(3.5,c+12)],[(.05,h),(4,e)],[(1,b+12),(2,c+12),(5,h)],
               [(0,e)],[(0,h+12),(1.5,c+12),(3,e)],[(2,c+12)],[(0,b+12),(3,h),(4,e)],[(0,e)]][i%8]
        if mode==3:fig=[(0,h)] if i!=1 else []
        for j,m in fig:
            key(s+j*beat,m,beat*2.7,(.61 if j<2 else .44)*level,mode==2)
        if mode==1:
            bow(s+.04,h+12,beat*5,.13,.28)
for i,m in enumerate([38,45,54,61,64,69,74]):
    key(T['credit']-.5+i*.22,m,3.0,.48)
# Short stereo reflections and a diffuse tail.
for ch in [0,1]:
    x = np.arange(2*R)/R
    ir = rng.normal(size=len(x))*np.exp(-3.6*x)*(1-np.exp(-35*x))
    ir = signal.sosfilt(signal.butter(2,4200,fs=R,output='sos'),ir)
    ir = (.31*ir/np.linalg.norm(ir)).astype('f')
    ir[int((.032+.011*ch)*R)] += .12
    music[:,ch] += signal.oaconvolve(music[:,ch],ir)[:N]
music *= .017/rms(music)
# Ambient sounds, using independent bands of wind, distant birds and two scissor blades.
def air(t,d,band,g,p):
    x = np.arange(int(d*R))/R
    noise = signal.sosfilt(signal.butter(2,band,'bandpass',fs=R,output='sos'),rng.normal(size=len(x)))
    y = noise/rms(noise)*np.sin(pi*x/d)**1.5*(.85+.15*np.sin(3*x))
    place(t,y,g,p)
for scene in ['market','warm','bridge','field','table']:
    for j in [-1,1]:
        air(T[scene]-2,11,(160,950),.0023,j*.7)
        air(T[scene]-1,9,(1100,3800),.0016,j*.6)
    for n in range(6):
        x = np.arange(int(R*.23))/R
        chirp = np.sin(2*pi*(x*(1900+170*(n%3))+96*x*np.sin(28*x)))
        place(T[scene]-.7+.27*n+1.7*(n//3),chirp*np.sin(pi*x/.23)**2,.003,.6)
for t in (T['bundle']-.28,T['pinch']+3.12):
    air(t,.15,(3200,8000),.011,-.3)
    air(t+.1,.051,(560,2800),.032,-.3)
    x = np.arange(int(.28*R))/R
    place(t+.12,.016*np.cos(x*2*pi*2604)*np.exp(-34*x),1,-.3)
air(T['cloth']-.24,2.2,(300,1700),.004,.15)
music[-R*3:] *= np.linspace(1.,0.,R*3)[:,None]
sf.write('out/five-petals.wav',music*2.7,R,subtype='PCM_24')
for t,wav in speech:
    a, rate = sf.read(wav,dtype='float32')
    a = signal.resample_poly(a, R//rate,1)
    a = signal.sosfilt(signal.butter(2,72,'highpass',fs=R,output='sos'),a)
    a /= rms(a)
    place(t,np.tanh(.204*a)*.65)
mix = .89*np.tanh(music/.89)
sf.write('build/mix.wav',mix,R,subtype='PCM_24')
print('mix peak',np.max(abs(mix)), 'rms',rms(mix))
