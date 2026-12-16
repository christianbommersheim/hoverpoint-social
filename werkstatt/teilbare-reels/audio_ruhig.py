# Ruhiges Klangbett ohne Effekte: weiche Flächen, leiser Bass, sanftes Klavier-Zupfen.
import numpy as np, subprocess, sys
from scipy.signal import butter, sosfilt
SR=48000
def m(n): return 440*2**((n-69)/12)
def env(N,a,r):
    e=np.ones(N); A=int(a*SR); R=int(r*SR)
    e[:A]=np.linspace(0,1,A); e[-R:]*=np.linspace(1,0,R); return e
def pad(f,d):
    t=np.arange(int(d*SR))/SR
    s=sum(np.sin(2*np.pi*f*k*t*(1+dt))/k**1.6 for k in (1,2,3) for dt in (-.002,0,.002))
    return s*env(len(t),1.2,1.4)
def pluck(f,d=1.6):
    t=np.arange(int(d*SR))/SR
    return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*3.2)
def lp(x,fc): return sosfilt(butter(2,fc,fs=SR,output='sos'),x)
def bed(D,seed=0,prog=None):
    N=int(D*SR)+SR; x=np.zeros(N)
    prog=prog or [[57,60,64,67],[53,57,60,64],[48,52,55,60],[55,59,62,65]]
    bar=4.0; rng=np.random.default_rng(seed)
    for i in range(int(D/bar)+1):
        c=prog[i%len(prog)]; t0=int(i*bar*SR)
        for n in c:
            p=pad(m(n),bar+1.4)*.06; e=min(N,t0+len(p)); x[t0:e]+=p[:e-t0]
        b=pad(m(c[0]-12),bar+1.4)*.09; e=min(N,t0+len(b)); x[t0:e]+=b[:e-t0]
        for k in range(4):
            if rng.random()<.7:
                n=c[rng.integers(0,4)]+12; s=pluck(m(n))*.05; ts=t0+int((k*1.0+.5)*SR); e=min(N,ts+len(s))
                if ts<N: x[ts:e]+=s[:e-ts]
    x=lp(x,2600)
    d=int(.33*SR); y=x.copy(); y[d:]+=.28*x[:-d]; y[2*d:]+=.12*x[:-2*d]
    y=y[:int(D*SR)]; y*=env(len(y),1.0,2.0)
    return np.stack([y,np.roll(y,int(.012*SR))],1)
def out(name,D,seed):
    a=bed(D,seed); a=a/np.abs(a).max()*.8
    import soundfile as sf; sf.write(f'/tmp/{name}_raw.wav',a,SR)
    subprocess.run(f'ffmpeg -v error -y -i /tmp/{name}_raw.wav -af loudnorm=I=-16:TP=-2:LRA=7 -ar 48000 out/{name}_ruhig.wav',shell=True,check=True)
for name,D,s in [(a,float(b),int(c)) for a,b,c in [x.split(':') for x in sys.argv[1:]]]: out(name,D,s)
