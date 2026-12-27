"""Compose, perform and mix Second Sun in stereo at 48 kHz."""
from pathlib import Path
import os
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io.wavfile import write

os.chdir(Path(__file__).resolve().parent)
Path("build").mkdir(exist_ok=True)
rng=np.random.default_rng(4563)
sr=48000
x=np.arange(sr*30)/sr
score=np.zeros((len(x),2))
fx=np.zeros_like(score)
tau=2*np.pi

def smooth(a,b,u=x):
    f=np.clip((u-a)/(b-a),0,1)
    return f*f*(3-2*f)

def band(n,lo,hi):
    a=sosfilt(butter(3,[lo,hi],btype="bandpass",fs=sr,output="sos"),rng.standard_normal(n))
    return a/(np.std(a)+1e-8)

def play(target,start,mono,pan=0):
    offset=round(start*sr)
    seg=target[offset:offset+len(mono)]
    seg+=mono[:len(seg),None]*np.sqrt([1-pan,1+pan])

# Slowly moving string partials and inharmonic glass over a low D pedal.
def bow(at,dur,hz,vol,pan):
    u=np.arange(round(dur*sr))/sr
    env=smooth(0,dur*.38,u)*smooth(dur,dur*.56,u)
    for ratio in (1.,.996,1.003):
        phase=tau*(u*hz*ratio+.021*np.sin(tau*u*4.71)+.15*np.sin(tau*u*.43+rng.uniform(0,6)))
        voice=np.zeros_like(u)
        for h in range(1,11):
            voice+=np.sin(h*phase+rng.uniform(0,6))*(1+.11*np.sin(u*(1+h)))/h**1.37
        play(score,at,vol*env*voice*.47,pan+rng.uniform(-.24,.24))

def glass(at,hz,vol,pan):
    u=np.arange(6*sr)/sr
    tone=0
    for ratio,weight in [(1.,1.),(2.003,.34),(2.39,.17),(4.12,.08),(6.71,.043)]:
        tone+=weight*np.sin(tau*hz*u*ratio)*np.exp(-u*ratio*.87)
    play(score,at,vol*tone*smooth(0,.042,u),pan)

for note in [(0,9,36.708,.092,0),(0,8.4,110,.046,-.4),(.73,8.7,146.83,.045,.43),
             (2.3,9.9,220,.024,-.41),(3.2,9.2,233.082,.021,.32),(4.65,8.2,55,.068,.03),
             (6.25,6.75,73.416,.061,-.1),(8,5.1,116.54,.041,.48),
             (11.5,4.8,146.83,.019,-.24),(12.2,4.1,155.56,.014,.23),
             (20,9.92,36.708,.106,0),(21.7,8.2,73.416,.061,.02),(22,7.83,110,.035,-.36),
             (23,6.77,146.83,.04,.49),(23.7,6.13,174.614,.032,-.42)]:
    bow(*note)
for note in [(.38,587.33,.039,.45),(2.31,440,.036,-.42),(4.69,293.66,.041,.18),
             (12.58,880,.015,-.55),(24.59,587.33,.044,.46),(26.34,440,.027,-.37),
             (27.77,293.66,.024,.06)]:
    glass(*note)

# Stereo air, accelerating entry, falling whistles and ground transients.
def wash(lo,hi,env,cor=.55):
    common=band(len(x),lo,hi)
    for chan in range(2):
        fx[:,chan]+=env*(common*cor+np.sqrt(1-cor**2)*band(len(x),lo,hi))

def rush(mid,left,right,vol):
    env=np.exp(-np.abs((x-mid)/np.where(x<mid,left,right))**1.62)*vol
    wash(28,119,env,.88)
    wash(156,770,env*.36)
    wash(950,4800,env*.154,.22)
    u=x-mid
    play(fx,0,env*np.sin(tau*(90*u-32*np.log(np.cosh(u*3.))/3))*.52)

rush(1.07,.43,1.27,.093)
rush(6.56,.36,1.21,.107)
rush(11.96,1.95,.38,.143)
entry=smooth(6.48,12.25)*smooth(12.69,12.29)
wash(44,260,entry*.064,.8)
wash(630,3200,entry*.017)
wash(60,450,.014*smooth(12.4,12.62)*smooth(16.31,16))
rush(16.08,1.07,.125,.126)
for freq,amp in [(213,.018),(428,.009),(1040,.004)]:
    phase=tau*freq*np.cumsum(1.0+.66*smooth(12.7,16.3))/sr
    play(fx,0,amp*np.sin(phase)*smooth(12.5,16.1)*smooth(16.27,16.05),-.23)

def pulse(at,amp,decay):
    u=np.arange(round(sr*decay*6))/sr
    phase=tau*(32*u+7.7*(1-np.exp(-u*12)))
    sub=(np.sin(phase)+.39*np.sin(phase*1.92))*np.exp(-u/decay)
    play(fx,at,amp*sub*smooth(0,.005,u))
    for lo,hi,vol,k in [(24,92,.44,2.),(110,440,.5,.47),(640,4100,.33,.19),(5100,12500,.183,.055)]:
        play(fx,at,amp*vol*band(len(u),lo,hi)*smooth(0,.001,u)*np.exp(-u/(decay*k)),rng.uniform(-.38,.38))
pulse(16.5,.65,.95)
pulse(16.74,.222,.77)
pulse(17.46,.18,.64)
pulse(18.67,.146,.56)
pulse(22.94,.23,.38)
u=np.maximum(0,x-16.5)
rumble=smooth(16.5,16.57)*np.exp(-u/6.7)*smooth(24.91,24.33)
wash(27,88,rumble*.179,.91)
wash(71,280,rumble*.144)
wash(270,1620,rumble*.059*(.61+.38*np.sin(6*x)))
wash(90,1370,.082*smooth(21.23,23.77)*smooth(24.56,24.23))
for i in range(102):
    at=rng.uniform(16.56,24.35)
    u=np.arange(int(sr*.39))/sr
    decay=rng.uniform(.005,.046)
    pop=band(len(u),rng.uniform(130,660),rng.uniform(1600,6800))
    play(fx,at,rng.uniform(.006,.031)*pop*np.exp(-u/decay)*smooth(0,.001,u),rng.uniform(-.98,.98))

u=np.maximum(x-16.5,0)
strain=np.sin(tau*(56*u+114*(1-np.exp(-u*.69))))+.45*np.sin(tau*(90*u+210*(1-np.exp(-u*.51))))
play(fx,0,strain*.079*rumble*smooth(.02,.32,u)*smooth(5.,1.9,u),-.24)
# Diffuse late returns. Let the low tail carry over the cut back to space.
for ch in range(2):
    u=np.arange(sr*4)/sr
    ir=band(len(u),100,5500)*np.exp(-u*1.98)*smooth(0,.057,u)
    ir/=np.linalg.norm(ir)
    score[:,ch]+=fftconvolve(score[:,ch],ir)[:len(x)]*.74
    fx[:,ch]+=fftconvolve(fx[:,ch],ir)[:len(x)]*.29
mix=score+fx
mix*=((1.-.96*smooth(16.08,16.34)*smooth(16.5,16.499))*smooth(0,.33)*smooth(29.99,28.25))[:,None]
mix=np.tanh(mix*1.29)
mix*=.765/np.max(np.abs(mix))
write("build/mix.wav",sr,(mix*32767).astype("int16"))
