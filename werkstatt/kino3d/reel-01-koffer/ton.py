# Ton „Der Koffer“: python3 ton.py [Musik.mp3 Start_s]. Ohne Musik entsteht nur die Geräuschspur. Ziel -20 LUFS mit Musik.
import numpy as np,soundfile as sf,subprocess,sys
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;rg=np.random.default_rng(5);B=60/116.2;V=695/24;D=V+6;N=int(D*SR);T=np.arange(N)/SR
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
C=[b*B for b in(0,8,18,30,38,48,56)];an=lambda a,b,f=.06:ss(a-f,a+f,T)*(1-ss(b-f,b+f,T))
halle=an(-1,C[2])+an(C[4],C[5])
fx+=bett(150,900,halle*(.8+.2*np.sin(T*.7)))*.035                                   # Hallenrauschen
bd=an(-1,C[1],.10);fx+=(bett(45,190,bd)*1.0+bett(700,2200,bd)*.10*(1+np.sin(2*np.pi*13*T)))*.16   # Band laeuft, stoppt am Schnitt
for i in range(9):put(klack(150),.1+i*.46,.10,rg.uniform(-.4,.4),.2)
for i in range(3):t=q(.16);put(np.sin(2*np.pi*880*t)*np.minimum(1,t/.01)*np.exp(-t*9),.5+i*1.1,.045,.3,.5)          # Warnton Akku
put(whoosh(.9),C[1]-.9,.20);put(boom(44),C[1],.50,0,.3);put(klack(90,.3,18),C[1],.35)
a,d=C[1],C[2]-C[1];fl=a+.84*d;e=an(a+.25,fl-.1,.25);f=220+260*np.sin(np.pi*np.clip((T-a)/(fl-a),0,1));ph=2*np.pi*np.cumsum(f)/SR
fx+=np.array([np.sin(ph)+.5*np.sin(ph*1.503+1),np.sin(ph*1.004)+.5*np.sin(ph*1.497)])*e*.030*(.8+.2*np.sin(2*np.pi*5*T))     # Schweben
put(whoosh(1.0),fl-1.15,.10);put(flt(rg.standard_normal(int(.35*SR)),700)*np.exp(-q(.35)*14)*3,fl-.02,.38,.2,.1);put(boom(60,.8),fl,.28,.2)
n=int(.42*SR);put(flt(rg.standard_normal(n),[2200,8000],'band')*(1+.9*np.sign(np.sin(2*np.pi*np.cumsum(np.linspace(55,95,n))/SR)))*np.sin(np.pi*np.arange(n)/n),a+.865*d,.11,.25)      # Reissverschluss
put(boom(34,2.4),C[2],.40,0,.4);s3=(C[3]-C[2])/6
for i,fr in enumerate((523.25,392.0,196.0)):t0=C[2]+(.45+i*1.1)*s3;put(klack(240,.2,30),t0,.40,(i-1)*.5,.4);put(glocke(fr) if i<2 else glocke(196)+glocke(207.65),t0+.02,.11,(i-1)*.5,.7)
fx+=bett(50,140,an(C[2],C[3]))*.05
a,b=C[3],C[4];put(whoosh(.5),C[3]-.5,.14);kn=np.repeat(rg.uniform(.2,1,N//900+1),900)[:N];fx+=bett(1200,7500,an(a+.12,a+.88*(b-a),.05)*kn)*.045      # Klebeband
put(klack(700,.14,38),a+.92*(b-a),.32,0,.2)
a=C[4];put(whoosh(.7),a-.45,.16);put(klack(260,.2,26),a+.62,.34,.1,.2);put(glocke(1046.5,.7),a+1.0,.05,.1,.5);put(glocke(1568,.7),a+1.12,.045,.1,.5)
put(whoosh(.8),C[5]-.8,.14);k=an(C[5],V,.12);fx+=(bett(60,420,k)*1.2+bett(500,1800,k)*.18)*.10;put(glocke(880,1.6)+0,C[5]+.35,.04,-.2,.8);put(glocke(698.5,1.8),C[5]+.75,.04,-.2,.8)
put(whoosh(1.0),V-.8,.16);put(boom(42,2.6),V+.1,.42,0,.4)
mu=np.zeros((2,N))
if len(sys.argv)>2:
    import librosa
    x=librosa.load(sys.argv[1],sr=SR,mono=False,offset=float(sys.argv[2]),duration=D)[0];n=min(N,x.shape[1]);mu[:,:n]=x[:,:n];mu*=.12/np.sqrt((mu**2).mean())*np.minimum(1,T/.02)
x=np.tanh((mu+fx*.9)*(1-ss(D-1.3,D-.02,T))*1.05);sf.write('/tmp/k.wav',x.T*.8,SR)
L=lambda f:float([l for l in subprocess.run(f'ffmpeg -hide_banner -i {f} -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr.split('Summary')[1].splitlines() if 'I:' in l][0].split()[1])
z=-20 if len(sys.argv)>2 else -24
subprocess.run(f'ffmpeg -v error -y -i /tmp/k.wav -af "volume={z-L("/tmp/k.wav")}dB,alimiter=limit=0.84:level=false" -ar 48000 ton.wav',shell=True,check=True);print(round(D,2),'s',L('ton.wav'),'LUFS')
