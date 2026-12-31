# Ton „Klartext“: python3 ton.py [Musik.mp3 Start_s]. Ohne Musik entsteht nur die Geräuschspur. Ziel -20 LUFS mit Musik.
import numpy as np,soundfile as sf,subprocess,sys
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;rg=np.random.default_rng(5);B=60/116.2;V=719/24;D=V+6;N=int(D*SR);T=np.arange(N)/SR
def flt(x,f,k='low',o=4):return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=-1)
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
ir=rg.standard_normal((2,int(2.6*SR)))*np.exp(-np.arange(int(2.6*SR))/SR*2.4);ir=flt(flt(ir,5200),180,'high');ir/=np.sqrt((ir**2).sum(1,keepdims=True))
fx=np.zeros((2,N));nz=lambda n:rg.standard_normal((2,n))
def put(x,t,g=1,pan=0,rev=0):
    x=np.atleast_2d(x);x=np.repeat(x,2,0) if x.shape[0]==1 else x
    if rev:x=np.concatenate([x,np.zeros((2,int(1.8*SR)))],1);x=x+rev*fftconvolve(x,ir,axes=1)[:,:x.shape[1]]
    i=int(t*SR);n=min(x.shape[1],N-i)
    if n>0:fx[0,i:i+n]+=x[0,:n]*g*(1-max(0,pan));fx[1,i:i+n]+=x[1,:n]*g*(1+min(0,pan))
q=lambda d:np.arange(int(d*SR))/SR
def whoosh(d,lo=400,hi=4200):n=int(d*SR);u=np.arange(n)/n;return (flt(nz(n),[lo,hi],'band')*u**2.2+flt(nz(n),[120,600],'band')*u**3*.8)*np.where(u>.94,(1-u)/.06,1)
def boom(f=46,d=2.0):t=q(d);return np.tanh((np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.exp(-t*22)))/SR)*np.exp(-t*2.6)+flt(rg.standard_normal(len(t)),900)*np.exp(-t*16)*.6)*1.5)
def klack(f,d=.12,k=45):t=q(d);return flt(rg.standard_normal(len(t)),min(9000,f*3))*np.exp(-t*k*1.5)+np.sin(2*np.pi*f*t)*np.exp(-t*k)*.7
def glocke(f,d=1.4):t=q(d);return sum(np.sin(2*np.pi*f*m*t)/m**1.3*np.exp(-t*(2.4+m)) for m in(1,2,3,4.2))*np.minimum(1,t/.006)
def bett(lo,hi,env):return flt(nz(N),[lo,hi],'band')*env
C=[b*B for b in(0,8,20,30,40,50,58)];an=lambda a,b,f=.06:ss(a-f,a+f,T)*(1-ss(b-f,b+f,T))
def rotor(env,f0=190):
    f=f0*(1+.018*np.sin(2*np.pi*.37*T)+.01*np.sin(2*np.pi*1.7*T))*(.35+.65*np.clip(env,0,1));ph=2*np.pi*np.cumsum(f)/SR;o=[]
    for c in(0,1):o.append(sum(np.sin(ph*q*(1+.0035*j)+j*2+c)/q**.8 for q in(1,2,3,4,6,8) for j in(0,1,2,3))/9+.5*flt(rg.standard_normal(N),[900,6500],'band')*(.8+.2*np.sin(ph)))
    return flt(np.array(o),150,'high')*env
def vogel(t0,t1,n,g):
    for _ in range(n):
        t=q(rg.uniform(.07,.16));f=rg.uniform(2900,4600);put(np.sin(2*np.pi*(f+500*np.sin(2*np.pi*rg.uniform(18,30)*t))*t)*np.sin(np.pi*t/t[-1])**2,rg.uniform(t0,t1),g*rg.uniform(.4,1),rg.uniform(-.8,.8),.5)
K=40*B                                             # Musikeinsatz, wenn die Buchstaben fallen
def stein(f,g,t,pan=0):put(klack(f,.30,16),t,g,pan,.45);put(flt(nz(int(.5*SR)),[300,2600],'band')*np.exp(-q(.5)*9),t,g*.5,pan,.4)
fx+=bett(200,1400,an(-1,C[3],.3)*(.6+.4*np.sin(T*.9)))*.012;fx+=bett(200,1400,an(C[3],V,.3)*(.6+.4*np.sin(T*.8)))*.010      # Wind ueber der Wiese
fx+=rotor(an(-1,C[1],.06)*.45)*.050
fx+=np.array([np.sin(2*np.pi*(41+d)*T)+.6*np.sin(2*np.pi*(61.5+d)*T) for d in(0,.35)])*an(.1,3.55,.35)*.045+bett(60,320,an(.1,3.55,.35))*.055     # Wand senkt sich
put(boom(38,2.8),3.50,.62,0,.6);[stein(rg.uniform(160,420),rg.uniform(.03,.07),3.52+rg.uniform(0,.45),rg.uniform(-.8,.8)) for _ in range(9)]
put(boom(34,3.2),C[1]+.02,.26,0,.6);fx+=bett(70,260,an(C[1],C[2],.4))*.014
[put(glocke(f,2.2),t,.018,p,1.0) for f,t,p in((587.33,6.2,-.4),(466.16,7.6,.4),(440,9.0,0))]
put(klack(1500,.06,85),C[2]+.12,.30,0,.10);put(glocke(1174.7,1.2),C[2]+.13,.045,0,.7)      # Tipp aufs Handy
for i in range(46):                                                                        # Risse
    u=(i+rg.random())/46;t=C[2]+.35+4.5*u;put(klack(rg.uniform(900,3400),.09,60),t,rg.uniform(.05,.13)*(.6+.6*u),rg.uniform(-.8,.8),.4)
for t,g,p in((10.75,.10,-.1),(11.5,.12,.3),(12.3,.13,-.4),(13.05,.15,.2),(13.7,.16,.5),(14.4,.18,-.5),(15.0,.20,.1)):stein(rg.uniform(120,240),g,t,p);put(boom(44,1.2),t,g*1.1,p,.5)
fx+=bett(80,380,ss(C[2]+.4,C[3]-.3,T)*(1-ss(C[3]-.06,C[3],T)))*.045
put(whoosh(1.2,150,1500),C[3]-.1,.09,-.2)
put(klack(1500,.06,85),C[3]+1.67,.20,.1,.10);put(whoosh(.8,500,3200),C[3]+1.75,.06,.1);put(glocke(587.33,1.0),C[3]+2.05,.045,0,.7);put(glocke(880,1.6),C[3]+2.35,.05,0,.8)
put(boom(40,2.4),C[4],.40,0,.5)                                                             # Buchstaben fallen wie Blaetter
fx+=bett(400,3800,ss(C[4],C[4]+.8,T)*(1-ss(C[5]-.8,C[5],T))*(.55+.45*np.sin(T*3.3)))*.030
for i in range(70):t=C[4]+.9+4.1*rg.random()**.8;put(klack(rg.uniform(110,420),.16,30),t,rg.uniform(.015,.07),rg.uniform(-.9,.9),.35)
[stein(rg.uniform(90,140),.13,t,p) for t,p in((22.6,-.5),(23.2,.4),(23.9,0))]
rot=np.interp(T,[0,C[5]-.02,C[5],C[5]+1.0,V-.4,V],[0,0,.55,.85,.5,0]);fx+=rotor(rot)*.085;put(whoosh(.8),C[5]-.75,.18);put(boom(46,2.0),C[5],.28,0,.4)
fx+=np.array([np.sin(2*np.pi*(880+d)*T)+.5*np.sin(2*np.pi*(1318.5+d)*T) for d in(0,1.2)])*an(C[5]+.2,V-.2,.6)*.0035     # Glaszone
vogel(C[5]+.4,V-.4,7,.014)
put(whoosh(1.0),V-.8,.16);put(boom(42,2.6),V+.1,.42,0,.4)
mu=np.zeros((2,N))
import librosa                       # Weitblick: 2 Schlaege Stille, ruhiger Teil, Einsatz genau beim Steigflug (Schlag 8), am Ende der ruhige Schluss
Y=librosa.load(sys.argv[1],sr=SR,mono=False)[0]
def seg(aus,t0,d,fi,fo,g=1):
    i=int(t0*SR);y=Y[:,int(aus*SR):int((aus+d)*SR)].astype(float).copy();n=min(y.shape[1],N-i);y=y[:,:n];k=np.arange(n)/SR;mu[:,i:i+n]+=y*np.minimum(1,np.minimum(k/fi,np.maximum(n/SR-k,0)/fo))*g
seg(74.47+8*B-(C[3]-C[2]),0,C[2]+.05,.05,.12,.70)      # ruhig unter Wand und Frage, bricht beim Tipp ab
seg(74.47+16*B-(K-C[3]),C[3],K-C[3],1.2,.04,.60)        # kommt beim Handy zurueck
seg(74.47+16*B,K,C[5]-K,.01,.10);seg(128.18,C[5]-.02,D-C[5]+.02,.06,.5,1.25)
mu*=.12/np.sqrt((mu**2).mean())
x=np.tanh((mu+fx*.9)*(1-ss(D-1.3,D-.02,T))*1.05);sf.write('/tmp/k.wav',x.T*.8,SR)
L=lambda f:float([l for l in subprocess.run(f'ffmpeg -hide_banner -i {f} -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr.split('Summary')[1].splitlines() if 'I:' in l][0].split()[1])
z=-20
subprocess.run(f'ffmpeg -v error -y -i /tmp/k.wav -af "volume={z-L("/tmp/k.wav")}dB,alimiter=limit=0.84:level=false" -ar 48000 /tmp/k_ton.wav',shell=True,check=True);print(round(D,2),'s',L('/tmp/k_ton.wav'),'LUFS')
