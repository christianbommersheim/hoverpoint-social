# Ton für die Uhr-Reels (uhr.html?v=a…j). Eigene Synthese, keine Fremdmusik.
# ✨ 22.12.2026 (Christian: „Die Musikuntermalung ist nicht gut, das muss
# irgendwie dynamischer sein“): neu gebaut als treibender House-/Future-Pop-
# Groove (120–128 BPM) mit Dramaturgie statt Dauerschleife:
#   • Jeder Schnitt landet auf einem Treffer (Crash + Sub-Impact), davor ein
#     Aufbau (Snare-Wirbel, Rauschen, steigender Ton).
#   • Wechsel aus vollen Abschnitten (4/4-Kick, Clap, offene Hi-Hats, Bass,
#     Akkord-Stabs, Lead-Hook) und kurzen Breakdowns (Pad, gefiltert) -- so
#     bleibt es spannend, ohne zu nerven.
#   • Bass und Akkorde „pumpen“ mit der Kick (Sidechain).
#   • Brummen und Tipps der Uhr (UI-Töne) drücken die Musik kurz weg
#     (Ducking), damit sie hörbar bleiben.
import numpy as np
exec(open('audio.py').read().split('import json,sys')[0])

def saw(f,t):return 2*((f*t)%1)-1
def supersaw(n,d,cut=2600,det=(-.18,-.08,0,.08,.18)):
    t=T(d);f=m(n);y=sum(saw(f*2**(c/12),t+k*.0013) for k,c in enumerate(det))/len(det)
    return flt(y,cut)
from functools import lru_cache
@lru_cache(None)
def _stab(n_list,d,cut):
    t=T(d*1.6);y=sum(supersaw(n,d*1.6,cut) for n in n_list)/len(n_list)
    return y*env(t,.004,d*.55)
def stab(n_list,d=.22,cut=3200):return _stab(tuple(n_list),d,cut)
@lru_cache(None)
def kick2():
    t=T(.45);y=np.sin(2*np.pi*(48*t+(150-48)*.035*(1-np.exp(-t/.035))))*env(t,.001,.22)
    y=np.tanh(1.6*y);c=nz(.02,2000,8000,.004);y[:len(c)]+=c*.5;return y
def clap():
    y=np.zeros(int(.3*S))
    for k,o in enumerate((0,.011,.022)):add2(y,nz(.25,900,4200,.02 if k<2 else .09),o,1 if k==2 else .7)
    return y
def add2(y,x,t,g):i=int(t*S);n=min(len(x),len(y)-i);y[i:i+n]+=x[:n]*g
def ohat():return nz(.16,7000,15000,.05,.002)
def shk():return nz(.05,6000,12000,.012,.003)
def crash(d=1.6):t=T(d);return flt(r.standard_normal(len(t)),6000,'high')*env(t,.002,.32)
@lru_cache(None)
def bass2(n,d):t=T(d);f=m(n);y=np.tanh(2.2*(saw(f,t)*.6+np.sin(2*np.pi*f*t)));return flt(y,700)*env(t,.004,d*.7)
def riser(d):
    t=T(d);p=(t/d)
    y=flt(r.standard_normal(len(t)),[400,9000],'band')*(.25+.75*p**2)*.55
    ph=np.cumsum(180+900*p**1.7)/S;y+=np.sign(np.sin(2*np.pi*ph))*p**2*.12
    return y
def snareroll(b,a,e,bpm,g):
    q=60/bpm/4;t=a;i=0;n=int((e-a)/q)
    while t<e-.01:
        v=.4+.6*(i/max(n,1))**1.5;add(b,nz(.09,1200,6000,.03),t,g*v);t+=q if (e-t)>4*q else q/2;i+=1
def pad2(b,c,t,d,g):
    x=T(d);y=sum(supersaw(n,d,1400) for n in c)/len(c)*np.minimum(1,(x/.25)+.35)*np.minimum(1,(d-x)/.4);add(b,y,t,g,.0)

HOOK=[0,2,1,2,3,2,1,2, 0,2,1,3,2,1,0,1]   # Index in den Akkord, 16tel

def music(D,cuts,ch,bpm,sfx_times,soft=()):
    drums=buf(D);bed=buf(D);fx=buf(D)
    q=60/bpm;bd=sorted(list(cuts)+list(soft));segs=list(zip([0]+bd,bd+[D]))
    n=len(segs)
    lv=[]
    for i in range(n):
        if i==0:l=2
        elif i==n-1:l=3
        elif i%3==2 and segs[i][1]-segs[i][0]>3.5:l=1
        else:l=3
        lv.append(l)
    kicks=[]
    for i,(a,e) in enumerate(segs):
        l=lv[i];c=ch[i%len(ch)];c2=ch[(i+1)%len(ch)]
        nxt=lv[i+1] if i+1<n else 0
        # Aufbau vor dem nächsten vollen Abschnitt
        bl=min(4*q if (e-a)>9 else 2*q,(e-a)*.35) if i+1<n and nxt==3 else 0
        body_e=e-bl
        t=a;k=0
        while t<body_e-.03:
            chord=c if (k//16)%2==0 else c2
            if l>=2:
                if k%4==0:add(drums,kick2(),t,.62 if l==3 else .5);kicks.append(t)
                if l==3 and k%8==4:add(drums,clap(),t,.42,.0)
                if k%4==2:add(drums,ohat(),t,.15 if l==3 else .08,.25)
                add(drums,shk(),t,(.07 if k%2 else .045)*(1 if l==3 else .6),-.3)
                if k%4 in(2,) or (l==3 and k%16 in(7,15)):add(bed,bass2(chord[0]-24+(12 if k%8==6 else 0),q*.45),t,.34)
                if l==3 and k%16 in(0,3,6,10,12):add(bed,stab([x+12 for x in chord[1:]]),t,.15,.25 if k%2 else -.25)
                if l==3 and (k//16)%2==1:add(bed,pluck(chord[HOOK[k%16]%len(chord)]+24,.18,.5),t,.09,.45 if k%2 else -.45)
                if l==2 and k%2==0:add(bed,pluck(chord[(k//2)%len(chord)]+12,.25),t,.1,-.35 if k%4 else .35)
            else:
                if k%16==0:pad2(bed,[x+12 for x in chord],t,min(16*q,body_e-t)+.3,.2)
                if k%4==0:add(drums,shk(),t,.05)
                if k%8==0:add(bed,bell(chord[(k//8)%len(chord)]+24),t,.12,.3*(-1)**(k//8))
            t+=q/4;k+=1
        if bl>0:
            snareroll(drums,body_e,e,bpm,.3);add(fx,riser(bl+.05),body_e,.15)
            tb=body_e;kb=0
            while tb<e-.05:
                add(drums,kick2(),tb,.5);kicks.append(tb)
                add(bed,bass2(c[0]-24,q*.9),tb,.26*(1+kb*.08));tb+=q;kb+=1
            pad2(bed,[x+12 for x in c2],body_e,bl+.2,.12)
        if i>0 and a in cuts:
            add(fx,crash(),a,.12,.1);sub(fx,a,.75 if l==3 else .45);add(fx,whoosh(.55),a-.42,.3)
            add(fx,bell(c[-1]+24),a+.02,.12)
    # Sidechain: Bett pumpt mit der Kick
    sc=np.ones(len(bed))
    for t in kicks:
        i=int(t*S);L=int(.32*S);x=np.arange(L)/S;sc[i:i+L]=np.minimum(sc[i:i+L],1-.72*np.exp(-x/.075))
    bed*=sc[:,None]
    mus=drums+bed+fx
    for c in(0,1):mus[:,c]-=.4*flt(mus[:,c],35)
    # Ducking unter den UI-Tönen
    dk=np.ones(len(mus))
    for t in sfx_times:
        i=int(max(t-.04,0)*S);L=int(.75*S);x=np.arange(L)/S;dk[i:i+L]=np.minimum(dk[i:i+L],1-.5*np.sin(np.pi*np.minimum(x/.75,1))**.5)
    return mus*dk[:,None]

def arp(b,ns,t,g,d=.07):
    for j,n in enumerate(ns):add(b,bell(n),t+j*d,g)
def buzz(b,t,g=.42):
    x=T(.45);add(b,np.sin(2*np.pi*170*x)*(np.sin(2*np.pi*28*x)>0)*np.exp(-x*3),t,g)

def reel(n,D,cuts,ch,bpm,buzzes,taps,extra=None):
    sfxt=list(buzzes)+list(taps)+(extra or {}).get('t',[])
    b=music(D,cuts,ch,bpm,sfxt,(extra or {}).get('soft',()))
    for t in buzzes:buzz(b,t)
    for t in taps:add(b,popp(620),t,.6)
    if extra:extra['f'](b)
    out(b,n,D)

CH=[[62,66,69,74],[59,62,66,71],[55,59,62,67],[57,61,64,69]]
cutsA=[5+6.3*i for i in range(11)]+[5+6.3*10+6]
reel('uhra',5+63+12+.5,cutsA,CH,124,[1.0,3.0,5+6.3*6+1.3,5+6.3*6+3.4,5+6.3*7+2.6],[5+6.3*5+2.4,5+6.3*9+2.6,68+1.7])
reel('uhrb',52.5,[5,15,23,33,41,46],[[57,60,64,67],[53,57,60,64],[55,59,62,65],[52,55,59,62]],120,[],[5.8,6.7,7.6,15+1.8]+[9.2+k for k in range(5)])
me=[2.4,7.2,10.8,14.0,18.4];dr=[.8,3.8,5.4,8.8,12.2,15.4,20.0]
def chatfx(b):
    for t in me:add(b,popp(640),max(.02,t),.6,.3)
    for t in dr:add(b,popp(430),t,.6,-.3);add(b,popp(610),t+.07,.5,-.3)
    buzz(b,24+1.2);buzz(b,24+3.4);add(b,popp(620),32+2.6,.5)
reel('uhrc',44.5,[24,32,38],[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,65]],122,[],[],{'f':chatfx,'t':me+dr+[25.2,27.4,34.6],'soft':[8,16]})
reel('uhrd',36.5,[5,13,21,29],[[64,67,71,76],[60,64,67,72],[57,60,64,69],[62,65,69,74]],118,[14.4,16.2],[])
reel('uhre',42.5,[5,15,23,31,36],[[57,60,64,69],[53,57,60,65],[50,53,57,62],[52,56,59,64]],126,[16.0,17.6,19.2],[])
reel('uhrf',47.5,[5,14,23,31,39],[[50,57,62,66],[52,59,64,67],[55,62,67,71],[48,55,60,64]],120,[1.2,3.0,23+4.0],[])
reel('uhrg',44.5,[5,14,24,32,38],[[60,64,67,72],[62,65,69,74],[57,60,64,69],[65,69,72,77]],124,[],[5+2.4,32+1.0])
reel('uhrh',40.5,[5,22,30,35],[[57,61,64,69],[59,62,66,71],[55,59,62,67],[52,56,59,64]],128,[30+1.0,30+2.8],[5+1.3]+[5+t for t in(1.8,3.6,6.0,8.0,9.6,11.6)])
reel('uhri',52.5,[5,13,23,31,39,45],[[57,61,64,69],[54,57,61,66],[52,57,61,64],[59,62,66,69]],120,[2.2,13+6.2],[13+1.8])
reel('uhrj',50.5,[5,13,21,29,37,44],[[60,64,67,71],[57,60,64,67],[62,65,69,72],[55,59,62,67]],124,[1.0,2.6,5.8],[5+3.0])
