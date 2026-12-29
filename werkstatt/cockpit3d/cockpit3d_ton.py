# Ton: Suno „Hoverpoint 2027 A Cockpit lang“ ab Takt 46, Einsatz (Takt 48) genau bei T0; dazu leise Geräusche
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt
SR=48000;BAR=1.9721;T0=2*BAR;DROP=94.545;D=590/30+6   # Film + Schlussbild
src=sys.argv[1]
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
k=int(DROP*SR)  # gemessen: 122,0 BPM, erster Schlag des Einsatzes
s=k-int(T0*SR);y=x[s:s+int(D*SR)].copy();n=len(y);t=np.arange(n)/SR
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
fx=np.zeros_like(y);b=lambda q:T0+q*BAR
put(fx,whoosh(1.1),T0-.55,.5);put(fx,drone(1.5),T0-.35,.22,.2)
for q,d,g in((1.35,1.0,.22),(2.95,.9,.25),(4.35,.9,.25),(5.6,1.0,.25),(6.6,1.2,.2)):put(fx,whoosh(d),b(q),g)
def ping(f,d=.5):u=np.arange(int(d*SR))/SR;return (np.sin(2*np.pi*f*u)+.35*np.sin(4*np.pi*f*u))*np.exp(-u*11)
put(fx,ping(1175),b(4)+1.15,.16);put(fx,ping(1568),b(4)+1.27,.16);put(fx,ping(2093,.25),b(5)+.55,.07)
for i in range(6):put(fx,whoosh(.42,900,5000),b(5.65)+i*.62,.08)
y=y+fx;fo=int(1.4*SR);y[-fo:]*=np.linspace(1,0,fo)[:,None]**1.5;y[:480]*=np.linspace(0,1,480)[:,None]
y/=max(1,np.abs(y).max()*1.05);subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-20:TP=-1.5:LRA=9','-ar','48000','out/cockpit3d.wav'],input=y.astype(np.float32).tobytes(),check=True);print('Dauer',n/SR)
