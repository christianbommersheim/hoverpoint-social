import sys;sys.argv,_a=[sys.argv[0]],sys.argv
from r import *

sys.argv=_a
TC=[b*B for b in(0,8,20,28,36,48,58,72)];F2=int(round(TC[7]*FPS));DZT=.55/FPS
n3=lambda v:v/np.linalg.norm(v);V3=lambda *a:np.array(a,float)
@njit(fastmath=True)
def strich(I,x0,y0,x1,y1,s,a,c):
    h,w,_=I.shape
    for i in range(x0.shape[0]):
        if not(a[i]>1e-4):continue
        q=s[i]
        if max(x0[i],x1[i])<-20 or min(x0[i],x1[i])>w+20 or max(y0[i],y1[i])<-20 or min(y0[i],y1[i])>h+20:continue
        L=np.hypot(x1[i]-x0[i],y1[i]-y0[i]);m=min(60,int(L/(q*1.1))+1);r=int(q*2.5)+1;k0=a[i]/(q*q+.35)/m**.72;g=-.5/(q*q)
        for j in range(m):
            f=(j+.5)/m;cx=x0[i]+(x1[i]-x0[i])*f;cy=y0[i]+(y1[i]-y0[i])*f
            if cx<-r or cy<-r or cx>w+r or cy>h+r:continue
            for v in range(max(0,int(cy)-r),min(h,int(cy)+r+1)):
                ey=np.exp(g*(v+.5-cy)**2)*k0
                for u in range(max(0,int(cx)-r),min(w,int(cx)+r+1)):
                    e=ey*np.exp(g*(u+.5-cx)**2);I[v,u,0]+=e*c[i,0];I[v,u,1]+=e*c[i,1];I[v,u,2]+=e*c[i,2]
# ---- Welt
ts=np.arange(0,40,1/192);vz=np.interp(ts,[0,TC[1],TC[1]+.25,TC[1]+1.1,TC[2],TC[3],TC[3]+1.1,40],[0,0,12,58,50,44,0,0]);ZT=np.cumsum(vz)/192+.36
zL=lambda t:np.interp(t,ts,ZT);ZO=zL(TC[2]-.3);ZC=zL(99)+14
def xc(z):return ss(4,60,np.abs(z))*(15*np.sin(z*.034)+6*np.sin(z*.081+1))*(1-ss(ZO+40,ZC-20,z))
def hh(x,z):
    d=np.abs(x-xc(z));o=ss(ZO-30,ZO+70,z);n=.5+.5*np.sin(x*.19+1.3*np.sin(z*.07))*np.cos(z*.13+x*.05)
    w=(17*ss(6,26,d)*(.45+.75*n)+4*ss(20,50,d))*(1-.80*o);far=.0035*np.maximum(np.hypot(x,z-ZC)-60,0)**1.5*o
    return w+far+.28*np.sin(x*.5+z*.23)*np.sin(z*.41)+.5*n*ss(2,8,d)+.9*np.sin(x*.07)*np.cos(z*.06)*o
def H0(x,z):return float(hh(np.array(x,float),np.array(z,float)))
def hsh(i,j,k):v=np.sin(i*127.1+j*311.7+k*74.7)*43758.5453;return v-np.floor(v)
class Kam:
    def __init__(s,c,z,roll=0,f=1150,cy=H/2):
        s.c=np.array(c,float);d=n3(np.array(z,float)-s.c);r=n3(np.cross([0,1,0],d));u=np.cross(d,r);cr,sr=np.cos(roll),np.sin(roll);s.r,s.u,s.d,s.f,s.cy=r*cr+u*sr,u*cr-r*sr,d,f,cy
    def __call__(s,P):
        q=P-s.c;z=q@s.d;k=s.f/np.maximum(z,.08);return W/2+(q@s.r)*k,s.cy-(q@s.u)*k,z
LOD=[(.24,54,0),(.62,150,24),(1.7,420,68)];GIT=[]
for cell,ext,inn in LOD:
    n=int(ext/cell);i,j=np.meshgrid(np.arange(n)-n//2,np.arange(n)-n//2);m=np.maximum(abs(i),abs(j))*cell>=inn;GIT.append((cell,i[m],j[m],ext/2,inn))
TN=int(200/1.1);ti,tj_=np.meshgrid(np.arange(TN)-TN//2,np.arange(TN)-TN//2);ix=np.arange(TN*TN).reshape(TN,TN);TR=np.concatenate([np.stack([ix[:-1,:-1],ix[1:,:-1],ix[:-1,1:]],-1).reshape(-1,3),np.stack([ix[1:,1:],ix[1:,:-1],ix[:-1,1:]],-1).reshape(-1,3)])
def tiefe(K):
    a=K.c+K.d*55;x=(ti+np.floor(a[0]/1.1))*1.1;z=(tj_+np.floor(a[2]/1.1))*1.1;P=np.stack([x,hh(x,z)-.12,z],-1).reshape(-1,3);X,Y,Z=K(P);zt=Z[TR];ok=(zt.min(1)>.5)
    zb=np.full((H//4,W//4),1e9);zbuf((X[TR][ok]/4).clip(-3000,3000),(Y[TR][ok]/4).clip(-3000,3000),zt[ok],zb);return zb
def frei(zb,x,y,z,e=.03):u=(x/4);v=(y/4);ok=(u>=0)&(v>=0)&(u<W//4)&(v<H//4);o=np.ones(len(x));o[ok]=z[ok]<zb[v[ok].astype(int),u[ok].astype(int)]*(1+e)+.35;return o
def zeichne(I,P,P0,K,K0,s,a,c,zb=None,smin=.8,smax=7):   # s in Metern, mit Bewegungsunschaerfe
    x,y,z=K(P);x0,y0,z0=K0(P0);ok=(z>.15)&(z0>.15)&(x>-900)&(x<W+900)&(y>-900)&(y<H+900)
    if not ok.any():return
    x,y,z,x0,y0=x[ok],y[ok],z[ok],x0[ok],y0[ok];s=np.broadcast_to(s,ok.shape)[ok];a=np.broadcast_to(a,ok.shape)[ok];c=np.broadcast_to(c,(len(ok),3))[ok]
    px=s*K.f/z;S=px.clip(smin,smax);A=a*np.minimum(1,(px/smin)**1.3)*np.maximum(1,S/1.)**1.2
    if zb is not None:A=A*frei(zb,x,y,z)
    strich(I,*(np.float32(v) for v in(x0,y0,x,y,S,A)),np.ascontiguousarray(np.float32(c)))
def boden(I,K,K0,zb,t,g,welle=None,hell=1.):
    a=K.c+K.d*np.array([18,0,18])
    for cell,i,j,hw,inn in GIT:
        I0,J0=np.floor(a[0]/cell)+i,np.floor(a[2]/cell)+j;r1,r2=hsh(I0,J0,1),hsh(I0,J0,2);x=(I0+r1*.7)*cell;z=(J0+r2*.7)*cell;y=hh(x,z);P=np.stack([x,y,z],-1);d=np.hypot(x-K.c[0],z-K.c[2])
        st=1.5 if cell<.5 else 3.;f=(y/st)%1;f=np.minimum(f,1-f)*st;ko=np.exp(-(f/(.10+cell*.16))**2)*ss(.3,1.2,y)
        A=g*np.exp(-d/95)*(.16+.15*r1+.95*ko)*(1-ss(hw*.82,hw*1.0,np.maximum(abs(i),abs(j))*cell))*(.85+.3*np.sin(t*2+r2*40));C_=TEAL*(1-ko[:,None])+CY*.9*ko[:,None]
        if welle:
            q,R,st2=welle;e=np.exp(-((np.hypot(x-q[0],z-q[2])-R)/5)**2)*st2;A=A+e*2.2;C_=C_*(1-e.clip(0,1)[:,None])+WARM*e.clip(0,1)[:,None]
        ok=A>.01;zeichne(I,P[ok],P[ok],K,K0,.022+cell*.03,A[ok]*hell,C_[ok],zb if cell<1 else zb)
DU=rg.random((5200,3));
def staub(I,K,K0,g):
    b=np.array([46,26,60.]);P=(DU*b-K.c)%b+K.c-b/2;P+=K.d*18;zeichne(I,P,P,K,K0,.03,g*.6*(1-ss(.3,.5,np.abs(DU[:,0]-.5)*0)),np.array([.75,.9,1.]))
# ---- Pilot
s_=trimesh.load('pilot.glb');pp,pn,pm=[],[],[]
for n in s_.graph.nodes_geometry:
    if 'Koerper' in n and False:continue
    T_,g_=s_.graph[n];m=s_.geometry[g_].copy();m.apply_transform(T_);mt=s_.geometry[g_].visual.material.name;k=int(m.area*26000)+30;p,fi=trimesh.sample.sample_surface(m,k,seed=5);pp.append(p);pn.append(m.face_normals[fi]);pm.append(np.full(k,{'p_gurt':1,'p_zip':1,'p_kappe':2,'p_screen':3}.get(mt,0)))
pp,pn,pm=np.concatenate(pp),np.concatenate(pn),np.concatenate(pm);print('Pilotpunkte',len(pp));SCH=V3(0,1.14,.37)
def pilot(I,K,K0,t,glut,rand=1.,g=1.,y0=0.):
    P=pp+[0,y0,0];v=K.c-P;dz=np.linalg.norm(v,axis=1);v/=dz[:,None];nv=(pn*v).sum(1);x,y,z=K(P)
    u=(x/7).astype(int);w=(y/7).astype(int);ok=(u>=0)&(w>=0)&(u<W//7+1)&(w<H//7+1)&(z>.1);zb=np.full((H//7+1,W//7+1),1e9);np.minimum.at(zb,(w[ok],u[ok]),z[ok]);vis=np.zeros(len(P));vis[ok]=z[ok]<zb[w[ok],u[ok]]+.10;vis*=nv>-.05
    fr=(1-nv.clip(0,1))**2.2;l=SCH+[0,.03+y0,-.02]-P;d2=(l**2).sum(1)+.02;lb=((pn*l).sum(1)/np.sqrt(d2)).clip(0,1)/d2*.055
    a=vis*(.035+.62*fr*rand+np.where(pm==1,.25,0)*rand);px=K.f/max(.3,np.median(z));dens=(px/330)**1.5
    c=WARM*(.9*a[:,None])+np.array([.35,.9,1.])*(vis*lb*glut*1.6)[:,None];A=c.max(1)+1e-6;zeichne(I,P,P,K,K0,.0026,A*g*.85*np.clip(dens,.05,2.2),c/A[:,None],None,.8,3)
    zeichne(I,np.array([SCH+[0,y0,0]]),np.array([SCH+[0,y0,0]]),K,K0,.02,np.array([3*glut*g]),CY+.1,None,4,26)
# ---- Drohne in der Welt
def rot(yaw,pitch,roll):
    c,s=np.cos,np.sin;return np.array([[c(yaw),0,s(yaw)],[0,1,0],[-s(yaw),0,c(yaw)]])@np.array([[1,0,0],[0,c(pitch),-s(pitch)],[0,s(pitch),c(pitch)]])@np.array([[c(roll),-s(roll),0],[s(roll),c(roll),0],[0,0,1]])
def dpkt(t,j=True):
    P=DP.copy()
    for k in range(4):
        i=DK==k;w=(t+DJ[i]*.014*j)*(41 if k in(0,3) else -41);d=P[i]-PC[k];c,s=np.cos(w),np.sin(w);P[i]=PC[k]+np.stack([d[:,0]*c-d[:,2]*s,d[:,1],d[:,0]*s+d[:,2]*c],1)
    return P
ZD=rg.normal(0,1,(N,3));ZD/=np.linalg.norm(ZD,axis=1,keepdims=True);ZR=.35+1.1*rg.random(N)
def drohne3(I,K,K0,t,pos,R,sc,g=1.,platz=0.,platz0=0.,pos0=None,R0=None):
    pos0=pos if pos0 is None else pos0;R0=R if R0 is None else R0;B0=dpkt(t);P=B0@R.T*sc+pos;P0=B0@R0.T*sc+pos0;n=DN@R.T;v=K.c-P;v/=np.linalg.norm(v,axis=1,keepdims=True);nv=(n*v).sum(1)
    tx,ty,tz=K(DT@R.T*sc+pos);a=DA*(.42+1.0*(n@n3(V3(-.4,.8,.4))).clip(0,1)+1.0*(1-np.abs(nv))**2);a=np.where(DK>=0,DA*.55,a);zm=(pos-K.c)@K.d
    if platz<1.5 and tz.min()>.1:
        zb=np.full((H//2,W//2),1e9);zbuf((tx/2).clip(-4000,4000),(ty/2).clip(-4000,4000),tz,zb);x,y,z=K(P);u=(x/2).astype(int);w=(y/2).astype(int);ok=(u>=0)&(w>=0)&(u<W//2)&(w<H//2);o=np.ones(N);o[ok]=np.where(z[ok]<zb[w[ok],u[ok]]+.013*sc,1,.04);a*=o
    if platz>0:P=P+ZD*(platz*ZR)[:,None];P0=P0+ZD*(platz0*ZR)[:,None];a=a*(1+1.6*min(1,platz/8))
    wpx=sc*K.f/max(zm,.3);zeichne(I,P,P0,K,K0,.0017*sc,a*g*np.clip((wpx/850)**1.5,.04,4.5)*1.05,DC,None,.85,5)
def blink(I,K,pos,R,sc,t,t0,k=1.):
    ph=(t-t0)%(2*B);b=np.exp(-ph*7)
    if t<t0 or b<.02:return
    x,y,z=K((V3(0,.085,.2)@R.T*sc+pos)[None]);w=sc*K.f/max(z[0],.3)/850*k
    if z[0]>.3:dot(I,x,y,max(1.5,6*w),150*b*w*w,[.8,1,.85]);dot(I,x,y,max(4,30*w),800*b*w*w,GRN);dot(I,x,y,max(12,120*w),2800*b*w*w,GRN*.8)
def stern(I,K,P,g,c=GOLD,zb=None):
    x,y,z=K(np.array([P]))
    if z[0]<.2 or (zb is not None and frei(zb,x,y,z)[0]<.5):return
    w=float(np.clip(9/z[0],.35,2.2));x,y=float(x[0]),float(y[0]);dot(I,x,y,4.5*w,80*g*w*w,WH);dot(I,x,y,17*w,260*g*w*w,c);dot(I,x,y,64*w,1000*g*w*w,np.array(c)*.8);dot(I,x,y,190*w,2600*g*w*w,np.array(c)*[.8,.6,.45])
# ---- Leitlicht
def leit(t):
    t=np.asarray(t,float);z=zL(t);s=np.maximum(t-TC[1],0);a=ss(0,1.2,s);x=xc(z)+a*(3.6*np.sin(s*2.3)+1.2*np.sin(s*5.1));y=hh(x,z)+1.14*(1-a)+a*(3.0+1.5*np.sin(s*1.9+.5));return np.stack([x,y,z],-1)
PV=V3(.95,1.50,2.05)
def kam(t):
    i=max(0,np.searchsorted(TC,t,'right')-1)
    if t<TC[1]:
        k=1-(1-cl(t/2.5))**3.2;h0=V3(-16,92,-52);e=PV+V3(-.15,.0,-.28)*ss(2.2,4.13,t);p=h0*(1-k)+e*k;p[1]=92*(1-k)**1.15+e[1]*k;z=V3(0,1.10,.1)*1.;ro=.9*(1-k)**1.5
        return p,z+V3(0,.33,0)*k,ro,1150
    if t<TC[3]:
        s=t-TC[1];L=leit(t);zz=L[2]-10.5;b=ss(.0,1.0,s)**1.0;q=V3(xc(zz)*.75+L[0]*.25,0,zz);q[1]=hh(q[0],zz)+2.3+.5*np.sin(s*1.3);hoch=ss(TC[2]+.2,TC[3],t);q[1]+=6.5*hoch;q[2]-=7*hoch
        if s<1.3:q=V3(PV[0]+(q[0]-PV[0])*b,PV[1]+(q[1]-PV[1])*b,max(PV[2]-.28,0)+(max(q[2],2.2)-2.2)*b)
        vor=leit(t+.28);zi=L*.55+vor*.45+V3(0,.6+1.2*hoch,0);dz=zi-q;ya=np.arctan2(dz[0],dz[2]);pi=np.arctan2(dz[1],np.hypot(dz[0],dz[2]))
        w=ss(.05,.62,s);d0=V3(0,1.58,.1)-PV;ya0=np.arctan2(d0[0],d0[2]);ya0=ya0+2*np.pi if ya0<0 else ya0;ya=ya0*(1-w)+ya*w;pi=np.arctan2(d0[1],np.hypot(d0[0],d0[2]))*(1-w)+pi*w
        kr=(xc(zz+14)-2*xc(zz+4)+xc(zz-6))/100;return q,q+V3(np.sin(ya)*np.cos(pi),np.sin(pi),np.cos(ya)*np.cos(pi)),float(-kr*3.2*w*(1-hoch))+.5*np.sin(np.pi*ss(0,.7,s))*.5,1150-170*ss(.2,1,s)*(1-hoch)
    Q=V3(0,0,ZC)
    if t<TC[4]:
        s=t-TC[3];a,_z,r0,f0=kam(TC[3]-1e-4);b=ss(0,1.7,s);an=np.pi+.9*s**1.1*.52;R=46-15*ss(.6,3.6,s);o=Q+V3(np.sin(an)*R,5+10*ss(.8,3.9,s),np.cos(an)*R);z0=a+n3(_z-a)*40;return a*(1-b)+o*b,z0*(1-b)+(Q+V3(0,19,0))*b,.10*np.sin(s)*b,f0*(1-b)+1120*b
    if t<TC[5]:
        s=t-TC[4];an=np.pi+.9*(TC[4]-TC[3])**1.1*.52;dv=V3(np.sin(an),0,np.cos(an));se=V3(dv[2],0,-dv[0]);D,_=dpos(t);zu=(D-Q)@dv;k=max(0,zu-22);cz=17.5+(k-14*ss(0,26,k))*(1 if k>0 else 0);o=Q+dv*cz+V3(0,20.5-5.5*ss(1.2,2.7,s)+5*ss(3.4,5.5,s),0)+se*(2.2*np.sin(s*.5)+4.5*ss(3.3,5.5,s))
        sh=.9*np.exp(-s*3.2);return o+sh*V3(np.sin(t*71),np.sin(t*83+1),0),D*1.0+sh*V3(np.sin(t*65),np.sin(t*77),0),.05*np.sin(s*.8)+.14*ss(3.2,4.2,s),1000
    if t<TC[6]:
        s=t-TC[5];z=ZO*.55+5*s;return V3(xc(z),hh(xc(z),z)+9,z),V3(xc(z+40),9+hh(xc(z+20),z+20),z+40),.05*np.sin(s),1000
    s=t-TC[6];k=s/7.23;e=ss(0,1,k);return V3(.75-.85*e,1.45+.85*e,2.75+.75*e),V3(.02,1.60+.10*e,-.1),.02*np.sin(s*.7),1120
AN=np.pi+.9*(TC[4]-TC[3])**1.1*.52;DV=V3(np.sin(AN),0,np.cos(AN))
def dpos(t):
    s=t-TC[4];u=max(0,s-1.75);f=.5*26*min(u,1.1)**2+max(0,u-1.1)*28.6;p=V3(0,20+.35*np.sin(s*2.2),ZC)+DV*f+V3(0,1.6*ss(0,1.3,u),0);k=ss(0,.5,u);return p,rot(AN+np.pi+.5*(1-ss(.5,1.9,s))+.08*np.sin(s*3),-.30*k+.03*np.sin(s*2.7),.06*np.sin(s*2.1))
# ---- Schwarm
NS=1000;NP=N//NS;SI=np.repeat(np.arange(NS),NP);SK=np.tile(np.arange(NP)/NP,NS);sd=rg.random(NS);dz_=rg.uniform(-4,95,NS);tj=rg.uniform(TC[2]-.55,TC[3]-.1,NS);tj[:14]=np.linspace(TC[2]-1.5,TC[2]-.1,14);se=np.where(rg.random(NS)<.5,-1,1)*rg.uniform(38,80,NS);ox=rg.normal(0,1,NS);oy=rg.gamma(2,1.6,NS);ph=rg.random(NS)*6.28;sc_=np.where(rg.random((NS,1))<.3,CY,np.where(rg.random((NS,1))<.5,GOLD,WARM))
def sw(t,i):
    z=zL(t)+dz_[i];k=ss(tj[i]-1.7,tj[i],t);br=3.5+7*ss(TC[2],TC[3],t)+.10*np.maximum(dz_[i],0);x=xc(z)+se[i]*(1-k)**1.6+ox[i]*br+1.5*np.sin(t*2.2+ph[i]);y=hh(x,z)+.8+(oy[i]+.8*np.sin(t*2.9+ph[i]*2))*(.3+.7*k);return np.stack([x,y,z],-1)
vu=rg.random(N)**.8;va=(rg.integers(0,6,N)*np.pi/3+rg.normal(0,.20,N));vr=1+.14*rg.normal(0,1,N);vt=rg.random(N)*.9
def wirbel(t):
    s=t-TC[3];q=cl((t-16.35)/1.95)**2.6;om=3.0/(.55+vu);w=va+vu*5.5+om*s*.75+16*q**1.5;r=(2.2+14*vu**1.35)*vr*(1-q)*(1+.10*np.sin(s*3+vu*9));y=(1.5+40*vu)*(1-q)+20*q;return np.stack([r*np.sin(w),y,ZC+r*np.cos(w)],-1)
def menge(t,tau=.34):
    A=sw(t-SK*tau,SI)
    if t<TC[3]-.2:return A,0
    k=ss(0,1.15,t-(TC[3]-.15)-vt)[:,None];return A*(1-k)+wirbel(t)*k,k[:,0]
# ---- Laternen im Schlussbild
NLA=1700;lax=rg.uniform(-60,60,NLA);laz=-rg.uniform(3.5,105,NLA)**1.0;lat=rg.uniform(-9,6.5,NLA);lav=rg.uniform(.9,2.2,NLA);lac=np.where(rg.random((NLA,1))<.22,CY,np.where(rg.random((NLA,1))<.6,GOLD,WARM))
def telefon(t):
    s=t-TC[5];k=1-np.exp(-s*4.2)*np.cos(s*5);ya=-1.25*(1-k)-.30+.44*ss(.3,4.8,s);pi=.16-.20*ss(0,4.5,s);z=2.44-.30*ss(.5,5,s)+2.5*np.exp(-s*5);R=rot(ya,pi,.03*np.sin(s));return R,V3(0,-.145*z,z)
FP=1100;hp=rr(N,-.5,-1.111,.5,1.111,.135);hd=R2>.72;ht=np.where(rg.random(N)<.35,.07,0.)
def handy(I,t):
    R,o=telefon(t);d=np.where(hd,np.abs(V[:,2])*.05,np.abs(V[:,2])*.0025);n=hp/np.linalg.norm(hp,axis=1,keepdims=True);k=ss(.0,.75,t-TC[5]-R3*.35);P=np.concatenate([hp*1.035+n*d[:,None],(ht+np.where(hd,V[:,0]*.05,0))[:,None]],1)+V*(1-k)[:,None]*.9;q=P@R.T+o;x=W/2+FP*q[:,0]/q[:,2];y=H/2-FP*q[:,1]/q[:,2];la=np.arctan2(hp[:,1],hp[:,0])
    splat(I,np.float32(x),np.float32(y),np.full(N,1.0,np.float32),np.float32(np.where(hd,.16,.62)*k*(.6+1.1*np.exp(-3*(1-np.cos(la+t*2.2))))),np.float32(np.where((R3<.4)[:,None],CY,WARM)))
T2=[Text(['Ein Pilot.','Eine Idee.'],150,300,.55,3.45,[WH,GOLD]),Text(['Er schreibt mir','einen Satz.'],124,290,5.15,8.2,[WH,GOLD]),Text(['Und er ist','nicht allein.'],142,290,TC[2]+.25,TC[3]-.35,[WH,CY]),
 Text(['Aus einem Satz','wurde das.'],112,250,TC[5]+.25,TC[6]-.4,[WH,CY]),Text(['Gebaut aus','euren Ideen.'],146,270,TC[6]+.5,TC[6]+3.55,[WH,CY]),Text(['Welche','fehlt noch?'],146,270,TC[6]+3.9,TC[7]-.4,[WH,GOLD])]
fu2=Image.new('L',(W,H));d=ImageDraw.Draw(fu2);s='Aufnahme aus der Hoverpoint-App · Karte: © OpenStreetMap';d.text(((W-d.textlength(s,font=ft))/2,1790),s,font=ft,fill=255);fu2=np.asarray(fu2,np.float32)/255
SP3=rg.normal(0,1,(2600,3));SP3/=np.linalg.norm(SP3,axis=1,keepdims=True);SP3[:,1]=np.abs(SP3[:,1])*.9+.02;SB=rg.random(2600)**4
def bild(n):
    t=n/FPS;I=np.zeros((H,W,3),np.float32);I+=np.float32([.0012,.004,.0075]);sh=lambda q:np.searchsorted(TC,q,'right');t0=t-DZT if sh(t-DZT)==sh(t) or t<TC[4] and t>.05 else t;t0=max(t0,0)
    K=Kam(*kam(t));K0=Kam(*kam(t0));inA,inB,inV,inD,inP,inE=t<TC[1],TC[1]<=t<TC[3],TC[3]<=t<TC[4],TC[4]<=t<TC[5],TC[5]<=t<TC[6],t>=TC[6]
    zeichne(I,K.c+SP3*900,K0.c+SP3*900,K,K0,.9,(SB*.9+.05)*(.4 if inP else 1),np.array([.75,.88,1.]))
    dunkel=1-.85*cl((t-17.0)/1.3)*(inV)
    w=None
    if inD:w=(V3(0,0,ZC),85*(t-TC[4])**.8,1.6*np.exp(-(t-TC[4])*.75))
    zb=tiefe(K);boden(I,K,K0,zb,t,(1.1+2.6*(1-ss(.6,2.3,t)))*(.55 if inP else 1)*dunkel,w)
    if inA:staub(I,K,K0,1.5*(1-ss(1.2,2.4,t)))
    if inA or (inB and t<TC[1]+.9) or inE:
        gl=(.9+.15*np.sin(t*6)) if not inE else .8+1.6*ss(TC[6]+3.6,TC[6]+4.3,t)
        if inA:
            gl*=1+1.6*ss(3.45,4.1,t)
            stern(I,K,SCH,.10+1.3*(1-ss(.2,2.0,t))+1.2*ss(3.55,4.13,t)**2,CY)
        pilot(I,K,K0,t,gl if not inB else 1.,g=ss(.9,2.2,t),y0=H0(0,0))
    if inB or (inV and t<TC[3]+1.2):
        L=leit(t);e=1-ss(TC[3]+.1,TC[3]+1.1,t);ta=rg_t=(np.arange(7000)/7000)**1.3*.85;tt=np.maximum(t-ta,TC[1]);P=leit(tt)+V3_r*(.02+ta[:,None]*.55)*[1,.7,1];zeichne(I,P,P,K,K0,.03,.5*(1-ta/.85)**1.4*e*(t-ta>TC[1]),GOLD*(1-ta[:,None])+CY*ta[:,None]*.6,zb);stern(I,K,L,(.55+.1*np.sin(t*13))*e,GOLD)
        staub(I,K,K0,.9*ss(TC[1]+.3,TC[1]+1,t)*e)
    if (inB and t>TC[2]-3.2) or inV:
        P,k=menge(t);P0,_=menge(t0);d_=ss(.0,.5,(TC[2]-3.2-t)*-1);f=(1-SK)**1.3*(1-k)+.75*k;kopf=(SK<.06)*(1-k);q=cl((t-16.35)/1.95) if inV else 0;c=np.where((R2<.38)[:,None],CY,GOLD)*np.clip(k,0,1).reshape(-1,1)+sc_[SI]*(1-np.clip(k,0,1).reshape(-1,1)) if inV else sc_[SI]
        zeichne(I,P,P0,K,K0,.045+.10*kopf,(f*(.30 if not inV else .34)+kopf*.9)*d_*(1+.5*q)*(1 if t<18.3 else max(0,1-(t-18.3)/.12)),c,zb if not inV else None,.85,6)
        if inV:stern(I,K,V3(0,20,ZC),(3.6*q**5)*(1 if t<18.25 else max(.012,1-(t-18.25)/.2)),WARM)
    if inD:
        s=t-TC[4];s0=max(t0-TC[4],0);D_=lambda s:52*(s/.17)*np.exp(1-s/.17);p,R=dpos(t);p0,R_0=dpos(t0);drohne3(I,K,K0,t,p,R,15,1.0,D_(s),D_(s0),p0,R_0);blink(I,K,p,R,15,t,TC[4]+4*B)
        stern(I,K,V3(0,20,ZC),9*np.exp(-s*9),WARM);I+=np.float32([2.6,2.1,1.5])*float(np.exp(-s*13))
        if s>1.9:
            for m in PC:
                ta=rg.random(2600)*.9;Q_=np.array([dpos(t-x)[0]+(m@dpos(t-x)[1].T)*15 for x in np.linspace(0,.9,24)]);P=np.stack([np.interp(ta,np.linspace(0,.9,24),Q_[:,a]) for a in range(3)],1)+rg.normal(0,1,(2600,3))*(.06+ta[:,None]*.5);zeichne(I,P,P,K,K0,.05,.55*(1-ta/.9)**1.5*ss(1.9,2.6,s),GOLD,None)
        k=ss(.6,2,s);P=np.stack([lbx,hh(lbx,lbz+ZC)+1.2+2.5*lbr*(1+.2*np.sin(t+lbr*50)),lbz+ZC],1);zeichne(I,P,P,K,K0,.13,k*1.9*(.6+.4*np.sin(t*3+lbr*80)),lbc,zb,.9,6);staub(I,K,K0,.5*ss(2.2,3,s))
    if inP:handy(I,t)
    if inE:
        s=t-TC[6];a=t-TC[6]-lat;LT=np.repeat(np.arange(NLA),9);tk=np.tile(np.arange(9)/9,NLA);aa=np.maximum(a[LT]-tk*.5,0);P=np.stack([lax[LT]+.5*np.sin(aa*.8+LT),hh(lax[LT],laz[LT])+.1+lav[LT]*aa,laz[LT]],1);zeichne(I,P,P,K,K0,.055,(a[LT]>0)*(1-tk)**1.5*np.where(tk==0,2.6,.5)*ss(0,.6,a[LT]),lac[LT],zb,.9,8)
        y0=H0(0,0);p=lambda t:V3(-.17-.15*(1-ss(0,1,(t-TC[6])/5))+.05*np.sin(t*.9),y0+1.80+.32*ss(0,1,(t-TC[6])/6)+.035*np.sin(t*1.9),1.35+.04*np.cos(t*.7));R=rot(np.pi-.55+.1*np.sin(t*.6),.04*np.sin(t*1.3),.05*np.sin(t*1.1));drohne3(I,K,K0,t,p(t),R,.72,1.15,pos0=p(t0));blink(I,K,p(t),R,.72,t,TC[6]+2*B,.9)
        q=t-(TC[6]+3.75)
        if q>0:
            def nl(u):
                k=ss(0,1,cl(u/2.3));a=SCH+[0,y0,0];b=K.c+K.d*3.0+K.r*(12/K.f*3)+K.u*((K.cy-819)/K.f*3.);m=(a+b)/2+V3(.55,.1,.5);return a*(1-k)**2+2*m*k*(1-k)+b*k*k
            e=ss(TC[7]-.5,TC[7],t);ta=np.arange(900)/900*.7;P=np.array([nl(max(q-x,0)) for x in np.linspace(0,.7,40)]);P=np.stack([np.interp(ta,np.linspace(0,.7,40),P[:,i]) for i in range(3)],1)+V3_r[:900]*(.002+ta[:,None]*.02);zeichne(I,P,P,K,K0,.004,1.3*(1-ta/.7)**1.5*(1-e),GOLD,None,1,3);x,y,_=K(nl(q)[None]);licht(I,x[0],y[0],ss(0,.4,q)*(.55+.1*np.sin(t*9))+6*e**2,GOLD);I+=np.float32([1.,.5,.24])*(1.2*e**2)+np.float32([6.,5.4,4.8])*e**5
    for T in T2:T.draw(I,t)
    b1=cv2.resize(I,(W//4,H//4),interpolation=cv2.INTER_AREA);bl=cv2.GaussianBlur(b1,(0,0),3)*.22+cv2.GaussianBlur(b1,(0,0),11)*.17+cv2.GaussianBlur(b1,(0,0),38)*.13
    an=cv2.GaussianBlur(np.clip(b1-1.6,0,5)*(1-.85*ss(17.2,17.7,t)*(1-ss(18.16,18.24,t))),(0,0),sigmaX=42,sigmaY=2.2).max(2,keepdims=True)*np.float32([.16,.42,.80])*.36;I+=cv2.resize(bl+an,(W,H),interpolation=cv2.INTER_LINEAR)
    I*=1.35*vig[:,:,None].astype(np.float32);mx=I.max(2,keepdims=True)+1e-6;O=.42*(1-np.exp(-I))+.58*I/mx*(1-np.exp(-mx*.85));O=O**(1/1.5)
    if inP:
        s=t-TC[5];R,o=telefon(t);im=np.asarray(Image.open(f'sch3/{min(125,int(round(s*24))):03d}.png').convert('RGB'),np.float32)/255;im=np.dstack([im,_rm2]);q=np.array([[-.5,1.111,0],[.5,1.111,0],[.5,-1.111,0],[-.5,-1.111,0]])@R.T+o;dst=np.float32(np.stack([W/2+FP*q[:,0]/q[:,2],H/2-FP*q[:,1]/q[:,2]],1));M=cv2.getPerspectiveTransform(np.float32([[0,0],[1159,0],[1159,2576],[0,2576]]),dst);wi=cv2.warpPerspective(im,M,(W,H),flags=cv2.INTER_AREA);hk=ss(.5,.95,s)*(1-ss(TC[6]-.12,TC[6],t));a=wi[:,:,3:]*hk;km=ss(1.5,1.72,s)*(1-ss(3.5,3.76,s));O=O*(1-a)+wi[:,:,:3]*(.97-.52*km)*a
        if km>0:
            weg=ss(3.4,3.76,s);f=(.92+.80*ss(1.55,2.1,s)+.06*ss(2,3.5,s))*(1-.42*weg);hw,hh_=.46*f,.368*f;ye=.397-.33*ss(1.55,2.1,s)+.05*weg;zf=.06+.36*ss(1.55,2.1,s);mm=np.array([[-hw,ye+hh_,zf*-1],[hw,ye+hh_,-zf],[hw,ye-hh_,-zf],[-hw,ye-hh_,-zf]]);R2_=R*.5+np.eye(3)*.5;q=mm@R2_.T+o;ds=np.float32(np.stack([W/2+FP*q[:,0]/q[:,2],H/2-FP*q[:,1]/q[:,2]],1));kc=cv2.warpPerspective(KARTE,cv2.getPerspectiveTransform(np.float32([[0,0],[1,0],[1,1],[0,1]])*np.float32([KARTE.shape[1],KARTE.shape[0]]),ds),(W,H),flags=cv2.INTER_AREA);ka=kc[:,:,3:]*km
            sch=cv2.GaussianBlur(cv2.resize(kc[:,:,3],(W//4,H//4)),(0,0),9);sch=cv2.resize(sch,(W,H))[:,:,None]*km;O=O*(1-.35*sch)+np.float32([.10,.50,.58])*sch*.75;O=O*(1-ka)+kc[:,:,:3]*ka
        O=O*(1-fu2[:,:,None]*hk)+fu2[:,:,None]*hk*.85
    ta=top[:,:,3:]*(ss(.1,.6,t)*(1-ss(TC[7]-.5,TC[7]-.1,t)));O=O*(1-ta)+top[:,:,:3]*ta
    return (cl(O+np.random.default_rng(n).normal(0,.0075,(H,W,1)).astype(np.float32))*255+.5).astype(np.uint8)
V3_r=rg.normal(0,1,(7000,3));lbr=rg.random(2600);_an=rg.random(2600)*6.28;_ra=150*np.sqrt(rg.random(2600));lbx=_ra*np.sin(_an);lbz=_ra*np.cos(_an);lbc=np.where(rg.random((2600,1))<.3,CY,GOLD);_rm=Image.new('L',(1159,2576));ImageDraw.Draw(_rm).rounded_rectangle([0,0,1158,2575],150,fill=255);_rm2=np.asarray(_rm,np.float32)/255
def _karte():
    k=cv2.imread('app/karte.png')[:,:,::-1].astype(np.float32)/255;h,w=k.shape[:2];m=Image.new('L',(w,h));ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],46,fill=255);r=Image.new('L',(w,h));ImageDraw.Draw(r).rounded_rectangle([3,3,w-4,h-4],44,outline=255,width=8);m=np.asarray(m,np.float32)/255;r=np.asarray(r,np.float32)[:,:,None]/255;return np.dstack([k*(1-r)+np.float32([.75,1,1])*r,m])
KARTE=_karte()
if __name__=='__main__':
    import time;o=sys.argv[1];os.makedirs(o,exist_ok=True);fr=range(int(sys.argv[2]),F2,int(sys.argv[3])) if len(sys.argv)>4 else [int(float(z)*FPS) for z in sys.argv[2].split(',')]
    for n in fr:
        z=time.time()
        if os.path.exists(f'{o}/{n:04d}.jpg') and len(sys.argv)>4:continue
        cv2.imwrite(f'{o}/{n:04d}.jpg',bild(n)[:,:,::-1],[1,96]);print(n,round(time.time()-z,2),flush=True)
