# Entfernt die fotografierten Flugzeuge samt Schatten aus dem Luftbild, dort stehen jetzt 3D-Modelle. Ergebnis: ortho_*.jpg ersetzt, Kennzeichen .retusche
import os,glob,cv2,numpy as np
from flugzeug import STELL
def machen(ORT):
    z=f'{ORT}/.retusche'
    if os.path.exists(z):return
    for f in glob.glob(f'{ORT}/ortho_*.jpg'):
        e,n=map(int,os.path.basename(f)[6:-4].split('-'));L=[q for q in STELL if e*1000-80<q[0][0]<e*1000+1080 and n*1000-80<q[0][1]<n*1000+1080]
        if not L:continue
        im=cv2.imread(f);W=im.shape[0];s=W/1000;g=1024;kl=cv2.resize(im,(g,g),interpolation=cv2.INTER_AREA);ma=np.zeros((g,g),'u1');k=g/1000
        P=lambda x,y:(int((x-e*1000)*k*16),int(((n+1)*1000-y)*k*16))
        for (hx,hy),(nx,ny) in L:
            a=np.array([nx-hx,ny-hy]);l=np.hypot(*a);u=a/l;q=np.array([-u[1],u[0]]);h=np.array([hx,hy])
            for i in range(-5,6):       # Umriss vom Flugzeug bis zum Ende des Schattens im Norden
                dx,dy=.14*l*i/5,.36*l*abs(i)/5
                for t0,t1,b0,b1 in((-.05,1.05,.10,.10),(.30,.72,.54,.54),(-.07,.20,.24,.24)):
                    c=[h+u*l*t+q*l*b*v+[dx,dy] for t,b,v in((t0,b0,1),(t1,b1,1),(t1,b1,-1),(t0,b0,-1))];cv2.fillPoly(ma,[np.array([P(*x) for x in c],'i4')],255,shift=4)
        lu=kl.mean(-1);gut=((ma==0)&(lu>95)).astype('f4')[...,None];voll=kl.astype('f4');fe=np.zeros((g,g,1),'f4')
        for si in(5,12,30,80):      # Farbe des Vorfelds aus der Umgebung, dunkle Reste zaehlen nicht mit
            w=cv2.GaussianBlur(gut,(0,0),si)[...,None];c_=cv2.GaussianBlur(kl.astype('f4')*gut,(0,0),si)/np.maximum(w,1e-6);an=np.clip((w-.12)/.1,0,1)*(1-fe);voll=voll*(1-an)+c_*an if si>5 else kl*(1-an)+c_*an;fe=fe+an
        gm=cv2.GaussianBlur(cv2.resize(ma,(W,W),interpolation=cv2.INTER_LINEAR),(0,0),max(1,.5*s)).astype('f4')[...,None]/255;r=np.random.default_rng(e+n);ko=cv2.resize(r.normal(0,2.2,(W//3,W//3)).astype('f4'),(W,W))[...,None];neu=cv2.resize(voll,(W,W),interpolation=cv2.INTER_CUBIC).astype('f4')+ko;cv2.imwrite(f+'.neu.jpg',np.clip(im*(1-gm)+neu*gm,0,255).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,93]);os.replace(f+'.neu.jpg',f)
        for x in glob.glob(f'{ORT}/k*_{e}-{n}.jpg'):os.remove(x)
    open(z,'w').write('ok')
