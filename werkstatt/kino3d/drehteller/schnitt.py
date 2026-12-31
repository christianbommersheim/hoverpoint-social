# Nachbearbeitung: Tisch und Innenwelt ueberblenden, Wolkendurchflug, Glanz, Korn, Titel, Kinobalken.
# /home/claude/bv/bin/python schnitt.py BILDORDNER AUSGABEORDNER bilder   -> 1920x1080
import sys,os,numpy as np,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import cv2
HIER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HIER)
import film as F
IN,OUT,WAS=sys.argv[1:4];os.makedirs(OUT,exist_ok=True);GES=720;FPS=24;B=F.B
W,H=1920,804;Y0=(1080-H)//2
bl=list(range(*map(int,WAS.split(':')))) if ':' in WAS else[int(x) for x in WAS.split(',')]
ft=lambda n,s:ImageFont.truetype(f'/home/claude/{n}.ttf',s);S=lambda a,b,x:float(F.ss(a,b,x))
def lade(p):
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED);return (a[...,:3][...,::-1].astype('f4')/65535)**2.2
def kub(a):return cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4)
# Zeitpunkte, an denen die Kamera die Wolkenschicht durchstoesst
TT=[f/FPS for f in range(620)];ab=[(t,)+tuple(F.lage(t)[-2:]) for t in TT];DUR=[]
for n in range(3):
    for a,b,r in((F.D0[n],F.D1[n],1),(F.U0[n],F.U1[n],-1)):
        if n==2 and r==1:continue     # Bergsee: Flug durch das Objektiv statt durch Wolken
        q=[(abs(math.log(d/.56)),t) for t,e,d in ab if a<t<b and 0<e<1];DUR.append((min(q)[1],r))
rg=np.random.default_rng(3)
def wolktex(s):
    n=1024;f=np.fft.fftfreq(n);r=np.hypot(*np.meshgrid(f,f));r[0,0]=1;z=np.fft.ifft2(np.fft.fft2(np.random.default_rng(s).standard_normal((n,n)))/r**1.55*(r>2.2/n)*np.exp(-(r*22)**2)).real;return ((z-z.mean())/z.std()).astype('f4')
WT=[wolktex(i) for i in range(3)];yy,xx=np.mgrid[0:H//2,0:W//2].astype('f4');px=(xx-W/4)/(H/2);py=(yy-H/4)/(H/2)
def wolken(t):
    A=np.zeros((H//2,W//2),'f4');L=np.zeros_like(A)
    for tc,r in DUR:
        u=(t-tc)*r;g=abs(t-tc)*FPS
        if g>6.5:continue
        for i,w in enumerate(WT):
            v=u*FPS-(i-1)*2.1;st=math.exp(-(v/1.75)**2)*.97
            if st<.03:continue
            acc=0
            for m in range(9):
                z=1.25*math.exp(.20*(v+m*.10))*.9;acc=acc+cv2.remap(w,((px/z*150+200*i)%1023).astype('f4'),((py/z*150+91*i)%1023).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
            acc/=9;q=F.ss(-1.7,1.5,acc*1.15+.9*st-.35).astype('f4')*st;L=L*(1-q)+q*(.90+.16*np.clip(acc,-1.2,1));A=A+q-A*q
    return kub(A),kub(L)
import linse as LN
def objektiv(a,fr,t):
    "Innenwelt a sitzt im Sensorfenster und waechst mit, davor das Innere des Objektivs"
    y=LN.weg(t);u=(t-LN.A0)/(LN.A1-LN.A0);d=max(.02,LN.SENS-y);sk=min(1.,LN.SW*1.06/d/math.tan(math.radians(LN.FOV)/2));ro=math.degrees(.55*(1-S(.05,.9,u)));ro=ro if sk<1 else ro*0
    M=cv2.getRotationMatrix2D((W/2,H/2),ro,max(sk,.02));M[0,2]-=0;hin=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    q=cv2.imread(f'{IN}/linse_{fr:04d}.png',cv2.IMREAD_UNCHANGED).astype('f4')/65535;al=kub(cv2.medianBlur(q[...,3],5));al=np.clip(al,0,1)[...,None];rgb=np.clip(kub((q[...,:3][...,::-1])**2.2),0,None)
    v=np.clip(rgb*al+hin*(1-al)*1.05,0,None);k=S(LN.A0,LN.A0+2.2/FPS,t)
    if k<1:v=v*k+np.clip(kub(lade(f'{IN}/tisch_{min(fr,int(F.LI1*FPS)):04d}.png')),0,None)*(1-k)
    return v
LOGO=Image.open(os.path.join(HIER,'../../teilbare-reels/img/logo1.png')).convert('RGBA')
def txt(d,im,s,f,y,col,a,x=None,sperr=0):
    if a<=0:return
    w=f.getlength(s)+sperr*(len(s)-1);x=(W-w)/2 if x is None else x;la=Image.new('L',im.size);dd=ImageDraw.Draw(la);cx=x
    if sperr:
        for c in s:dd.text((cx,y),c,font=f,fill=255);cx+=f.getlength(c)+sperr
    else:dd.text((x,y),s,font=f,fill=255)
    if y<940:im.paste((0,6,8),(0,0),la.filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(min(255,v*1.5)*a*.62)))
    im.paste(col,(0,0),la.point(lambda v:int(v*a)))
WEI=(246,250,251);TITEL=[(.75,2.95,'Du willst fliegen.',WEI),(4.75,6.65,'Hier nicht.',(255,64,48)),(10.35,12.85,'Hier erst prüfen.',(255,178,44)),(17.55,20.75,'Hier schon.',(57,240,140)),(22.45,24.95,'Sieh es, bevor du startest.',WEI)]
LETZT=None
REIN=os.environ.get('REIN')      # REIN=1: ohne Titel, Hinweise und Korn, als Grundlage fuer appfilm.py
for f in bl:
    t=f/FPS;fr=min(f,600);p=lambda m,g=fr:f'{IN}/{m}_{g:04d}.png';tt=fr/FPS;n=F.welt(tt);k=F.anteil(tt);inn=lambda:lade(p(f'innen{n}'));ti=lambda:lade(p('tisch'))
    a=inn() if k>=1 else ti() if k<=0 else ti()*(1-k)+inn()*k
    a=np.clip(kub(a),0,None)
    if LN.A0<=tt<LN.A1:a=objektiv(a,fr,tt)
    ENDE=S(24.75,25.5,t)
    if ENDE>0:
        z=1+.05*(t-25)*.2;b_=cv2.GaussianBlur(a,(0,0),1+38*ENDE);a=b_*(1-.80*ENDE);a[...,2]+=.010*ENDE;a[...,1]+=.006*ENDE
    if t<25:
        s_=a-cv2.GaussianBlur(a,(0,0),1.5);a=np.clip(a+.42*s_,0,None)
    A,L=wolken(t);
    if A.max()>0:
        warm=np.array([1.,.965,.92],'f4');a=a*(1-A[...,None])+(L[...,None]*warm)*.88
    # Glanz auf hellen Stellen, dazu ein feiner waagerechter Streif wie bei Kinoobjektiven
    hi=np.clip(a-.62,0,1.);kl=cv2.resize(hi,(W//4,H//4),interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(kl,(0,0),5)*.5+cv2.GaussianBlur(kl,(0,0),20)*.45;st=cv2.GaussianBlur(np.clip(kl-.22,0,1),(0,0),sigmaX=46,sigmaY=.8);g=g+st*np.array([.25,.7,1.],'f4')*.55
    if A.max()<.2:a=a+cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)*.55
    Yy,Xx=np.ogrid[-1:1:H*1j,-1:1:W*1j];a=a*(1-.30*np.clip((Xx**2*.75+Yy**2*.45),0,1.3)**1.5)[...,None]
    a=np.clip(a,0,1)**(1/2.2);l=a.mean(-1,keepdims=True);a=l+(a-l)*1.07;a=a+np.array([-.010,.002,.012],'f4')*(1-l)**2+np.array([.012,.003,-.012],'f4')*l**2
    a=a+np.random.default_rng(f).standard_normal((H,W,1)).astype('f4')*(0 if REIN else .011);a=a*S(0,.35,t)*(1-S(29.55,29.98,t))
    im=Image.new('RGB',(1920,1080));im.paste(Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')),(0,Y0));d=ImageDraw.Draw(im)
    if REIN:im.save(f'{OUT}/{f:04d}.jpg',quality=96,subsampling=0);continue
    for x,y,s,c in TITEL:
        q=S(x,x+.28,t)*(1-S(y-.25,y,t))
        if q>0:
            u=1-(1-S(x,x+.5,t))
            if x>22:
                for i,z in enumerate(('Sieh es,','bevor du','startest.')):txt(d,im,z,ft('fett',92),388+i*100+int(26*(1-u)),WEI,S(x+i*.16,x+.3+i*.16,t)*(1-S(y-.25,y,t)),1462)
            else:
                yy_=770+int(26*(1-u));fo=ft('fett',96);w0=fo.getlength(s);x0=W-110-w0 if 'erst' in s else 110;txt(d,im,s,fo,yy_,WEI,q,x0)
                if c!=WEI:w=w0*S(x+.10,x+.55,t);la=Image.new('L',im.size);ImageDraw.Draw(la).rounded_rectangle((x0,yy_+118,x0+max(9,w),yy_+128),4,fill=int(255*q));im.paste(c,(0,0),la)
    q=S(3.0,3.4,t)*(1-S(20.9,21.3,t));txt(d,im,'Beispielzonen, vereinfacht',ft('mittel',23),1004,(120,136,142),q*.95)
    q=S(21.9,22.3,t)*(1-S(24.7,25.,t));txt(d,im,'Hoverpoint im Browser, 31.12.2026 · Karte © OpenStreetMap · Geozonen BAZL/swisstopo, dipul (DFS/BMV)',ft('mittel',21),1005,(120,136,142),q*.95)
    if t>25.1:
        q=S(25.15,25.6,t);u=S(25.1,26.1,t);h=int(250*(.94+.06*u+.004*(t-26)));lo=LOGO.resize((int(h*LOGO.width/LOGO.height),h),Image.LANCZOS);lo.putalpha(lo.getchannel('A').point(lambda v:int(v*q)));im.paste(lo,((W-lo.width)//2,218),lo)
        txt(d,im,'Hoverpoint',ft('fett',150),476,WEI,S(25.35,25.8,t));cl='Alles für deinen Flug. ';f2=ft('mittel',50);w=f2.getlength(cl+'An einem Punkt.');q=S(25.75,26.2,t);txt(d,im,cl,f2,664,WEI,q,(W-w)/2);txt(d,im,'An einem Punkt.',f2,664,(84,220,236),q,(W-w)/2+f2.getlength(cl))
        q=S(26.3,26.8,t);txt(d,im,'Kostenlos laden  ·  App Store  ·  Google Play  ·  web.hoverpoint.info',ft('mittel',34),782,(190,214,219),q)
    im.save(f'{OUT}/{f:04d}.jpg',quality=95,subsampling=0)
