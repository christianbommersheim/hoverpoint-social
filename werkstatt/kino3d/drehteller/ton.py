# Ton Teaser: python3 ton.py "Hoverpoint 2027 B Weitblick.mp3"   (Musikeinsatz 8,359 s liegt auf Schlag 8 des Films)
import numpy as np,re,subprocess,sys,os,soundfile as sf
os.chdir(os.path.dirname(os.path.abspath(__file__)));q0=open('../reel-01-koffer/ton.py').read().replace('V=695/24;D=V+6','D=30.0');i=q0.index('C=[b*B for b');exec(q0[:i])
b=lambda x:x*B;D0,D1=[6,17,29],[8.8,19.6,31.8];U0,U1=[13,25,41],[14.5,26.5,42.8];FL=[14.35,26.35];an=lambda a,c,f=.12:ss(a-f,a+f,T)*(1-ss(c-f,c+f,T))
def sturz(d):
    n=int(d*SR);u=np.arange(n)/n;x=nz(n);o=np.zeros((2,n))
    for lo,hi,a in((120,500,0),(400,1500,.25),(1200,5200,.5)):o+=flt(x,[lo,hi],'band')*np.clip((u-a)/(1-a),0,1)**2.4
    return o*np.where(u>.9,((1-u)/.1)**1.5,1)
def riser(d):t=q(d);u=t/d;return np.sin(2*np.pi*np.cumsum(70*2**(u*2.6))/SR)*u**2.5*.6
# Raumton, Lampen gehen an
fx+=bett(40,160,an(0,b(8)))*.05+bett(2500,8000,an(b(.3),b(6)))*.004
put(klack(120,.4,14),b(.3),.45,0,.7);put(boom(50,1.6),b(.3),.30,0,.6);put(klack(1900,.06,70),b(1.2),.12,.2,.5);put(whoosh(1.0,200,1800),b(3.2)-.4,.14,-.3,.4);put(glocke(196,2.2),b(2.7),.07,0,.8);put(glocke(207.65,2.2),b(3.6),.05,0,.8)
# Drohne: vier leicht verstimmte Motoren, naeher in den Welten
def drohne_():
    lvl=.10*an(b(2),b(6.6),.5)
    for n in range(3):lvl=lvl+1.0*an(b(D0[n]+1.6 if n<2 else 33),b(U0[n]+.8),.25)
    lvl=lvl+.10*an(b(43),b(48),.4);o=np.zeros((2,N))
    for i,f in enumerate((186,193,201,208)):
        ph=2*np.pi*np.cumsum(f*(1+.035*np.sin(T*1.7+i)+.02*np.sin(T*4.1+2*i)+.10*sum(np.exp(-((T-b(D0[n]+2.4))/.35)**2) for n in range(3))))/SR;s=sum(np.sin(ph*m)/m**.85 for m in range(1,9));o[i%2]+=s;o[1-i%2]+=s*.45
    return (flt(flt(o,2600),150,'high')*.010+flt(nz(N),[900,4200],'band')*.018)*lvl
fx+=drohne_()
for n in range(2):
    mi=b((D0[n]+D1[n])/2)+.02;put(sturz(1.25),mi-1.12,.62);put(riser(1.2),mi-1.2,.22);put(boom(38+4*n,2.6),mi+.05,.75,0,.45);put(flt(nz(int(.5*SR)),[300,2500],'band')*np.hanning(int(.5*SR)),mi-.2,.34)
for n in range(3):
    me=b((U0[n]+U1[n])/2);put(sturz(.75)[:,::-1],me-.10,.40);put(whoosh(.6),me-.55,.30)
for i,s in enumerate(FL):put(whoosh(.45,300,3000),b(s)-.34,.30,.4-.8*i);put(klack(95,.35,16),b(s)+.38,.5,0,.4);put(boom(56,1.),b(s)+.38,.28,0,.3)
# Welt 0: Zone summt, Flugzeug donnert vorbei
fx+=bett(90,240,an(b(8.6),b(13.2),.3))*.05;tp=5.62;g=np.exp(-((T-tp)/.75)**2);fx+=(flt(nz(N),[60,900],'band')*.55+flt(nz(N),[900,5000],'band')*.12)*g*np.array([1-.4*np.tanh((T-tp)*2),1+.4*np.tanh((T-tp)*2)])*.42
# Welt 1: Brandung und Moewen-freie Luft; Welt 2: Wind und Wasser
w1=an(b(18.6),b(25.6),.3);fx+=(bett(250,2800,w1*(.45+.55*np.sin(T*1.5-.4)**2))*.10+bett(2500,7500,w1*np.sin(T*1.5+.5)**2)*.03);w2=an(b(32.8),b(41.6),.3);fx+=bett(180,1100,w2*(.6+.4*np.sin(T*.9)))*.075
# Objektivflug: Ruck, Servo, Zoom, Blende, Sensor, Aufgehen ueber dem See
t=q(.42);put(flt(rg.standard_normal(len(t)),[700,5200],'band')*np.sin(np.pi*t/.42)**2,b(27.72),.10,-.1);put(boom(52,1.5),b(28),.75,0,.35);put(klack(320,.22,26),b(28),.5,0,.3)
put(sturz(b(2.0)),b(28.05),.60);put(riser(b(2.)),b(28.0),.26);put(klack(2100,.10,55),b(30),.35,0,.5);put(glocke(1318.5,1.1),b(30),.05,.2,.9)
u=an(b(30),b(33),.08);fx+=bett(70,260,u)*.10+np.array([np.sin(2*np.pi*96*T),np.sin(2*np.pi*97.3*T)])*u*.045
for i in range(9):put(klack(1500+i*160,.05,95),b(30.75)+i*.021,.16,(-1)**i*.4,.4)
for i in range(14):put(np.sin(2*np.pi*rg.choice([1568,2093,2637,3136])*q(.05))*np.hanning(len(q(.05))),b(31.5)+i*.055,.030,rg.uniform(-.8,.8),.6)
put(sturz(.8),b(33)-.78,.55);put(boom(42,3.),b(33),.85,0,.5)
# App
for i,fq in enumerate((784,1174.7)):put(glocke(fq,1.),b(43.6)+i*.13,.10,.35,.6)
put(whoosh(1.0),24.95-.95,.30);put(boom(40,3.2),25.15,.85,0,.5);put(glocke(392,2.6),25.2,.06,0,.9)
import librosa
off=8.359-b(8)
x=librosa.load(sys.argv[1],sr=SR,mono=False,offset=off,duration=D)[0];n=min(N,x.shape[1]);mu=np.zeros((2,N));mu[:,:n]=x[:,:n];mu*=.125/np.sqrt((mu**2).mean());du=1-.34*sum(np.exp(-((T-b((D0[n]+D1[n])/2)+.12)/.16)**2) for n in range(2));mu*=np.minimum(1,T/.05)*du*(1-.45*np.exp(-((T-b(28)+.10)/.12)**2))*(1-.55*ss(27.4,29.8,T))
np.save('/tmp/fx.npy',fx.astype('f4'))
x=np.tanh((mu+fx*.95)*1.05)*(1-ss(28.9,29.97,T));sf.write('/tmp/k.wav',x.T*.8,SR)
L=lambda f:float([l for l in subprocess.run(f'ffmpeg -hide_banner -i {f} -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr.split('Summary')[1].splitlines() if 'I:' in l][0].split()[1])
subprocess.run(f'ffmpeg -v error -y -i /tmp/k.wav -af "volume={-16-L("/tmp/k.wav")}dB,alimiter=limit=0.84:level=false" -ar 48000 /home/claude/teaser.wav',shell=True,check=True);print(D,'s',L('/home/claude/teaser.wav'),'LUFS','Effekte/Musik RMS',np.sqrt((fx**2).mean())/np.sqrt((mu**2).mean()))
