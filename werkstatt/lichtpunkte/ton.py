import numpy as np,soundfile as sf,subprocess,librosa
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;rg=np.random.default_rng(5);B=60/116.2;C=[b*B for b in(0,8,15,22,32,44,54,66)];V=round(C[7]*24)/24;D=V+6-.25;N=int(D*SR);T=np.arange(N)/SR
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
put(glocke(784,2),.12,.06,0,1)
for _ in range(46):t=.6+rg.random()*1.7;put(glocke(rg.choice([1568,1760,2093,2349,2637]),.5),t,.006,(t-1.6)*.4,.9)
put(whoosh(1.0),C[1]-.75,.16)
for i,f in enumerate((1046.5,1174.7,1318.5,1568,1760)):put(glocke(f,1.1),C[1]+.95+i*B*.75,.045,-.3,.7)
put(whoosh(1.0),C[2]-.75,.14)
for u,f in zip((.10,.27,.46,.66,.86),(880,1046.5,1174.7,1318.5,1568)):put(glocke(f,1.3),C[2]+.2+2.15*u,.045,.3*np.sin(u*9),.9)
for _ in range(90):t=C[3]+4.9*rg.random()**.6;put(glocke(rg.choice([1046.5,1174.7,1318.5,1568,1760,2093]),.7),t,.008,rg.uniform(-.8,.8),1)
put(whoosh(2.0,400,5000),C[4]-.9,.24,0,.3);put(glocke(523.25,2.4)+glocke(784,2.4),C[4]+1.25,.05,0,1)
put(whoosh(.9),C[5]-.7,.13)
put(glocke(1568,.8),C[5]+.9,.03,0,.4)
for i,f in enumerate((1046.5,1174.7,1318.5,1568)):put(glocke(f,.9),C[5]+1.55+.33*i,.03,0,.5)
put(whoosh(1.0),C[6]-.75,.14);put(glocke(1046.5,2.2),C[6]+2.7,.045,.5,1);put(glocke(1568,2.2),C[6]+4.5,.05,0,1);put(whoosh(1.1,500,6000),C[7]-1.0,.24)
rot=ss(C[4]+1,C[4]+2.2,T)*(1-ss(C[5]-.5,C[5],T))+.7*ss(C[6],C[6]+1,T)*(1-ss(C[7]-.6,C[7],T));ph=2*np.pi*np.cumsum(190*(1+.018*np.sin(2*np.pi*.37*T)))/SR
fx+=flt(np.array([sum(np.sin(ph*k*(1+.0035*j)+j*2+c)/k**.8 for k in(1,2,3,4,6) for j in(0,1,2))/8+.5*flt(rg.standard_normal(N),[900,6500],'band') for c in(0,1)]),200,'high')*rot*.022
Y=librosa.load('w.mp3',sr=SR,mono=False)[0];mu=np.zeros((2,N))
def seg(aus,t0,d,fi,fo,g=1):
    i=int(t0*SR);y=Y[:,int(aus*SR):int((aus+d)*SR)].copy();n=min(y.shape[1],N-i);y=y[:,:n];k=np.arange(n)/SR;mu[:,i:i+n]+=y*np.minimum(1,np.minimum(k/fi,np.maximum(n/SR-k,0)/fo))*g
seg(37.30,0,C[7]+.1,.05,.25);seg(128.18,C[7]-.02,D-C[7]+.02,.06,.5,1.25)
mu*=.12/np.sqrt((mu**2).mean());x=np.tanh((mu+fx)*(1-ss(D-1.2,D-.02,T)));sf.write('/tmp/k.wav',x.T*.8,SR)
lu=lambda f:float([l for l in subprocess.run(f'ffmpeg -hide_banner -i {f} -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr.split('Summary')[1].splitlines() if 'I:' in l][0].split()[1])
subprocess.run(f'ffmpeg -v error -y -i /tmp/k.wav -af "volume={-20-lu("/tmp/k.wav")}dB,alimiter=limit=0.84:level=false" -ar 48000 ton.wav',shell=True,check=True);print(D,lu('ton.wav'))
