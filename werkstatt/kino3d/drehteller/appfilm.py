# Teaser mit App: Fragen in der Landschaft, Antworten auf dem Handy.
# python3 appfilm.py REIN HANDY FERTIG MUSIK.mp3 AUSGABE.mp4 [nur bilder "12,300"]      (REIN: schnitt.py mit REIN=1, HANDY: handy.py, FERTIG: Schnittbilder mit End-Bild)
import sys,os,subprocess,numpy as np,cv2,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
RE,HA,FE,MU,ZIEL=sys.argv[1:6];NUR=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else None
B=60/116.2;FPS=24;H12=149;W,H=1920,804;Y0=138
def S(a,b,x):x=min(1,max(0,(x-a)/(b-a)));return x*x*(3-2*x)
ft=lambda n,s:ImageFont.truetype(f'/home/claude/{n}.ttf',s);WEI=(247,250,251);TU=(84,220,236)
# ---- Ablauf: normale Strecken und Haltepunkte (Zeitlupe, unscharf, Handy davor)
L=[]                                   # je Ausgabebild: (Quellbild als Kommazahl, Unschaerfe 0..1, Handyszene, Handybild, Endbild)
def strecke(a,b):L.extend((float(f),0.,None,0,None) for f in range(a,b))
def halt(a,b,p):
    for i in range(H12):
        u=i/(H12-1);w=a+(b-a)*(.5*(1-(1-min(1,u/.35))**2)+.5*max(0,(u-.86)/.14)**2);L.append((w,S(0,.13,u)*(1-S(.90,1.,u)),p,i,None))
M={}
ZS=1000;ZJ=2000;R2=os.path.dirname(RE.rstrip('/'))+'/rein2'      # Quellbild ab 1000: Sturm, ab 2000: Waldjagd
strecke(ZJ,ZJ+49);M['t']=len(L);strecke(0,136);M['h1']=len(L);halt(136,158,'p1');M['n1']=len(L);strecke(158,272);M['s']=len(L);strecke(ZS,ZS+149);M['s2']=len(L);strecke(272,292);M['h2']=len(L);halt(292,308,'p2');M['n2']=len(L);strecke(308,474);M['h3']=len(L);halt(474,494,'p3');M['n3']=len(L);M['j']=len(L);strecke(ZJ+48,ZJ+172);M['h4']=len(L);halt(ZJ+172,ZJ+179,'p4');M['e']=len(L)
L.extend((ZJ+179.,1.,None,0,f) for f in range(608,720));N=len(L)
s=lambda f:f/FPS
# Texte: (von, bis, x, y, Groesse, Zeilen, Farbe der Linie). Fragen unten links, Antworten als Spalte links
fr=lambda q:next(i for i,z in enumerate(L) if z[2] is None and q<=z[0]<(1000 if q<1000 else q+900) and (q<2048 or i>200))
TX=[(s(fr(18)),s(fr(70)),110,770,96,['Du willst fliegen.'],None),
    (s(fr(104)),s(M['h1'])+.25,110,770,96,['Darf ich hier fliegen?'],(255,70,52)),
    (s(M['h1'])+.9,s(M['n1'])-.35,84,330,72,['Hoverpoint','zeigt dir','die Zone.'],TU),
    (s(M['s'])+2.2,s(M['s2'])-.1,110,770,96,['Und der Wind da oben?'],(255,178,44)),
    (s(M['h2'])+.9,s(M['n2'])-.35,84,330,72,['Wie hoch','es heute','geht.'],TU),
    (s(M['j'])+.35,s(M['j'])+1.95,110,770,96,['Alles geklärt?'],None),(s(M['j'])+2.45,s(M['j'])+4.6,110,770,96,['Dann flieg.'],(57,240,140)),
    (s(fr(418)),s(M['h3'])+.25,110,770,96,['Und im Urlaub?'],(57,240,140)),
    (s(M['h3'])+.9,s(M['n3'])-.35,84,330,72,['Regeln für','rund 140','Länder.'],TU)]
def text(im,t):
    for a,b,x,y,g,zl,li in TX:
        if not a<=t<=b:continue
        f=ft('fett',g);y0=y
        for i,z in enumerate(zl):
            q=S(a+i*.13,a+.32+i*.13,t)*(1-S(b-.22,b,t));yy=y0+i*int(g*1.08)+int(24*(1-S(a+i*.13,a+.5+i*.13,t)))
            if q<=0:continue
            la=Image.new('L',im.size);ImageDraw.Draw(la).text((x,yy),z,font=f,fill=255);im.paste((0,8,10),(0,0),la.filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(min(255,v*1.6)*q*.7)));im.paste(WEI,(0,0),la.point(lambda v:int(v*q)))
        if li:
            q=S(a+.25,a+.8,t)*(1-S(b-.22,b,t));w=f.getlength(zl[-1])*q
            if w>10:yy=y0+(len(zl)-1)*int(g*1.08)+int(g*1.24);ImageDraw.Draw(im).rounded_rectangle((x,yy,x+w,yy+9),4,fill=li)
def klein(d,im,z,q):
    if q<=0:return
    f=ft('mittel',22);w=f.getlength(z);d.text(((W-w)/2,1003),z,font=f,fill=tuple(int(v*q) for v in(126,142,148)))
ca={}
def quelle(q):
    if q<1000:q=min(q,544.);g_=544
    else:g_=(ZJ+179 if q>=ZJ else ZS+167)
    a=int(q);b=min(a+1,g_);k=q-a
    def l(f):
        if f not in ca:
            if len(ca)>6:ca.clear()
            ca[f]=cv2.imread(f'{RE}/{f:04d}.jpg' if f<1000 else f"{R2}/{'sturm' if f<ZJ else 'jagd'}_{f%1000:04d}.jpg")[Y0:Y0+H].astype('f4')
        return ca[f]
    return l(a) if k<.02 else l(a)*(1-k)+l(b)*k
def bild(n):
    q,u,p,i,e=L[n];t=n/FPS
    if e:
        im=cv2.imread(f'{FE}/{e:04d}.jpg');im=im if n-M['e']>8 else None
        if im is not None:return im
    a=quelle(q)
    for m_,st in((M['s'],1.),(M['s2'],1.),(M['j'],.7)):       # Schnitt im Blitz
        k_=n-m_
        if -2<=k_<6:g_=st*(.45 if k_==-2 else .85 if k_==-1 else (1-k_/6)**1.6);a=a*(1-g_)+np.array([255,250,240],'f4')*g_
    if n<M['t']:a=a*min(1,(M['t']-n)/3)
    if u>.01:
        a=cv2.GaussianBlur(a,(0,0),.8+17*u);a*=1-.42*u
        if p!='p4':g=np.linspace(0,1,W,dtype='f4');a*=(1-.30*u*np.clip(1-g*2.6,0,1))[None,:,None]
    if p:
        h=cv2.imread(f'{HA}/{p}_{i:04d}.png',cv2.IMREAD_UNCHANGED).astype('f4');al=h[...,3:]/255;pm=cv2.resize(h[...,:3]*al,(W,H),interpolation=cv2.INTER_LANCZOS4);al=np.clip(cv2.resize(al,(W,H),interpolation=cv2.INTER_LINEAR),0,1)[...,None];a=np.clip(pm,0,255)+a*(1-al)
    if e:k=(n-M['e']+1)/10;a=a*(1-k)+cv2.imread(f'{FE}/{e:04d}.jpg')[Y0:Y0+H].astype('f4')*k
    a=a+np.random.default_rng(n).standard_normal((H,W,1)).astype('f4')*2.3
    im=Image.new('RGB',(1920,1080));im.paste(Image.fromarray(np.clip(a,0,255).astype('u1')[...,::-1]),(0,Y0));d=ImageDraw.Draw(im);text(im,t)
    if p=='p4':
        q=S(.7,1.1,i/FPS)*(1-S(5.75,6.1,i/FPS));f=ft('fett',70);z='Alles in einer App.';w=f.getlength(z);la=Image.new('L',im.size);ImageDraw.Draw(la).text(((W-w)/2,160+int(20*(1-S(.7,1.2,i/FPS)))),z,font=f,fill=255);im.paste((0,8,10),(0,0),la.filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(min(255,v*1.5)*q*.6)));im.paste(WEI,(0,0),la.point(lambda v:int(v*q)))
    if p:klein(d,im,'Echte Bildschirme aus der App, Stand November 2026 · Karten © OpenStreetMap',S(.5,.9,i/FPS)*(1-S(5.6,6.,i/FPS)))
    elif n>fr(72) and n<M['j'] :klein(d,im,'Beispielzonen, vereinfacht',1.)
    return cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR)
if NUR:
    os.makedirs(ZIEL,exist_ok=True)
    for n in NUR:cv2.imwrite(f'{ZIEL}/{n:04d}.jpg',bild(n),[cv2.IMWRITE_JPEG_QUALITY,92])
    print(N,'Bilder',round(N/FPS,1),'s',M);sys.exit()
os.makedirs('/tmp/af',exist_ok=True)
for n in range(N):
    if not os.path.exists(f'/tmp/af/{n:04d}.jpg'):cv2.imwrite(f'/tmp/af/{n:04d}.jpg',bild(n),[cv2.IMWRITE_JPEG_QUALITY,96])
# ---- Ton: Musik durchgehend, Geraeusche der Strecken aus ton.py, eigene Klaenge fuer die App
import soundfile as sf,librosa
os.chdir(os.path.dirname(os.path.abspath(__file__)));V=N/FPS;q0=open('../reel-01-koffer/ton.py').read().replace('V=695/24;D=V+6','D=V_');V_=V;exec(q0[:q0.index('C=[b*B for b')])
fx0=np.load('/tmp/fx.npy');o=np.zeros((2,int(V*SR)+SR))
def nimm(ziel,qa,qb):
    a=int(qa/FPS*SR);m=int((qb-qa)/FPS*SR);x=fx0[:,a:a+m].copy();m=x.shape[1];r=min(m//2,6000);h=np.minimum(1,np.arange(m)/800)*np.minimum(1,(m-np.arange(m))/r);z=int(ziel/FPS*SR);m=min(m,o.shape[1]-z);o[:,z:z+m]+=(x*h)[:,:m]
nimm(M['t'],0,146);nimm(M['n1'],158,280);nimm(M['s2'],272,302);nimm(M['n2'],308,484);nimm(M['e']-1,600,720)
fx[:]=0
for m,k in((M['h1'],0),(M['h2'],1),(M['h3'],2),(M['h4'],3)):
    t=m/FPS;put(whoosh(.55,250,2600),t-.30,.34,.3);put(boom(48,1.4),t+.22,.34,.1,.3);x=whoosh(.5,400,3600)[:,::-1];put(whoosh(.5,300,3200),t+5.65,.26,.2)
    if k==0:put(klack(1300,.07,70),t+1.0,.30,.3,.3);put(glocke(1174.7,.9),t+1.02,.07,.3,.5);put(whoosh(.5,500,2600),t+1.6,.10,.3)
    for a in {0:(2.55,),1:(1.25,3.0),2:(1.0,2.3,3.4),3:(.05,.2,.35)}[k]:put(klack(520,.10,50),t+a+.05,.22,-.1,.25);put(glocke([784,880,988,784][k],1.),t+a+.06,.055,-.1,.6)
fx+=o[:,:fx.shape[1]]
rz=np.random.default_rng(5);T0=np.arange(fx.shape[1])/SR
def zone_(a,b,f=.08):return np.clip((T0-a)/f,0,1)*np.clip((b-T0)/f,0,1)
def lauf(a,b,pegel,wende):                    # Motoren mit Kurvendrehzahl
    h=zone_(a,b);o_=np.zeros_like(fx)
    for i,f in enumerate((186,193,201,208)):ph=2*np.pi*np.cumsum(f*(1.18+.13*np.sin((T0-a)*wende+i*.3)+.05*np.sin((T0-a)*7.3+i)))/SR;x_=sum(np.sin(ph*m)/m**.85 for m in range(1,9));o_[i%2]+=x_;o_[1-i%2]+=x_*.45
    return (flt(flt(o_,3000),150,'high')*.012+flt(rz.standard_normal(fx.shape),[900,4800],'band')*.022)*h*pegel
tj=M['j']/FPS;ts=M['s']/FPS;te=M['s2']/FPS
fx+=lauf(0,M['t']/FPS,1.25,2.6)+lauf(tj,M['h4']/FPS+.4,1.25,2.2)+lauf(ts,te,.8,3.1)
fx+=flt(rz.standard_normal(fx.shape),[160,1400],'band')*zone_(0,M['t']/FPS)*.05+flt(rz.standard_normal(fx.shape),[160,1400],'band')*zone_(tj,M['h4']/FPS+.5,.2)*.05
for a_,b_ in((0,M['t']/FPS),(tj,tj+2.3)):       # Baeume rauschen vorbei
    x_=a_+.16;i=0
    while x_<b_-.15:put(whoosh(.26,350,3400),x_-.13,.20+.10*rz.random(),(-1)**i*.75);x_+=rz.uniform(.16,.34);i+=1
put(boom(40,2.4),M['t']/FPS-.02,.7,0,.5);put(whoosh(1.1,200,3800),tj+3.3,.34);put(boom(44,2.2),tj+.02,.6,0,.4)
fx+=flt(rz.standard_normal(fx.shape),[120,900],'band')*zone_(ts,te,.1)*(.6+.4*np.sin(T0*2.3))*.13+flt(rz.standard_normal(fx.shape),[2200,9000],'band')*zone_(ts,te,.1)*.028
for q_,g_ in((-.04,.8),(.55,.55),(2.05,1.),(4.5,.75),(6.15,.8)):
    n_=int(2.6*SR);u_=np.arange(n_)/SR;d_=flt(rz.standard_normal((2,n_)),[28,420],'band')*np.exp(-u_*1.7)*(1+.7*np.sin(u_*13+np.sin(u_*5)))*np.minimum(1,u_/.006)+flt(rz.standard_normal((2,n_)),[500,5000],'band')*np.exp(-u_*16)*.35;z_=int((ts+q_)*SR);z_=max(z_,0);m_=min(n_,fx.shape[1]-z_);fx[:,z_:z_+m_]+=d_[:,:m_]*.55*g_
for q_ in(2.15,4.6):put(whoosh(.8,180,2200),ts+q_-.15,.5,.4)
x=librosa.load(MU,sr=SR,mono=False,offset=8.359-8*B-M['t']/FPS,duration=V)[0];N2=min(x.shape[1],fx.shape[1]);mu=np.zeros_like(fx);mu[:,:N2]=x[:,:N2];mu*=.125/np.sqrt((mu**2).mean());T=np.arange(fx.shape[1])/SR
for m in(M['h1'],M['h2'],M['h3']):mu*=1-.28*ss(m/FPS,m/FPS+.4,T)*(1-ss(m/FPS+5.6,m/FPS+6.1,T))
y=np.tanh((mu*np.minimum(1,T/.05)*(1-.5*ss(V-2.6,V-.3,T))+fx*.95)*1.05)*(1-ss(V-1.1,V-.03,T));sf.write('/tmp/af.wav',y.T*.8,SR)
L_=float([l for l in subprocess.run('ffmpeg -hide_banner -i /tmp/af.wav -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr.split('Summary')[1].splitlines() if 'I:' in l][0].split()[1])
subprocess.run(f'ffmpeg -v error -y -framerate 24 -i /tmp/af/%04d.jpg -i /tmp/af.wav -af "volume={-16-L_}dB,alimiter=limit=0.84:level=false" -c:v libx264 -preset medium -b:v {int(22.5*8192/V-240)}k -maxrate 9000k -bufsize 12000k -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "{ZIEL}"',shell=True,check=True);print(N,'Bilder',round(V,1),'s')
