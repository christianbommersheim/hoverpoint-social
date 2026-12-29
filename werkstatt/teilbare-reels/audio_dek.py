# Musik für 1995 (Eurodance 140), 2005 (Electro 120, Klingelton), 2015 (Tropical House 120), alles selbst erzeugt
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
S=48000;D=43.5;r=np.random.default_rng(7);CUT=[0,6,12,18,24,31.5,37.5,43.5]
T=lambda d:np.arange(int(d*S))/S
m=lambda n:440*2**((n-69)/12)
def flt(x,f,k='low',o=2):return sosfilt(butter(o,f,k,fs=S,output='sos'),x)
env=lambda t,a,d:np.minimum(t/a,1)*np.exp(-t/d)
def saw(f,t,q=0):return 2*((f*(1+q)*t+r.random())%1)-1
gate=lambda t,d,rl=.03:np.minimum(t/.004,1)*np.where(t<d,1,np.exp(-(t-d)/rl))
class Mix:
    def __init__(s):s.b=np.zeros((int((D+3)*S),2));s.w=np.zeros_like(s.b);s.k=[]
    def add(s,x,t,g=1,p=0,w=0):
        i=int(round(t*S));n=min(len(x),len(s.b)-i)
        if i<0 or n<=0:return
        y=np.stack([x[:n]*g*(1-max(0,p)),x[:n]*g*(1+min(0,p))],1);s.b[i:i+n]+=y;s.w[i:i+n]+=y*w
def kick(f=52,d=.13,c=0):t=T(.4);return np.sin(2*np.pi*(f*t+95*.03*(1-np.exp(-t/.03))))*env(t,.001,d)+c*np.exp(-t/.004)*r.standard_normal(len(t))
def nz(d,lo,hi,de):t=T(d);return flt(r.standard_normal(len(t)),[lo,hi],'band')*env(t,.001,de)
hat=lambda d=.02:nz(.15,7000,14000,d);clap=lambda:nz(.3,900,6000,.07)+np.concatenate([np.zeros(500),nz(.29,900,6000,.05)])[:int(.3*S)]*.7
crash=lambda:nz(2,2800,12000,.5);rise=lambda d:flt(r.standard_normal(int(d*S)),[900,6000],'band')*(T(d)/d)**2.5
def super_(n,d,cut=3500,w=.006):t=T(d+.15);return flt(sum(saw(m(n),t,q) for q in(-w,-w/2,0,w/2,w)),cut)*gate(t,d)*.5
def sq(n,d,cut=5000):t=T(d+.05);return flt(np.sign(np.sin(2*np.pi*m(n)*t)),cut)*gate(t,d,.01)
def sine(n,d):t=T(d*4);return np.sin(2*np.pi*m(n)*t)*env(t,.003,d)
def piano(n,d=.3):t=T(d*3);f=m(n);return sum(np.sin(2*np.pi*f*h*t)*.55**(h-1)*np.exp(-t*(h-1)*3) for h in range(1,7))*env(t,.002,d)
def marimba(n,d=.22):t=T(1);f=m(n);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*18)+.12*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*45))*env(t,.002,d)
def flute(n,d,g0=0):t=T(d+.2);f=m(n)*(1+.006*np.sin(2*np.pi*5.4*t)*np.minimum(t/.25,1))*(1-.06*np.exp(-t/.03));p=2*np.pi*np.cumsum(f)/S;return (np.sin(p)+.28*np.sin(2*p)+.12*np.sin(3*p)+.05*flt(r.standard_normal(len(t)),[1500,6000],'band'))*np.minimum(t/.03,1)*np.where(t<d,1,np.exp(-(t-d)/.06))
def snap():return nz(.2,1500,5000,.022)+.6*nz(.2,2200,2900,.03)
def seg():return [(i,CUT[i],CUT[i+1]) for i in range(7)]
def finish(M,n,duck=.0,rev=.45):
    L=int(1.4*S);ir=np.stack([flt(r.standard_normal(L),[350,6000],'band')*np.exp(-np.arange(L)/S/.35) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
    b=M.b+rev*np.stack([fftconvolve(M.w[:,k],ir[:,k])[:len(M.b)] for k in(0,1)],1)
    low=np.stack([flt(b[:,k],120) for k in(0,1)],1);b-=low*.62;b=b[:int(D*S)];b=np.tanh(b*1.2);e=int(.35*S);b[-e:]*=np.linspace(1,0,e)[:,None];b/=abs(b).max()*1.1
    x=b.mean(1);F=np.abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/S);bd=lambda a,z:10*np.log10(F[(f>=a)&(f<z)].sum());print(n,'<120:',round(bd(20,120)-bd(300,1000),1),'120-300:',round(bd(120,300)-bd(300,1000),1))
    wavfile.write(f'out/{n}.wav',S,(b*32767).astype(np.int16));subprocess.run(f'ffmpeg -v error -y -i out/{n}.wav -af loudnorm=I=-20:TP=-2:LRA=9 -ar 48000 out/{n}_n.wav',shell=True,check=True)
def hits(M,g=.09):
    for i,a,e in seg():
        if i:M.add(crash(),a,g,0,.4)
        if i<6:M.add(rise(.8),e-.8,g*.9,0,.2)
        if i<4:M.add(crash(),a+2.5,g*.7,.2,.4)
def e95():
    M=Mix();q=60/140;CH=[[57,60,64],[53,57,60],[55,59,62],[52,55,59]];mel=[(0,76),(.75,76),(1.5,74),(2,72),(2.5,74),(3,76),(3.5,79),(4,77),(4.75,76),(5.5,74),(6,72),(7,69),(8,74),(8.75,74),(9.5,76),(10,74),(10.5,71),(11,67),(12,71),(12.5,72),(13,74),(13.5,76)]
    for i,a,e in seg():
        n=int(round((e-a)/q*4));qs=q/4
        for s in range(n):
            t=a+s*qs
            if t>43:break
            bt=s//4;c=CH[(bt//4)%4];quiet=(i==4 and t<27)or(i==0 and t<1.2);fill=s>=n-8
            if quiet:
                if s%4==2:M.add(sq(c[(s//4)%3]+12,.07),t,.05,.3,.4)
                continue
            if s%4==0:M.add(kick(55,.12,.08),t,.36)
            if s%4==2:M.add(hat(.05),t,.13,.15);M.add(flt(super_(c[0]-12,q*.35,900),800),t,.24)
            if s%2==1:M.add(hat(.012),t,.05,-.3)
            if s%8==4:M.add(clap(),t,.16,0,.3)
            if fill and s%2==0 and i<6:M.add(nz(.12,700,7000,.04),t,.09*(1+(s-n+8)/8),0,.2)
            if s%16 in(0,3,6,8,11,14):
                for j,x in enumerate(c):M.add(piano(x+12,.16),t,.07,(-.4,0,.4)[j],.3)
        if i in(0,2,5,6)or i==4:
            for b,x in mel:
                t=a+b*q
                if t<e-.1 and t<43 and not(i==0 and t<2.5)and not(i==4 and t<27):M.add(super_(x,q*.42,4200),t,.10 if i!=5 else .13,0,.5)
    # Videorekorder und CD-Laufwerk
    M.add(nz(.12,150,2500,.03),.02,.4);M.add(nz(.12,300,3000,.02),.18,.25)
    t=T(2.4);f=np.interp(t,[0,1.2,2.4],[180,900,1100]);M.add(flt(np.sin(2*np.pi*np.cumsum(f)/S)+.8*r.standard_normal(len(t)),[300,3500],'band')*np.minimum(t/.3,1)*np.minimum((2.4-t)/.3,1)*(1+.4*np.sin(2*np.pi*9*t)),24.3,.035)
    for k in range(6):M.add(nz(.05,400,3000,.012),24.6+k*.37,.10,.2)
    for k,x in enumerate((76,83)):M.add(sq(x,.12),27+k*.14,.09,0,.4)
    hits(M);finish(M,'d95')
def e05():
    M=Mix();q=.5;CH=[[52,55,59],[48,52,55],[55,59,62],[50,54,57]];mel=[(0,83),(.5,83),(1,86),(1.5,83),(2.5,79),(3,81),(3.5,83),(4,84),(4.5,83),(5,79),(6,76),(7,79),(8,83),(8.5,83),(9,86),(9.5,88),(10.5,86),(11,83),(11.5,81)]
    for i,a,e in seg():
        n=int(round((e-a)/.125))
        for s in range(n):
            t=a+s*.125
            if t>43:break
            c=CH[(s//16)%4];quiet=(i==0 and t<2)or(i==4 and t<27)
            if quiet:continue
            if s%4==0:M.add(kick(54,.12,.12),t,.36)
            if s%8==4:M.add(clap(),t,.19,0,.2)
            if s%4==2:M.add(hat(.04),t,.10,.2)
            if s%16 in(0,2,3,6,8,10,11,14):
                x=super_(c[0]-(12 if s%16 not in(3,11)else 0),.085,1500+900*np.sin(s*.7)**2,.01);M.add(np.tanh(2.2*x),t,.15)
            if s%4!=0 and s%2==0:
                for j,x in enumerate(c):M.add(super_(x+12,.09,3000),t,.035,(-.5,0,.5)[j],.3)
        for b,x in mel:
            t=a+b*q
            if t>=e-.1 or t>43 or i in(1,3)and b>3.6 or(i==4 and t<27):continue
            if i==0 and t<2:M.add(sq(x,.17,3200),t,.12);M.add(sq(x-12,.17,2500),t,.05)
            else:M.add(sq(x,.17,4500),t,.055,.2,.5);M.add(sine(x,.2),t,.05,-.2,.5)
    dt=lambda x,y:(np.sin(2*np.pi*x*T(.11))+np.sin(2*np.pi*y*T(.11)))*gate(T(.11),.1,.005)
    for k,(x,y) in enumerate([(697,1209),(770,1336),(852,1477),(941,1336),(697,1477),(770,1209)]):M.add(dt(x,y),24.55+k*.17,.06)
    for k in range(3):M.add(sq(71+k*0,.05,3000),25.75+k*.35,.05)
    for k,x in enumerate((79,83,88)):M.add(sine(x,.14),27+k*.09,.12,0,.5)
    hits(M,.07);finish(M,'d05')
def e15():
    M=Mix();q=.5;CH=[[53,57,60,64],[55,59,62,65],[57,60,64,67],[52,55,60,64]];pat=[0,None,2,None,1,3,None,2,None,0,2,None,3,None,1,None];mel=[(0,72),(.75,76),(1.5,79),(2.5,76),(3,74),(4,72),(4.75,74),(5.5,76),(7,69),(8,72),(8.75,76),(9.5,81),(10.5,79),(11,76)]
    for i,a,e in seg():
        n=int(round((e-a)/.125))
        for k in range(int((e-a)/2)+1):
            t=a+k*2
            if t<e-.2:
                tt=T(min(2,e-t)+.3);x=flt(sum(saw(m(x),tt,z) for x in CH[k%4] for z in(-.003,.003)),[250,1400],'band')*np.minimum(tt/.25,1)*np.minimum((tt[-1]-tt)/.3,1);M.add(x,t,.03,0,.5)
        for s in range(n):
            t=a+s*.125
            if t>43:break
            c=CH[(s//16)%4];quiet=(i==0 and t<2)or(i==4 and t<27);p=pat[s%16]
            if p is not None:M.add(marimba(c[p]+12),t,.19,(-.35 if s%4<2 else .35),.45);M.add(marimba(c[p]+24,.1),t,.05,0,.5)
            if s%8==4:M.add(snap(),t,.32,.1,.35)
            if quiet:continue
            if s%4==0:M.add(kick(50,.12),t,.36)
            if s%4==2:M.add(hat(.025),t,.06,.25)
            if s%2==1:M.add(nz(.06,5000,11000,.012),t,.035,-.35)
            if s%16 in(0,3,6,10,12):M.add(sine(c[0]-12,.16),t,.21);M.add(sine(c[0],.1),t,.05)
        if i in(0,2,4,5,6):
            for b,x in mel:
                t=a+b*q
                if t<e-.2 and t<43 and not(i==0 and t<2)and not(i==4 and t<27):M.add(flute(x,.28),t,.10 if i!=5 else .13,-.1,.7)
    for k,(t,x) in enumerate([(24.7,79),(25.0,84),(25.6,72),(25.85,74),(26.1,76),(26.35,79)]):M.add(marimba(x+12,.08),t,.10,.2,.4)
    for k,x in enumerate((84,88)):M.add(sine(x,.16),27+k*.11,.11,0,.5)
    hits(M,.045);finish(M,'d15')
def e25():
    # Garage-House 120: gebrochener Beat, weiche Akkorde, zerhackte Stimme
    M=Mix();q=.5;CH=[[54,57,61,64],[50,54,57,61],[57,61,64,68],[52,56,59,64]];sw=.028
    mel=[(0,73),(.75,76),(1.25,78),(2.5,76),(3.25,73),(4,69),(4.75,73),(5.5,71),(7,68),(8,73),(8.75,76),(9.25,80),(10.5,78),(11.25,76)]
    def vox(n,d):
        t=T(d+.12);f=m(n)*(1+.05*np.exp(-t/.025));x=2*((np.cumsum(f)/S)%1)-1;y=flt(x,[650,1050],'band')+.7*flt(x,[1100,1700],'band')+.25*flt(x,[2600,3300],'band');return y*np.minimum(t/.012,1)*np.where(t<d,1,np.exp(-(t-d)/.03))
    for i,a,e in seg():
        n=int(round((e-a)/.125))
        for s in range(n):
            t=a+s*.125+(sw if s%2 else 0)
            if t>43:break
            c=CH[(s//16)%4];quiet=(i==0 and t<2)or(i==4 and t<27);x=s%16
            if x in(0,3,6,10,13):
                for j,k in enumerate(c):
                    tt=T(.7);y=sum(np.sin(2*np.pi*m(k+12)*h*tt)*.45**(h-1)*np.exp(-tt*h*2) for h in(1,2,3))*env(tt,.006,.17);M.add(y,t,.055,(-.5,-.2,.2,.5)[j],.5)
            if quiet:continue
            if x in(0,10)or(x==7 and (s//16)%2):M.add(kick(54,.11,.12),t,.34)
            if x in(4,12):M.add(clap(),t,.17,0,.25);M.add(snap(),t,.16,.1,.3)
            if x==15 or x==9:M.add(nz(.08,1200,6000,.018),t,.08,-.2,.2)
            if s%2==0:M.add(hat(.016),t,.05,.3)
            if x%4==2:M.add(hat(.05),t,.08,-.2)
            if x in(0,3,8,11,14):
                tt=T(.3);b0=c[0]-12;M.add(np.tanh(1.6*np.sin(2*np.pi*np.cumsum(m(b0)*(1+.25*np.exp(-tt/.02)))/S))*env(tt,.004,.12),t,.135);M.add(flt(super_(b0+12,.1,1100),1200),t,.05)
        if i in(0,2,3,4,5,6):
            for b,x in mel:
                t=a+b*q
                if t<e-.2 and t<43 and not(i==0 and t<2)and not(i==4 and t<27):M.add(vox(x,.16),t,.20 if i!=5 else .25,.1,.6);M.add(sine(x+12,.1),t,.035,-.3,.6)
    for k in range(9):M.add(sine(88+[0,2,4][k%3],.02),24.8+k*.1,.05,0,.3)
    for k in range(22):M.add(nz(.02,2500,7000,.004),25.7+k*.05,.06,.1)
    for k,x in enumerate((81,85,88)):M.add(sine(x,.2),27.2+k*.09,.10,0,.6)
    hits(M,.05);finish(M,'d25')
if __name__=='__main__':
    for k in sys.argv[1:] or['95','05','15','25']:globals()['e'+k]()
