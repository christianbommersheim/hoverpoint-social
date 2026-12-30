# 1910 Ragtime-Klavier (160), 1905 Spieluhr-Walzer (180), 1895 Drehorgel-Polka (160) – eigene Kompositionen, alles selbst erzeugt
import numpy as np,sys
from audio_dek import *
r2=np.random.default_rng(3)
def klavier(n,d,v=1):
    t=T(max(.5,d*2.4));f=m(n);y=np.zeros(len(t));B=.00018*2**((n-60)/14)
    for cent in(-7,0,6):
        g=f*2**(cent/1200)
        for h in range(1,11):
            fh=g*h*np.sqrt(1+B*h*h)
            if fh<9000:y+=np.sin(2*np.pi*fh*t+r2.random()*6)*(.62**(h-1))*(1+.5*(h in(2,3)))*np.exp(-t*(1.6+h*.8+(n-48)*.05))
    y+=flt(r2.standard_normal(len(t)),[900,4200],'band')*np.exp(-t/.007)*.9
    return y*np.minimum(t/.0015,1)*np.where(t<d,1,np.exp(-(t-d)/.07))*.22*v
def spieluhr(n,d=1.3):
    t=T(d);f=m(n);return (np.sin(2*np.pi*f*t)*np.exp(-t/.55)+.42*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.16)+.22*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/.06)+.10*np.sin(2*np.pi*f*8.9*t)*np.exp(-t/.025))*np.minimum(t/.0012,1)*.5
def pizz(n):t=T(.5);f=m(n);return sum(np.sin(2*np.pi*f*h*t)*.5**(h-1)*np.exp(-t*(6+h*5)) for h in range(1,7))*np.minimum(t/.003,1)*.6
def geige(n,d):
    t=T(d+.15);f=m(n)*(1+.0055*np.sin(2*np.pi*5.7*t)*np.minimum(t/.15,1));y=sum(2*((np.cumsum(f*(1+q))/S+r2.random())%1)-1 for q in(-.0035,0,.003));return flt(flt(y,[180,3800],'band'),5200)*np.minimum(t/.05,1)*np.where(t<d,1,np.exp(-(t-d)/.05))*.25
def pfeife(n,d,art=0):
    t=T(d+.05);f=m(n)*(1+.004*np.sin(2*np.pi*6.3*t));p=2*np.pi*np.cumsum(f)/S;H=[(1,1),(2,.32),(3,.42),(4,.14),(5,.18),(6,.06),(7,.07)] if art==0 else [(1,1),(2,.75),(3,.6),(4,.45),(5,.32),(6,.22),(8,.12)]
    y=sum(a*np.sin(h*p) for h,a in H if m(n)*h<11000);y+=flt(r2.standard_normal(len(t)),[1500,6000],'band')*(.5*np.exp(-t/.018)+.035);return y*(1+.10*np.sin(2*np.pi*6.3*t))*np.minimum(t/.012,1)*np.where(t<d,1,np.exp(-(t-d)/.014))*.3
def kornett(n,d):t=T(d+.08);f=m(n)*(1+.006*np.sin(2*np.pi*5.5*t)*np.minimum(t/.12,1));p=2*np.pi*np.cumsum(f)/S;br=np.minimum(t/.05,1);return sum(np.sin(h*p)*.72**(h-1)*br**(h*.5) for h in range(1,10) if m(n)*h<10000)*np.minimum(t/.02,1)*np.where(t<d,1,np.exp(-(t-d)/.03))*.22
trom=lambda g=1:nz(.16,900,8000,.045)*g+np.pad(np.sin(2*np.pi*185*T(.1))*np.exp(-T(.1)/.03)*.5*g,(0,len(T(.16))-len(T(.1))))
beck=lambda:nz(.5,3500,13000,.13)
holz=lambda f=900:np.sin(2*np.pi*f*T(.08))*np.exp(-T(.08)/.014)
def wirbel(M,a,e,g=.10):
    t=a
    while t<e:M.add(trom(.5+.5*(t-a)/(e-a)),t,g*(.4+.6*(t-a)/(e-a)),0,.2);t+=.042
def knistern(M,g=.02):
    for k in range(260):M.add(nz(.012,1500,9000,.0015),r2.random()*43,g*(.3+r2.random()),r2.random()*1.4-.7)
def schluss(M,f,t):
    for i,x in enumerate(f):M.add(x,t,1,0,.4)
def e10():
    M=Mix();q=.375
    # Akkorde je 2 Schläge, 16 Schläge je Szene
    P1=[(48,[60,64,67]),(43,[60,64,67]),(45,[61,64,67]),(40,[61,64,67]),(50,[60,62,66]),(45,[60,62,66]),(43,[59,62,65]),(48,[60,64,67])]
    P2=[(41,[60,65,69]),(41,[60,65,69]),(42,[60,63,66]),(42,[60,63,66]),(43,[60,64,67]),(45,[61,64,67]),(50,[60,62,66]),(43,[59,62,65])]
    # rechte Hand: Achtel-Raster (32 je Szene), eigene Melodie mit typischem Ragtime-Versatz
    A=[(0,76),(1,79),(3,84),(4,79),(6,76),(7,79),(8,81),(9,85),(11,88),(12,85),(14,81),(15,79),(16,78),(17,81),(19,86),(20,81),(22,78),(23,81),(24,79),(25,83),(27,86),(28,83),(29,84),(31,79)]
    B=[(0,81),(1,84),(3,89),(4,88),(5,86),(7,84),(8,81),(9,84),(11,87),(12,84),(14,81),(15,78),(16,79),(17,84),(19,88),(20,85),(21,88),(23,91),(24,90),(25,86),(27,84),(28,83),(29,86),(30,89),(31,86)]
    def block(a,n,P_,mel,voll,band,ab=0):
        for b in range(ab,n):
            t=a+b*q;bs,ch=P_[(b//2)%8]
            if b%2==0:M.add(klavier(bs-12,.3),t,.55,-.35,.12);M.add(klavier(bs,.3),t,.42,-.35,.12)
            else:
                for x in ch:M.add(klavier(x,.14),t,.24,-.15,.15)
            if band:
                M.add(holz(1100 if b%4 else 820),t,.07,.5,.2)
                if b%2:M.add(trom(.7),t,.07,.2,.15)
                if b%2==0:M.add(sine(bs-12,.09),t,.10)
        for p,x in mel:
            if p<ab*2 or p>=n*2:continue
            t=a+p*q/2;M.add(klavier(x,.2),t,.62,.25,.2);M.add(klavier(x-12,.2),t,.30,.2,.2)
            if voll:M.add(kornett(x-12,.15),t,.13,-.45,.4)
    block(0,16,P1,A,0,0);block(6,16,P1,A,0,1);block(12,16,P2,B,0,1);block(18,16,P2,B,1,1);block(27,10,P1,A[:20],0,1)
    block(31.5,16,P2,B,1,1);block(37.5,12,P1,[(p,x) for p,x in A if p<24],1,1)
    for p,x in[(0,83),(1,84),(2,86),(3,88)]:M.add(klavier(x,.2),42+p*q/2,.6,.2,.2)
    for x in(36,48,55,60,64,67,72,84,96):M.add(klavier(x,1.1),42.75,.42,0,.4)
    for x in(60,64,67,72):M.add(kornett(x,.5),42.75,.10,0,.5)
    M.add(beck(),42.75,.20,0,.5)
    for i in range(7):M.add(nz(.09,500,4500,.03),24.08+i*.1,.16*(1-i*.05),(-1)**i*.6,.2) # Zeitung wirbelt
    M.add(trom(1.3),24.78,.25,0,.3)
    for i in range(4):M.add(klavier(60+[0,3,6,9][i],.12),25.2+i*.28,.4,0,.3);M.add(klavier(72+[0,3,6,9][i],.12),25.2+i*.28,.3,0,.3)
    M.add(beck(),27,.18,.2,.4);wirbel(M,30.85,31.42);M.add(beck(),31.5,.24,0,.5)
    for a in(6,12,18,37.5):M.add(beck(),a,.14,.2,.4)
    knistern(M);finish(M,'d10',rev=.32)
def e05():
    M=Mix();q=1/3;K={'G':(43,[59,62,67]),'D':(38,[60,62,66]),'E':(40,[59,64,67]),'C':(36,[60,64,67]),'A':(45,[60,64,67]),'H':(47,[59,62,66])}
    # Takte je Szene (6), Melodie als (Viertel,Ton,Länge)
    F1=['G','G','D','D','C','D'];F2=['E','E','A','D','D','G']
    A=[(0,86,2),(2,83,1),(3,79,2),(5,83,1),(6,81,1),(7,84,1),(8,86,1),(9,90,2),(11,86,1),(12,88,1),(13,86,1),(14,84,1),(15,81,2),(17,86,1)]
    B=[(0,88,1),(1,87,1),(2,88,1),(3,91,2),(5,88,1),(6,86,1),(7,84,1),(8,81,1),(9,78,2),(11,81,1),(12,84,1),(13,86,1),(14,90,1),(15,91,3)]
    def walz(a,F,mel,st,n=18):
        for b in range(n):
            t=a+b*q;bs,ch=K[F[(b//3)%6]]
            if b%3==0:M.add(pizz(bs),t,.55,-.2,.3);M.add(pizz(bs+12),t,.25,-.2,.3)
            elif st:
                for x in ch:M.add(pizz(x),t,.15,.35,.4)
            else:
                for x in ch:M.add(spieluhr(x+12,.5),t,.07,.35,.4)
        for p,x,l in mel:
            if p>=n:continue
            t=a+p*q;M.add(spieluhr(x),t,.30,.1,.6);M.add(spieluhr(x+12,.7),t+.008,.09,-.3,.6)
            if l>=2:M.add(spieluhr(x-3 if x%2 else x-4,.7),t+q,.07,.3,.6)
            if st>1:M.add(geige(x-12,l*q*.92),t,.17,-.35,.6);M.add(geige(x-24,l*q*.92),t,.10,.4,.6)
    walz(0,F1,A,0);walz(6,F2,B,1);walz(12,F1,A,2);walz(18,F2,B,2);walz(27,F1,A,1,11);walz(31.5,F1,A,2);walz(37.5,F2,B,2,15)
    for i,x in enumerate((67,71,74,79,83,86,91,95)):M.add(spieluhr(x,1.6),42.5+i*.045,.22,-.5+i*.14,.7)
    M.add(pizz(43),42.5,.6,0,.4);M.add(geige(67,.8),42.5,.14,-.3,.6);M.add(geige(74,.8),42.5,.12,.3,.6)
    M.add(nz(.35,400,3000,.10),24.12,.20,-.3,.2)
    for i in range(24):M.add(nz(.05,2500,7000,.016),24.95+i*.085+.02*r2.random(),.05,.3,.05) # Feder kratzt
    M.add(trom(1.2),24.62,.20,.3,.2) # Poststempel
    for i in range(10):M.add(spieluhr([79,83,86,91,95][i%5]+(12 if i>4 else 0),.8),30.72+i*.07,.05+.012*i,0,.6)
    M.add(trom(1.1),27.1,.14,0,.2);knistern(M,.010);finish(M,'d05x',rev=.6)
def e1895():
    M=Mix();q=.375;K={'F':(41,[60,65,69]),'C':(36,[58,60,64]),'B':(46,[62,65,70]),'D':(38,[62,66,69]),'g':(43,[62,67,70])}
    F1=['F','F','C','C','C','C','F','F'];F2=['B','B','F','F','g','C','F','F']
    A=[(0,84,1),(1,86,1),(2,84,1),(3,81,1),(4,77,2),(6,81,1),(7,84,1),(8,82,1),(9,84,1),(10,82,1),(11,79,1),(12,76,2),(14,79,1),(15,82,1),(16,81,1),(17,82,1),(18,84,1),(19,86,1),(20,88,2),(22,84,1),(23,82,1),(24,81,1),(25,84,1),(26,89,2),(28,84,2),(30,81,2)]
    B=[(0,86,1),(1,89,1),(2,94,2),(4,93,1),(5,91,1),(6,89,1),(7,86,1),(8,84,1),(9,89,1),(10,93,2),(12,91,1),(13,89,1),(14,86,1),(15,84,1),(16,82,1),(17,86,1),(18,91,2),(20,88,1),(21,91,1),(22,88,1),(23,84,1),(24,89,1),(25,84,1),(26,81,1),(27,84,1),(28,89,2),(30,89,1)]
    def polka(a,F,mel,v,n=16):
        for b in range(n):
            t=a+b*q;bs,ch=K[F[(b//2)%8]]
            if b%2==0:M.add(pfeife(bs,.17,1),t,.30,-.2,.25);M.add(pfeife(bs+12,.17,1),t,.16,-.2,.25)
            for z in(0,.5):
                if b%2 or z:
                    for x in ch:M.add(pfeife(x,.09),t+z*q,.085,.25,.3)
            if v:
                if b%2==0:M.add(kick(58,.09),t,.24)
                else:M.add(trom(.9),t,.11,.2,.2);M.add(beck(),t,.05,.3,.2)
        for p,x,l in mel:
            if p>=2*n:continue
            t=a+p*q/2
            if l==2 and v>1:
                for z in range(6):M.add(pfeife(x+(2 if z%2 else 0),.055),t+z*.062,.24,.05,.45)
            else:M.add(pfeife(x,l*q/2*.86),t,.26,.05,.45)
            M.add(pfeife(x-12,l*q/2*.86,1),t,.09,-.35,.45)
            if v>1:M.add(spieluhr(x+12,.4),t,.05,.5,.4);M.add(pfeife(x-(4 if x%3 else 3),l*q/2*.8),t,.09,.4,.4)
    polka(0,F1,A,0);polka(6,F1,A,1);polka(12,F2,B,1);polka(18,F2,B,2);polka(27,F1,A,1,10);polka(31.5,F2,B,2);polka(37.5,F1,[z for z in A if z[0]<26],2,13)
    for x in(41,53,65,69,72,77,81,84,89):M.add(pfeife(x,.75),42.56,.13,0,.5)
    M.add(beck(),42.56,.24,0,.5);M.add(kick(55,.12),42.56,.35)
    # Dampfmaschine
    for i in range(7):M.add(nz(.22,700,6000,.06),24.35+i*.36*(1-.05*i),.14,(-1)**i*.5,.3);M.add(kick(70,.05),24.35+i*.36*(1-.05*i),.16)
    tt=T(.8);M.add((np.sin(2*np.pi*1180*tt)+.8*np.sin(2*np.pi*1490*tt)+.25*r2.standard_normal(len(tt)))*np.minimum(tt/.05,1)*np.minimum((.8-tt)/.15,1),26.1,.06,.2,.7)
    M.add(beck(),27,.18,0,.4);wirbel(M,30.85,31.42);M.add(beck(),31.5,.22,0,.5)
    for a in(6,12,18,37.5):M.add(beck(),a,.14,.2,.4)
    knistern(M,.012);finish(M,'d1895',rev=.42)
if __name__=='__main__':
  for k in sys.argv[1:] or['10','05','1895']:globals()['e'+k]()
