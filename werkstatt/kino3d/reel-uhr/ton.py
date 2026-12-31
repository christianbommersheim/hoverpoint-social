# Ton: Naturgeraeusche, Drohne, Vibration, Hubschrauber, Musik ab der Vibration, End-Screen-Ton
import numpy as np,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt
SR=48000;D=90.0;n=int(SR*D);t=np.arange(n)/SR;R=np.random.default_rng(7);M='/mnt/user-data/uploads/14ed1bfd-Hoverpoint_2027_C_Spannung.mp3'
def lad(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).astype('f8')
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x,axis=0)
def lp(x,a,o=2):return sosfilt(butter(o,a,fs=SR,output='sos'),x,axis=0)
def kurve(P):return np.interp(t,[p[0] for p in P],[p[1] for p in P])
def pan(x,p):return np.c_[x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)]
out=np.zeros((n,2))
# Wind in der Wiese
w=np.c_[bp(R.standard_normal(n),180,1400,1),bp(R.standard_normal(n),180,1400,1)];boe=.6+.4*np.interp(t,np.arange(0,D+2,1.7),R.random(len(np.arange(0,D+2,1.7))))[:n];out+=w*boe[:,None]*.058*kurve([(0,.6),(1,1),(46,1),(62,1.2),(74,1),(83.5,.8),(84.3,0),(90,0)])[:,None]
# Grillen
for f0,ph,p in((4200,0,-.6),(4650,.21,.5),(3900,.4,.1)):
    puls=(np.sin(2*np.pi*27*t)>0)*((t*1.25+ph)%1<.42);out+=pan(np.sin(2*np.pi*f0*t)*lp(puls.astype(float),90),p)*.0125*kurve([(0,0),(3,1),(24,1),(57,.5),(62,.1),(72,.5),(76,1),(83.5,.8),(84.3,0),(90,0)])[:,None]
# Abendvoegel
def ruf(ab,p,l=1.,s=1):
    q=np.random.default_rng(s)
    for i in range(q.integers(3,6)):
        d=q.uniform(.07,.16);m=int(d*SR);a=int((ab+i*q.uniform(.17,.26))*SR);f=np.linspace(q.uniform(2600,3600),q.uniform(2300,4200),m)+q.uniform(60,220)*np.sin(2*np.pi*q.uniform(18,34)*np.arange(m)/SR);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.hanning(m)*.042*l
        if a+m<n:out[a:a+m]+=pan(x,p)
for i,(a,p,l) in enumerate(((1.4,.6,.8),(5.1,-.5,1),(8.9,.3,.9),(12.6,-.7,1),(16.2,.5,.8),(19.3,-.2,1),(22.4,.7,.9),(74.9,-.5,.9),(77.6,.4,1),(81,-.2,.8))):ruf(a,p,l,i+3)
# Drohne: vier leicht verstimmte Propeller
def drohne(P,Pp,h=1.):
    x=np.zeros(n)
    for f in(171,176,183,189):
        ph=2*np.pi*np.cumsum(f*h*(1+.006*np.sin(2*np.pi*.7*t+f))+kurve(Pp))/SR
        for k,g in((1,.5),(2,1),(3,.7),(4,.5),(6,.35),(8,.22),(11,.12)):x+=np.sin(ph*k+f)*g
    x+=bp(R.standard_normal(n),1500,6000,1)*2.2
    return x*kurve(P)*.0075
out+=pan(drohne([(0,.5),(.25,3.2),(.7,2.2),(1.6,.8),(3,.35),(3.02,1.5),(7.4,1.5),(7.5,.30),(12,.17),(24,.10),(26,0),(45.9,0),(46,.9),(48.5,1.5),(50.6,1.9),(51.2,1.3),(52.6,.5),(53,0),(90,0)],[(0,14),(.4,14),(.8,-12),(3,-12),(3.02,0),(46,-10),(51,-6),(52.8,-60),(90,-60)]),0)
# Vibration der Uhr: 600 ms, Pause 200, 600 ms (Muster der App)
v=np.zeros(n)
for a in(26.0,26.8):
    m=(t>=a)&(t<a+.6);h=np.clip((t-a)/.03,0,1)*np.clip((a+.6-t)/.03,0,1);v+=m*h*(np.sign(np.sin(2*np.pi*155*t))*.5+np.sin(2*np.pi*310*t)*.4+np.sin(2*np.pi*77*t)*.5)
out+=pan(bp(v,70,1800,1),-.35)*.17
# Hubschrauber: Blattschlag, Turbine, Naehe steuert Helligkeit
nah=kurve([(0,0),(52.8,0),(55,.05),(57,.13),(61.9,.36),(62,.40),(65,.80),(66.7,1),(68.4,.80),(70,.40),(72.5,.14),(75.5,.03),(78,0),(90,0)]);dop=kurve([(0,1.03),(65.5,1.03),(68,.955),(90,.955)]);ph=np.cumsum(13.2*dop)/SR
sl=np.exp(-((ph%1))*9)*np.clip((ph%1)/.02,0,1);ba=sl*(np.sin(2*np.pi*np.cumsum(62*dop)/SR)+.7*np.sin(2*np.pi*np.cumsum(38*dop)/SR));kl=sl*bp(R.standard_normal(n),300,2600,1)*2.4;tu=np.sin(2*np.pi*np.cumsum(1180*dop)/SR)*.10+np.sin(2*np.pi*np.cumsum(2370*dop)/SR)*.05;ro=bp(R.standard_normal(n),90,700,1)*.8
hx=ba*nah**.8*1.15+kl*nah**1.5+tu*nah**2+ro*nah**1.4*.55;out+=pan(hx,kurve([(0,-.1),(62,-.75),(66.7,0),(70,.75),(75,.5),(90,.5)]))*.15 if False else np.c_[hx*np.cos((kurve([(0,-.1),(62,-.7),(66.7,0),(70,.7),(90,.5)])+1)*np.pi/4),hx*np.sin((kurve([(0,-.1),(62,-.7),(66.7,0),(70,.7),(90,.5)])+1)*np.pi/4)]*.34
# Musik: Einsatz bei 6,36 s faellt auf die Vibration, Schlag bei 64,57 s auf das Schlussbild
mu=lad(M);V=19.62;a=int(V*SR);x=np.zeros((n,2));m=min(len(mu),n-a);x[a:a+m]=mu[:m];x*=kurve([(0,0),(V,.0),(V+1.5,.28),(25.6,.34),(25.95,.85),(36,.80),(46,.85),(53,.70),(56,.55),(62,.55),(64.5,.36),(69,.40),(74,.80),(83.6,.9),(88.4,.9),(89.9,0),(90,0)])[:,None];out+=x*.62
en=lad('ende.mp4');a=84*SR;m=min(len(en),n-a);out[a:a+m]+=en[:m]*.30
out=sosfiltfilt(butter(2,32,'high',fs=SR,output='sos'),out,axis=0);out*=np.minimum(1,np.minimum(t/.12,(D-t)/.25))[:,None]
out=np.tanh(out*1.15)/1.15;np.clip(out,-1,1).astype('f4').tofile('/tmp/t.raw');subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i /tmp/t.raw ton_roh.wav',shell=True,check=True)
