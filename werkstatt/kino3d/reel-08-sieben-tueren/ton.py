# Ton „Sieben Türen“: python3 ton.py [Musik.mp3 Start_s]. Ohne Musik entsteht nur die Geräuschspur. Ziel -20 LUFS mit Musik.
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
K=42*B                                             # Musikeinsatz, wenn die Tuer aufgeht
def klopf(t,g=1,pan=0):                             # Klopfen auf einer schweren Holztuer
    for i,a in enumerate((.85,.8,1)):
        u=q(.45);x=(np.sin(2*np.pi*np.cumsum(96*(1+.5*np.exp(-u*60)))/SR)*np.exp(-u*15)+.55*np.sin(2*np.pi*212*u)*np.exp(-u*24)+.28*np.sin(2*np.pi*431*u)*np.exp(-u*36)+flt(rg.standard_normal(len(u)),[500,3200],'band')*np.exp(-u*85)*.9)*np.minimum(1,u/.0015);put(x,t+i*.30+rg.uniform(-.008,.008),g*a,pan,.55)
def papier(t0,d,g,pan):n=int(d*SR);u=np.arange(n)/n;k=np.interp(u,np.linspace(0,1,40),.45+.55*rg.random(40));put(flt(nz(n),[1400,7800],'band')*k*np.sin(np.pi*np.clip(u,0,1))**.6,t0,g,pan,.15)
fx+=bett(200,1400,an(-1,C[2],.3)*(.6+.4*np.sin(T*.9)))*.012+bett(200,1100,an(C[2],V,.4)*(.6+.4*np.sin(T*.7)))*.008     # Wind
gr=np.zeros(N)                                      # Grillen ab der Daemmerung
for f,r,p in((4350,2.7,0),(4720,3.3,1)):gr+=np.sin(2*np.pi*f*T)*np.clip(np.sin(2*np.pi*r*T+p),0,1)**3*(.5+.5*np.sin(2*np.pi*38*T))
fx+=np.array([gr,np.roll(gr,900)])*an(C[2],V,.6)*.0035
vogel(.2,C[1],6,.012)
klopf(.42,.36)
# Fahrt an den Tueren: zu jedem Relief ein leiser Anklang
for t in(C[1]+.72,C[1]+2.30,C[1]+3.90):put(whoosh(.8,250,2200),t,.055,.2)
for i in range(6):[put(klack(f,.10,50),C[1]+.02+i*.34+o,.045,-.3,.5) for f,o in((520,0),(470,.09))]                     # Schienenstoesse
fx+=bett(250,1700,an(5.7,7.0,.25)*(.5+.5*np.sin(T*5.2)**2))*.035                                                        # Wasser
put(flt(nz(int(.16*SR)),[900,3200],'band'),7.45,.05,0,.1);[put(np.sin(2*np.pi*f*q(.09))*np.minimum(1,q(.09)/.004)*np.exp(-q(.09)*12),t,.030,.1,.3) for f,t in((1180,7.63),(1570,7.76))]     # Funk
[put(glocke(f,1.4),t,.020,.2,.8) for f,t in((659.25,9.15),(880,9.45))]
# Handy: jede Zeile ein Ton, dazu springt hinter einer Tuer das Licht an
put(klack(1500,.06,85),C[2]+.30,.22,0,.10)
for i,f in enumerate((293.66,349.23,440,523.25,587.33,698.46,880)):t=C[2]+1.17+i*.33;put(klack(1900,.05,95),t,.10,0,.10);put(glocke(f,1.5),t,.042,(-.5,.5,-.3,.2,.6,-.6,.1)[i],.9);put(boom(52,.9),t,.055,(-.5,.5,-.3,.2,.6,-.6,.1)[i],.3)
fx+=np.array([np.sin(2*np.pi*(73.4+d)*T)+.5*np.sin(2*np.pi*(146.8+d)*T) for d in(0,.3)])*ss(C[2]+1.2,C[2]+3.6,T)*(1-ss(C[4]+.3,C[4]+1.2,T))*.012      # Licht hinter den Tueren
# Umschlaege
for t,p,g in((.5,-.6,.5),(1.15,-.1,1),(2.75,.15,1),(3.5,.6,.6)):put(whoosh(.9,700,5200),C[3]+max(.0,t-.85),.045*g,p);papier(C[3]+t-.02,.16,.10*g,p);papier(C[3]+t+.10,1.45,.050*g,p)
# Tuer: Klinke, Knarren, Licht
put(klack(780,.14,38),C[4]+.20,.24,.1,.35);put(klack(430,.16,30),C[4]+.31,.20,.1,.35)
n=int(2.9*SR);u=np.arange(n)/SR;f=115+75*u/2.9+22*np.sin(u*5.1)+np.interp(u,np.linspace(0,2.9,60),rg.normal(0,9,60));x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.interp(u,np.linspace(0,2.9,90),rg.random(90)**2);put(flt(flt(x,[420,2300],'band'),2600)*np.sin(np.pi*u/2.9)**.7,C[4]+.42,.040,-.15,.5)
put(boom(38,3.0),K,.34,0,.6);put(whoosh(1.0,300,5000),K-.95,.10);fx+=bett(900,6000,ss(K-.2,K+1.2,T)*(1-ss(C[5]-.4,C[5]+.6,T)))*.007
[put(glocke(261.63,3.2)*1.0,t,.016,.35,1.3) for t in(22.9,24.35)]                                                         # Kirche in der Ferne
klopf(C[5]+1.95,.30)                                                                                                    # "wo du klopfst"
put(whoosh(1.0),V-.8,.16);put(boom(42,2.6),V+.1,.42,0,.4)
mu=np.zeros((2,N))
import librosa                       # Weitblick: der ruhige Teil (16 Schlaege ab 74,47 s) traegt bis zur offenen Tuer, Einsatz auf Schlag 42, am Ende der ruhige Schluss
Y=librosa.load(sys.argv[1],sr=SR,mono=False)[0];M=74.47
def seg(aus,t0,d,fi,fo,g=1):
    i=int(t0*SR);y=Y[:,int(aus*SR):int((aus+d)*SR)].astype(float).copy();n=min(y.shape[1],N-i);y=y[:,:n];k=np.arange(n)/SR;mu[:,i:i+n]+=y*np.minimum(1,np.minimum(k/fi,np.maximum(n/SR-k,0)/fo))*g
seg(M,2*B,16*B+.04,1.2,.04,.72);seg(M,18*B,8*B+.04,.04,.04,.72);seg(M,26*B,16*B,.04,.04,.78)
seg(M+16*B,K,C[5]-K,.01,.10);seg(128.18,C[5]-.02,D-C[5]+.02,.06,.5,1.25)
mu*=.12/np.sqrt((mu**2).mean())
x=np.tanh((mu+fx*.9)*(1-ss(D-1.3,D-.02,T))*1.05);sf.write('/tmp/k.wav',x.T*.8,SR)
L=lambda f:float([l for l in subprocess.run(f'ffmpeg -hide_banner -i {f} -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr.split('Summary')[1].splitlines() if 'I:' in l][0].split()[1])
z=-20
subprocess.run(f'ffmpeg -v error -y -i /tmp/k.wav -af "volume={z-L("/tmp/k.wav")}dB,alimiter=limit=0.84:level=false" -ar 48000 /tmp/k_ton.wav',shell=True,check=True);print(round(D,2),'s',L('/tmp/k_ton.wav'),'LUFS')
