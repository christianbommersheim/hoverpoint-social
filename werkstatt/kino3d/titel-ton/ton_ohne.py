# Filmton: Suno-Stücke 2027 auf Schnitt, Sprecher, Geräusche
import numpy as np,soundfile as sf,subprocess,librosa,sys,json
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
SR=48000;rg=np.random.default_rng(5);W='/home/claude/w/'
def flt(x,f,k='low',o=4):return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=-1)
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
MU={k:librosa.load(f'{W}mus/Hoverpoint 2027 {n}.mp3',sr=SR,mono=False)[0] for k,n in dict(A='A Cockpit lang',B='B Weitblick',C='C Spannung').items()}
ir=rg.standard_normal((2,int(2.6*SR)))*np.exp(-np.arange(int(2.6*SR))/SR*2.4);ir=flt(flt(ir,5200),180,'high');ir/=np.sqrt((ir**2).sum(1,keepdims=True))
def mk(k):
    V={'a':668,'b':706,'c':661,'d':713}[k]/24;D=V+6;N=int(D*SR);T=np.arange(N)/SR;mus=np.zeros((2,N));fx=np.zeros((2,N));vo=np.zeros((2,N))
    def seg(m,a,t0,d,fi=.01,fo=.05,g=1):
        i=int(t0*SR);x=MU[m][:,int(a*SR):int((a+d)*SR)].astype(float).copy();n=min(x.shape[1],N-i);x=x[:,:n];e=np.minimum(1,np.minimum(np.arange(n)/(fi*SR),(n-np.arange(n))/(fo*SR)));mus[:,i:i+n]+=x*e*g
    def put(x,t,g=1,pan=0,rev=0):
        x=np.atleast_2d(x);x=np.repeat(x,2,0) if x.shape[0]==1 else x
        if rev:x=np.concatenate([x,np.zeros((2,int(1.8*SR)))],1);x=x+rev*fftconvolve(x,ir,axes=1)[:,:x.shape[1]]
        i=int(t*SR);n=min(x.shape[1],N-i);
        if n>0:fx[0,i:i+n]+=x[0,:n]*g*(1-max(0,pan));fx[1,i:i+n]+=x[1,:n]*g*(1+min(0,pan))
    nz=lambda d:rg.standard_normal((2,int(d*SR)))
    def whoosh(d,lo=500,hi=4500):
        n=int(d*SR);u=np.arange(n)/n;x=nz(d);return (flt(x,[lo,hi],'band')*u**2.2+flt(x,[120,600],'band')*u**3*.8)*np.where(u>.94,(1-u)/.06,1)
    def boom(f=46,d=2.2):t=np.arange(int(d*SR))/SR;return np.tanh((np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.exp(-t*22)))/SR)*np.exp(-t*2.6)+flt(rg.standard_normal(len(t)),900)*np.exp(-t*16)*.6)*1.5)
    def rotor(env,f0=190):
        f=f0*(1+.018*np.sin(2*np.pi*.37*T)+.01*np.sin(2*np.pi*1.7*T))*(.35+.65*np.clip(env,0,1));ph=2*np.pi*np.cumsum(f)/SR;o=[]
        for c in(0,1):o.append(sum(np.sin(ph*q*(1+.0035*j)+j*2+c)/q**.8 for q in(1,2,3,4,6,8) for j in(0,1,2,3))/9+.5*flt(rg.standard_normal(N),[900,6500],'band')*(.8+.2*np.sin(ph)))
        return flt(np.array(o),150,'high')*env
    def wind(lo,hi,env):return flt(rg.standard_normal((2,N)),[lo,hi],'band')*env*(.6+.25*np.sin(2*np.pi*.11*T+1)+.15*np.sin(2*np.pi*.43*T))
    def say(n,t,g=1):return
    birds=lambda t0,t1,n,g:[put((lambda t,f:np.sin(2*np.pi*(f+500*np.sin(2*np.pi*rg.uniform(18,30)*t))*t)*np.sin(np.pi*t/t[-1])**2)(np.arange(int(rg.uniform(.07,.16)*SR))/SR,rg.uniform(2900,4600)),rg.uniform(t0,t1),g*rg.uniform(.4,1),rg.uniform(-.8,.8),.5) for _ in range(n)]
    live=1-ss(V-.5,V+.05,T)
    if k=='a':
        seg('B',3.0,0,D+.0,.6);birds(0,5,14,.02);fx+=wind(200,1300,(.25+.5*ss(9,16,T))*live)*.10
        fx+=rotor(ss(2.9,5.2,T)*np.interp(T,[0,5.4,7,9.4,9.47,13.5,13.55,17.6,17.64,21.7,21.72,V],[1,1,.9,.45,.8,.8,.6,.6,.28,.28,.75,.6])*live)*.10;w=T-19.80;st=ss(0,.18,w)*np.exp(-np.maximum(0,w-.4)*1.5)
        fx+=rotor(np.clip(st*(.75+.25*np.sin(2*np.pi*7.5*T)),0,1),250)*.50;fx+=flt(rg.standard_normal((2,N)),[110,1500],'band')*st*(.65+.35*np.sin(2*np.pi*5.3*T))*.75;put(whoosh(.55),19.38,.6)
        p=1.25*np.exp(-((T-19.85)/.95)**2)+.35*ss(19.2,20.0,T)*(1-ss(21.0,24.0,T));q=1+.10*np.tanh(-(T-19.85)*1.8);ph=2*np.pi*np.cumsum(82*q)/SR;pl=sum(np.sin(ph*n+n)/n**.7 for n in range(1,12))/4+.5*flt(rg.standard_normal(N),900);fx+=np.array([pl*(.6+.25*np.tanh(T-19.9)),pl*(.6-.25*np.tanh(T-19.9))])*p*.34
        put(boom(),5.38,.35);put(whoosh(1.1),4.35,.16);put(whoosh(1.4),20.4,.14);put(boom(38,2.6),19.75,.42,0,.3);[put((lambda q,f:np.sin(2*np.pi*f*q)*np.exp(-q*5)*np.minimum(1,q/.01))(np.arange(int(.9*SR))/SR,440*2**(i/12)),14.0+i*.42,.05,rg.uniform(-.4,.4),.6) for i in range(9)];put(boom(33,3.4),21.75,.45,0,.4);put(boom(40),21.72,.4);say('a1',.55);say('a2',9.95);say('a3',18.0);say('a4',24.45,1.1)
    if k=='b':
        seg('B',29.87,0,D,.8);birds(0,6.5,16,.02);fx+=wind(200,1300,(.3+.2*ss(6.9,8,T))*live)*.09;put(whoosh(2.4,300,6500),8.7,.30);put(boom(44,3),11.02,.6,0,.3)
        t=np.arange(int(3.2*SR))/SR;put(np.sin(2*np.pi*np.cumsum(180+1500*(t/3.2)**1.5)/SR)*np.exp(-t*1.3)*.5+flt(rg.standard_normal(len(t)),[700,5000],'band')*np.exp(-t*1.5)*.5,11.05,.11,0,.5);put(boom(52,1.6),11.9,.25);put(boom(39,1.8),12.4,.30);put(boom(44,1.8),12.75,.28);put(boom(36,2.2),13.1,.30);put(boom(31,3.2),13.55,.45,0,.4);put(whoosh(.8),16.6,.16,-.6);put(whoosh(.8),17.7,.16,.6)
        fx+=rotor(np.interp(T,[0,15.05,15.1,19.1,19.19,23.2,23.28,V],[0,0,.95,1,1,.95,.5,.4])*live)*.11;put(whoosh(.9),14.3,.2);put(whoosh(.8),18.45,.2);say('b1',.55);say('b2',3.5);say('b3',7.55);say('b4',9.98,1.1);say('b5',24.3,1.1)
    if k=='c':
        seg('A',39.49,0,D,.5);tt=np.arange(int(.35*SR))/SR;put(np.sin(2*np.pi*1180*tt)*np.exp(-tt*26)+.5*np.sin(2*np.pi*1770*tt)*np.exp(-tt*34),.96,.30,0,.8);put(boom(48,1.8),1.0,.4);put(whoosh(1.0,300,5000),.98,.2);put(boom(42,2.6),1.967,.62,0,.3)
        def klack(t,g,f):n=int(.10*SR);q=np.arange(n)/SR;put(flt(rg.standard_normal(n),f*2.2)*np.exp(-q*70)+np.sin(2*np.pi*f*q)*np.exp(-q*45)*.7,t,g,rg.uniform(-.8,.8),.18)
        for i in range(70):klack(2.0+i/70*1.9+rg.uniform(-.02,.02),.30,rg.uniform(140,420))
        for i in range(90):klack(4.0+i/90*3.6+rg.uniform(-.03,.03),.34*(1-.5*i/90),rg.uniform(110,380))
        for i in range(110):klack(7.9+i/110*3.6+rg.uniform(-.03,.03),.30,rg.uniform(120,420))
        dn=((T>1.97)&(T<11.8))*(.6+.4*np.sin(T*2.1));fx+=flt(rg.standard_normal((2,N)),[60,340],'band')*np.convolve(dn,np.ones(4000)/4000,'same')*.10
        put(boom(50,1.6),6.5,.45);put(whoosh(1.3),6.75,.22);fx+=wind(300,2600,(ss(7.87,8.6,T)*(1-ss(11.4,11.8,T))))*.16;put(whoosh(1.2),10.65,.24);put(boom(36,3),11.8,.55,0,.4)
        for t0,f in((12.05,220),(12.55,262),(13.05,330),(13.5,392)):
            q=np.arange(int(1.5*SR))/SR;put(sum(np.sin(2*np.pi*f*m*q+m)/m for m in(1,2,3))*np.exp(-q*2.6)*np.minimum(1,q/.05),t0,.055,rg.uniform(-.5,.5),.7)
        put(whoosh(1.3),14.5,.2);put(boom(44,2.4),15.74,.45,0,.3);fx+=wind(180,1100,ss(15.5,16.2,T)*live)*.13;fx+=rotor(np.interp(T,[0,15.7,15.75,19.6,19.67,23.5,23.6,V],[0,0,.95,.95,.28,.2,.12,.12])*live,235)*.09
        wa=np.interp(T,[0,19.6,19.67,23.5,23.6,V-.4,V],[0,0,1,.55,.30,.28,0]);fx+=(flt(rg.standard_normal((2,N)),[400,7000],'band')*.6+flt(rg.standard_normal((2,N)),[90,500],'band')*.8)*wa*.075
        birds(19.9,V-1,18,.018);put(whoosh(1.1),22.5,.18);put(boom(42),23.6,.5)
    if k=='d':
        seg('C',0,0,7.02,.005,.03,.95);seg('C',14.17,6.99,8.58,.005,.12);seg('B',36.94,15.54,D-15.54,.25,.05,1.0)
        birds(.4,6.5,8,.014);r=np.convolve(((T>6.99)&(T<15.54)).astype(float),np.ones(3000)/3000,'same');fx+=flt(rg.standard_normal((2,N)),1500,'high')*r*.055+flt(rg.standard_normal((2,N)),[300,1200],'band')*r*.03+wind(140,800,r)*.30
        for t0,g in((12.03,1.0),(13.38,.6),(14.33,.95)):
            t=np.arange(int(3.4*SR))/SR;cr=flt(rg.standard_normal((2,len(t))),[300,5000],'band')*np.exp(-t*13)*(1+np.sin(2*np.pi*23*t))*.7+flt(rg.standard_normal((2,len(t))),130)*np.exp(-t*1.25)*(1+.7*np.sin(2*np.pi*2.7*t))*5;put(np.tanh(cr),t0,g*.55,0,.3)
        birds(15.8,22,12,.02);fx+=wind(200,1200,ss(15.5,17,T)*live*.4)*.09;fx+=rotor(ss(17.6,19.4,T)*np.interp(T,[0,23.5,23.6,V],[1,.8,.6,.45])*live)*.11;put(whoosh(1.2),18.25,.18);put(boom(46),19.5,.4);say('d1',1.3);say('d2',7.9);say('d3',16.5,1.25);say('d4',24.5,1.6)
    rms=lambda x:np.sqrt((x**2).mean());mus*=.12/rms(mus);e=np.abs(vo[0]);w=int(.12*SR);e=np.convolve(e,np.ones(w)/w,'same');duck=1-.55*np.clip(np.convolve((e>.012).astype(float),np.ones(int(.35*SR))/int(.35*SR),'same')*1.6,0,1)
    vo*=0;duck=np.ones(N)
    x=mus*duck*(1-ss(D-1.3,D-.02,T))+fx*.9*(.6+.4*duck)+vo;x=np.tanh(x*1.05);f=f'/tmp/k_{k}.wav';sf.write(f,x.T*.8,SR)
    L=lambda f:float([l for l in subprocess.run(f'ffmpeg -hide_banner -i {f} -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr.split('Summary')[1].splitlines() if 'I:' in l][0].split()[1])
    subprocess.run(f'ffmpeg -v error -y -i {f} -af "volume={-20-L(f)}dB,alimiter=limit=0.84:level=false" -ar 48000 {W}ov/out/ohne_{k}.wav',shell=True,check=True);print(k,round(D,2),L(f'{W}ov/out/ohne_{k}.wav'),flush=True)
for k in sys.argv[1:] or 'abcd':mk(k)
