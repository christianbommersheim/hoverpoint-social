# Nachbearbeitung der Zusatzszenen: Farbe, Glanz, Regen, Blitz.  python3 szenen_schnitt.py BILD2 REIN2 sturm|jagd bilder
import sys,os,numpy as np,cv2,math
IN,OUT,Z,WAS=sys.argv[1:5];os.makedirs(OUT,exist_ok=True);W,H,Y0=1920,804,138;M={'sturm':'innen1','jagd':'innen2'}[Z]
bl=range(*map(int,WAS.split(':'))) if ':' in WAS else [int(x) for x in WAS.split(',')]
S=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def regen(f):
    r=np.random.default_rng(900+f);la=np.zeros((H,W),'f4')
    for n,l,d,s in((520,46,1,.10),(210,110,2,.13),(34,260,4,.10)):
        q=np.zeros((H,W),'u1')
        for x,y,j in zip(r.uniform(-300,W+300,n),r.uniform(-200,H,n),r.uniform(.6,1.3,n)):cv2.line(q,(int(x),int(y)),(int(x+l*j*.62),int(y+l*j)),255,d,cv2.LINE_AA)
        la+=cv2.GaussianBlur(q,(0,0),.7*d).astype('f4')/255*s
    return la
def wolktex(s):
    n=1024;q=np.fft.fftfreq(n);r=np.hypot(*np.meshgrid(q,q));r[0,0]=1;z=np.fft.ifft2(np.fft.fft2(np.random.default_rng(s).standard_normal((n,n)))/r**1.6*(r>2.2/n)*np.exp(-(r*22)**2)).real;return ((z-z.mean())/z.std()).astype('f4')
WO=[wolktex(i+40) for i in range(3)];yy,xx=np.mgrid[0:H//2,0:W//2].astype('f4');px=(xx-W/4)/(H/2);py=(yy-H*.22)/(H/2)
def fetzen(t):          # Wolkenfetzen, die oben an der Kamera vorbeiziehen (nur Sturm, sobald die Drohne steigt)
    A=np.zeros((H//2,W//2),'f4')
    for i,w in enumerate(WO):
        u=(t/1.5+i/3)%1;g=S(0,.35,u)*(1-S(.75,1,u))*S(1.0,2.0,t);k=int(t/1.5+i/3);acc=0
        for m in range(7):z=.5*math.exp(2.0*(u+m*.004));acc=acc+cv2.remap(w,((px/z*170+300*i+217*k)%1023).astype('f4'),((py/z*170+131*i+97*k)%1023).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        q=np.clip((acc/7-.45)/1.6,0,1);q=q*q*(3-2*q)*g*.62*np.clip(np.hypot(px,py*1.3)*1.5-.12,0,1);A=A+q-A*q
    return cv2.resize(A,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
for f in bl:
    p=f'{IN}/{Z}/{M}_{f:04d}.png'
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED)
    if a is None:print('fehlt',p);continue
    a=(a[...,:3][...,::-1].astype('f4')/65535)**2.2;a=np.clip(cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4),0,None);t=f/24
    a=np.clip(a+.55*(a-cv2.GaussianBlur(a,(0,0),1.8)),0,None)
    if Z=='jagd':l=cv2.GaussianBlur(a.mean(-1),(0,0),12)[...,None];a=a*(1+1.5*np.exp(-l/.045))      # Schatten im Wald aufhellen
    if Z=='sturm':
        bz=sum(max(0,1-(t-q)/.16)*(1 if int(t*24)%3!=1 else .35) for q in(.55,2.05,2.22,4.5,6.1) if 0<=t-q<.16)
        l=a.mean(-1,keepdims=True);a=(l+(a-l)*.80)*np.array([.40,.47,.54],'f4')*(1+.75*bz);a=a*(1-.12)+np.array([.030,.040,.050],'f4')*.22*(1+2*bz);a=np.clip(a,0,None)**1.12*1.16;fz=fetzen(t);a=a*(1-fz)+fz*np.array([.20,.24,.28],'f4')*(1+2.2*bz);a=a+regen(f)[...,None]*np.array([.75,.9,1.],'f4')*(.42+1.2*bz)
    hi=np.clip(a-.62,0,1.);k=cv2.resize(hi,(W//4,H//4),interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(k,(0,0),5)*.5+cv2.GaussianBlur(k,(0,0),20)*.45;st=cv2.GaussianBlur(np.clip(k-.22,0,1),(0,0),sigmaX=46,sigmaY=.8);a=a+cv2.resize(g+st*np.array([.25,.7,1.],'f4')*.55,(W,H))*.55
    Yy,Xx=np.ogrid[-1:1:H*1j,-1:1:W*1j];a=a*(1-.34*np.clip((Xx**2*.75+Yy**2*.45),0,1.3)**1.5)[...,None]
    a=np.clip(a,0,1)**(1/2.2);l=a.mean(-1,keepdims=True);a=l+(a-l)*1.07;a=a+np.array([-.010,.002,.012],'f4')*(1-l)**2+np.array([.012,.003,-.012],'f4')*l**2
    o=np.zeros((1080,W,3),'u1');o[Y0:Y0+H]=(np.clip(a,0,1)*255+.5).astype('u1')[...,::-1];cv2.imwrite(f'{OUT}/{Z}_{f:04d}.jpg',o,[cv2.IMWRITE_JPEG_QUALITY,96])
