# Ton „Zehntausend Runden“: python3 ton.py [Musik.mp3 Start_s]. Ohne Musik entsteht nur die Geräuschspur. Ziel -20 LUFS mit Musik.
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
KL=C[4]+2.50;K=45*B                                   # Propeller rastet ein; Musikeinsatz auf Schlag 45
def luft(t,d,f,g,p0,p1):n=int(d*SR);u=np.arange(n)/n;e=np.exp(-((u-.5)/.17)**2);x=(flt(rg.standard_normal(n),[f*.5,f*1.6],'band')+.8*np.sin(2*np.pi*np.cumsum(f*.32*(1.12-.24*ss(.35,.65,u)))/SR)*.5)*e*g;p=p0+(p1-p0)*u;put(np.stack([x*(1-np.maximum(0,p)),x*(1+np.minimum(0,p))]),t-d/2,1,0,.5)
luft(1.62,1.5,240,.42,-.6,.7);luft(4.0,1.4,250,.40,-.6,.7)                      # Blatt zieht an der Linse vorbei
fx+=np.array([np.sin(2*np.pi*(55+d)*T)*an(-1,C[1],.2) for d in(0,.3)])*.020+bett(3000,8000,an(-1,C[1],.2))*.003
sc=an(C[1],C[2],.10);fx+=rotor(sc*.42)*.055;put(boom(48,1.6),C[1],.34,0,.4)
vogel(C[1]+.1,C[1]+1.8,9,.020)                                                     # Sommer
fx+=bett(500,4200,ss(6.0,6.7,T)*(1-ss(8.0,8.6,T))*(.55+.45*np.sin(T*3.1)))*.030;[put(klack(rg.uniform(1800,3600),.05,120),rg.uniform(6.2,8.2),rg.uniform(.01,.04),rg.uniform(-.8,.8),.3) for _ in range(26)]   # Herbst: Wind und Laub
fx+=bett(180,700,ss(8.0,8.7,T)*(1-ss(C[2]-.15,C[2],T))*(.6+.4*np.sin(T*1.9)))*.050;[put(glocke(f,1.6),t,.016,p,1.0) for f,t,p in((1567,8.5,-.5),(1318,9.0,.4),(1046,9.6,0))]                                       # Winter
put(whoosh(.9),6.13-.75,.13,-.2);put(whoosh(.9),8.20-.75,.13,.2)
raum=an(C[2],C[5],.1);fx+=bett(90,420,raum*.6)*.010                                 # Werkstatt
for i in range(20,40):put(klack(2300 if i%2 else 1900,.04,130),i*B,.075,.35,.35)   # Uhr an der Wand, auf dem Schlag
put(boom(40,1.8),C[2],.30,0,.5);[put(flt(nz(int(.5*SR)),[2500,7500],'band')*np.sin(np.pi*np.linspace(0,1,int(.5*SR)))**2,t,.030,p,.6) for t,p in((11.6,-.3),(12.7,0),(13.7,.3))];put(glocke(1318,2.0),13.4,.028,.2,1.0)
put(whoosh(1.6,150,1500),C[3]-.1,.10,-.2)               # Handy setzt auf
for i in range(26):x=ss(0,1,(i+.5)/26);t0=C[3]+.9+2.4*(i+.5)/26;put(klack(1100+30*i,.04,110),t0,.045+.05*4*(i/26)*(1-i/26),.1,.1)
put(glocke(587.33,.9),C[3]+2.60,.045,0,.6);put(glocke(440,1.8),C[3]+3.28,.075,0,.7);put(glocke(466.16,1.8),C[3]+3.28,.035,0,.7);put(boom(44,1.4),C[3]+3.28,.26,0,.4)
put(klack(700,.08,60),C[4]+.18,.18,0,.2);put(whoosh(.9,300,3000),C[4]+.25,.14,.2);put(whoosh(1.2,300,2600)[:,::-1],C[4]+1.2,.12,-.2);put(klack(240,.16,34),KL,.46,0,.12);put(klack(1700,.05,80),KL+.01,.32,0,.1)
rot=np.interp(T,[0,C[4]+3.5,C[5],C[5]+1.2,V-.4,V],[0,0,.40,.88,.34,0]);fx+=rotor(rot)*.090
fx+=bett(300,2600,ss(C[5]+.1,C[5]+.7,T)*(1-ss(C[5]+1.2,C[5]+3.2,T)))*.032;put(whoosh(.8),C[5]-.75,.22);put(boom(46,2.2),C[5],.40,0,.4)
put(glocke(880,1.6),C[5]+.6,.030,-.2,.8);put(whoosh(1.0),V-.8,.16);put(boom(42,2.6),V+.1,.42,0,.4)
mu=np.zeros((2,N))
import librosa                       # Weitblick: 2 Schlaege Stille, ruhiger Teil, Einsatz genau beim Steigflug (Schlag 8), am Ende der ruhige Schluss
Y=librosa.load(sys.argv[1],sr=SR,mono=False)[0]
def seg(aus,t0,d,fi,fo,g=1):
    i=int(t0*SR);y=Y[:,int(aus*SR):int((aus+d)*SR)].astype(float).copy();n=min(y.shape[1],N-i);y=y[:,:n];k=np.arange(n)/SR;mu[:,i:i+n]+=y*np.minimum(1,np.minimum(k/fi,np.maximum(n/SR-k,0)/fo))*g
seg(74.47+8*B,0,C[2]+.05,.05,.25,.85)              # ruhig, Einsatz bei den Jahreszeiten
seg(74.47+16*B-(K-C[2]),C[2],K-C[2],1.5,.04,.55)
seg(74.47+16*B,K,C[5]-K,.01,.10);seg(128.18,C[5]-.02,D-C[5]+.02,.06,.5,1.25)
mu*=.12/np.sqrt((mu**2).mean())
x=np.tanh((mu+fx*.9)*(1-ss(D-1.3,D-.02,T))*1.05);sf.write('/tmp/k.wav',x.T*.8,SR)
L=lambda f:float([l for l in subprocess.run(f'ffmpeg -hide_banner -i {f} -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr.split('Summary')[1].splitlines() if 'I:' in l][0].split()[1])
z=-20
subprocess.run(f'ffmpeg -v error -y -i /tmp/k.wav -af "volume={z-L("/tmp/k.wav")}dB,alimiter=limit=0.84:level=false" -ar 48000 ton2.wav',shell=True,check=True);print(round(D,2),'s',L('ton2.wav'),'LUFS')
