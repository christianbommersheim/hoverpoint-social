import numpy as np,subprocess,json
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
S=48000;r=np.random.default_rng(1)
def buf(d):return np.zeros((int(d*S)+S,2))
def add(b,x,t,g=1,p=0):
    i=int(t*S);n=min(len(x),len(b)-i)
    if n>0:b[i:i+n,0]+=x[:n]*g*(1-max(0,p));b[i:i+n,1]+=x[:n]*g*(1+min(0,p))
T=lambda d:np.arange(int(d*S))/S
env=lambda t,a,d:np.minimum(t/a,1)*np.exp(-t/d)
def flt(x,f,k='low',o=2):return sosfilt(butter(o,f,k,fs=S,output='sos'),x)
m=lambda n:440*2**((n-69)/12)
def pluck(n,d=.5,br=.35):t=T(d*3);f=m(n);return sum(np.sin(2*np.pi*f*h*t)*br**(h-1)*np.exp(-t*(h-1)*5) for h in(1,2,3,4))*env(t,.004,d*.5)
def bell(n,d=.9):t=T(2);f=m(n);return (np.sin(2*np.pi*f*t)+.45*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6)+.25*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*12))*env(t,.002,d*.45)
def kick(f0=120,f1=45,d=.16):t=T(.5);return np.sin(2*np.pi*(f1*t+(f0-f1)*.04*(1-np.exp(-t/.04))))*env(t,.002,d)
def nz(d,lo,hi,de,a=.002):t=T(d);return flt(r.standard_normal(len(t)),[lo,hi],'band')*env(t,a,de)
def popp(f=520):t=T(.12);return np.sin(2*np.pi*(f*t+f*3*t*t))*env(t,.003,.035)
def whoosh(d=.5):t=T(d);x=r.standard_normal(len(t));return flt(x,[300,3500],'band')*np.sin(np.pi*t/d)**2
def sub(b,t,g=1):tt=T(1.3);add(b,np.sin(2*np.pi*(38*tt+50*.12*(1-np.exp(-tt/.12))))*env(tt,.003,.4),t,g);add(b,nz(.4,100,2500,.06),t,g*.6)
def bass(n,d=.22):t=T(d*2);f=m(n);return np.tanh(2*np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t))*env(t,.005,d*.6)
def beat(b,a,e,bpm,ch,g=1,pl=True):
    q=60/bpm;t=a;i=0
    while t<e-.05:
        if i%4==0:add(b,kick(),t,.55*g)
        if i%8==4:add(b,nz(.2,900,6000,.05),t,.32*g)
        if i%2==1 or i%4==2:add(b,nz(.06,7000,14000,.015),t,.16*g,.3)
        c=ch[(i//16)%len(ch)]
        if i%8 in(0,3,6):add(b,bass(c[0]-24),t,.22*g)
        if pl and i%2==0:add(b,pluck(c[(i//2)%len(c)]+12,.3),t,.11*g,-.4 if i%4 else .4)
        t+=q/4*1;i+=1
def out(b,n,d):
    b=b[:int(d*S)];b=np.tanh(b*1.15);f=int(.15*S);b[-f:]*=np.linspace(1,0,f)[:,None];b/=np.abs(b).max()*1.12
    wavfile.write(f'out/{n}.wav',S,(b*32767).astype(np.int16))
    subprocess.run(f'ffmpeg -v error -y -i out/{n}.wav -af loudnorm=I=-14:TP=-1.2:LRA=9 -ar 48000 out/{n}_n.wav',shell=True,check=True)

import json,sys
W=json.load(open('warp.json'));X=lambda n:(lambda t:float(np.interp(t,[w[0] for w in W[n]],[w[1] for w in W[n]])))
def arp(b,ns,t,g,d=.06):
    for j,n in enumerate(ns):add(b,bell(n),t+j*d,g)
def pad(b,c,t,d,g=.07):
    x=T(d)
    for n in c:add(b,flt(np.sign(np.sin(2*np.pi*m(n)*x)),900)*np.sin(np.pi*x/d)**.6,t,g)

def mu(b,a,e,bpm,ch,g=.5,bellmel=None):
    q=60/bpm/2;i=0
    while a+i*q<e-.05:
        t=a+i*q
        if i%4==0:add(b,kick(),t,.45*g/.5)
        if i%4==2:add(b,nz(.15,900,6000,.04),t,.22*g/.5)
        add(b,nz(.05,6500,12000,.02),t,.08)
        c=ch[(i//8)%len(ch)]
        if i%2==0:add(b,bass(c[0]-24),t,.2*g/.5)
        if bellmel:add(b,bell(bellmel[i%len(bellmel)]),t,.11,.3*(-1)**i)
        i+=1
mel=[72,76,79,76,81,79,76,72,74,77,81,77,79,76,74,71]
CH=[[60,64,67,72],[57,60,64,69],[53,57,60,65],[55,59,62,67]]
def shop(n,D,H,P,k):
    b=buf(D);mu(b,0,H,120,CH,.4,mel[:8]);add(b,whoosh(.5),H-.25,.45)
    for i in range(k):
        a=H+i*P;i and add(b,whoosh(.5),a-.25,.4);add(b,popp(520+40*i),a+.3,.5);add(b,bell(79+(i%3)*2),a+.6,.2)
    E=H+k*P;mu(b,H,E,120,CH,.5,mel);add(b,whoosh(.5),E-.25,.45);sub(b,E,.6);arp(b,[72,76,79,84],E+.1,.25,.07);mu(b,E+.4,D,120,CH,.45,mel[8:])
    out(b,n,D)
def arp(b,ns,t,g,d=.06):
    for j,x in enumerate(ns):add(b,bell(x),t+j*d,g)

def track(n,D,cuts,ch,bpm=116,ticks=None):
    b=buf(D);mu(b,0,D,bpm,ch,.42,mel)
    for t in cuts: add(b,whoosh(.5),t-.22,.38);add(b,popp(520),t+.25,.3)
    for t in (ticks or []): add(b,popp(900),t,.35)
    out(b,n,D)
CH2=[[57,60,64,69],[53,57,60,65],[55,59,62,67],[52,55,59,64]]
track('pfca',44.2,[4.6,11.4,18.6,25.4,33.4,40.6],CH2,108)
track('pfcb',42,[4.4,10.8,17.6,25,31.6,38.2],CH,118)
tk=[];[tk.extend([4.2+i*9.2+2.6+k for k in (0,1,2)]) for i in range(3)]
track('pfcc',40.2,[4.2,13.4,22.6,31.8],CH,124,tk)
track('pfcd',42.2,[4.4,11.6,18.8,26,32.4,38.4],CH2,126)
D=7;b=buf(D);sub(b,0,.5);arp(b,[60,64,67,72,76,79],.05,.22,.09);mu(b,.6,D,116,CH,.3,mel[:8]);out(b,'pfcend',D)
