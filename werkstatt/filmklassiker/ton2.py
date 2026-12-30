# Fassung 2 ohne Sprache. Bekannte, gemeinfreie Melodien in eigener Bearbeitung:
# Beethoven „Ode an die Freude“ (1824) · Leontowytsch „Schtschedryk“ (1916) · Pierpont „Jingle Bells“ (1857) · Rossini „Wilhelm Tell“ (1829) · Gruber „Stille Nacht“ (1818)
from ton import *
import ton
def lade(n,a=0,d=None,rate=1.):
    x=np.frombuffer(subprocess.run(f'ffmpeg -v error -ss {a} -i sfx/{n}.mp3 '+(f'-t {d} ' if d else '')+f'-ac 1 -ar {int(SR/rate)} -f f32le -',shell=True,capture_output=True).stdout,'f4').astype(float).copy();x/=np.abs(x).max()+1e-9;k=min(400,len(x)//4);x[:k]*=np.linspace(0,1,k);k=min(6000,len(x)//3);x[-k:]*=np.linspace(1,0,k);return x
_L=lade('lacher');_e=np.convolve(np.abs(_L),np.ones(4000)/4000,'same')>.012
_c=[];_i=0
while _i<len(_e):
    if _e[_i]:
        j=_i
        while j<len(_e) and _e[j:j+9000].any():j+=2000
        if j-_i>SR*.8:_c.append(_L[_i:j].copy())
        _i=j
    _i+=500
LACH=[c/np.sqrt((c**2).mean()) for c in _c]
def lach(m,t,i,g=.05,d=3.2):
    x=LACH[i%len(LACH)][:int(d*SR)].copy();k=min(len(x)//3,int(.7*SR));x[-k:]*=np.linspace(1,0,k)**1.5;m.add(x,t,g)
def heli(m,t0,t1,g=.12):
    x=lade('heli');n=int((t1-t0)*SR);y=np.tile(x,n//len(x)+1)[:n];k=np.linspace(0,1,n);y=y*np.minimum(np.minimum(k*8,1),(1-k)*8);m.add(y,t0,g)
EX=lade('explosion');EX2=lade('explosion',rate=.6)
def knall(m,t,g=1.):m.add(EX,t,.42*g);m.add(EX2,t+.02,.5*g,-.2);boom(m,t,.8*g)
def rakete(m,t,g=.25):
    r=int(t*7)%5;x=lade('feuerwerk',[4.95,5.45,5.9,6.4,6.95][r],.55);m.add(x,t,g,((r%3)-1)*.4);x2=T(.9);m.add(flt(nz(.9,t),[2500,9000],'band')*(np.random.default_rng(int(t*100)).random(len(x2))>.985)*np.exp(-x2/.4)*6,t+.25,g*.5)
def glas(m,t,g=.3):
    r=np.random.default_rng(4);m.add(flt(nz(.5,t),2500,'high')*np.exp(-T(.5)/.09),t,g)
    for i in range(46):f=2200+r.random()*7000;d=.12+r.random()*.35;x=T(d);m.add(np.sin(2*np.pi*f*x)*np.exp(-x/(d*.25)),t+r.random()**1.6*1.4,g*.16*r.random(),r.random()*1.4-.7)
def pfanne(m,t,g=.5,p=1.):m.add(lade('pfanne',rate=p),t,g);x=T(1.1);m.add(sum(np.sin(2*np.pi*f*p*x)*np.exp(-x/q) for f,q in((620,.35),(1490,.22),(2380,.15))),t,g*.16)
def boing(m,t,g=.16):x=T(.6);f=170+90*np.sin(2*np.pi*13*x)*np.exp(-x/.25);m.add(flt(saw(1,np.cumsum(f)/SR),2600)*np.exp(-x/.2),t,g)
def servo(m,t0,t1,g=.03):x=T(t1-t0);f=310+60*np.sin(2*np.pi*.8*x);m.add(flt(saw(1,np.cumsum(f)/SR),[300,2600],'band')*np.minimum(1,x/.2),t0,g)
def herz(m,t0,t1,g=.4,st=.8):
    t=t0
    while t<t1:
        for d,q in((0,1),(.2,.7)):x=T(.2);m.add(np.sin(2*np.pi*52*x)*np.exp(-x/.05),t+d,g*q)
        t+=st
def gesang(m,t0,seq,b,inst,v=90,tr=0,p=0,leg=.92):
    t=t0
    for n,d in seq:
        if n:
            for pr,o,q in inst:m.note(pr,n+tr+o,t,d*b*leg,min(127,v*q),p)
        t+=d*b
    return t
O1=[(66,1),(66,1),(67,1),(69,1),(69,1),(67,1),(66,1),(64,1),(62,1),(62,1),(64,1),(66,1),(66,1.5),(64,.5),(64,2)]
O2=O1[:12]+[(64,1.5),(62,.5),(62,2)]
OB=[(64,1),(64,1),(66,1),(62,1),(64,1),(66,.5),(67,.5),(66,1),(62,1),(64,1),(66,.5),(67,.5),(66,1),(64,1),(62,1),(64,1),(57,2)]
moll=lambda s:[(n-1 if n in(66,) else n,d) for n,d in s]
OBAS=[(38,[62,66,69])]*2+[(45,[61,64,69])]*1+[(38,[62,66,69])]*2+[(43,[59,62,67])]+[(45,[61,64,69])]*2
def tutti(m,t0,seq,b=.5,v=108,dr=1,ch=OBAS):
    gesang(m,t0,seq,b,[(56,12,1),(61,0,.95),(60,0,.85),(48,12,.8),(48,24,.6)],v,0,-.1);n=int(sum(d for _,d in seq))
    for i in range(n):
        r,c=ch[(i//2)%8];t=t0+i*b;m.note(58,r,t,b*.8,v,.1);m.note(57,r+12,t,b*.8,v-14,.2);m.add(sbass(r,.24),t,.14);m.add(sbass(r,.24),t+b/2,.12)
        if i%2==0:m.note(47,r if r>40 else r,t,b,v)
        for q in range(4):m.note(48,c[q%3]+12,t+q*b/4,b/4,v*.62,.4)
        if dr:
            m.add(kick(),t,.4);m.add(gsn(i%7),t,.17 if i%2 else 0);m.add(hat(i%9),t+b/2,.05)
        if i%8==0:m.note(0,49,t,2,96,0,True)
        m.note(0,83,t,.2,56,0,True);m.note(0,83,t+b/2,.2,38,0,True)
def leise_ode(m,t0,seq,b,v=74,schell=True):
    e=gesang(m,t0,seq,b,[(45,-12,1),(32,-24,.95)],v,0,-.2,.5);n=int(sum(d for _,d in seq))
    if schell:
        for i in range(n*2):m.note(0,83,t0+i*b/2,.2,34 if i%2 else 48,0,True)
    return e
def jagd(m,t0,t1,b=.25,r=38,v=88,lv=2,steig=0):
    P=[0,0,3,0,5,0,3,0,0,0,3,0,6,5,3,1];t=t0;i=0
    while t<t1-.02:
        k=r+int((t-t0)*steig);n=k+P[i%16]
        for pr,o,q in((48,12,.9),(48,24,.8),(43,0,1)):m.note(pr,n+o,t,b*.7,v*q,-.25 if pr==48 else .1)
        m.add(sbass(k,.2),t,.10)
        if lv>=1 and i%4==0:m.note(47,k,t,.4,v+14);m.add(kick(),t,.38)
        if lv>=1 and i%8==4:m.add(gsn(i%5),t,.2)
        if lv>=2 and i%16 in(0,6,12):
            for q in(12,15,19):m.note(61,k+q,t,.22,v+16,.2)
        if lv>=2:m.add(hat(i%9),t,.035)
        t+=b;i+=1
def flaeche(m,t0,d,ns,v=60,pr=44):[m.note(pr,n,t0,d,v,-.2+.1*i) for i,n in enumerate(ns)]
JB=[(64,1),(64,1),(64,2),(64,1),(64,1),(64,2),(64,1),(67,1),(60,1.5),(62,.5),(64,4),(65,1),(65,1),(65,1.5),(65,.5),(65,1),(64,1),(64,1),(64,.5),(64,.5),(64,1),(62,1),(62,1),(64,1),(62,2),(67,2)]
JB2=JB[:20]+[(67,1),(67,1),(65,1),(62,1),(60,4)]
JC=[(36,[60,64,67])]*3+[(36,[60,64,67])]+[(41,[60,65,69]),(36,[60,64,67]),(38,[62,66,69]),(43,[59,62,67])]
def jingle(m,t0,t1,b=.25,lv=2,tr=0,seq=None):
    s=(seq or JB+JB2);t=t0
    for n,d in s*3:
        if t>=t1-.05:break
        dd=min(d*b,t1-t)
        for pr,o,q in(((71,12,.8),(40,12,.8)) if lv<2 else ((56,12,.75),(73,24,.8),(48,12,.9),(48,24,.6))):m.note(pr,n+tr+o,t,dd*.8,92*q,-.2)
        t+=d*b
    t=t0;i=0
    while t<t1-.03:
        r,c=JC[(i//4)%8]
        if i%2==0:m.note(58 if lv>1 else 32,r+tr,t,b*.8,86);m.note(45,r+tr+12,t,b*.7,84,-.2)
        else:
            for n in c:m.note(45,n+tr,t,b*.6,72,.3)
            if lv>1:[m.note(60,n+tr,t,b*.6,60,.25) for n in c]
        m.note(0,83,t,.2,56,0,True);m.note(0,83,t+b/2,.2,34,0,True)
        if lv>1:m.note(0,38 if i%2 else 36,t,.1,58,0,True);(m.note(0,49,t,1,72,0,True) if i%16==0 else 0)
        t+=b;i+=1
WT=[(67,.5),(67,.5),(67,1),(67,.5),(67,.5),(67,1),(67,.5),(67,.5),(72,1),(74,1),(76,1),(67,.5),(67,.5),(67,1),(67,.5),(67,.5),(72,1),(76,.5),(76,.5),(74,1),(71,1),(67,1)]
WT2=WT[:11]+[(72,.5),(76,.5),(79,2),(77,.5),(76,.5),(74,.5),(72,1),(76,1),(72,1)]
def tell(m,t0,t1,b=.2,v=98,lv=2):
    t=t0
    for n,d in (WT+WT2)*8:
        if t>=t1-.04:break
        for pr,o,q in((48,0,.95),(48,12,.8),(56,0,.75),(73,12,.7)):m.note(pr,n+o,t,d*b*.75,v*q,-.15)
        t+=d*b
    t=t0;i=0
    while t<t1-.03:
        r,c=((36,[60,64,67]) if (i//8)%4!=2 else (43,[59,62,67]));
        if i%2==0:m.note(58,r,t,b*.8,v-6);m.note(43,r+12,t,b*.7,v-10,.2)
        else:[m.note(45,n,t,b*.6,v-24,.3) for n in c];[m.note(60,n,t,b*.5,v-34,.2) for n in c]
        m.note(0,38,t,.1,54 if i%2 else 40,0,True);m.note(0,38,t+b/2,.1,34,0,True)
        if i%4==0:m.note(0,36,t,.1,80,0,True)
        if i%32==0:m.note(0,49,t,1.2,88,0,True)
        t+=b;i+=1
def schtsch(m,t0,bars,bar=1.2,v=80):
    q=bar/3;O=[(70,1),(69,.5),(70,.5),(67,1)];BS=[67,65,63,62,60,62,63,62]
    for k in range(bars):
        t=t0+k*bar;V=v+k*4;gesang(m,t,O,q,[(45,0,1),(48,0,.55)]+([(45,12,.8)] if k>1 else [])+([(48,12,.8),(71,0,.6)] if k>3 else []),V,0,-.2,.6)
        if k>0:m.note(48,BS[k%8]-12,t,bar*.95,V*.8,.3);m.note(43,BS[k%8]-24,t,bar*.9,V,.1);m.note(32,BS[k%8]-24,t,.3,V)
        if k>3:gesang(m,t,[(BS[k%8],1.5),(BS[k%8]+3,.5),(BS[k%8],1)],q,[(61,0,.8),(60,0,.8)],V)
        m.note(47,43,t,.5,60+k*7)
        if k>1:[m.note(0,83,t+i*q/2,.2,50 if i%2==0 else 32,0,True) for i in range(6)]
        if k>4:[m.note(0,38,t+i*q/2,.1,38+k*3,0,True) for i in range(6)]
def stille(m,t0,b=.42):gesang(m,t0,[(67,1.5),(69,.5),(67,1),(64,3),(67,1.5),(69,.5),(67,1),(64,3)],b,[(71,0,1)],76,0,-.2)
def fanfare(m,t):[m.note(p,n+o,t+d0,d,112,.1) for d0,d,n in((0,.2,60),(.22,.2,64),(.44,.2,67),(.66,.9,72)) for p,o in((56,0),(61,-12),(60,-5))];m.note(47,36,t+.66,1,118);m.note(0,49,t+.66,1.5,96,0,True)
def schnarch(m,t,g=.05):
    x=T(.9);m.add(flt(nz(.9,t),[90,520],'band')*(.5+.5*np.sign(np.sin(2*np.pi*27*x)))*np.sin(np.pi*x/.9)**1.5,t,g*3);x=T(.6);m.add(np.sin(2*np.pi*(900+500*x)*x)*np.sin(np.pi*x/.6)**2,t+1.0,g*.5)
def regen(m,t0,t1,g=.05):m.add(flt(nz(t1-t0,t0),2500,'high')*np.minimum(1,T(t1-t0)/.4),t0,g)
def stop(m,*r): # Musik in diesen Bereichen stumm (nur Noten vor dem Aufruf)
    m.ev=[e if not any(a<=e[0]<z for a,z in r) else None for e in m.ev];m.ev=[e for e in m.ev if e]
    for i,e in enumerate(m.ev):
        for a,z in r:
            if e[0]<a<e[0]+e[1]:m.ev[i]=(e[0],a-e[0],*e[2:])
def fertig2(m,name,bw=(),lufs=-16):
    m.render();b=m.b;low=np.stack([flt(b[:,c],95) for c in(0,1)],1);b=b-low*.35;act=np.sqrt((b[SR*5:SR*80]**2).mean());b=b/act*.10
    for a,z in bw:
        i,j=int(a*SR),int(z*SR);y=b[i:j].mean(1);tt=np.arange(j-i);y=np.interp(tt+np.sin(2*np.pi*.6*tt/SR)*22+np.sin(2*np.pi*4.1*tt/SR)*3,tt,y);y=flt(flt(y,220,'high'),4600,o=3)*1.5;r=np.random.default_rng(2);cr=flt((r.random(j-i)>.99988)*r.standard_normal(j-i)*.5,[700,6000],'band')*1.4;b[i:j]=(y+cr+flt(r.standard_normal(j-i),[1200,5000],'band')*.0025)[:,None]
    # sanfter Begrenzer
    e=np.abs(b).max(1);w=int(.012*SR);from_=np.lib.stride_tricks.sliding_window_view(np.pad(e,(w//2,w-1-w//2)),w)[::64].max(1);gn=np.minimum(1,.8/np.maximum(from_,1e-6));gn=np.minimum.accumulate(gn[::1]) if 0 else gn;gn=np.interp(np.arange(len(b)),np.arange(len(gn))*64,np.convolve(np.pad(gn,8,'edge'),np.ones(17)/17,'valid'));b=np.tanh(b*gn[:,None]*1.05)
    x=b[:DUR*SR];x[-int(1.0*SR):]*=np.linspace(1,0,int(1.0*SR))[:,None];z=int(89.62*SR);q=T(.12);x[z:z+len(q)]+=(np.sin(2*np.pi*(1800*np.exp(-q/.03)+90)*q)*np.exp(-q/.04)*.12)[:,None]
    wavfile.write(f'out/{name}_r.wav',SR,(np.clip(x,-1,1)*32000).astype(np.int16));subprocess.run(f'ffmpeg -v error -y -i out/{name}_r.wav -af loudnorm=I={lufs}:TP=-1.5:LRA=14 -ar 48000 out/{name}.wav',shell=True,check=True);print(name,'ok',flush=True)
def reel_a():
    m=Mix();knall(m,.0,1.2);knall(m,.9,.8);tutti(m,0,O1[:4]+[(69,2)],.5,108);boom(m,3.0,1.2)
    heli(m,3.6,8,.05);rotor(m,4,8,.014);leise_ode(m,4,O1[:8],.5,80);static(m,8,.5,.2);[beep(m,8.1+i*.5,700,.22,.13) for i in range(6)];[beep(m,9.3+i*.09,1300,.05,.08) for i in range(3)];flaeche(m,8,3.3,(38,45,50),64)
    jagd(m,11.2,16.4,.2,38,92,2,.6);rotor(m,11.2,16.5,.04,220);riser(m,14.0,2.6,.3);[whoosh(m,t,.4,.2) for t in(13.1,14.5)]
    knall(m,16.6,.9);glas(m,16.6,.5);glas(m,17.2,.22);herz(m,17.6,21,.5,.9);flaeche(m,17,8.6,(38,41,45,50),52);plumps(m,20.2,.6)
    gesang(m,21.6,moll(O1[:8]),.55,[(42,-12,1)],78);[static(m,t,.12,.05) for t in(21.8,23.1,24.6)]
    [tusch(m,26.2+i*.454,(50+i,53+i,57+i),70+i*8) for i in range(5)];servo(m,26,31.4,.03);herz(m,28.6,31.4,.35,.5);jagd(m,28.9,31.4,.25,38,70,0)
    flaeche(m,31.5,3.2,(38,39,50,51),72);[m.note(47,38,31.5+i*.1,.12,30+i*4) for i in range(15)];tusch(m,33,(50,57,62,66),122);boom(m,33,.9);m.note(30,38,33,1.6,110);beep(m,34.75,1500,.2,.1)
    jagd(m,34.8,37,.2,38,100,2);whoosh(m,35.6,1.2,.25);boom(m,37,.8)
    jagd(m,37,51,.2,38,96,2,.45);rotor(m,37,51,.035,215);gesang(m,37.4,moll(O1),.8,[(61,-12,1),(57,-24,.9),(60,-12,.8)],104);[tick(m,37,45.4,.4,.06)];m.add(flt(nz(3.3,5),[1800,5200],'band')*(.6+.4*np.sin(2*np.pi*9*T(3.3))),45.4,.10);zap(m,45.4,3.2,.14);[klirr(m,45.5+i*.4,.06) for i in range(8)];whoosh(m,48.5,.9,.3);riser(m,49.2,2.5,.25)
    knall(m,51.7,.35);plumps(m,51.7,.9);heli(m,51.2,62,.16);wind(m,51.5,8,.10);tutti(m,51.7,moll(O1[:6]),.5,92,1);servo(m,54.6,59,.03);[m.note(0,38,55+i*.1,.1,30+i*1.6,0,True) for i in range(40)];jagd(m,54.8,59,.2,41,92,1,.5)
    for i in range(3):tusch(m,59+i,(50+i*2,57+i*2,62+i*2),110+i*6);boom(m,59+i,.7+.2*i)
    zap(m,59,2.9,.05);riser(m,59.6,2.4,.35)
    [knall(m,62+t,g) for t,g in((0,1.5),(.35,.9),(.8,1),(1.5,1.1),(2.5,.9),(3.3,.8))];tutti(m,62.05,O1,.5,122);tutti(m,70.05,O2,.5,100,1);[rakete(m,t,.3) for t in(63.1,63.8,64.7,65.5,66.3,69.2,70,70.7,71.6,72.3,73.1,73.9,74.8,75.4)];rotor(m,69,74.6,.02);plumps(m,74.2,.3)
    [beep(m,76.9+i*.11,900+i*40,.04,.06) for i in range(11)];kasse(m,78);tutti(m,78.05,OB[:8],.5,84,1);tutti(m,82.05,O2,.5,116);[rakete(m,t,.26) for t in(80.7,81.4,82.2,82.9,84.5,86,87.5)];fertig2(m,'a')
def reel_b():
    m=Mix();jingle(m,.05,4.6,.2,2);x=T(4);m.add(flt(saw(1,np.cumsum(42+18*np.minimum(x/2,1)+3*np.sin(2*np.pi*7*x))/SR),420)*np.minimum(1,(4-x)/1.5),.3,.14);[m.add(lade('tut'),t,.22) for t in(.5,1.1)];plumps(m,.15,.5)
    m.note(47,38,5,1.5,118);flaeche(m,5,2.8,(50,53,56,59),88,48);riser(m,6.2,1.8,.14);tusch(m,7.85,(50,53,56,59),112)
    wind(m,8,3.2,.08);stille(m,8.3,.36);pfeife=lade('pfeife',10.4,.9);jingle(m,11.2,16.55,.2,2);[boing(m,11.2+i*.5,.10) for i in range(10)];m.add(lade('tut'),12.6,.22);[m.add(lade('tut'),t,.16) for t in(14.6,)]
    jingle(m,16.6,18.8,.27,0,-5);tusch(m,18.95,(50,53,56,59),96);tritte(m,17,21,.10,.3);schleich(m,19.2,27);tusch(m,21.05,(48,51,54,60),108);tusch(m,24.05,(47,50,53,59),100);plumps(m,21.4,.6);plumps(m,24.4,.4);wind(m,21,6,.06)
    fanfare(m,27.7);whoosh(m,27.8,.5,.25);schtsch(m,28.8,8,1.2,84);[whoosh(m,28.75+i*1.2,.22,.14) for i in range(8)];plumps(m,29.7,.3);[klirr(m,30.2+i*.1,.03) for i in range(7)];m.add(lade('tut'),31.4,.24);beep(m,32.7,900,.2,.07);plumps(m,33.8,.5);plumps(m,34.4,.5);tick(m,36,37.2,.3,.16);beep(m,37.8,200,.05,.2)
    schleich(m,38.4,40.3,-2);tritte(m,38.4,40.1,.16,.3);m.add(lade('tuer',15.6,1.4),40.35,.45);[m.note(48,64+i%2,41+i*.06,.07,70+i*2,-.1) for i in range(9)];slide(m,41.0,1400,300,.55,.12)
    r=T(1.6);m.add(flt(nz(1.6,7),520)*np.exp(-r/.35)*3,41.5,.55);[plumps(m,41.5+i*.09,.7-.05*i) for i in range(8)];boom(m,41.6,1.0);boing(m,43.4,.22);[m.note(71,n,43.6+i*.3,.25,84) for i,n in enumerate((63,62,61,60))]
    schleich(m,45.6,47.3);tritte(m,45.6,47.4,.16,.3);tell(m,47.5,58,.2,100);[klirr(m,47.5+i*.07,.03) for i in range(20)];slide(m,47.5,500,1700,1.4,.12);m.add(lade('strike'),49.0,.75);tusch(m,49.02,(56,59,62,65),122);klirr(m,49.1,.3);[beep(m,49.6+i*.18,1500+300*(i%3),.06,.03) for i in range(12)]
    m.add(lade('tut'),53.0,.3);m.add(lade('tut'),54.3,.3);[m.note(0,37,54.2+i*.1,.05,60,0,True) for i in range(31)];slide(m,57.3,600,1900,.4,.16);slide(m,57.7,1900,400,.35,.16);m.add(lade('strike'),58.02,.5);plumps(m,58.02,1);boing(m,58.1,.22)
    schleich(m,59.8,61.6,-3);tritte(m,59.8,61.6,.18,.3);tusch(m,61.7,(56,59,62,65),124);knall(m,61.7,.35);zap(m,61.7,3.8,.17);tell(m,61.75,67.3,.2,96);slide(m,62,1600,380,3.7,.06);kasse(m,65.6)
    tell(m,67.4,73,.19,104);slide(m,68.4,420,1700,.4,.16);slide(m,68.8,1700,500,.4,.16);plumps(m,69.2,1);tusch(m,69.2,(57,60,63,66),120);zap(m,69.25,2.6,.17);slide(m,69.4,380,1500,2.4,.06);kasse(m,72.2)
    tusch(m,73.0,(55,60,64,67),100);jingle(m,73.3,79.3,.27,0);plumps(m,73.7,.6);jingle(m,79.4,88.4,.2,2);[m.note(p,n,88.45,1.2,112) for p in(48,56,61) for n in(60,64,67,72)];m.note(58,36,88.45,1,112);m.note(0,49,88.45,1.4,100,0,True);fertig2(m,'b')
def bums(m,t,i,g=.6,d=3.4):pfanne(m,t,g);boing(m,t+.12,.12);lach(m,t+.35,i,.06,d)
def reel_c():
    m=Mix();x=lade('applaus',0,3.2);m.add(x,0,.35);[m.note(0,38,.05+i*.055,.06,30+i*1.4,0,True) for i in range(46)];m.note(0,49,2.6,1.5,96,0,True);salon(m,2.7,11);m.add(lade('lachapplaus',0,2.6),5.4,.22)
    [m.note(48,n,11.05,2.5,70) for n in(55,59,62)];[m.note(0,n,11.05,1.5,80) for n in(43,55,59,62)];lach(m,14.4,1,.05,2.2);[m.note(48,n,16.65,2.4,74) for n in(48,60,64,67)];[m.note(0,n,16.65,1.5,84) for n in(48,60,64)];lach(m,17.2,2,.055,2.6)
    def g(a,b,h,st):
        salon(m,a,b);stop(m,*[(q,q+w) for q,w in st])
    g(19.3,30.8,0,[(22.05,1.7)]);bums(m,22.05,0);klirr(m,27.2,.12);kasse(m,26.5)
    m2=m;t=30.9;ev=m.ev;m.ev=[];salon(m,30.9,42.4,True,1.05);stop(m,(33.55,1.8+33.55));m.ev=ev+m.ev;bums(m,33.55,3,.65,4.2);klirr(m,38.8,.12);kasse(m,38.1)
    ev=m.ev;m.ev=[];schleich(m,42.6,45.6,2);[m.note(p,n,46.0,.7,96) for p in(56,48) for n in(60,64,67)];stop(m,(46.85,50));salon(m,48.8,54.2,True,1.08);m.ev=ev+m.ev;whoosh(m,46.5,.45,.12);bums(m,46.9,4,.8,4.4);lach(m,44.2,5,.03,1.4);kasse(m,50.5)
    ev=m.ev;m.ev=[];[m.note(70,n,54.6+i*.42,.4,88) for i,n in enumerate((48,47,46,45,44,43,42,41))];salon(m,59.8,62.5,True,.92);m.ev=ev+m.ev;lach(m,55.0,6,.04,2.2);bums(m,58.0,7,.75,4);m.note(0,49,62.6,1.6,92,0,True);regen(m,63.2,69,.05);boom(m,63.0,.35);lach(m,65.3,8,.07,3.6)
    ev=m.ev;m.ev=[];[m.note(42,n,69.1+i*.5,.55,84) for i,n in enumerate((60,58,57,53))];m.ev=ev+m.ev;[beep(m,69.3+i*.3,1100,.08,.05) for i in range(4)];slide(m,70.4,900,160,.8,.12);plumps(m,71.2,.8);klirr(m,71.25,.1);lach(m,71.5,0,.055,3);[schnarch(m,t) for t in(72.3,74.6,76.9,79)];rotor(m,74,76.6,.05,140);[kasse(m,76.6+i*.42) for i in range(4)];m.note(45,60,78.3,.4,80);m.note(45,61,78.3,.4,80);lach(m,78.6,1,.04,1.8)
    boing(m,81.6,.2);m.add(lade('lachapplaus'),81.9,.3);salon(m,81.6,88.0,True,1.1);m.add(lade('applaus',11,11),84.0,.22);[m.note(0,n,88.1,1.5,96) for n in(36,48,60,64,67,72)];m.note(40,84,88.1,1.5,84,.3);fertig2(m,'c',[(0,90)])
def reel_d():
    m=Mix();salon(m,.05,3.3);klirr(m,.2,.12);[m.note(48,n,.2,2.8,58) for n in(72,76,79)];lach(m,1.2,2,.03,1.8);[m.note(0,n,3.45,1.4,84) for n in(43,55,58,61)];[m.note(48,n,3.45,2.4,70) for n in(43,55,58,61)];[m.note(32,n,6.05+i*.3,.25,80) for i,n in enumerate((36,35,34,33))];bums(m,7.35,3,.8,1.6)
    stille(m,8.95,.40);wind(m,9,6,.05);[m.note(45,n,13.6+i*.15,.1,80) for i,n in enumerate((60,61,60,61,60))];schleich(m,15,19.2);tritte(m,15.2,19.2,.12,.3);riser(m,17.8,1.6,.25)
    knall(m,19.45,1.3);heli(m,19.4,25,.07);tutti(m,19.45,O1[:9],.5,116);tusch(m,20.8,(55,59,62,67),104);knall(m,21.1,.8);[m.note(0,n,21.8,1.4,90) for n in(48,60,64,67)];jagd(m,25,30.3,.2,38,98,2,.6);rotor(m,25,30.4,.04,220);tick(m,25,30.4,.25,.09);riser(m,28,2.7,.3)
    knall(m,30.75,.7);glas(m,30.75,.5);tusch(m,30.75,(55,59,62,67),120);tell(m,31.4,40.3,.19,102);slide(m,33.7,500,1700,1.3,.12);m.add(lade('strike'),35.1,.75);tusch(m,35.1,(56,59,62,65),118);m.add(lade('tut'),37.0,.3);slide(m,39.4,600,1900,.4,.16);m.add(lade('strike'),40.05,.6);plumps(m,40.05,1)
    jingle(m,40.4,43.35,.2,2);jagd(m,43.4,46.8,.2,41,94,2,.6);heli(m,43.4,49.8,.14);servo(m,43.4,46.8,.03);tick(m,43.4,46.8,.25,.09)
    for i in range(3):tusch(m,46.8+i,(50+i*2,57+i*2,62+i*2),110+i*6);boom(m,46.8+i,.7+.2*i)
    riser(m,47.5,2.3,.35);[knall(m,49.8+t,g) for t,g in((0,1.5),(.35,.9),(.8,1),(1.5,1.1),(2.5,.9),(3.3,.8))];tutti(m,49.85,O1[:12],.5,122);[rakete(m,t,.3) for t in(50.9,51.6,52.4,53.3,54.1,55)]
    flaeche(m,56.4,3.1,(53,60,65,69),66,48);[beep(m,56.5+i*.87,900 if i<2 else 1200,.12,.1) for i in range(3)];beep(m,59.0,2000,.05,.15);slide(m,59.1,800,150,1.1,.14);plumps(m,60.1,.7);[m.note(57,n,60.2+i*.5,.6 if i<3 else 1.2,92) for i,n in enumerate((55,54,53,52))]
    [m.note(0,n,62.7,1.5,84) for n in(43,55,59,62)];[m.note(48,n,62.7,2.4,70) for n in(43,55,59,62)];[m.note(32,n,65.5+i*.5,.4,74) for i,n in enumerate((36,43,40,43))];[m.note(0,n,67.5,1.5,88) for n in(48,60,64)];[m.note(48,n,67.5,2,74) for n in(48,60,64,67)];lach(m,67.8,4,.06,2);bums(m,70.55,0,.8,2)
    jingle(m,72.6,78.3,.25,1);plumps(m,72.9,.4);plumps(m,74.9,.4);salon(m,78.45,80.2);tutti(m,80.3,O1[:3]+[(69,.7)],.5,112);jingle(m,82.2,88.4,.2,2);[m.note(p,n,88.45,1.2,112) for p in(48,56,61) for n in(60,64,67,72)];m.note(0,49,88.45,1.4,100,0,True)
    [static(m,t,.13,.12) for t in(8.8,19.4,30.4,43.4,56.4,62.6,72.6,78.4,80.27,82.14)];fertig2(m,'d',[(0,8.8),(62.6,72.6),(78.4,80.27)])
if __name__=='__main__':
    print('Lacher',[round(len(c)/SR,1) for c in LACH])
    for r in sys.argv[1:] or 'abcd':globals()['reel_'+r]()
