# Festlicher Groove 120 BPM: Jingle Bells (gemeinfrei, J. Pierpont 1857) als Glockenspiel, Schlittenglocken, Kick/Clap, Bass, Akkorde.
# Szenenwechsel 6,12,16,20,26 auf Taktanfängen; Akzente 11 (Lichter an) und 24 (Stern).
import numpy as np, subprocess, soundfile as sf
import audio_peppig as P
SR=P.SR;flt=P.flt;m=P.m
D=34.0;B=.5;N=int((D+2)*SR)
def buf():return np.zeros(N)
dr,bass,pad,mel,bells,fx=buf(),buf(),buf(),buf(),buf(),buf();side=np.ones(N)
def put(b,x,t,g=1):
    i=int(t*SR);e=min(N,i+len(x))
    if 0<=i<N:b[i:e]+=g*x[:e-i]
def glock(n,d=1.2):
    t=np.arange(int(d*SR))/SR;f=m(n)
    return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6)+.15*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*12))*np.exp(-t*3.2)
def jingle(seed):
    t=np.arange(int(.18*SR))/SR;r=np.random.default_rng(seed);y=np.zeros_like(t)
    for k in range(7):
        f=5200+r.random()*4500;o=r.random()*.02;y+=np.sin(2*np.pi*f*(t-o))*(t>=o)*np.exp(-np.clip(t-o,0,None)*45)
    return flt(y,4000,'high')*.5
def crash():
    t=np.arange(int(1.8*SR))/SR;n=np.random.default_rng(9).standard_normal(len(t));return flt(n,5000,'high')*np.exp(-t*2.4)*.7
def impact():
    t=np.arange(int(.7*SR))/SR;f=38+70*np.exp(-t*12);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4.5)
def riser(d):
    t=np.arange(int(d*SR))/SR;n=np.random.default_rng(5).standard_normal(len(t));return flt(n,3000,'high')*(t/d)**2.2*.3
def gliss(t0):
    for i,n in enumerate([72,76,79,84,88,91,96,100]):put(fx,glock(n,.9),t0+i*.045,.35)
K,C=P.kick(),P.clap();J=[jingle(s) for s in range(4)]
# Melodie (Halbtöne über C5=72), Dauer in Vierteln
E,F,G,C5,Dd=76,77,79,72,74
A=[(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(C5,1.5),(Dd,.5),(E,4),(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(E,1),(Dd,1),(Dd,1),(E,1),(Dd,2),(G,2)]
Bm=A[:19]+[(E,.5),(E,.5),(G,1),(G,1),(F,1),(Dd,1),(C5,4)]
CH={'C':[48,52,55],'F':[53,57,60],'G':[55,59,62],'D':[50,54,57]}
prog1=['C','C','C','C','F','C','D','G'];prog2=['C','C','C','C','F','C','G','C']
# Intro 0-6: nur Glocken + Glockenspiel-Arpeggio + Pad, Riser in die 6
for i in range(12):
    t=i*B;put(bells,J[i%4],t,.35+.1*(i%2))
    put(mel,glock([72,76,79,84][i%4],.8),t,.25)
for b in range(3):
    for nn in CH['C']:put(pad,flt(P.saw(nn,2.0,(-.006,0,.006)),1400),b*2,.10)
put(fx,riser(2.0),4.0,1);put(fx,crash(),6,.5);put(fx,impact(),6,.6)
# Hauptteil 6-34: 14 Takte
def melody(seq,t0,g=.55):
    t=t0
    for n,d in seq:put(mel,glock(n,max(.6,d*B*1.6)),t,g);t+=d*B
melody(A,6);melody(A[:6],22);melody(Bm[11:],26)
progs=prog1+['C','C','F','C','G','C']
for bar in range(14):
    t0=6+bar*2;ch=CH[progs[bar]]
    last=t0+2>=D
    for q in range(4):
        t=t0+q*B;put(dr,K,t,1.0);j=int(t*SR);L=int(.16*SR);e=min(N,j+L)
        if j<N:side[j:e]=np.minimum(side[j:e],.3+.7*np.linspace(0,1,e-j)**.7)
        if q%2:put(dr,C,t,.5)
        for k in range(4):put(bells,J[(q*4+k)%4],t+k*B/4,.22 if k%2 else .32)
        put(bass,flt(P.saw(ch[0]-12,round(B*.45,3)),700)*np.exp(-np.arange(int(round(B*.45,3)*SR))/SR*4),t+B/2,.5)
        for nn in ch:put(pad,flt(P.saw(nn,round(B*.4,3),(-.006,0,.006)),2600)*np.exp(-np.arange(int(round(B*.4,3)*SR))/SR*4),t+B/2,.11)
for c in (12,16,20,26):put(fx,crash(),c,.45);put(fx,impact(),c,.5)
for c in (10,14,18):put(fx,riser(2.0),c,.6)
put(fx,riser(2.0),22,.9);put(fx,riser(1.0),10,.5)
put(fx,crash(),11,.5);gliss(11)
put(fx,crash(),24,.7);put(fx,impact(),24,.8);gliss(24);gliss(24.4)
y=dr+(bass+pad)*side+mel*(.75+.25*side)+bells*.8+fx
y=y[:int(D*SR)];fo=int(1.0*SR);y[-fo:]*=np.linspace(1,0,fo)
y=np.tanh(y*1.3)/np.tanh(1.3);y/=np.abs(y).max()*1.05
sf.write('/tmp/xmas_s.wav',np.stack([y,np.roll(y,int(.004*SR))],1),SR)
subprocess.run('ffmpeg -v error -y -i /tmp/xmas_s.wav -af loudnorm=I=-14:TP=-1.5:LRA=9,volume=-6dB -ar 48000 out/xmas_schnitt.wav',shell=True,check=True);print('ok')
