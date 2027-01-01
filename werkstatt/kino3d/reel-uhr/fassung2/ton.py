# Ton: Naturgeraeusche, Drohne, Vibration, Hubschrauber, Musik ab der Vibration, End-Screen-Ton
import numpy as np,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=48000;D=84.5;n=int(SR*D);t=np.arange(n)/SR;R=np.random.default_rng(7);M='/mnt/user-data/uploads/14ed1bfd-Hoverpoint_2027_C_Spannung.mp3'
def lad(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).astype('f8')
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x,axis=0)
def lp(x,a,o=2):return sosfilt(butter(o,a,fs=SR,output='sos'),x,axis=0)
def kurve(P):return np.interp(t,[p[0] for p in P],[p[1] for p in P])
def pan(x,p):return np.c_[x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)]
out=np.zeros((n,2))
# Wind in der Wiese
w=np.c_[bp(R.standard_normal(n),180,1400,1),bp(R.standard_normal(n),180,1400,1)];boe=.6+.4*np.interp(t,np.arange(0,D+2,1.7),R.random(len(np.arange(0,D+2,1.7))))[:n];out+=w*boe[:,None]*.058*kurve([(0,.6),(1,1),(51,1),(53,1.25),(57,1),(78,.8),(78.8,0),(90,0)])[:,None]
# Grillen
for f0,ph,p in((4200,0,-.6),(4650,.21,.5),(3900,.4,.1)):
    puls=(np.sin(2*np.pi*27*t)>0)*((t*1.25+ph)%1<.42);out+=pan(np.sin(2*np.pi*f0*t)*lp(puls.astype(float),90),p)*.0125*kurve([(0,0),(3,1),(46,1),(51,.3),(53,.1),(58,.6),(63,1),(78,.8),(78.8,0),(90,0)])[:,None]
# Abendvoegel
def ruf(ab,p,l=1.,s=1):
    q=np.random.default_rng(s)
    for i in range(q.integers(3,6)):
        d=q.uniform(.07,.16);m=int(d*SR);a=int((ab+i*q.uniform(.17,.26))*SR);f=np.linspace(q.uniform(2600,3600),q.uniform(2300,4200),m)+q.uniform(60,220)*np.sin(2*np.pi*q.uniform(18,34)*np.arange(m)/SR);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.hanning(m)*.042*l
        if a+m<n:out[a:a+m]+=pan(x,p)
for i,(a,p,l) in enumerate(((1.4,.6,.8),(5.1,-.5,1),(8.9,.3,.9),(12.4,-.7,1),(26.3,.5,.8),(30.4,-.2,.9),(36.2,.7,.7),(58.4,-.5,.8),(63.3,.4,.8),(69.6,-.3,.8),(75.1,.5,.8))):ruf(a,p,l,i+3)
# Drohne: vier leicht verstimmte Propeller
def drohne(P,Pp,h=1.):
    x=np.zeros(n)
    for f in(171,176,183,189):
        ph=2*np.pi*np.cumsum(f*h*(1+.006*np.sin(2*np.pi*.7*t+f))+kurve(Pp))/SR
        for k,g in((1,.5),(2,1),(3,.7),(4,.5),(6,.35),(8,.22),(11,.12)):x+=np.sin(ph*k+f)*g
    x+=bp(R.standard_normal(n),1500,6000,1)*2.2
    return x*kurve(P)*.0075
out+=pan(drohne([(0,.5),(.25,3.2),(.7,2.2),(1.6,.8),(3,.35),(3.02,1.5),(6.4,1.5),(6.5,.30),(10.5,.17),(19,.12),(24.9,.10),(25,0),(37.4,0),(37.5,1.2),(38.3,1.9),(39.5,1.5),(41.4,1.0),(41.5,.30),(46.4,.24),(49.5,.10),(51.4,0),(59.95,0),(60,1.4),(61.8,1.8),(62.3,1.1),(62.5,.25),(63.6,0),(90,0)],[(0,14),(.4,14),(.8,-12),(3,-12),(3.02,0),(37.4,0),(37.5,-30),(38.3,12),(41.5,0),(60,-10),(62.3,-10),(63.5,-90),(90,-90)]),0)
# Vibration der Uhr: 600 ms, Pause 200, 600 ms (Muster der App)
v=np.zeros(n)
for a in(16.0,16.8,45.0,45.8):
    m=(t>=a)&(t<a+.6);h=np.clip((t-a)/.03,0,1)*np.clip((a+.6-t)/.03,0,1);v+=m*h*(np.sign(np.sin(2*np.pi*155*t))*.5+np.sin(2*np.pi*310*t)*.4+np.sin(2*np.pi*77*t)*.5)
out+=pan(bp(v,70,1800,1),-.35)*.17
# Hubschrauber: Blattschlag, Turbine, Naehe steuert Helligkeit
nah=kurve([(0,0),(47.5,0),(49.3,.08),(50.4,.20),(51.45,.45),(51.5,.62),(53.6,1),(55.45,.72),(55.55,.34),(57.5,.12),(60,.03),(62,0),(90,0)]);dop=kurve([(0,1.03),(52.6,1.03),(54.8,.955),(90,.955)]);ph=np.cumsum(13.2*dop)/SR
sl=np.exp(-((ph%1))*9)*np.clip((ph%1)/.02,0,1);ba=sl*(np.sin(2*np.pi*np.cumsum(62*dop)/SR)+.7*np.sin(2*np.pi*np.cumsum(38*dop)/SR));kl=sl*bp(R.standard_normal(n),300,2600,1)*2.4;tu=np.sin(2*np.pi*np.cumsum(1180*dop)/SR)*.10+np.sin(2*np.pi*np.cumsum(2370*dop)/SR)*.05;ro=bp(R.standard_normal(n),90,700,1)*.8
hx=ba*nah**.8*1.15+kl*nah**1.5+tu*nah**2+ro*nah**1.4*.55;out+=pan(hx,kurve([(0,0),(90,0)]))*.15 if False else np.c_[hx*np.cos((kurve([(0,0),(51.4,.05),(51.5,-.6),(53.6,0),(55.5,.7),(90,.5)])+1)*np.pi/4),hx*np.sin((kurve([(0,0),(51.4,.05),(51.5,-.6),(53.6,0),(55.5,.7),(90,.5)])+1)*np.pi/4)]*.34
# Antippen: leiser Finger auf Glas, kurzes Haptik-Signal; Ruecksprung: gezogener Luftzug
for a in(28.7,33.0,64.5):
    i=int(a*SR);m=int(.09*SR);x=np.random.default_rng(int(a)).standard_normal(m)*np.exp(-np.arange(m)/SR*130);out[i:i+m]+=pan(lp(x,1800)*.10,-.1);h=np.arange(int(.035*SR))/SR;j=i+int(.03*SR);out[j:j+len(h)]+=pan(np.sin(2*np.pi*165*h)*np.hanning(len(h))*.07,-.2)
z=np.clip((t-24.1)/.9,0,1)**3*(t<25.02);out+=pan(bp(R.standard_normal(n),350,3800,1)*z,0)*.16
for a0,a1,g in((19.05,20.25,.07),(41.5,42.3,.03),(67.5,68.6,.03)):
    z=np.where((t>a0)&(t<a1),np.sin(np.pi*np.clip((t-a0)/(a1-a0),0,1))**2,0);out+=pan(bp(R.standard_normal(n),250,1600,1)*z,0)*g
# Musik: Einsatz bei 6,36 s faellt auf die Vibration, Schlag bei 64,57 s auf das Schlussbild
mu=lad(M);V=13.94;a=int(V*SR);x=np.zeros((n,2));m=min(len(mu),n-a);x[a:a+m]=mu[:m];x*=kurve([(0,0),(V,.0),(V+1.5,.28),(19.9,.34),(20.25,.85),(48,.80),(50.4,.62),(51.5,.50),(53,.38),(55,.45),(57,.78),(78.2,.9),(82.4,.85),(83.5,0),(90,0)])[:,None];out+=x*.62
en=lad('ende.mp4');a=int(78.5*SR);m=min(len(en),n-a);out[a:a+m]+=en[:m]*.30
out=sosfiltfilt(butter(2,32,'high',fs=SR,output='sos'),out,axis=0);out*=np.minimum(1,np.minimum(t/.12,(D-t)/.25))[:,None]
out=np.tanh(out*1.15)/1.15;np.clip(out,-1,1).astype('f4').tofile('/tmp/t.raw');subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i /tmp/t.raw ton_roh.wav',shell=True,check=True)
