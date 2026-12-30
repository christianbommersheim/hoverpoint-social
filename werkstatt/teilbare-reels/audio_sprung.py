# 1527 Renaissance-Tanz (6/8), 2127 Liquid Drum'n'Bass (160), 2527 Museums-Groove (80) – eigene Kompositionen, alles selbst erzeugt
import sys,numpy as np
from audio_kaiser import *
from scipy.signal import lfilter
r3=np.random.default_rng(11);_c={}
def laute(n,d=1.4):
    if n in _c:return _c[n]
    N=S/m(n);k=int(N);x=np.zeros(int(d*S));e=flt(r3.standard_normal(k),4200);x[:k]=e-e.mean();fr=N-k;den=np.zeros(k+2);den[0]=1;g=.9965;den[k]=-g*(1-fr*.5-.25);den[k+1]=-g*(fr*.5+.25)
    y=lfilter([1],den,x);y=flt(y,90,'high');y/=abs(y).max();t=T(d)[:len(y)];_c[n]=y*np.exp(-t/.55)*.8;return _c[n]
rahmen=lambda:np.sin(2*np.pi*(92*T(.35)+3*(1-np.exp(-T(.35)/.03))))*np.exp(-T(.35)/.10)+.5*nz(.35,300,2200,.02)[:len(T(.35))]
schelle=lambda g=1:nz(.18,6000,14000,.04)*g
def e1527():
    M=Mix();q=.25;A=[(0,74,2),(2,76,1),(3,77,2),(5,76,1),(6,74,2),(8,72,1),(9,69,3),(12,74,2),(14,76,1),(15,77,1),(16,79,1),(17,81,1),(18,76,3),(21,73,3)]
    B=[(0,81,2),(2,79,1),(3,77,2),(5,79,1),(6,81,1),(7,83,1),(8,84,1),(9,81,3),(12,79,2),(14,77,1),(15,76,1),(16,77,1),(17,79,1),(18,77,1),(19,76,1),(20,73,1),(21,74,3)]
    Dm,F,Am,C,X=(50,[57,62,65]),(53,[57,60,65]),(45,[57,60,64]),(48,[55,60,64]),(45,[57,61,64])
    KA=[Dm,F,Dm,Am,Dm,F,Am,X];KB=[F,Dm,Am,F,C,C,X,Dm]
    def tanz(a,K,mel,v,n=24):
        for h in range(n//3):
            bs,ch=K[h%8];t=a+h*3*q;M.add(laute(bs),t,.62,-.3,.2)
            for j,x in((1,ch[0]),(1,ch[1]),(2,ch[1]),(2,ch[2])):M.add(laute(x),t+j*q+.012*r3.random(),.26,-.25,.2)
            if v:
                M.add(rahmen(),t,.34 if h%2==0 else .20,.1,.2);M.add(rahmen(),t+2*q,.10,.1,.2)
                for j in range(3):M.add(schelle(.5+.5*(j==0)),t+j*q,.055,.45,.2)
            if v>1:M.add(geige(bs+12,3*q*.95),t,.09,.5,.4);M.add(geige(bs+19,3*q*.95),t,.05,-.5,.4)
        for p,x,l in mel:
            if p>=n:continue
            t=a+p*q;M.add(flute(x+(12 if v else 0),l*q*.88),t,.20 if v else 0,.15,.5);M.add(laute(x),t,.55 if v<1 else .30,.1,.3)
            if v>1:M.add(flute(x+(3 if x in(74,76,81,83) else 4)-12+12,l*q*.88),t,.07,-.35,.5)
    tanz(0,KA,A,0);tanz(6,KA,A,1);tanz(12,KB,B,1);tanz(18,KB,B,2)
    for i,(x,l) in enumerate([(62,.2),(62,.1),(62,.1),(69,.45),(66,.2),(69,.2),(74,.9)]):
        t=24.1+[0,.25,.375,.5,1,1.25,1.5][i]
        M.add(kornett(x,l),t,.26,-.2,.6);M.add(kornett(x-5 if x!=62 else 57,l),t,.13,.3,.6)
    tanz(27,KA,[(p,x,l) for p,x,l in A if p<12],1,15);M.add(nz(.3,200,1500,.05),27,.35,.2,.3)
    wirbel(M,30.8,31.45,.12);tanz(31.5,KB,B,2);tanz(37.5,KB,B,2,18)
    for i,x in enumerate((50,57,62,66,69,74)):M.add(laute(x),42+i*.045,.5,-.3+i*.12,.5)
    M.add(flute(86,.95),42.05,.17,0,.6);M.add(rahmen(),42,.4,0,.3)
    for a in(6,12,18,31.5,37.5):M.add(schelle(1.5),a,.16,.3,.4)
    finish(M,'d1527',rev=.55)
def glocke(n,d=.9,i=2.2):t=T(d);f=m(n);return np.sin(2*np.pi*f*t+i*np.exp(-t/.12)*np.sin(2*np.pi*f*3.5*t))*np.minimum(t/.002,1)*np.exp(-t/(d*.33))*.5
def e2127():
    M=Mix();q=.375;CH=[(45,[57,60,64,67,71]),(41,[57,60,64,65,69]),(48,[55,59,62,64,67]),(43,[55,59,62,66,69])]
    mel=[(0,76,3),(3,79,1),(4,83,2),(6,81,2),(8,79,3),(11,76,1),(12,74,2),(14,78,2)]
    for i,a,e in seg():
        n=int(round((e-a)/q));
        for b in range(0,n,4):
            bs,ch=CH[(b//4)%4];t=a+b*q;d=min(4,n-b)*q
            for j,x in enumerate(ch):M.add(super_(x,d*.96,1500 if i in(0,4) else 2400,.004)*np.minimum(T(d*.96+.15)[:len(super_(x,d*.96))]/.12,1),t,.055,-.6+j*.3,.5)
            if i>0 or b>7:
                M.add(sine(bs-(0 if bs<44 else 0),.5)[:int((d+.1)*S)],t,.16);M.add(sine(bs+12,.3),t,.10)
        for s in range(n*2):
            t=a+s*q/2;bt=s/2;
            if t>42.7:break
            ch=CH[int(bt//4)%4][1];x=ch[[0,2,4,1,3,2,4,3][s%8]]+12+(12 if s%16>=8 else 0)
            M.add(glocke(x),t,.075,-.5+(s%5)*.25,.7);M.add(glocke(x,.5),t+.28,.028,.5-(s%5)*.25,.7)
            voll=i in(1,2,3,5,6) or(i==4 and t>=27) or(i==0 and t>=3)
            if voll:
                p=s%8
                if p in(0,5):M.add(kick(54,.10,.06),t,.30)
                if p in(2,6):M.add(clap(),t,.13,0,.25);M.add(trom(1),t,.13,0,.25)
                if p in(3,7):M.add(trom(.5),t+q/4,.045,.2,.2)
                M.add(hat(.014),t,.07,.35);M.add(hat(.01),t+q/4,.035,-.35)
        if i in(2,3,5,6):
            for p,x,l in mel:
                if p<n and a+p*q<42.4:M.add(super_(x,l*q*.85,3200,.005),a+p*q,.10,.1,.6);M.add(flute(x,l*q*.9),a+p*q,.10,-.2,.6)
    hits(M,.10)
    for k in range(9):M.add(glocke(84+[0,3,7,10,12,15,12,19,24][k],.4,1),24.15+k*.1,.10,-.6+k*.15,.8)
    for x in(57,64,69,71,76,81,88):M.add(glocke(x,2.4,1.2),42.75,.14,(x%5-2)*.2,.9)
    M.add(crash(),42.75,.16,0,.6);finish(M,'d2127',rev=.6)
def stein(f=1400):return np.sin(2*np.pi*f*T(.1))*np.exp(-T(.1)/.01)+.6*nz(.1,1800,6000,.008)
def e2527():
    M=Mix();q=.75;K=[(40,[59,64,67]),(40,[59,64,67]),(36,[60,64,67]),(38,[57,62,66]),(40,[59,64,67]),(43,[59,62,67]),(45,[60,64,69]),(47,[59,63,66])]
    A=[(0,76),(1.5,79),(2,78),(3,71),(4,76),(5.5,74),(6,72),(7,71),(8,76),(9.5,79),(10,83),(11,81),(12,79),(13,76),(14,75),(15,71)]
    def groove(a,n8,v,off=0):
        for s in range(n8):
            sw=.05 if s%2 else 0;t=a+s*q/2+sw
            bs,ch=K[((s+off)//2)%8]
            if s%2==0:M.add(pizz(bs),t,.50,-.1,.2);M.add(pizz(bs+12),t,.26,-.1,.2)
            else:
                for x in ch:M.add(pizz(x),t,.13,.3,.4)
            if v:
                if s%4==0:M.add(kick(56,.10),t,.26)
                if s%4==2:M.add(snap(),t,.20,.1,.4);M.add(stein(900),t,.10,-.2,.4)
                M.add(stein(1700 if s%2 else 2300),t+q/4+.02,.05,.5,.4);M.add(hat(.012),t,.05,-.3,.2)
            if v>1:M.add(spieluhr(ch[s%3]+24,.8),t,.045,-.5,.7)
        for p,x in A:
            if p<n8 and t<43:M.add(marimba(x,.3),a+p*q/2,.42,.1,.5);M.add(marimba(x-12,.3),a+p*q/2,.16,-.2,.4)
            if p<n8 and v>1:M.add(flute(x,.26),a+p*q/2,.12,-.35,.6)
    for i,a in enumerate((0,6,12,18)): # Pinsel auf Sand
        for k in range(8):M.add(flt(nz(.16,1200,7000,.06),6000),a+.05+k*.2,.10,(-1)**k*.4,.2)
        for x in(76,83,88):M.add(spieluhr(x,1.4),a+1.85,.12,(x-82)*.08,.8)
        groove(a,16,0 if i==0 else 1+(i>1))
    M.add(nz(.12,300,2500,.02),24.2,.25,0,.2)
    for k,x in enumerate((64,71,76,83)):M.add(glocke(x,1.3,.8),24.9+k*.16,.20,-.3+k*.2,.8)
    for k in range(4):M.add(stein(2600),25.5+k*.375,.10,.3,.4)
    groove(27,12,1);wirbel(M,30.9,31.4,.07);groove(31.5,16,2);groove(37.5,14,2)
    for x in(40,52,59,64,67,71,76,88):M.add(marimba(x,.7),42.75,.26,0,.7)
    M.add(beck(),42.75,.14,0,.6)
    for a in(12,18,31.5,37.5):M.add(beck(),a,.12,.2,.5)
    finish(M,'d2527',rev=.6)
if __name__=='__main__':
    for k in sys.argv[1:] or['1527','2127','2527']:globals()['e'+k]()
