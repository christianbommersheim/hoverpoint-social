import numpy as np,cv2,os
W,H=1348,2758;os.makedirs('sch2',exist_ok=True);R=lambda f:cv2.imread('echt/'+f)
a=R('a.jpg').astype(np.float32)
for y in range(558,566):a[y]=a[557]*(1-(y-557)/9)+a[566]*((y-557)/9)
a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);l=cv2.resize(R('l.jpg'),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
m1,m2=R('m1.jpg'),R('m2.jpg');w=min(m1.shape[1],m2.shape[1]);m=np.vstack([m1[:,:w],m2[:,:w]])[6:-6,6:-6].astype(np.float32);mh,mw=m.shape[:2];print(mw,mh)
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1));HD=int(88/1565*H)
def karte(t):
    k=ss(0,1.7,t);z=1.04+.36*k;cw=mw/z;ch=min(mh,cw*H/W);cx=mw*(.5+.055*k);cy=mh*(.5-.01*k);x0=np.clip(cx-cw/2,0,mw-cw);y0=np.clip(cy-ch/2,0,mh-ch);M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]]);return cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
yb,xb=int(970/1565*H),W//2;T1,T2=1.50,3.25
for n in range(126):
    t=n/24
    if t<T1+.35:
        o=a.copy();d=ss(1.12,1.22,t)*(1-ss(1.34,1.46,t))
        if d>0:
            Y,X=np.ogrid[:H,:W];r=40+260*ss(1.12,1.5,t);g=np.clip((r-np.hypot(X-xb-120,Y-yb))/12,0,1)*d*.45;bt=(Y>yb-54)&(Y<yb+54)&(X>92)&(X<W-92);o+=((255-o)*(g*bt)[:,:,None])
    if t>=T1:
        k=ss(T1,T1+.35,t);q=karte(t-T1)
        if t<T2+.45:
            if k<1:s=int(W*(1-k));b=np.full_like(q,0);b[:,s:]=q[:,:W-s];b[:,:s]=o[:,W-s-(W-s)//1:W-(W-s)][:,:s] if 0 else o[:,(W-s)//3:(W-s)//3+s]*(1-.25*k);o=b
            else:o=q
    if t>=T2:
        k=ss(T2,T2+.5,t);s=int((H)*(1-k)*.999);b=o.copy() if t<T2+.45 else np.full((H,W,3),(243,242,238),np.float32)
        s=min(s,H)
        body=l[HD:];y=HD+s
        if y<H:b[y:]=body[:H-y]
        if s<H-HD and y>HD and k>.97:b[HD:y]=l[H-8:H-7].mean((0,1))
        b[:HD]=b[:HD]*(1-k)+l[:HD]*k;o=b
    cv2.imwrite(f'sch2/{n:03d}.png',np.clip(o,0,255).astype(np.uint8))
