# Ton: Suno „Hoverpoint 2027 C Spannung“ ab 18,51 s; Stille vor dem Abriss, Schlag bei T0; Sprung um 3 Takte (52,81 -> 60,01)
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt
SR=48000;T0=7.0;TC=18.4;TR=19.7;FILM=975/24;D=FILM+6
src=sys.argv[1]
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
n=int(D*SR);A=18.51;C1,C2=52.80,60.00;h=int(.012*SR);y=np.zeros((n,2));m=int((C1-A)*SR);a0=int(A*SR);y[:m]=x[a0:a0+m];c2=int(C2*SR);z=x[c2-h:].copy();r=np.linspace(0,1,2*h)[:,None];z[:2*h]*=r;y[m-h:m]*=1-r[:h];l=min(len(z),n-m+h);y[m-h:m-h+l]+=z[:l];t=np.arange(n)/SR
rng=np.random.default_rng(3)
def put(buf,z,at,g,pan=0):
  i=int(at*SR);z=z[:max(0,n-i)];buf[i:i+len(z),0]+=z*g*(1-max(0,pan));buf[i:i+len(z),1]+=z*g*(1+min(0,pan))
def whoosh(d,f0=400,f1=3500):
  m=int(d*SR);z=rng.standard_normal(m);o=np.zeros(m);B=1024
  for i in range(0,m,B):
    q=np.sin(np.pi*i/m);f=f0+(f1-f0)*q;o[i:i+B]=sosfilt(butter(2,[f*.6,min(f*1.6,20000)],'band',fs=SR,output='sos'),np.r_[z[max(0,i-2000):i],z[i:i+B]])[-len(z[i:i+B]):]
  return o*np.sin(np.pi*np.arange(m)/m)**2
def drone(d):
  m=int(d*SR);u=np.arange(m)/SR;p=np.interp(u,[0,d*.42,d*.6,d],[1.12,1.08,.86,.8]);ph=np.cumsum(p)/SR*2*np.pi;z=sum(np.sin(ph*f*(1+.004*j))/(j+1) for j,f in enumerate((182,187,364,551,735,1100)));env=np.interp(u,[0,d*.45,d*.55,d],[0,1,1,0])**2;return z*env*.3
fx=np.zeros_like(y)
def ping(f,d=.5):u=np.arange(int(d*SR))/SR;return (np.sin(2*np.pi*f*u)+.35*np.sin(4*np.pi*f*u))*np.exp(-u*11)
def hum(d,k=1.0):
  m=int(d*SR);u=np.arange(m)/SR;w=1+.012*np.sin(2*np.pi*.7*u)+.006*np.sin(2*np.pi*3.1*u);ph=np.cumsum(k*w)/SR*2*np.pi;z=sum(np.sin(ph*f)/(j+1) for j,f in enumerate((186,191,371,558,744,1116)));return z*np.minimum(1,np.minimum(u/.4,(d-u)/.25))*.3
put(fx,hum(7.2),0,.10,.3)
nz=lambda d:rng.standard_normal(int(d*SR))*(np.repeat(rng.random(int(d*60)+2)>.35,SR//60)[:int(d*SR)])
put(fx,nz(.55)*.35,T0-.12,.30)
for i in range(4):put(fx,ping(740,.22),T0+.55+i*.62,.13)
put(fx,hum(TC-10.4,1.04),10.4,.12,.2)
put(fx,nz(.10),TC,.5);u=np.arange(int(.5*SR))/SR;put(fx,np.sin(2*np.pi*(58*u+16*np.exp(-u*20)))*np.exp(-u*9),TC,.8)
for i in range(9):put(fx,sosfilt(butter(2,[900,5200],'band',fs=SR,output='sos'),rng.standard_normal(int(.09*SR)))*np.exp(-np.arange(int(.09*SR))/SR*45),TC+.05+.1*i+rng.random()*.05,.55*(1-i/11),rng.uniform(-.4,.5))
u=np.arange(int(1.9*SR))/SR;f=np.interp(u,[0,.3,1.5,1.9],[300,1500,2600,500]);put(fx,np.sin(np.cumsum(f)/SR*2*np.pi)*(.5+.5*np.sign(np.sin(2*np.pi*26*u)))*np.interp(u,[0,.08,1.7,1.9],[0,1,1,0]),TR,.07);put(fx,whoosh(2.0,300,2600),TR,.35)
put(fx,ping(1175),26.3,.16);put(fx,ping(1568),26.42,.16)
put(fx,hum(8.9,1.02),29.0,.10)
for i in range(3):put(fx,ping(740,.22),30.95+i*.5,.10)
put(fx,whoosh(1.3),21.6,.2);put(fx,whoosh(1.2),28.6,.25);put(fx,whoosh(2.2,300,1400),33.4,.18)
for a,g in((FILM+.05,.22),(FILM+.9,.16)):put(fx,whoosh(.8,500,4200),a,g)
y=y+fx;fo=int(1.4*SR);y[-fo:]*=np.linspace(1,0,fo)[:,None]**1.5;y[:480]*=np.linspace(0,1,480)[:,None]
y/=max(1,np.abs(y).max()*1.05);subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-20:TP=-1.5:LRA=9','-ar','48000','out/signal3d.wav'],input=y.astype(np.float32).tobytes(),check=True);print('Dauer',n/SR)
