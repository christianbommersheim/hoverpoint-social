# Musik und Geräusche: alles selbst komponiert. Klänge: FluidR3 (MIT) über fluidsynth, dazu eigene Synthese.
import numpy as np,json,sys,fluidsynth,subprocess
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.io import wavfile
SR=44100;DUR=90
T=lambda d:np.arange(int(d*SR))/SR
hz=lambda n:440*2**((n-69)/12)
def flt(x,f,k='low',o=2):return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
def nz(d,s=0):return np.random.default_rng(int(s*97+d*1000)).standard_normal(int(d*SR))
class Mix:
    def __init__(s):s.b=np.zeros((int((DUR+4)*SR),2));s.ev=[]
    def add(s,x,t,g=1,p=0):
        i=int(t*SR);
        if i<0:x=x[-i:];i=0
        n=min(len(x),len(s.b)-i)
        if n>0:s.b[i:i+n]+=np.stack([x[:n]*g*min(1,1-p),x[:n]*g*min(1,1+p)],1)
    def note(s,prog,n,t,d,v=90,p=0,drum=False):s.ev.append((t,d,prog,n,int(v),p,drum))
    def render(s):
        fs=fluidsynth.Synth(gain=.5,samplerate=float(SR));sf=fs.sfload('fluid.sf2');fs.set_reverb(.45,.4,.7,.35)
        ch={};c=0
        for e in s.ev:
            k=('d',0) if e[6] else (e[2],e[5])
            if k in ch:continue
            if e[6]:ch[k]=9;fs.program_select(9,sf,128,0 if e[2]==0 else e[2])
            else:
                while c in(9,):c+=1
                assert c<64;ch[k]=c;fs.program_select(c%16 if c<16 else c,sf,0,e[2]);fs.cc(c,10,int(64+e[5]*50));c+=1
        q=[]
        for t,d,pr,n,v,p,dr in s.ev:
            k=ch[('d',0) if dr else (pr,p)];q.append((t,1,k,n,v));q.append((t+d,0,k,n,0))
        q.sort();out=[];pos=0
        for t,on,k,n,v in q:
            i=int(t*SR)
            if i>pos:out.append(fs.get_samples(i-pos));pos=i
            fs.noteon(k,n,v) if on else fs.noteoff(k,n)
        out.append(fs.get_samples(SR*3));x=np.concatenate(out).reshape(-1,2)/32768.;n=min(len(x),len(s.b));s.b[:n]+=x[:n]*1.5
# ---------- 80er: Synth-Action, 120 BPM ----------
def saw(f,t,det=0):p=f*(1+det)*t;return 2*(p%1)-1
def sbass(n,d):t=T(d);return flt(saw(hz(n),t)+saw(hz(n),t,.005)+.6*np.sign(np.sin(2*np.pi*hz(n)*t/2)),900)*np.minimum(t/.004,1)*np.exp(-t/.28)
def sarp(n,cut=2600):t=T(.3);return flt(saw(hz(n),t,.002)+saw(hz(n),t,-.003),cut)*np.minimum(t/.003,1)*np.exp(-t/.09)
def kick(g=1):t=T(.35);return g*np.sin(2*np.pi*(50*t+100*.035*(1-np.exp(-t/.035))))*np.exp(-t/.12)
def gsn(s=1):t=T(.45);return flt(nz(.45,s),[600,7500],'band')*np.where(t<.22,np.exp(-t/.3),.48*np.exp(-(t-.22)/.012))+.5*np.sin(2*np.pi*185*t)*np.exp(-t/.07)
def hat(s=1):t=T(.09);return flt(nz(.09,s),7500,'high')*np.exp(-t/.022)
def lead(n,d):t=T(d+.35);v=1+.005*np.sin(2*np.pi*5.4*t)*np.minimum(t/.3,1);p=np.cumsum(hz(n)*v)/SR;x=(2*(p%1)-1)+(2*((p*1.006)%1)-1)+.5*np.sign(np.sin(np.pi*2*p));return flt(x,3400)*np.minimum(t/.012,1)*np.where(t<d,1,np.exp(-(t-d)/.12))
A_=[38,38,34,36];AC=[[62,65,69],[62,65,69],[58,62,65],[60,64,67]];AH=[41,36,34,36];AHC=[[65,69,72],[64,67,72],[62,65,70],[64,67,72]]
def action(m,t0,t1,lv=2,hero=False,sp=1.):
    e=.25/sp;i=0;t=t0
    while t<t1-.01:
        k=int(i*e*sp//2)%4;B=(AH if hero else A_)[k];C=(AHC if hero else AC)[k]
        m.add(sbass(B,.24),t,.16 if lv else .10)
        m.add(sarp(C[[0,1,2,1,2,0,1,2][i%8]]+12,1700+500*lv),t,.045,(-.5 if i%2 else .5))
        if lv>=1 and i%4==0:m.add(kick(),t,.42)
        if lv>=1 and i%4==2:m.add(gsn(i%7),t,.17)
        if lv>=1:m.add(hat(i%9),t+e/2,.05,.2)
        if lv>=2 and i%8 in(0,3,6):
            for n in C:m.note(62,n,t,.18,88,-.3)
            m.note(61,C[0]-12,t,.2,84,.3)
        i+=1;t+=e
def helden(m,t0,seq,g=.07):
    t=t0
    for n,d in seq:
        if n:m.add(lead(n,d*.92),t,g,-.1);m.note(30,n-12,t,d*.9,70,.35)
        t+=d
def boom(m,t,g=1):
    d=2.4;x=T(d);m.add(flt(nz(d,t),420)*np.exp(-x/.55)*2.2+np.sin(2*np.pi*(34*x+70*.08*(1-np.exp(-x/.08))))*np.exp(-x/.5),t,.5*g);m.add(flt(nz(d,t+3),[900,6000],'band')*np.exp(-x/.16),t,.16*g)
    m.note(47,38,t,1.5,int(min(127,115*g)));m.note(47,33,t,1.5,int(min(127,110*g)),-.3)
def riser(m,t,d,g=.16):x=T(d);m.add(flt(nz(d,t),[700,7000],'band')*(x/d)**2.6,t,g)
# ---------- 90er: Familienkomödie, 120 BPM ----------
FC=[(43,[59,62,67]),(40,[59,64,67]),(45,[60,64,69]),(38,[60,66,69])]  # G Em Am D
MEL=[(74,.5),(71,.25),(74,.25),(79,.5),(78,.25),(76,.25),(76,.5),(74,.25),(71,.25),(67,.5),(None,.5),(72,.5),(76,.25),(72,.25),(69,.5),(72,.5),(74,.75),(78,.25),(81,.5),(None,.5)]
def heiter(m,t0,t1,lv=2,mel=True):
    t=t0;b=0
    while t<t1-.05:
        r,c=FC[b%4]
        for j in range(4):
            u=t+j*.5
            if u>=t1-.05:break
            if j%2==0:m.note(45,r if j==0 else r+7-(12 if r>42 else 0),u,.25,100,-.2);m.note(58,r,u,.2,62,.1)
            else:
                for n in c:m.note(45,n,u,.2,76,.3)
            if lv>=1:m.note(0,83,u,.2,46,0,True);m.note(0,83,u+.25,.2,30,0,True)
            if lv>=2:
                m.note(0,40 if j%2 else 36,u,.2,48,0,True)
                if j==3:[m.note(61,n,u,.16,62,.2) for n in c]
        b+=1;t+=2
    if mel:
        t=t0;i=0
        while t<t1-.3:
            n,d=MEL[i%len(MEL)]
            if n:m.note(71 if lv<2 else 73,n,t,d*.85,84,-.35);(m.note(48,n,t,d*.95,60,.3) if lv>=2 else 0)
            t+=d;i+=1
def schleich(m,t0,t1,off=0):
    P=[43,None,46,None,50,49,48,None,46,None,45,None,44,43,None,None];t=t0;i=0
    while t<t1-.05:
        n=P[i%16]
        if n:m.note(70,n+off,t,.13,92,-.25);m.note(45,n+off+12,t,.13,80,.25);m.note(32,n+off-12 if n+off>40 else n+off,t,.15,84)
        if i%8==4:m.note(0,37,t,.1,40,0,True)
        if i%16==14:m.note(71,70+off,t,.12,70,.3);m.note(71,69+off,t+.14,.3,72,.3)
        t+=.25;i+=1
def tusch(m,t,ns=(55,59,62,67),v=112):
    for n in ns:m.note(61,n,t,.5,v,.1);m.note(48,n+12,t,.5,v-12,-.2)
    m.note(47,43,t,.8,110);m.note(0,49,t,1.2,84,0,True)
def lauf(m,t,n0,n1,d,pr=71,v=88):
    r=list(range(n0,n1,1 if n1>n0 else -1))
    for i,n in enumerate(r):m.note(pr,n,t+d*i/len(r),d/len(r)*1.1,v,-.2)
# ---------- Salonmusik, 112 BPM ----------
SC_=[(36,[60,64,67]),(33,[60,64,69]),(38,[60,65,69]),(31,[59,65,67])]*1+[(36,[60,64,67]),(40,[60,64,67]),(29,[57,60,65]),(31,[59,65,67])]
SM=[76,75,76,79,None,76,72,None,73,74,77,None,74,71,67,None,76,75,76,79,None,84,83,81,81,80,81,77,74,71,72,None]
def salon(m,t0,t1,mel=True,sp=1.,ph=0):
    e=60/112/2/sp;t=t0;i=ph
    while t<t1-.05:
        r,c=SC_[(i//8)%8]
        if i%2==0:
            if i%4==0:m.note(0,r+12,t,e*1.6,86,-.15);m.note(32,r+(0 if i%8==0 else 7),t,e*1.5,88)
            else:
                for n in c:m.note(0,n,t,e*.9,60,.05)
        if mel:
            n=SM[i%32]
            if n:m.note(40,n,t,e*(1.7 if SM[(i+1)%32] is None else .95),76,.3);m.note(0,n+12,t,e*.8,54,.15)
        t+=e;i+=1
    return i
# ---------- Geräusche ----------
def whoosh(m,t,d=.6,g=.22,a=300,z=3500):
    x=T(d);n=nz(d,t);k=np.sin(np.pi*x/d)**1.5;y=flt(n,[a,z],'band')*k;m.add(y,t,g)
def rotor(m,t0,t1,g=.03,f=182):
    d=t1-t0;x=T(d);w=1+.02*np.sin(2*np.pi*.9*x)+.015*np.sin(2*np.pi*2.3*x);p=np.cumsum(f*w)/SR;y=sum(np.sin(2*np.pi*p*k)/k for k in(1,2,3,4,6));y=y*(.8+.2*np.sin(2*np.pi*31*x))+flt(nz(d,t0),[900,3500],'band')*.7;e=np.minimum(np.minimum(x/.15,1),np.maximum((d-x)/.15,0));m.add(y*e,t0,g)
def beep(m,t,f=1200,d=.09,g=.12):x=T(d);m.add(np.sign(np.sin(2*np.pi*f*x))*np.minimum(1,(d-x)/.01),t,g*.5)
def static(m,t,d,g=.12):x=T(d);m.add(flt(nz(d,t),[500,9000],'band')*(.6+.4*np.sign(np.sin(2*np.pi*23*x))),t,g)
def rew(m,t,d,g=.13):x=T(d);f=900+1400*np.abs(np.sin(2*np.pi*1.7*x));m.add(np.sin(2*np.pi*np.cumsum(f)/SR)*(.5+.5*np.sign(np.sin(2*np.pi*17*x)))+.7*flt(nz(d,t),[1500,8000],'band'),t,g)
def wind(m,t,d,g=.3):
    x=T(d);n=nz(d,t);a=flt(n,[180,700],'band');b=flt(n,[600,1500],'band');k=np.sin(np.pi*np.minimum(x/d,1))**.8;m.add((a*1.6+b*(.5+.5*np.sin(2*np.pi*1.1*x)))*k,t,g)
def zap(m,t,d,g=.12):x=T(d);m.add(flt(np.sign(np.sin(2*np.pi*110*x))*(np.random.default_rng(3).random(len(x))>.35)*np.repeat(np.random.default_rng(5).random(int(d*40)+2)>.35,SR//40)[:len(x)],[700,7000],'band'),t,g)
def slide(m,t,a,z,d,g=.13):x=T(d);f=a*(z/a)**(x/d)*(1+.01*np.sin(2*np.pi*7*x));m.add(np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*x/d)**.4,t,g)
def plumps(m,t,g=.6):x=T(.3);m.add(np.sin(2*np.pi*(60*x+90*.03*(1-np.exp(-x/.03))))*np.exp(-x/.07)+.4*flt(nz(.3,t),1500)*np.exp(-x/.03),t,g)
def tritte(m,t0,t1,g=.13,st=.35):
    t=t0
    while t<t1:x=T(.08);m.add(flt(nz(.08,t),[200,1400],'band')*np.exp(-x/.018),t,g);t+=st
def tick(m,t0,t1,st=.5,g=.09):
    t=t0;i=0
    while t<t1-.02:x=T(.03);m.add(np.sin(2*np.pi*(1900 if i%2 else 2400)*x)*np.exp(-x/.006),t,g);t+=st;i+=1
def klatsch(m,t0,d,g=.05):
    r=np.random.default_rng(8);N=int(d*170)
    for _ in range(N):
        u=r.random()*d;k=min(1,u/.3,(d-u)/.8);x=T(.03);m.add(flt(r.standard_normal(len(x)),[900+r.random()*600,3200],'band')*np.exp(-x/.006),t0+u,g*k*(.5+r.random()),r.random()*1.6-.8)
def klirr(m,t,g=.12):
    for i,f in enumerate((2100,3150,4410,5230)):x=T(.5);m.add(np.sin(2*np.pi*f*x)*np.exp(-x/(.09+.03*i)),t+i*.03,g/(i+1.5))
def kasse(m,t):
    for i,n in enumerate((76,81)):m.note(4,n,t+i*.09,.25,80)
def finale(m,st):
    if st=='a':action(m,84,88,2,True);helden(m,84,[(77,.5),(81,.5),(84,1),(82,.5),(81,.5),(77,1)]);[m.note(62,n,88,1.6,92) for n in(53,60,65,69,77)];boom(m,88,.35)
    if st=='b':heiter(m,84,88,2);tusch(m,88,(55,59,62,67));m.note(58,31,88,.6,90)
    if st=='c':salon(m,84,88.0);[m.note(0,n,88.1,1.5,92) for n in(36,48,60,64,67,72)];m.note(40,84,88.1,1.5,80,.3)
def fertig(m,name,vo,bw=None):
    m.render();S=json.load(open('script.json'))[name];v=np.zeros(len(m.b))
    for t,k,*_ in S:
        r,x=wavfile.read(f'vo/{k}.wav');x=resample_poly(x/32768.,2,1);x=x/np.sqrt((x[np.abs(x)>.03]**2).mean())*.145;i=int(t*SR);v[i:i+len(x)]+=x
    e=np.abs(v);w=int(.05*SR);e=np.convolve(e,np.ones(w)/w,'same');h=(e>.006).astype(float);k=int(.18*SR);h=np.convolve(h,np.hanning(2*k)/np.hanning(2*k).sum(),'same');duck=1-.73*np.clip(h*1.5,0,1)
    b=m.b;low=np.stack([flt(b[:,c],110) for c in(0,1)],1);b=b-low*.42
    act=np.sqrt((b[int(10*SR):int(80*SR)]**2).mean());b=b/act*.085;b=np.tanh(b*1.4)/1.4
    if bw is not None:
        for a,z in bw:
            i,j=int(a*SR),int(z*SR);y=b[i:j].mean(1);tt=np.arange(j-i)/SR;y=np.interp(np.arange(j-i)+ (np.sin(2*np.pi*.6*tt)*22+np.sin(2*np.pi*4.1*tt)*3),np.arange(j-i),y);y=flt(flt(y,240,'high'),4200,o=3)*1.5
            r=np.random.default_rng(2);cr=(r.random(j-i)>.99985)*r.standard_normal(j-i)*.5;cr=flt(cr,[700,6000],'band')*1.6;y=y+cr+flt(r.standard_normal(j-i),[1200,5000],'band')*.0035;b[i:j]=y[:,None]
    x=b*duck[:,None]+v[:,None];x=x[:DUR*SR];x[-int(1.2*SR):]*=np.linspace(1,0,int(1.2*SR))[:,None];z=int(89.62*SR);q=T(.12);x[z:z+len(q)]+=(np.sin(2*np.pi*(1800*np.exp(-q/.03)+90)*q)*np.exp(-q/.04)*.12)[:,None];x=np.tanh(x*1.1)
    wavfile.write(f'out/{name}_r.wav',SR,(np.clip(x,-1,1)*32000).astype(np.int16));subprocess.run(f'ffmpeg -v error -y -i out/{name}_r.wav -af loudnorm=I=-18:TP=-1.5:LRA=11 -ar 48000 out/{name}.wav',shell=True,check=True);print(name,'ok')
def reel_a():
    m=Mix()
    for t in(.05,2.5,4.8):boom(m,t,.8 if t<1 else 1)
    static(m,1.3,.35,.07);[beep(m,t,900) for t in(.1,.5,.9,1.6,2.0)];action(m,4.8,8.8,0);riser(m,7.6,1.6,.2);boom(m,9.2,1.4);boom(m,9.75,1);action(m,9.2,13,2);helden(m,9.2,[(74,.5),(77,.5),(81,1),(79,.5),(77,.5),(74,.8)])
    action(m,13,18,1);rotor(m,13,18,.02);static(m,18,.7,.2);[beep(m,18.1+i*.45,620,.2,.13) for i in range(9)];rotor(m,18.7,23,.025);action(m,19,23,0)
    beep(m,23,1500);[beep(m,24.6+i*.18,700+i*60,.05,.06) for i in range(12)];tick(m,23.5,35.4,.5,.05);action(m,25,35.4,0);beep(m,28.8,300,.3,.13);[beep(m,30.5+i*.66,240,.16,.09) for i in range(7)]
    boom(m,35.5,1);boom(m,36.8,.8);action(m,35.4,38.4,0);action(m,38.4,46.9,2,False,1.25);rotor(m,38.4,47,.045,230);[beep(m,40.4+i*(.42-.016*i),1000+i*25,.07,.09) for i in range(20) if 40.4+i*(.42-.016*i)<46.9];[whoosh(m,t,.5,.2) for t in(42.1,44.7)];riser(m,44.5,2.5,.24)
    static(m,46.95,.25,.3);[m.add(np.sin(2*np.pi*60*T(3.6)),47.1,.012)];rew(m,50.8,2.55);beep(m,53.4,1500)
    action(m,53.4,60.2,1,True);[beep(m,t,880) for t in(54,57.2)];boom(m,56.4,.5);whoosh(m,57,2.2,.12);action(m,60.2,71.4,2,True);rotor(m,60.2,69,.02);helden(m,60.2,[(77,1),(81,.5),(84,1.5),(82,.5),(81,.5),(79,1),(77,.5),(79,.5),(81,2),(None,1),(77,.5),(79,.5),(81,.5),(84,1),(89,1.4)],.06);[boom(m,t,.9) for t in(69,69.5,70.1,70.8)]
    action(m,72.4,84,1,True);whoosh(m,72.4,.5);beep(m,74.6,620,.3,.08);kasse(m,78);[boom(m,t,.45) for t in(79.5,80,80.5)];finale(m,'a');fertig(m,'a',1)
def reel_b():
    m=Mix();wind(m,0,7,.10)
    for i,(n,d) in enumerate([(67,1),(71,.5),(74,1.5),(72,.5),(71,.5),(69,1),(67,1.2)]):m.note(71,n,.2+sum([1,.5,1.5,.5,.5,1,1.2][:i]),d*.95,78,-.2)
    for t,c in[(0,(43,59,62)),(2,(40,59,64)),(4,(45,60,64))]:[m.note(48,n,t,1.9,52,.2) for n in c];m.note(45,c[0],t,.4,86)
    plumps(m,3.35,.35);schleich(m,6.7,9.7,5);tusch(m,9.9);heiter(m,10,15,2);[plumps(m,10+i*.523,.18) for i in range(9)]
    heiter(m,15,22,1);static(m,15,6.8,.012);[plumps(m,16+i*.7,.06) for i in range(8)];m.note(47,38,22,1,110);schleich(m,22.3,35.2);tritte(m,22.2,25.3,.10);wind(m,25.4,9.8,.09);tusch(m,25.4,(50,53,56,62),100);tusch(m,29.8,(48,51,54,60),84)
    [m.note(61,n,t,d,108,.1) for t,d,n in[(35.35,.25,62),(35.6,.25,67),(35.85,.7,71),(36.6,.25,69),(36.85,.8,74)]];tusch(m,36.85)
    heiter(m,37.8,43,1,False);lauf(m,37.9,67,79,1.2);lauf(m,40,69,81,1.2);[kasse(m,t) for t in(39.2,41.4)];plumps(m,43,.3);rotor(m,38,44.6,.012)
    schleich(m,44.8,47.2,-3);tritte(m,44.8,47.3,.18);klirr(m,47.4,.16);tusch(m,47.4,(56,59,62,65),118);zap(m,47.4,4.0,.13);[lauf(m,48+i*.9,84-i*2,72-i*2,.8,71,80) for i in range(4)];heiter(m,48,53,1,False);slide(m,47.8,1500,420,4,.05)
    schleich(m,53.3,56.3);tritte(m,53.3,56.4,.18);slide(m,56.45,380,1500,.4,.16);slide(m,56.85,1500,500,.4,.16);plumps(m,57.25,.8);zap(m,57.3,3.0,.13);tusch(m,57.25,(56,59,62,65),112);[lauf(m,57.6+i*.75,64+i*4,76+i*4,.7,71,80) for i in range(4)];kasse(m,60.5)
    tusch(m,60.75,(55,59,62,67),92);heiter(m,61.0,65.4,1);heiter(m,65.5,74.2,0,False);[kasse(m,t) for t in(67.8,70.8,71.6,72.4)];heiter(m,74.3,84,1);whoosh(m,74.3,.4,.12);[beep(m,t,800,.05,.04) for t in(74.9,75.3,75.7)];m.note(47,43,76.6,.6,80);finale(m,'b');fertig(m,'b',1)
def boe(m,t,d=3.4):
    wind(m,t,d,.55);m.note(0,49,t,1.4,92,0,True);klirr(m,t+.3,.10);lauf(m,t,88,64,.7,40,84);plumps(m,t+1.0,.4);klirr(m,t+1.05,.2)
def reel_c():
    m=Mix();klatsch(m,0,3.4,.09);[m.note(47,43,.1+i*.06,.1,40+i*3) for i in range(16)];whoosh(m,3.4,2,.10,200,1200);salon(m,3.5,14.2);
    [m.note(32,n,14.5+i*.55,.4,70) for i,n in enumerate((36,43,40,43,36,43,40,36))]
    for a,g,z in[(19.4,24.7,29),(29,35.2,38.8),(38.8,43.8,50)]:salon(m,a,g,True,1+.05*(a>29)+.05*(a>38));klirr(m,a+1.75,.09);boe(m,g);(schleich(m,g+3.1,z,2) if g>43 else 0)
    salon(m,50,54.2);klirr(m,51.75,.09);[m.note(48,60+i%2,54.5+i*.1,.12,60+i) for i in range(34)];[m.note(47,38,54.6+i*.42,.2,60+i*5) for i in range(8)]
    [m.note(45,n,58.5+i*.42,.2,80) for i,n in enumerate((60,64,67,72,None and 0 or 71,67))];wind(m,61.35,4.4,1.0);boe(m,61.4);[lauf(m,61.5+i*.55,60+i*3,78+i*3,.5,48,92) for i in range(6)];[m.note(47,36+i%3,61.5+i*.14,.2,100) for i in range(25)];[plumps(m,t,.5) for t in(62.2,63.4,64.3)];klirr(m,62.9,.25);klirr(m,64.6,.25)
    [m.note(32,n,65.7+i*.6,.4,72) for i,n in enumerate((36,43,40,43,36,31))];m.note(70,43,69.3,.3,80);salon(m,69.6,84);[kasse(m,74.4+i*.6) for i in range(4)];klatsch(m,85.6,4.0,.07);finale(m,'c');fertig(m,'c',1,[(0,84.0),(84.0,90)])
def reel_d():
    m=Mix();salon(m,.05,4.2);klirr(m,1.0,.1);m.note(0,49,4.6,1,70,0,True);[m.note(32,n,5.0+i*.45,.35,76) for i,n in enumerate((36,35,34,33))];lauf(m,6.9,84,66,.6,40,90);boom(m,6.9,.3)
    [m.note(71,n,t,d,80,-.2) for t,d,n in[(8.7,.6,74),(9.3,.4,71),(9.7,.9,67),(10.7,.4,69),(11.1,.8,66)]];heiter(m,12,16.7,0);tusch(m,12.2);schleich(m,16.9,23.4);tritte(m,16.9,19.3,.14);riser(m,22.3,1.4,.2)
    boom(m,23.7,1.3);boom(m,26.3,1);action(m,23.6,29.8,2);tusch(m,25,(55,59,62,67));action(m,29.8,33.2,1);tick(m,29.8,43.2,.5,.08);rotor(m,29.8,33.2,.03);boom(m,33.2,.7);action(m,33.3,36.8,0);action(m,36.8,43.2,2);rotor(m,36.8,43.2,.03,210);whoosh(m,36.7,.5)
    schleich(m,43.2,45.7,3);tritte(m,43.2,45.7,.16);klirr(m,45.8,.3);whoosh(m,45.7,.7,.3);salon(m,45.85,46.95);action(m,46.95,48.1,2);heiter(m,48.1,49.25,2);salon(m,49.25,50.35)
    [whoosh(m,t,.25,.2) for t in(46.9,48.05,49.2)];action(m,50.4,53.8,2,False,1.2);wind(m,50.4,3.6,.6);rotor(m,50.4,53.8,.05,240);slide(m,51.6,500,1900,1.6,.10);klirr(m,53.1,.2);tusch(m,53.85);heiter(m,54,56.3,2)
    boom(m,56.4,.7);action(m,56.4,61.6,2,True,1.2);tick(m,56.4,63.4,.25,.09);boom(m,57.6,.8);rotor(m,56.4,61.7,.03,220);helden(m,57,[(77,.5),(81,.5),(84,1),(86,.5),(84,.5),(81,1)],.06)
    [m.note(48,n,61.8,2.4,60,.2) for n in(53,60,65)];[m.note(71,n,62+i*.5,.45,76) for i,n in enumerate((69,72,77))];slide(m,63.4,700,180,1.0,.12);plumps(m,64.4,.5);[m.note(70,n,64.8+i*.45,.4,86) for i,n in enumerate((48,47,46,45))]
    [m.note(32,n,67.8+i*.55,.4,72) for i,n in enumerate((36,43,40,43,36,43,40,43,36,43,40,36,31))];heiter(m,75.2,80.3,1);[kasse(m,t) for t in(76,76.9,77.8,78.4)];salon(m,80.4,81.6);action(m,81.6,82.8,2);heiter(m,82.8,84,2);[whoosh(m,t,.25,.2) for t in(81.5,82.7)];finale(m,'b');[static(m,t,.13,.10) for t in(8.6,23.6,33.2,35.2,43.2,45.8,46.95,48.1,49.25,50.4,53.8,56.4,61.8,67.7,75.2,80.4,81.6,82.8)];fertig(m,'d',1,[(0,8.6),(45.85,46.95),(49.25,50.35),(67.7,75.2),(80.4,81.6)])
if __name__=='__main__':
    for r in sys.argv[1:] or 'abcd':globals()['reel_'+r]()
