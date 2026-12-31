# Ton: Suno „Hoverpoint 2027 A Cockpit lang“ ab Takt 46, Einsatz (Takt 48) genau bei T0; dazu leise Geräusche
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt
SR=48000;BAR=1.96721;T0=4*BAR;DROP=94.545;FILM=1180/30;D=FILM+6
src=sys.argv[1]
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
# Takte 44–63 am Stück (Einsatz = Takt 48), Schlussbild springt auf den Einsatz in Takt 72
q=lambda k:int((DROP+(k-48)*BAR)*SR);n=int(D*SR);m=q(64)-q(44);y=np.zeros((n,2));y[:m]=x[q(44):q(44)+m];h=240
z=x[q(72)-h:q(72)+n-m].copy();r=np.linspace(0,1,2*h)[:,None];z[:2*h]*=r;y[m-h:m]*=1-r[:h];y[m-h:]+=z[:n-m+h];t=np.arange(n)/SR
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
put(fx,whoosh(1.1),T0-.55,.5);put(fx,drone(1.5),T0-.35,.22,.2)
def ping(f,d=.5):u=np.arange(int(d*SR))/SR;return (np.sin(2*np.pi*f*u)+.35*np.sin(4*np.pi*f*u))*np.exp(-u*11)
for c in(13.45,15.06,34.0):put(fx,ping(1175),c,.15);put(fx,ping(1568),c+.12,.15)
# Wärmebild an: kurzes Umschalten, dann Fund
put(fx,ping(880,.25),10.32,.08);put(fx,ping(1320),11.98,.12)
# Schritte durchs Gras
for k in range(7):
  a=24.62+k/1.75;m_=int(.42*SR);u=np.arange(m_)/SR;z=sosfilt(butter(2,[1400,7500],'band',fs=SR,output='sos'),rng.standard_normal(m_))*np.exp(-((u-.15)/.085)**2)*(.6+.4*rng.random());put(fx,z,a,.20,.18*(-1)**k)
# Holzkiste setzt auf
def holz():
  u=np.arange(int(.5*SR))/SR;return .9*np.sin(2*np.pi*(92*u+10*np.exp(-u*30)))*np.exp(-u*16)+sum(g*np.sin(2*np.pi*f*u+f)*np.exp(-u*d) for f,g,d in((310,.35,38),(545,.28,46),(910,.18,60)))+.30*rng.standard_normal(len(u))*np.exp(-u*75)
put(fx,holz(),32.38,.42);put(fx,holz()*.5,32.47,.22,.2)
m_=int(.9*SR);u=np.arange(m_)/SR;put(fx,sosfilt(butter(2,[1200,6000],'band',fs=SR,output='sos'),rng.standard_normal(m_))*np.exp(-((u-.45)/.2)**2),31.95,.10)
for a in(17.0,20.6,28.0,35.1):put(fx,whoosh(.9),a,.13)
put(fx,sosfilt(butter(2,[45,240],'band',fs=SR,output='sos'),rng.standard_normal(4*SR))*np.interp(np.arange(4*SR)/SR,[0,.8,3,4],[0,1,1,0]),35.3,.12,-.3)
# Traktor im Leerlauf, fern
m=int((T0+.3)*SR);u=np.arange(m)/SR;mo=sosfilt(butter(2,[45,260],'band',fs=SR,output='sos'),rng.standard_normal(m))*(.55+.45*np.sin(2*np.pi*13*u))*np.interp(u,[0,.6,T0-.3,T0+.3],[0,1,1,0]);put(fx,mo,0,.28,.35)
for a,g in((FILM+.05,.22),(FILM+.9,.16)):put(fx,whoosh(.8,500,4200),a,g)
y=y+fx;fo=int(1.4*SR);y[-fo:]*=np.linspace(1,0,fo)[:,None]**1.5;y[:480]*=np.linspace(0,1,480)[:,None]
y/=max(1,np.abs(y).max()*1.05);subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-20:TP=-1.5:LRA=9','-ar','48000','out/kitz3d.wav'],input=y.astype(np.float32).tobytes(),check=True);print('Dauer',n/SR)
