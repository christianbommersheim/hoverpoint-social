import numpy as np,soundfile as sf,subprocess,librosa
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;rg=np.random.default_rng(5);B=60/116.2;C=[b*B for b in(0,8,20,28,36,48,58,72)];V=round(C[7]*24)/24;D=V+6-.25;N=int(D*SR);T=np.arange(N)/SR
flt=lambda x,f,k='low',o=4:sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=-1)
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
L=int(2.8*SR);ir=flt(flt(rg.standard_normal((2,L))*np.exp(-np.arange(L)/SR*2.2),5200),220,'high');ir/=np.sqrt((ir**2).sum(1,keepdims=True))
fx=np.zeros((2,N));q=lambda d:np.arange(int(d*SR))/SR
def put(x,t,g=1,pan=0,rev=0):
    x=np.atleast_2d(x);x=np.repeat(x,2,0) if x.shape[0]==1 else x
    if rev:x=np.concatenate([x,np.zeros((2,2*SR))],1);x=x+rev*fftconvolve(x,ir,axes=1)[:,:x.shape[1]]
    i=int(t*SR);n=min(x.shape[1],N-i)
    if n>0:fx[0,i:i+n]+=x[0,:n]*g*(1-max(0,pan));fx[1,i:i+n]+=x[1,:n]*g*(1+min(0,pan))
def whoosh(d,lo=500,hi=4200):n=int(d*SR);u=np.arange(n)/n;return flt(rg.standard_normal((2,n)),[lo,hi],'band')*u**2.2*np.where(u>.9,(1-u)/.1,1)
def glocke(f,d=1.6):t=q(d);return sum(np.sin(2*np.pi*f*m*t)/m**1.4*np.exp(-t*(2.4+m)) for m in(1,2,3,4.2))*np.minimum(1,t/.006)
def boom(f=44,d=2.6):t=q(d);return np.tanh((np.sin(2*np.pi*np.cumsum(f*(1+1.8*np.exp(-t*20)))/SR)*np.exp(-t*2.2)+flt(rg.standard_normal(len(t)),1100)*np.exp(-t*14)*.7)*1.5)
def vorbei(d,m,f0=230,pan=1):   # Vorbeiflug mit Tonhoehenfall
    t=q(d)-m;f=f0*(1-.28*np.tanh(t*4));p=2*np.pi*np.cumsum(f)/SR;e=1/(1+(t*3.2)**2);x=sum(np.sin(p*k*(1+.004*j)+j)/k**.8 for k in(1,2,3,4,6) for j in(0,1))/6+flt(rg.standard_normal(len(t)),[400,5000],'band')*.9;w=np.tanh(t*3)*pan*.7;return np.stack([x*e*(1-w),x*e*(1+w)])*np.minimum(1,np.minimum(q(d)/.2,(d-q(d))/.3))
put(whoosh(2.4,200,3800),.0,.30,0,.3);put(glocke(784,2),.10,.05,0,1);put(boom(50,1.4),2.2,.16,0,.4)
for i,f in enumerate((1046.5,1318.5,1568,2093)):put(glocke(f,.7),3.3+i*.13,.04,0,.6)
put(whoosh(.75,500,7000),C[1]-.72,.30);put(boom(48,1.8),C[1],.34,0,.3);put(vorbei(1.4,.35,420,1),C[1]-.05,.30,0,.3)
wi=flt(rg.standard_normal((2,N)),[250,2600],'band')*(ss(C[1],C[1]+.8,T)*(1-ss(C[3],C[3]+1.2,T)))*(.75+.25*np.sin(T*2.3))*.050;fx+=wi
for j,t in enumerate(np.linspace(C[2]-1.5,C[3]-.3,16)):put(vorbei(.9,.4,rg.uniform(380,820),(-1)**j),t,.07+.05*j/16,0,.3)
for _ in range(60):t=C[2]+4*rg.random();put(glocke(rg.choice([1046.5,1174.7,1318.5,1568,1760,2093]),.6),t,.010,rg.uniform(-.8,.8),1)
n=int(2.25*SR);u=np.arange(n)/n;rs=flt(rg.standard_normal((2,n)),[300,6000],'band')*u**2.4*.5+np.sin(2*np.pi*np.cumsum(180*2**(2.3*u**1.6))/SR)*u**2*.16*(.6+.4*np.sin(2*np.pi*np.cumsum(5+22*u**2)/SR));put(rs,C[4]-.16-2.25,.42)
put(boom(38,3.4),C[4],.50,0,.6);put(whoosh(1.1)[:,::-1],C[4]+.02,.42);put(glocke(523.25,3)+glocke(784,3)+glocke(1046.5,3),C[4]+.95,.05,0,1)
put(vorbei(3.2,1.55,150,.5),C[4]+1.45,.62,0,.35)
put(whoosh(.8),C[5]-.72,.24);put(boom(50,1.4),C[5]+.55,.20,0,.3)
put(glocke(1568,.5),C[5]+1.15,.05,0,.3);put(whoosh(.5),C[5]+1.35,.10)
for i,f in enumerate((1046.5,1174.7,1318.5,1568,1760)):put(glocke(f,.9),C[5]+1.9+.2*i,.03,0,.5)
put(whoosh(.55),C[5]+3.1,.10)
put(whoosh(1.0),C[6]-.9,.20);put(glocke(523.25,3)+glocke(784,3),C[6]+.1,.05,0,1)
for _ in range(50):put(glocke(rg.choice([1046.5,1174.7,1568,1760,2093]),.8),C[6]+6*rg.random(),.007,rg.uniform(-.8,.8),1)
put(glocke(1046.5,2),C[6]+3.75,.05,0,1);put(whoosh(1.2,500,6500),C[7]-1.1,.30)
rot=.9*ss(C[4]+1.2,C[4]+2,T)*(1-ss(C[5]-.4,C[5],T))+.45*ss(C[6],C[6]+.8,T)*(1-ss(C[7]-.6,C[7],T));p_=2*np.pi*np.cumsum(190*(1+.018*np.sin(2*np.pi*.37*T)))/SR
fx+=flt(np.array([sum(np.sin(p_*k*(1+.0035*j)+j*2+c)/k**.8 for k in(1,2,3,4,6) for j in(0,1,2))/8+.5*flt(rg.standard_normal(N),[900,6500],'band') for c in(0,1)]),200,'high')*rot*.022
Y=librosa.load('w.mp3',sr=SR,mono=False)[0];mu=np.zeros((2,N))
def seg(aus,t0,d,fi,fo,g=1):
    i=int(t0*SR);y=Y[:,int(aus*SR):int((aus+d)*SR)].copy();n=min(y.shape[1],N-i);y=y[:,:n];k=np.arange(n)/SR;mu[:,i:i+n]+=y*np.minimum(1,np.minimum(k/fi,np.maximum(n/SR-k,0)/fo))*g
seg(37.30,0,C[4]-4*B+.03,.05,.05);seg(82.46-4*B,C[4]-4*B,4*B-.10,.02,.05,.55);seg(82.46,C[4],C[7]-C[4]+.1,.004,.25,1.12);seg(128.18,C[7]-.02,D-C[7]+.02,.06,.5,1.25)
mu*=.12/np.sqrt((mu**2).mean());x=np.tanh((mu+fx)*(1-ss(D-1.2,D-.02,T)));sf.write('/tmp/k.wav',x.T*.8,SR)
lu=lambda f:float([l for l in subprocess.run(f'ffmpeg -hide_banner -i {f} -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr.split('Summary')[1].splitlines() if 'I:' in l][0].split()[1])
subprocess.run(f'ffmpeg -v error -y -i /tmp/k.wav -af "volume={-20-lu("/tmp/k.wav")}dB,alimiter=limit=0.84:level=false" -ar 48000 ton2.wav',shell=True,check=True);print(D,lu('ton2.wav'))
