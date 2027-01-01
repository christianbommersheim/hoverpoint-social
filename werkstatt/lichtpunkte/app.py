import numpy as np,cv2,os
os.makedirs('sch3',exist_ok=True);ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
def R(f):
    i=cv2.imread('app/'+f);i[30:70,1092:1130]=i[30:70,1050:1088];return i.astype(np.float32)   # gruener Systempunkt
a,m,l=R('a.jpg'),R('m.jpg'),R('l.jpg');H,W=a.shape[:2];print(W,H);HD=271
cv2.imwrite('app/karte.png',m[404:1257,47:1113]);T1=1.45
Y,X=np.ogrid[:H,:W]
for n in range(126):
    t=n/24;o=a.copy();d=ss(1.0,1.1,t)*(1-ss(1.3,1.5,t))
    if d>0:g=np.clip((40+90*ss(1.0,1.45,t)-np.hypot(X-1040,Y-2030))/8,0,1)*d*.45;o=o*(1-g[:,:,None])+np.float32([150,140,0])*g[:,:,None]
    k=ss(T1,T1+.4,t)
    if k>0:
        s=int((W)*(1-k));b=o.copy();b[HD:,s:]=l[HD:,:W-s]
        if s>0:b[HD:,:s]=o[HD:,(W-s)//3:(W-s)//3+s]*(1-.25*k)
        o=b
    cv2.imwrite(f'sch3/{n:03d}.png',np.clip(o,0,255).astype(np.uint8))
