# Peppiger House-Groove (124 BPM): Kick, Clap, Hats, Offbeat-Bass, gepumpte Akkord-Stabs, kurze Lead-Hook.
import numpy as np, subprocess, sys
from functools import lru_cache
from scipy.signal import butter, sosfilt
SR=48000
m=lambda n:440*2**((n-69)/12)
def flt(x,f,t='low',o=2):return sosfilt(butter(o,f,btype=t,fs=SR,output='sos'),x)
@lru_cache(None)
def saw(n,d,det=(0,)):
    t=np.arange(int(d*SR))/SR;s=np.zeros_like(t)
    for dt in det:
        f=m(n)*(1+dt);ph=np.random.default_rng(int(n*100)).random()
        for k in range(1,int(9000/f)+1):s+=np.sin(2*np.pi*f*k*t+ph*k)/k
    return s/len(det)
def kick():
    t=np.arange(int(.32*SR))/SR;f=48+110*np.exp(-t*28);ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*9)+.25*np.random.default_rng(1).standard_normal(len(t))*np.exp(-t*300)
def clap():
    t=np.arange(int(.25*SR))/SR;n=np.random.default_rng(2).standard_normal(len(t));e=np.zeros_like(t)
    for o in (0,.011,.022):e+=np.exp(-np.clip(t-o,0,None)*(60 if o<.02 else 14))*(t>=o)
    return flt(flt(n,900,'high'),5000)*e*.9
def hat(op=False):
    t=np.arange(int((.22 if op else .05)*SR))/SR;n=np.random.default_rng(3+op).standard_normal(len(t))
    return flt(n,7500,'high')*np.exp(-t*(16 if op else 70))
def pluck(n,d=.32):
    t=np.arange(int(d*SR))/SR;f=m(n)
    s=np.sign(np.sin(2*np.pi*f*t))*.5+np.sin(2*np.pi*2*f*t)*.3
    return flt(s,4200)*np.exp(-t*9)
KEYS={'a':(57,[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]),'g':(55,[[55,58,62],[51,55,58],[46,50,53],[53,57,60]]),
      'c':(60,[[60,64,67],[57,60,64],[53,57,60],[55,59,62]]),'d':(62,[[62,65,69],[58,62,65],[60,64,67],[57,61,64]])}
HOOK=[0,None,7,None,5,None,3,2, 0,None,None,7,10,None,7,None]  # 16tel, Halbtöne über Grundton
def track(D,key='a',bpm=124):
    b=60/bpm;s16=b/4;N=int((D+2)*SR);dr=np.zeros(N);mus=np.zeros(N);ld=np.zeros(N)
    root,prog=KEYS[key];K,C,H,HO=kick(),clap(),hat(),hat(True)
    def put(buf,x,t,g=1):
        i=int(t*SR);e=min(N,i+len(x))
        if i<N:buf[i:e]+=g*x[:e-i]
    nb=int(D/b)+2;side=np.ones(N)
    for i in range(nb):
        t=i*b;put(dr,K,t,1.0)
        j=int(t*SR);L=int(.18*SR);e=min(N,j+L)
        if j<N:side[j:e]=np.minimum(side[j:e],.25+.75*np.linspace(0,1,e-j)**.7)
        if i%2==1:put(dr,C,t,.55)
        put(dr,HO,t+b/2,.22)
        for k in (1,3):put(dr,H,t+k*s16,.10)
        bar=i//4;ch=prog[bar%4]
        put(mus,flt(saw(ch[0]-24,b/2*.9),900)*np.exp(-np.arange(int(b/2*.9*SR))/SR*3),t+b/2,.55)
        put(mus,flt(saw(ch[0]-12,s16*.9),1200),t+3*s16,.25)
        for n in ch:put(mus,flt(saw(n,b*.42,(-.006,0,.006)),2800)*np.exp(-np.arange(int(b*.42*SR))/SR*4),t+b/2,.13)
    bars=int(D/(4*b))+1
    for B in range(bars):
        if B%4==0 and B==0: continue
        ch=prog[B%4]
        for k,o in enumerate(HOOK):
            if o is None:continue
            put(ld,pluck(root+12+o),B*4*b+k*s16,.32)
    d=int(s16*3*SR);ld2=ld.copy();ld2[d:]+=.35*ld[:-d];ld2[2*d:]+=.15*ld[:-2*d]
    y=dr+mus*side+ld2*side**.5
    y=y[:int(D*SR)];fo=int(1.5*SR);y[-fo:]*=np.linspace(1,0,fo);fi=int(.02*SR);y[:fi]*=np.linspace(0,1,fi)
    y=np.tanh(y*1.4)/np.tanh(1.4)
    return np.stack([y,flt(y,8000,'high')*.0+np.roll(y,int(.004*SR))],1)
if __name__=="__main__":
  import soundfile as sf
  for spec in sys.argv[1:]:
      name,D,key=spec.split(':');a=track(float(D),key);a/=np.abs(a).max()*1.05
      sf.write(f'/tmp/{name}_p.wav',a,SR)
      subprocess.run(f'ffmpeg -v error -y -i /tmp/{name}_p.wav -af loudnorm=I=-14:TP=-1.5:LRA=9 -ar 48000 out/{name}_peppig.wav',shell=True,check=True)
      print(name)
