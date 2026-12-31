# Ton „Die letzte Minute“: python3 ton.py [Musik.mp3 Start_s]. Ohne Musik entsteht nur die Geräuschspur. Ziel -20 LUFS mit Musik.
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
FR=2.05;LA=C[4]+3.0                                   # Zeit steht von FR bis LA
lauf=np.where((T<FR)|(T>LA),1.,0.);lauf=flt(lauf,18);steht=an(FR,LA,.10)
vogel(0,FR-.3,9,.020);vogel(LA+.2,V-.3,16,.018)
def summ(f0,env,g,p):f=f0*(1+.05*np.sin(2*np.pi*2.7*T)+.02*np.sin(2*np.pi*7*T));ph=2*np.pi*np.cumsum(f)/SR;x=sum(np.sin(ph*k)/k**1.1 for k in(1,2,3,4,5,6))*env*g;fx[0]+=x*(1-max(0,p));fx[1]+=x*(1+min(0,p))
summ(228,np.interp(T,[0,.6,1.5,FR-.03,FR+.02],[0,.3,1,1,0]),.030,.1);k3=C[3]+1.0;summ(228,np.interp(T,[C[3],k3+.6,C[4]-.15,C[4]],[0,0,.55,0]),.020,-.4);summ(228,np.interp(T,[LA,LA+.15,LA+1.2,C[5],C[5]+1.6],[0,1,.5,.25,0]),.028,-.4)
fx+=bett(140,900,lauf*(.6+.25*np.sin(T*.9)))*.018
rot=np.interp(T,[0,FR-.02,FR+.05,LA,LA+.5,C[5]-.02,C[5],C[5]+1.2,V-.4,V],[.38,.42,0,0,.55,.60,.55,.85,.30,0]);fx+=rotor(rot)*.085
fx+=np.array([np.sin(2*np.pi*(62+d)*T)*steht for d in(0,.35)])*.018+bett(2600,7000,steht*(.5+.2*np.sin(T*.8)))*.0035          # Stille: tiefer Ton, ein Hauch Luft
def rueck(d):x=whoosh(d,200,3000);return x[:,::-1]
put(whoosh(.9),FR-.85,.26);put(boom(34,3.0),FR,.62,0,.7);put(rueck(1.4),FR+.02,.20);put(glocke(196,2.4),FR+.02,.05,0,1.0)
put(whoosh(1.4,120,1300),C[1]-.2,.12,.3);put(klack(2100,.05,90),C[1]+4.7,.16,.1,.3);put(klack(1500,.09,70),C[1]+4.78,.20,-.1,.5);put(boom(44,1.4),C[1]+4.75,.24,0,.5)
for i,x in enumerate((C[2]+.30,C[2]+1.75,C[2]+3.2)):put(glocke((523.25,587.33,659.25)[i],1.0),x,.055,(-.2,.2,0)[i],.7);put(klack(420,.12,40),x,.12,0,.3)
put(whoosh(1.0),C[2]+1.0,.12,.3);put(whoosh(1.0),C[2]+2.6,.15,-.3)
for i in range(11):t0=C[3]+1.0+3.35*(i+1)/11.75;put(klack(900+45*i,.07,70),t0,.17,.1,.12);put(glocke(784*2**([0,2,4,5,7,9,11,12,14,16,19][i]/12),.5),t0,.026+.0016*i,.1,.5)
put(whoosh(.9,300,3000),C[4]+.3,.14,.2);put(whoosh(1.2,300,2600)[:,::-1],C[4]+1.2,.12,-.2);put(klack(240,.16,34),C[4]+2.50,.42,0,.12);put(klack(1700,.05,80),C[4]+2.51,.30,0,.1)
put(boom(46,2.2),LA,.44,0,.4);put(whoosh(.8),LA-.75,.20)
put(glocke(880,1.6),C[5]+.5,.035,-.2,.8);put(whoosh(1.0),V-.8,.16);put(boom(42,2.6),V+.1,.42,0,.4)
mu=np.zeros((2,N))
import librosa                       # Weitblick: 2 Schlaege Stille, ruhiger Teil, Einsatz genau beim Steigflug (Schlag 8), am Ende der ruhige Schluss
Y=librosa.load(sys.argv[1],sr=SR,mono=False)[0]
def seg(aus,t0,d,fi,fo,g=1):
    i=int(t0*SR);y=Y[:,int(aus*SR):int((aus+d)*SR)].astype(float).copy();n=min(y.shape[1],N-i);y=y[:,:n];k=np.arange(n)/SR;mu[:,i:i+n]+=y*np.minimum(1,np.minimum(k/fi,np.maximum(n/SR-k,0)/fo))*g
B0=74.47+16*B-LA                                 # Einsatz der Musik (Schlag 16 im Stueck) faellt auf LA
seg(74.47+16*B,0,FR+.01,.02,.03,.9)
seg(74.47+16*B-(LA-C[1]),C[1],LA-C[1],2.5,.05,.62)
seg(74.47+16*B,LA,C[5]-LA,.01,.10);seg(128.18,C[5]-.02,D-C[5]+.02,.06,.5,1.25)
mu*=.12/np.sqrt((mu**2).mean())
x=np.tanh((mu+fx*.9)*(1-ss(D-1.3,D-.02,T))*1.05);sf.write('/tmp/k.wav',x.T*.8,SR)
L=lambda f:float([l for l in subprocess.run(f'ffmpeg -hide_banner -i {f} -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr.split('Summary')[1].splitlines() if 'I:' in l][0].split()[1])
z=-20
subprocess.run(f'ffmpeg -v error -y -i /tmp/k.wav -af "volume={z-L("/tmp/k.wav")}dB,alimiter=limit=0.84:level=false" -ar 48000 ton.wav',shell=True,check=True);print(round(D,2),'s',L('ton.wav'),'LUFS')
