# Handybild aus zwei echten Screenshots von Christian (App, 31.12.2026). Namen, Koordinaten und Drohnenmodell unkenntlich, sonst unveraendert.
# python3 schirm.py KARTE.jpg ZONE.jpg  -> schirm/00.jpg bis 47.jpg (Karte, Tipp auf "Auflagen", Zonen-Briefing faehrt hoch)
import cv2,sys,numpy as np
A,B=[cv2.imread(f) for f in sys.argv[1:3]];H,W=A.shape[:2];B=cv2.resize(B,(W,H));k=W/1159;print(W,H)
def karte(i,x0,y0,x1,y1,wink=None):
    # Schrift auf der Karte: dunkle und helle Buchstabenkanten auffuellen
    m=np.zeros((H,W),'u1')
    if wink is None:cv2.rectangle(m,(int(x0*k),int(y0*k)),(int(x1*k),int(y1*k)),255,-1)
    else:cv2.fillPoly(m,[(np.array(wink)*k).astype('i4')],255)
    return cv2.inpaint(i,m,5*k,cv2.INPAINT_TELEA)
def weich(i,x0,y0,x1,y1):
    x0,y0,x1,y1=[int(v*k) for v in(x0,y0,x1,y1)];t=i[y0:y1,x0:x1].copy();h,w=t.shape[:2];q=cv2.GaussianBlur(cv2.resize(cv2.resize(t,(max(2,w//int(34*k+1)),3),interpolation=cv2.INTER_AREA),(w,h),interpolation=cv2.INTER_CUBIC),(0,0),9*k);m=np.zeros((h,w),'f4');r=int(9*k);m[r:-r,r:-r]=1;m=cv2.GaussianBlur(m,(0,0),4*k)[...,None];hg=np.median(t.reshape(-1,3)[t.reshape(-1,3).sum(1)>690],0) if (t.sum(2)>690).any() else t.mean((0,1));q=q*m+hg*(1-m);i[y0:y1,x0:x1]=q;return i
for n in(0,1):
    i=(A,B)[n];i=karte(i,382,366,534,406);i=karte(i,812,464,932,504)
    if n==0:
        i=karte(i,482,938,760,982);i=karte(i,0,0,0,0,[(16,1600),(120,1596),(300,1600),(440,1558),(560,1546),(634,1550),(636,1592),(560,1596),(450,1618),(330,1630),(200,1638),(16,1642)]);i=karte(i,298,1640,326,1654);i=karte(i,190,2440,492,2486);A=i
    else:i=weich(i,54,944,466,990);i=weich(i,764,756,1106,794);i=weich(i,488,2352,594,2390);B=i
cv2.imwrite('/tmp/sa.png',A);cv2.imwrite('/tmp/sb.png',B)
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))))
y0=int(644*k);M=np.ones((H-y0,W),'f4');r=int(66*k);yy,xx=np.mgrid[:r,:r];e=np.clip(r-np.hypot(r-xx,r-yy)+.5,0,1);M[:r,:r]=e;M[:r,-r:]=e[:,::-1]
for f in range(48):
    t=f/47;d=ss(.42,.85,t);i=A.astype('f4');q=ss(.02,.40,t)
    if 0<q<1:
        o=i.copy();cv2.circle(o,(int(48*k),int(660*k)),int((40+70*q)*k),(255,255,255),-1,cv2.LINE_AA);i=i+(o-i)*.55*np.sin(np.pi*q)
    i=i*(1-.44*d);v=int((H-y0)*(1-ss(.42,1,t)));h=H-y0-v
    if h>0:m=M[:h,:,None];i[y0+v:]=i[y0+v:]*(1-m)+B[y0:y0+h]*m
    if f==47:i=B.astype('f4')
    cv2.imwrite(f'schirm/{f:02d}.jpg',np.clip(i,0,255).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,94])
cv2.imwrite('/tmp/b.jpg',np.hstack([cv2.imread(f'schirm/{n}.jpg') for n in('00','32','47')]))
