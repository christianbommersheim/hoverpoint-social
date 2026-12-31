# Ton „Nachtflug“: python3 ton.py [Musik.mp3 Start_s]. Ohne Musik entsteht nur die Geräuschspur. Ziel -20 LUFS mit Musik.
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
def grille(t0,t1,f,takt,g,pan):                       # Grille: kurze Triller
    t=t0+rg.uniform(0,takt)
    while t<t1:
        x=q(.34);put(np.sin(2*np.pi*f*x)*(.5+.5*np.sin(2*np.pi*31*x-1.57))**2*np.sin(np.pi*x/.34)**.6,t,g*rg.uniform(.7,1),pan);t+=takt*rg.uniform(.92,1.1)
def kauz(t0,g,pan):                                     # ferner Waldkauz
    for d,l,f0 in((0,.55,760),(1.25,.18,700),(1.55,1.05,740)):
        x=q(l);f=f0*(1+.06*np.sin(np.pi*x/l))*(1+(.012*np.sin(2*np.pi*13*x) if l>1 else 0));put(np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*x/l)**.7,t0+d,g,pan,1.6)
for f,tk,p in((4300,.92,-.6),(4650,1.13,.5),(3950,1.37,.1)):grille(C[1]+.1,C[2]-.1,f,tk,.010,p);grille(C[3],C[5],f,tk,.020,p);grille(C[5],V-.2,f,tk,.013,p)
kauz(C[3]+1.5,.030,.6);kauz(C[5]+1.9,.022,-.5)
rot=np.interp(T,[0,.5,C[1]-.02,C[1],C[2]-.02,C[2],C[3]-.02,C[3],C[4]-.02,C[4],C[5],C[5]+.05,V-.3,V],[0,.62,.70,.80,.45,.95,.95,.13,.10,.04,.03,.09,.05,0])
fx+=rotor(rot)*.085
fx+=bett(60,420,.10*an(C[1],C[2],.3)+.12*an(C[3],V,.4))*.10
for k in range(1,29):                                   # Blinklicht: leises Ticken genau auf dem Blitz, nah laut, fern kaum
    t=2*k*B
    if t>=C[5]+4:break
    i=max(j for j in range(7) if C[j]<=t+1e-6);g=(.075,.035,.085,.016,0,.012,0)[i]
    if g:put(klack(1500,.09,70),t,g*2.2,0,.35);put(glocke(1318.5,.5),t,g*.42,0,.9)
put(boom(40,2.4),2*B,.34,0,.5);put(whoosh(1.2),C[1]-1.1,.24,-.2);put(boom(40,2.4),C[1],.42,0,.4);put(boom(44,1.8),C[2],.32,0,.3);put(whoosh(.8),C[2]-.7,.16,.2)
put(glocke(1046.5,.7),C[4]+1.0,.045,.1,.5);put(glocke(1568,.7),C[4]+1.12,.040,.1,.5);put(whoosh(1.0),C[5]-.9,.12)
put(glocke(880,1.6),C[5]+.5,.035,-.2,.8);put(whoosh(1.0),V-.8,.16);put(boom(42,2.6),V+.1,.42,0,.4)
mu=np.zeros((2,N))
import librosa                       # Weitblick: 2 Schlaege Stille, ruhiger Teil, Einsatz genau beim Steigflug (Schlag 8), am Ende der ruhige Schluss
Y=librosa.load(sys.argv[1],sr=SR,mono=False)[0]
def seg(aus,t0,d,fi,fo,g=1):
    i=int(t0*SR);y=Y[:,int(aus*SR):int((aus+d)*SR)].astype(float).copy();n=min(y.shape[1],N-i);y=y[:,:n];k=np.arange(n)/SR;mu[:,i:i+n]+=y*np.minimum(1,np.minimum(k/fi,np.maximum(n/SR-k,0)/fo))*g
seg(74.47+10*B,2*B,C[5]-2*B,.6,.10);seg(128.18,C[5]-.02,D-C[5]+.02,.06,.5,1.25)
mu*=.12/np.sqrt((mu**2).mean())
x=np.tanh((mu+fx*.9)*(1-ss(D-1.3,D-.02,T))*1.05);sf.write('/tmp/k.wav',x.T*.8,SR)
L=lambda f:float([l for l in subprocess.run(f'ffmpeg -hide_banner -i {f} -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr.split('Summary')[1].splitlines() if 'I:' in l][0].split()[1])
z=-20
subprocess.run(f'ffmpeg -v error -y -i /tmp/k.wav -af "volume={z-L("/tmp/k.wav")}dB,alimiter=limit=0.84:level=false" -ar 48000 ton.wav',shell=True,check=True);print(round(D,2),'s',L('ton.wav'),'LUFS')
