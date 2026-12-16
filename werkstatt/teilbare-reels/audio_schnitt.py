# House-Groove, auf den Schnitt gelegt: jeder Szenenwechsel fällt auf eine Eins, davor Snare-Wirbel + Riser, darauf Crash + Impact.
import numpy as np, subprocess, sys, json
from scipy.signal import butter, sosfilt
import audio_peppig as P   # nutzt Klangbausteine
SR=P.SR;flt=P.flt;m=P.m
def crash():
    t=np.arange(int(1.6*SR))/SR;n=np.random.default_rng(9).standard_normal(len(t))
    return flt(n,5000,'high')*np.exp(-t*2.6)*.8
def impact():
    t=np.arange(int(.6*SR))/SR;f=40+60*np.exp(-t*12)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*5)
def riser(d):
    t=np.arange(int(d*SR))/SR;n=np.random.default_rng(5).standard_normal(len(t))
    y=np.zeros_like(n);k=int(.05*SR)
    for i in range(0,len(n),k):
        fc=800+9000*(i/len(n))**2;y[i:i+k]=flt(n[i:i+k+2000],fc,'band' if False else 'high')[:len(y[i:i+k])]
    return y*(t/d)**2*.35
def track(D,cuts,acc,key,bpm=124):
    N=int((D+2)*SR);dr=np.zeros(N);mus=np.zeros(N);ld=np.zeros(N);fx=np.zeros(N);side=np.ones(N)
    root,prog=P.KEYS[key];K,C,H,HO=P.kick(),P.clap(),P.hat(),P.hat(True);snr=P.clap()*.6
    def put(buf,x,t,g=1):
        i=int(t*SR);e=min(N,i+len(x))
        if 0<=i<N:buf[i:e]+=g*x[:e-i]
    edges=[0]+cuts+[D];seg=0
    for a,c in zip(edges[:-1],edges[1:]):
        n=max(4,round((c-a)/(60/bpm)));b=(c-a)/n;s16=b/4;last=c==edges[-1]
        for i in range(n):
            t=a+i*b;bar=i//4;ch=prog[(bar+seg)%4]
            fill=(i>=n-2) and not last
            put(dr,K,t,1.0);j=int(t*SR);L=int(.18*SR);e=min(N,j+L)
            if j<N:side[j:e]=np.minimum(side[j:e],.25+.75*np.linspace(0,1,e-j)**.7)
            if i%2==1 and not fill:put(dr,C,t,.55)
            put(dr,HO,t+b/2,.22)
            for k in (1,3):put(dr,H,t+k*s16,.10)
            if fill:
                for k in range(4):put(dr,snr,t+k*s16,.25+.12*k+(.2 if i==n-1 else 0))
            put(mus,flt(P.saw(ch[0]-24,round(b/2*.9,3)),900)*np.exp(-np.arange(int(round(b/2*.9,3)*SR))/SR*3),t+b/2,.55)
            put(mus,flt(P.saw(ch[0]-12,round(s16*.9,3)),1200),t+3*s16,.25)
            for nn in ch:
                d=round(b*.42,3);put(mus,flt(P.saw(nn,d,(-.006,0,.006)),2800)*np.exp(-np.arange(int(d*SR))/SR*4),t+b/2,.13)
            if seg>0 and not fill:
                o=P.HOOK[(i%4)*4:(i%4)*4+4]
                for k,x in enumerate(o):
                    if x is not None:put(ld,P.pluck(root+12+x),t+k*s16,.30)
        if not last:put(fx,riser(2*b),c-2*b,1)
        seg+=1
    for c in cuts:put(fx,crash(),c,.5);put(fx,impact(),c,.6)
    for c in acc:put(fx,crash(),c,.35);put(dr,K,c,.6)
    d=int(.36*SR);ld2=ld.copy();ld2[d:]+=.3*ld[:-d]
    y=dr+mus*side+ld2*side**.5+fx
    y=y[:int(D*SR)];fo=int(1.2*SR);y[-fo:]*=np.linspace(1,0,fo)
    y=np.tanh(y*1.4)/np.tanh(1.4)
    return np.stack([y,np.roll(y,int(.004*SR))],1)
import soundfile as sf
R=json.loads(sys.argv[1])
for name,(D,cuts,acc,key) in R.items():
    a=track(D,cuts,acc,key);a/=np.abs(a).max()*1.05;sf.write(f'/tmp/{name}_s.wav',a,SR)
    subprocess.run(f'ffmpeg -v error -y -i /tmp/{name}_s.wav -af loudnorm=I=-14:TP=-1.5:LRA=9 -ar 48000 out/{name}_schnitt.wav',shell=True,check=True);print(name)
