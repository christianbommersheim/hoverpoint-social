# Nachbearbeitung der Zusatzszenen: Farbe, Glanz, Regen, Blitz.  python3 szenen_schnitt.py BILD2 REIN2 sturm|jagd bilder
import sys,os,numpy as np,cv2,math
IN,OUT,Z,WAS=sys.argv[1:5];os.makedirs(OUT,exist_ok=True);W,H,Y0=1920,804,138;M={'sturm':'innen1','jagd':'innen2'}[Z]
bl=range(*map(int,WAS.split(':'))) if ':' in WAS else [int(x) for x in WAS.split(',')]
S=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
for f in bl:
    p=f'{IN}/{Z}/{M}_{f:04d}.png'
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED)
    if a is None:print('fehlt',p);continue
    a=(a[...,:3][...,::-1].astype('f4')/65535)**2.2;a=np.clip(cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4),0,None);t=f/24
    a=np.clip(a+.55*(a-cv2.GaussianBlur(a,(0,0),1.8)),0,None)
    if Z=='jagd':l=cv2.GaussianBlur(a.mean(-1),(0,0),12)[...,None];a=a*(1+1.5*np.exp(-l/.045))      # Schatten im Wald aufhellen
    if Z=='sturm':
        # trockener, stuermischer Tag: kein Regen, kein Gewitter, keine Wolken auf Flughoehe (Christian, 31.12.)
        l=a.mean(-1,keepdims=True);a=(l+(a-l)*1.22)*np.array([.86,.89,.92],'f4');a=np.clip(a,0,None)**1.14*1.22
    hi=np.clip(a-.62,0,1.);k=cv2.resize(hi,(W//4,H//4),interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(k,(0,0),5)*.5+cv2.GaussianBlur(k,(0,0),20)*.45;st=cv2.GaussianBlur(np.clip(k-.22,0,1),(0,0),sigmaX=46,sigmaY=.8);a=a+cv2.resize(g+st*np.array([.25,.7,1.],'f4')*.55,(W,H))*.55
    Yy,Xx=np.ogrid[-1:1:H*1j,-1:1:W*1j];a=a*(1-.34*np.clip((Xx**2*.75+Yy**2*.45),0,1.3)**1.5)[...,None]
    a=np.clip(a,0,1)**(1/2.2);l=a.mean(-1,keepdims=True);a=l+(a-l)*1.07;a=a+np.array([-.010,.002,.012],'f4')*(1-l)**2+np.array([.012,.003,-.012],'f4')*l**2
    o=np.zeros((1080,W,3),'u1');o[Y0:Y0+H]=(np.clip(a,0,1)*255+.5).astype('u1')[...,::-1];cv2.imwrite(f'{OUT}/{Z}_{f:04d}.jpg',o,[cv2.IMWRITE_JPEG_QUALITY,96])
