# Musik zu 1489, 1027, 80, 2560 v. Chr., Hoehle, Dinos, Erde – eigene Kompositionen, alles selbst erzeugt
import sys,numpy as np
from audio_sprung import *
r4=np.random.default_rng(21)
def tom(f=80,d=.22,g=1):t=T(d*3);return (np.sin(2*np.pi*(f*t+f*.5*.035*(1-np.exp(-t/.035))))*np.exp(-t/d)+.35*nz(d*3,250,1800,.018)[:len(t)])*np.minimum(t/.001,1)*g
def horn(n,d,g0=.94):t=T(d+.15);f=m(n)*(g0+(1-g0)*(1-np.exp(-t/.05)));p=2*np.pi*np.cumsum(f)/S;return sum(np.sin(h*p)*.66**(h-1) for h in range(1,9))*np.minimum(t/.05,1)*np.where(t<d,1,np.exp(-(t-d)/.05))*.24
def chor(n,d):
    t=T(d+.3);y=sum(saw(m(n)*(1+.004*np.sin(2*np.pi*(4.5+j*.3)*t+j)*0+j*.0025),t) for j in(-1,0,1));y=flt(y,[380,760],'band')*1.0+flt(y,[950,1400],'band')*.4;return y*np.minimum(t/.12,1)*np.where(t<d,1,np.exp(-(t-d)/.12))*.5
tek=lambda:nz(.12,1800,7000,.014)+.4*stein(1100)[:int(.1*S)].sum()*0
def spiel(M,a,n,q,K,per,mel,v,I):
    "n Schläge; K Akkorde je per Schläge; I: Instrumente als Funktionen"
    for b in range(n*2):
        t=a+b*q/2;bs,ch=K[int(b/2//per)%len(K)]
        if t>42.8:break
        I['begl'](M,t,b,bs,ch,v,q)
        if v>0:I['trom'](M,t,b,v,q)
    for p,x,l in mel:
        if p<n and a+p*q<42.4:I['mel'](M,a+p*q,x,min(l,n-p)*q,v)
def bau(name,q,K,per,A,B,I,fx,ende,rev=.5,vs=(0,1,1,2),kf=27):
    M=Mix();s=lambda d:int(round(d/q));spiel(M,0,s(6),q,K,per,A,vs[0],I);spiel(M,6,s(6),q,K,per,A,vs[1],I);spiel(M,12,s(6),q,K,per,B,vs[2],I);spiel(M,18,s(6),q,K,per,B,vs[3],I)
    fx(M);spiel(M,kf,s(31.5-kf-.375),q,K,per,[z for z in A if z[0]<s(4.1)],1,I);wirbel(M,31.0,31.45,.05)
    spiel(M,31.5,s(6),q,K,per,B,2,I);spiel(M,37.5,s(5.25),q,K,per,A,2,I);ende(M)
    for x in(6,12,18,31.5,37.5):M.add(beck(),x,.09,.2,.5)
    finish(M,name,rev=rev)
def e1489():
    q=.25;K=[(43,[59,62,67]),(48,[60,64,67]),(43,[59,62,67]),(50,[57,62,66]),(40,[59,64,67]),(48,[60,64,67]),(45,[57,60,64]),(50,[57,62,66])]
    A=[(0,79,3),(3,83,3),(6,81,2),(8,79,1),(9,76,3),(12,74,2),(14,76,1),(15,79,2),(17,81,1),(18,78,3),(21,74,3)];B=[(0,83,2),(2,84,1),(3,83,2),(5,79,1),(6,84,2),(8,83,1),(9,81,3),(12,81,2),(14,79,1),(15,76,3),(18,78,2),(20,76,1),(21,74,3)]
    def begl(M,t,b,bs,ch,v,q):
        if b%2:return
        i=b//2%6;M.add(laute(bs if i==0 else ch[[0,0,1,2,1,2][i]]),t,.55 if i==0 else .30,-.25,.3)
    def trm(M,t,b,v,q):
        if v>1 and b%6==0:M.add(schelle(.6),t,.06,.4,.3)
        if v>1 and b%12==0:M.add(rahmen(),t,.16,0,.3)
    def mel(M,t,x,l,v):
        M.add(laute(x),t,.55,.15,.4)
        if v>0:M.add(flute(x,l*.9),t,.15,.2,.6)
        if v>1:M.add(geige(x-12,l*.95),t,.13,-.35,.6)
    def fx(M):
        for k in range(20):M.add(nz(.06,2500,7000,.02),24.1+k*.062+.02*r4.random(),.05,.3,.1)
        for k,x in enumerate((74,79,83,86,91)):M.add(spieluhr(x,1.2),25.5+k*.1,.14,-.4+k*.2,.7)
    def ende(M):
        for k,x in enumerate((43,55,59,62,67,71,79)):M.add(laute(x),42.5+k*.045,.45,-.3+k*.1,.5)
        M.add(geige(67,.6),42.5,.14,0,.6)
    bau('d1489',q,K,3,A,B,dict(begl=begl,trom=trm,mel=mel),fx,ende,.6)
def e1027():
    q=.375;K=[(38,[62,65,69]),(38,[62,65,69]),(36,[60,64,67]),(33,[57,64,69])];A=[(0,74,2),(2,69,1),(3,72,1),(4,74,3),(8,76,1),(9,77,1),(10,76,1),(11,72,1),(12,74,2),(14,72,1),(15,69,1)];B=[(0,81,2),(2,79,1),(3,77,1),(4,79,2),(6,76,2),(8,77,1),(9,76,1),(10,74,1),(11,72,1),(12,69,2),(14,72,1),(15,74,1)]
    def begl(M,t,b,bs,ch,v,q):
        if b%8==0:
            M.add(chor(bs+12,q*3.8),t,.20,-.3,.6);M.add(chor(bs+19,q*3.8),t,.14,.3,.6)
        M.add(laute([bs+12,ch[0],ch[2],ch[1]][b%4]),t,.30,(-1)**b*.3,.3)
    def trm(M,t,b,v,q):
        if b%8 in(0,3,4):M.add(tom(72,.16),t,.36 if b%8!=3 else .22,-.1,.3)
        if b%8==6:M.add(tom(110,.12),t,.24,.2,.3)
        if v>1:M.add(schelle(.6 if b%2 else 1),t,.05,.4,.2)
        if b%8==4:M.add(clap(),t,.09,.1,.4)
    def mel(M,t,x,l,v):
        if v<1:M.add(flute(x,l*.9),t,.18,.1,.6)
        else:
            M.add(geige(x-12,l*.95),t,.22,.15,.5);M.add(geige(x-24,l*.95),t,.10,-.2,.5)
            if v>1:M.add(flute(x,l*.9),t,.12,-.3,.6)
    def fx(M):
        for x,d,t in((50,.7,24.1),(57,.9,24.85)):M.add(horn(x,d),t,.55,0,.8);M.add(horn(x+.07,d),t,.35,.3,.8)
        for k in range(4):M.add(tom(66,.2),26+k*.25,.25+.05*k,0,.4)
    def ende(M):
        for x in(38,50,57,62):M.add(horn(x,.6),42.5,.22,0,.7)
        M.add(tom(60,.3),42.5,.5,0,.5)
    bau('d1027',q,K,4,A,B,dict(begl=begl,trom=trm,mel=mel),fx,ende,.6)
def e0080():
    q=.5;K=[(36,[60,64,67]),(34,[58,62,65]),(36,[60,64,67]),(41,[60,65,69]),(43,[59,62,67]),(36,[60,64,67])];A=[(0,72,1.5),(1.5,72,.5),(2,76,1),(3,79,1),(4,77,1),(5,74,1),(6,76,1.5),(7.5,74,.5),(8,72,1),(9,74,1),(10,79,1),(11,72,1)];B=[(0,79,1.5),(1.5,79,.5),(2,84,1),(3,83,.5),(3.5,81,.5),(4,79,1),(5,77,1),(6,76,.5),(6.5,77,.5),(7,79,1),(8,81,.5),(8.5,79,.5),(9,77,1),(10,74,1),(11,72,1)]
    def begl(M,t,b,bs,ch,v,q):
        if b%2==0:M.add(pizz(bs+12),t,.40,-.2,.2)
        M.add(laute(ch[[0,2,1,2][b%4]]),t,.26,.3,.3)
        if v>1 and b%4==0:
            for x in ch:M.add(horn(x-12,q*1.4),t,.10,-.2,.4)
    def trm(M,t,b,v,q):
        if b%4==0:M.add(tom(78,.14),t,.32,0,.2)
        if b%4 in(2,3):M.add(trom(.9),t,.12 if b%4==2 else .07,.15,.2)
        if v>1:M.add(trom(.4),t+q/4,.05,.15,.2)
    def mel(M,t,x,l,v):
        if v<1:M.add(kornett(x-12,l*.85),t,.28,.1,.6)
        else:M.add(kornett(x-12,l*.85),t,.30,.1,.5);M.add(horn(x-24,l*.85),t,.16,-.3,.5);M.add(kornett(x-(17 if x%12 in(0,7) else 16),l*.85),t,.10,.4,.5)
    def fx(M):
        for x,d,t in((60,.18,24.1),(60,.1,24.35),(60,.1,24.5),(67,.5,24.65),(64,.2,25.25),(67,.2,25.5),(72,.9,25.75)):M.add(kornett(x,d),t,.34,-.2,.7);M.add(kornett(x-5,d),t,.18,.3,.7)
    def ende(M):
        for x in(36,48,55,60,64,67,72):M.add(horn(x,.6),42.5,.16,0,.6)
        M.add(beck(),42.5,.16,0,.5);M.add(tom(66,.25),42.5,.4,0,.4)
    bau('d0080',q,K,2,A,B,dict(begl=begl,trom=trm,mel=mel),fx,ende,.6)
def ev2560():
    q=.375;K=[(40,[59,64,68]),(40,[59,64,68]),(41,[60,65,69]),(40,[59,64,68])];A=[(0,76,1),(1,77,.5),(1.5,76,.5),(2,80,2),(4,81,1),(5,80,.5),(5.5,77,.5),(6,76,2),(8,81,1),(9,83,.5),(9.5,81,.5),(10,80,1),(11,77,1),(12,80,.5),(12.5,77,.5),(13,76,1),(14,74,1),(15,76,1)];B=[(0,83,1),(1,84,.5),(1.5,83,.5),(2,81,1),(3,80,1),(4,81,.5),(4.5,80,.5),(5,77,1),(6,80,2),(8,84,1),(9,83,1),(10,81,.5),(10.5,80,.5),(11,77,1),(12,76,.5),(12.5,77,.5),(13,80,1),(14,77,1),(15,76,1)]
    def begl(M,t,b,bs,ch,v,q):
        i=b%8;M.add(laute([bs,ch[0],ch[1],ch[2],bs+12,ch[2],ch[1],ch[0]][i]),t,.50 if i==0 else .28,-.3+.08*i,.4)
        if b%16==0 and v:M.add(geige(bs+12,q*7.6),t,.06,-.4,.6);M.add(geige(bs+19,q*7.6),t,.05,.4,.6)
    def trm(M,t,b,v,q):
        i=b%8
        if i in(0,4,5) and not(i==5 and v<2):M.add(tom(88,.13),t,.32 if i!=5 else .18,0,.2)
        if i in(1,3,6):M.add(tek(),t,.16,.2,.25)
        if v>1:M.add(tek(),t+q/4,.05,.3,.2);M.add(schelle(.8),t,.05,-.4,.2)
    def mel(M,t,x,l,v):
        M.add(flute(x-12 if v<1 else x,l*.93),t,.24,.1,.7)
        if v>1:M.add(geige(x-12,l*.93),t,.14,-.3,.5)
    def fx(M):
        M.add(np.sin(2*np.pi*98*T(2.4))*np.exp(-T(2.4)/.7)+.5*np.sin(2*np.pi*151*T(2.4))*np.exp(-T(2.4)/.5)+.3*np.sin(2*np.pi*233*T(2.4))*np.exp(-T(2.4)/.35),24.1,.24,0,.7)
        for k,x in enumerate((64,65,68,69,71,72,74,76)):M.add(laute(x),25.1+k*.1,.3,-.4+k*.1,.5)
        for k in range(3):M.add(stein(1500),26.2+k*.25,.14,.3,.4)
    def ende(M):
        for x in(40,52,59,64,68,76):M.add(laute(x),42.5,.40,0,.5)
        M.add(tom(80,.25),42.5,.4,0,.4);M.add(flute(76,.6),42.5,.18,0,.6)
    bau('dv2560',q,K,4,A,B,dict(begl=begl,trom=trm,mel=mel),fx,ende,.6)
def ehoehle():
    q=.375;K=[(33,[57,64]),(33,[57,64]),(36,[60,67]),(31,[55,62])];A=[(0,81,1),(1.5,84,.5),(2,81,1),(3,79,1),(4,76,2),(8,79,1),(9.5,81,.5),(10,79,1),(11,76,1),(12,74,1),(13,76,2)];B=[(0,88,1),(1,86,.5),(1.5,84,.5),(2,86,1),(3,84,1),(4,81,2),(6,84,1),(7,81,1),(8,79,1),(9,81,.5),(9.5,84,.5),(10,81,1),(11,79,1),(12,76,1),(13,79,1),(14,81,2)]
    def begl(M,t,b,bs,ch,v,q):
        if b%8==0:M.add(chor(bs+24,q*1.6),t,.24,-.2,.6);M.add(chor(bs+12,q*1.6),t,.16,.2,.6)
        if b%8==5 and v:M.add(chor(bs+27 if b%16>8 else bs+24,q*.4),t,.22,.1,.5)
        if b%2==0:M.add(marimba(ch[b//2%2],.16),t,.30,.25,.3)
    def trm(M,t,b,v,q):
        i=b%8
        if i in(0,3,6):M.add(tom(70,.17),t,.34,-.1,.3)
        if i in(2,4,7):M.add(tom(104,.11),t,.20,.2,.3)
        M.add(stein([2100,1500,1800,1300][b%4]),t,.09,(-1)**b*.4,.4)
        if v>1:M.add(stein(2500),t+q/4,.05,.5,.4)
        if i==4:M.add(clap(),t,.09,0,.4)
    def mel(M,t,x,l,v):M.add(flute(x-(12 if v<1 else 0),l*.85),t,.24,.05,.8)
    def fx(M):
        for k in range(12):M.add(stein(1500+400*r4.random()),24.1+k*.17+.03*r4.random(),.16,-.4+.07*k,.5)
        M.add(chor(57,.35),26.1,.4,0,.6);M.add(chor(52,.5),26.5,.4,0,.6)
    def ende(M):
        M.add(tom(64,.3),42.5,.5,0,.5);M.add(chor(57,.35),42.5,.35,0,.6);M.add(chor(45,.35),42.5,.25,0,.6);M.add(flute(81,.5),42.5,.16,0,.7)
    bau('dhoehle',q,K,4,A,B,dict(begl=begl,trom=trm,mel=mel),fx,ende,.7)
def edino():
    q=.375;K=[(36,[60,64,70]),(36,[60,64,70]),(41,[60,63,69]),(43,[59,65,67])];A=[(0,72,.5),(.5,75,.5),(1,76,1),(2.5,79,.5),(3,76,1),(4,72,.5),(5,70,.5),(5.5,72,1),(8,77,.5),(8.5,80,.5),(9,81,1),(10.5,84,.5),(11,81,1),(12,79,.5),(12.5,77,.5),(13,74,.5),(13.5,71,.5),(14,72,1.5)];B=[(0,84,.5),(1,82,.5),(1.5,79,.5),(2,76,.5),(2.5,79,.5),(3,82,1),(4,84,.5),(5,87,.5),(5.5,84,.5),(6,82,1),(8,81,.5),(8.5,84,.5),(9,87,1),(10,84,.5),(10.5,81,.5),(11,77,1),(12,79,.5),(12.5,81,.5),(13,83,.5),(13.5,86,.5),(14,84,1.5)]
    def begl(M,t,b,bs,ch,v,q):
        i=b%8
        if i in(0,3,6):M.add(horn(bs+(0 if i!=6 else 7),q*.38),t,.42,-.1,.15)
        if i in(2,5,7):
            for j,x in enumerate(ch):M.add(marimba(x,.10),t,.18,-.3+.3*j,.3)
    def trm(M,t,b,v,q):
        i=b%8
        if i in(0,5):M.add(kick(56,.11,.05),t,.30)
        if i in(2,6):M.add(snap(),t,.22,.1,.3);M.add(trom(.8),t,.08,0,.2)
        M.add(tom([190,150,170,130][b%4],.06),t+(q/4 if b%2 else 0),.11,(-1)**b*.5,.3)
        if v>1:M.add(hat(.012),t+q/4,.05,.4)
    def mel(M,t,x,l,v):
        M.add(marimba(x,.26),t,.42,.1,.4)
        if v>1:M.add(kornett(x-12,l*.7),t,.15,-.3,.4)
        elif v:M.add(flute(x,l*.7),t,.10,-.3,.5)
    def roar(d=1.3):t=T(d);f=95*(1+.5*np.sin(np.pi*t/d))*(1+.03*np.sin(2*np.pi*27*t));p=np.cumsum(f)/S;y=2*(p%1)-1;y=np.tanh(3*(flt(y,[220,1500],'band')+.35*flt(r4.standard_normal(len(t)),[300,2200],'band')));return y*np.sin(np.pi*np.minimum(t/d,1))**.6*(.75+.25*np.sin(2*np.pi*27*t))
    def fx(M):
        for k in range(3):M.add(tom(58,.25),24.1+k*.5,.42,0,.4)
        M.add(roar(),25.5,.26,0,.6)
    def ende(M):
        for x in(36,48,60,64,70,72):M.add(horn(x,.3),42.5,.15,0,.4)
        M.add(marimba(84,.4),42.5,.4,0,.5);M.add(kick(54,.14),42.5,.35);M.add(roar(.9),42.55,.12,0,.6)
    bau('ddino',q,K,4,A,B,dict(begl=begl,trom=trm,mel=mel),fx,ende,.45)
def eerde():
    q=.75;K=[(38,[57,62,65,69]),(34,[58,62,65,70]),(41,[57,60,65,69]),(36,[55,60,64,67])];A=[(0,74,2),(2,77,1),(3,76,1),(4,72,3),(7,74,1)];B=[(0,81,1.5),(1.5,79,.5),(2,77,1),(3,79,1),(4,84,2),(6,79,1),(7,76,1)]
    def begl(M,t,b,bs,ch,v,q):
        if b%4==0:
            d=q*1.95
            for j,x in enumerate(ch):M.add(super_(x,d,1300 if v<2 else 2400,.005)*np.minimum(T(d+.15)/.25,1)[:len(super_(x,d))],t,.075,-.6+.4*j,.6)
            M.add(sine(bs,.55)[:int(1.6*S)],t,.13);M.add(sine(bs+12,.4),t,.10)
        for z in(0,1):M.add(glocke(ch[(b*2+z)%4]+12+(12 if b%4>1 else 0),.7),t+z*q/4,.06,-.5+.3*((b+z)%4),.7)
    def trm(M,t,b,v,q):
        i=b%4
        if i in(0,3):M.add(tom(60,.24),t,.36 if i==0 else .20,-.1,.4)
        if i==2:M.add(tom(92,.18),t,.24,.15,.4);M.add(clap(),t,.10,0,.5)
        if v>1:
            for z in range(3):M.add(tom(150,.05),t+z*q/8+.0,.08,.4-.2*z,.3)
            M.add(hat(.014),t+q/4,.05,.3)
    def mel(M,t,x,l,v):
        M.add(horn(x-12,l*.92),t,.20,.1,.6)
        if v>0:M.add(super_(x,l*.9,2600,.005),t,.10,-.2,.6)
        if v>1:M.add(chor(x-12,l*.9),t,.12,.3,.7)
    def fx(M):
        M.add(flt(r4.standard_normal(int(2.8*S)),[60,420],'band')*np.sin(np.pi*T(2.8)/2.8)[:int(2.8*S)],24.05,.30,0,.4)
        for k in range(16):M.add(nz(.05,1500,7000,.008),24.2+2.4*r4.random(),.12,r4.random()*1.4-.7,.3)
        M.add(rise(1.0),25.95,.16,0,.4)
    def ende(M):
        for x in(38,50,57,62,65,69,74):M.add(horn(x,.7),42.4,.13,0,.7)
        M.add(tom(56,.35),42.4,.45,0,.6);M.add(crash(),42.4,.13,0,.6)
    bau('derde',q,K,2,A,B,dict(begl=begl,trom=trm,mel=mel),fx,ende,.7)
if __name__=='__main__':
    for k in sys.argv[1:] or['1489','1027','0080','v2560','hoehle','dino','erde']:globals()['e'+k]()
