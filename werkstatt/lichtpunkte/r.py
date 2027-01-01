import numpy as np,cv2,trimesh,sys,os
from numba import njit,prange
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,24
B=60/116.2;C=[b*B for b in(0,8,15,22,32,44,54,66)];F=int(round(C[7]*FPS))
rg=np.random.default_rng(7);N=60000
cl=lambda x:np.clip(x,0,1);ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(cl((x-a)/(b-a)))
GOLD=np.array([1.,.70,.30]);WARM=np.array([1.,.80,.46]);CY=np.array([.16,.82,.95]);TEAL=np.array([.05,.42,.50]);GRN=np.array([.15,1.,.38]);WH=np.array([1.,.97,.92])
@njit(fastmath=True)
def splat(I,x,y,s,a,c):
    h,w,_=I.shape
    for i in range(x.shape[0]):
        if a[i]<=1e-5:continue
        q=s[i];r=int(q*2.6)+1;cx=x[i];cy=y[i]
        if cx<-r or cy<-r or cx>w+r or cy>h+r or not(q>0):continue
        k=a[i]/(q*q+.35);g=-.5/(q*q)
        for v in range(max(0,int(cy)-r),min(h,int(cy)+r+1)):
            ey=np.exp(g*(v+.5-cy)**2)*k
            for u in range(max(0,int(cx)-r),min(w,int(cx)+r+1)):
                e=ey*np.exp(g*(u+.5-cx)**2)
                I[v,u,0]+=e*c[i,0];I[v,u,1]+=e*c[i,1];I[v,u,2]+=e*c[i,2]
def dot(I,x,y,s,a,c):
    splat(I,np.atleast_1d(np.float32(x)),np.atleast_1d(np.float32(y)),np.atleast_1d(np.float32(s)),np.atleast_1d(np.float32(a)),np.atleast_2d(np.float32(c)))
def licht(I,x,y,g,c=WARM):   # einzelnes Licht mit Hof
    dot(I,x,y,5,90*g,WH);dot(I,x,y,18,260*g,c);dot(I,x,y,62,900*g,np.array(c)*.8);dot(I,x,y,150,1500*g,np.array(c)*[.8,.6,.45])
def font(px,w=800,wd=100):
    f=ImageFont.truetype('archivo.ttf',px)
    try:f.set_variation_by_axes([w if a['name'] in(b'Weight','Weight') else wd for a in f.get_variation_axes()])
    except Exception:pass
    return f
def maske(lines,px,w=800,lh=1.08,y0=0,x=None,top=True):
    im=Image.new('L',(W,H));d=ImageDraw.Draw(im);f=font(px,w)
    for i,l in enumerate(lines):
        tw=d.textlength(l,font=f);d.text(((W-tw)/2 if x is None else x,y0+i*px*lh),l,font=f,fill=255)
    return np.asarray(im,np.float32)/255
def punkte(m,n,edge=.55):
    e=cv2.morphologyEx(m,cv2.MORPH_GRADIENT,np.ones((3,3)));p=(m/m.sum()*(1-edge)+e/e.sum()*edge).ravel();k=rg.choice(p.size,n,p=p/p.sum());return np.stack([k%W+rg.random(n),k//W+rg.random(n)],1).astype(np.float32)
# ---- Schrift aus Lichtpunkten
class Text:
    def __init__(s,lines,px,y,t0,t1,cols=None,n=15000,w=800):
        s.m=maske(lines,px,w,y0=y);s.p=punkte(s.m,n);s.t=(t0,t1);s.r=rg.random(n);s.v=rg.normal(0,1,(n,2));s.px=px;li=((s.p[:,1]-y)//(px*1.08)).astype(int).clip(0,len(lines)-1)
        cols=cols or [WARM]*len(lines);s.c=np.array(cols)[li].astype(np.float32);s.cm=np.zeros((H,W,3),np.float32)
        for i,c in enumerate(cols):
            a=int(max(0,y+i*px*1.08));b=int(y+(i+1)*px*1.08) if i<len(lines)-1 else H;s.cm[a:b]=c
    def draw(s,I,t):
        a,b=s.t
        if t<a or t>b+.7:return
        d=(s.p[:,0]/W)*.45+s.r*.2;k=ss(0,.55,t-a-d);o=cl((t-b-s.r*.25)/.45);off=s.v*[70,90]*(1-k)[:,None]**1.5+(s.v*[50,30]+[0,-130])*(o**1.6)[:,None]
        q=s.p+off;tw=.75+.45*np.sin(t*5+s.r*60)
        splat(I,q[:,0].astype(np.float32),q[:,1].astype(np.float32),(.85+1.6*(1-k)+2*o).astype(np.float32),(k*(1-o)*tw*.95).astype(np.float32),s.c)
        f=ss(a+.35,a+.95,t)*(1-ss(b,b+.2,t))
        if f>0:I+=s.m[:,:,None]*s.cm*(f*.62)
# ---- Gelaende
GX,GZ=420,300
gx=np.linspace(-46,46,GX)[None]+rg.normal(0,.05,(GZ,GX));gz=(1.5+78*np.linspace(0,1,GZ)**1.5)[:,None]+rg.normal(0,.02,(GZ,GX))
def hoehe(x,z):return 1.5*np.sin(x*.16+1)*np.cos(z*.13)+.8*np.sin(x*.33-z*.21)+.35*np.sin(x*.8+z*.6)+ .0016*np.maximum(z-20,0)**2+.0035*np.maximum(np.abs(x)-7,0)**2
gy=hoehe(gx,gz);gr=rg.random((GZ,GX))
def kam(P,c,pitch,yaw=0,f=1250,cy=H*.5):
    x,y,z=P[...,0]-c[0],P[...,1]-c[1],P[...,2]-c[2];cw,sw=np.cos(yaw),np.sin(yaw);x,z=x*cw-z*sw,x*sw+z*cw;cp,sp=np.cos(pitch),np.sin(pitch);y,z=y*cp+z*sp,-y*sp+z*cp
    zz=np.maximum(z,.05);return W/2+f*x/zz,cy-f*y/zz,z
@njit
def verdeckt(x,y,z,o):
    h=np.full(W//6+2,1e9)
    for j in range(x.shape[0]):
        for i in range(x.shape[1]-1):
            if z[j,i]<.6 or z[j,i+1]<.6:o[j,i]=0;continue
            a=int(x[j,i]/6)
            if 0<=a<h.shape[0]:o[j,i]=1. if y[j,i]<h[a]+1 else 0.
        for i in range(x.shape[1]-1):
            if z[j,i]<.6 or z[j,i+1]<.6:continue
            a=x[j,i]/6;b=x[j,i+1]/6
            if b<a:a,b=b,a
            for u in range(max(0,int(a)),min(h.shape[0]-1,int(b))+1):
                m=max(y[j,i],y[j,i+1])
                if m<h[u]:h[u]=m
def gelaende(I,c,pitch,yaw,g,t,cy=H*.5):
    if g<=0:return
    x,y,z=kam(np.stack([gx,gy,gz+np.floor(0)],-1),c,pitch,yaw,cy=cy);o=np.zeros_like(x);verdeckt(x,y,z,o)
    a=o*g*(.5+.5*gr)*np.exp(-np.maximum(z,0)/42)*(.8+.35*np.sin(t*1.5+gr*40));s=np.clip(5/np.maximum(z,.3),.75,7);col=TEAL*(1-gr[...,None]**6)+CY*gr[...,None]**6
    splat(I,x.ravel().astype(np.float32),y.ravel().astype(np.float32),s.ravel().astype(np.float32),(a*1.25*s**1.1).ravel().astype(np.float32),col.reshape(-1,3).astype(np.float32))
# ---- Sterne
st=np.stack([rg.random(900)*W,rg.random(900)**1.3*H*.75],1).astype(np.float32);sa=rg.random(900)**3
def sterne(I,t,g):splat(I,st[:,0],st[:,1],np.full(900,1.,np.float32),(sa*g*(.7+.3*np.sin(t*2+sa*90))).astype(np.float32),np.tile(np.float32([.7,.85,1]),(900,1)))
# ---- Drohne
S=trimesh.load('hoverpoint-drohne.glb');teile=[]
for n in S.graph.nodes_geometry:
    T,g=S.graph[n];m=S.geometry[g].copy();m.apply_transform(T);teile.append((n,S.geometry[g].visual.material.name,m))
pc={k:np.concatenate([m.vertices for n,_,m in teile if k in n]).mean(0) for k in('vorn_rechts','hinten_rechts','vorn_links','hinten_links')}
def baue():
    P=[];Nn=[];A=[];Co=[];K=[]
    MV=np.concatenate([m.vertices for _,_,m in teile]);off=0;tri=[];
    for n,mt,m in teile:
        prop=next((i for i,k in enumerate(pc) if k in n),-1)
        if mt!='logo':m=trimesh.Trimesh(m.vertices,m.faces,process=False);m.merge_vertices(merge_norm=True,merge_tex=True,digits_vertex=5)
        ar=m.area;e=m.face_adjacency_edges[m.face_adjacency_angles>.33];L=np.linalg.norm(m.vertices[e[:,0]]-m.vertices[e[:,1]],axis=1)
        nf=int(ar*52000)+60;ne=int(L.sum()*1500*(1.5 if prop<0 else .8));led=mt.startswith('led') or mt=='leucht'
        if mt=='logo':nf=5000;ne=0
        p,fi=trimesh.sample.sample_surface(m,nf,seed=3);nn=m.face_normals[fi];a=np.full(nf,.34);col=np.tile(WARM*.95,(nf,1))
        if mt=='logo':
            tm=S.geometry[S.graph[n][1]];uv=tm.visual.uv;im=np.asarray(tm.visual.material.baseColorTexture.convert('RGBA'),float)/255
            bc=trimesh.triangles.points_to_barycentric(m.triangles[fi],p);u=(uv[tm.faces[fi]]*bc[:,:,None]).sum(1);px=im[((1-u[:,1]%1)*(im.shape[0]-1)).astype(int),((u[:,0]%1)*(im.shape[1]-1)).astype(int)];a=px[:,3]*.9;col=px[:,:3]*.6+CY*.5
        if led:a[:]=2.2;col[:]=GRN
        if mt in('objglas','objglas2','frontglas','glas'):col[:]=CY
        P.append(p);Nn.append(nn);A.append(a);Co.append(col);K.append(np.full(nf,prop))
        if ne>0 and len(e):
            i=rg.choice(len(e),ne,p=L/L.sum());k=rg.random((ne,1));p=m.vertices[e[i,0]]*(1-k)+m.vertices[e[i,1]]*k;af=m.face_normals[m.face_adjacency[m.face_adjacency_angles>.33][i]].sum(1);af/=np.linalg.norm(af,axis=1,keepdims=True)+1e-9
            P.append(p);Nn.append(af);A.append(np.full(ne,1.25 if not led else 2));Co.append(np.tile(GRN if led else WARM,(ne,1)));K.append(np.full(ne,prop))
        if prop<0:tri.append(m.triangles)
    P,Nn,A,Co,K=[np.concatenate(v) for v in(P,Nn,A,Co,K)];print('Drohnenpunkte',len(P));i=rg.choice(len(P),N,replace=len(P)<N);A=A*(len(P)/N)*.62
    P=P[i];_,iv,ct=np.unique(np.floor(P/.014).astype(int),axis=0,return_inverse=True,return_counts=True);ct=ct[iv.ravel()];A=A.copy();A=np.concatenate([A])[i]/np.maximum(ct/9.,1)**.72;return P,Nn[i],A,Co[i],K[i],np.concatenate(tri)
DP,DN,DA,DC,DK,DT=baue();PC=np.array(list(pc.values()));DJ=rg.random(N)
@njit(fastmath=True)
def zbuf(X,Y,Z,zb):
    h,w=zb.shape
    for i in range(X.shape[0]):
        x0,x1,x2=X[i];y0,y1,y2=Y[i];d=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(d)<1e-6:continue
        for v in range(max(0,int(min(y0,y1,y2))),min(h-1,int(max(y0,y1,y2))+1)+1):
            for u in range(max(0,int(min(x0,x1,x2))),min(w-1,int(max(x0,x1,x2))+1)+1):
                a=((y1-y2)*(u+.5-x2)+(x2-x1)*(v+.5-y2))/d;b=((y2-y0)*(u+.5-x2)+(x0-x2)*(v+.5-y2))/d;c=1-a-b
                if a>=-.02 and b>=-.02 and c>=-.02:
                    z=a*Z[i,0]+b*Z[i,1]+c*Z[i,2]
                    if z<zb[v,u]:zb[v,u]=z
def drohne(t,yaw,pitch,sc,cx,cy,roll=0):
    P=DP.copy();
    for k in range(4):
        i=DK==k;w=(t+DJ[i]*.02)*34*(1 if k in(0,3) else -1);d=P[i]-PC[k];c,s=np.cos(w),np.sin(w);P[i]=PC[k]+np.stack([d[:,0]*c-d[:,2]*s,d[:,1],d[:,0]*s+d[:,2]*c],1)
    cw,sw=np.cos(yaw),np.sin(yaw);cp,sp=np.cos(pitch),np.sin(pitch);cr,sr=np.cos(roll),np.sin(roll)
    R=np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cw,0,sw],[0,1,0],[-sw,0,cw]])@np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])
    def pr(q):
        q=q@R.T;z=2.6-q[...,2];f=sc*2.6;return cx+f*q[...,0]/z,cy-f*q[...,1]/z,z   # Kamera bei +z
    x,y,z=pr(P);n=DN@R.T;tx,ty,tz=pr(DT);zb=np.full((H//2,W//2),1e9);zbuf(tx/2,ty/2,tz,zb)
    u=(x/2).astype(int).clip(0,W//2-1);v=(y/2).astype(int).clip(0,H//2-1);vis=np.where(z<zb[v,u]+.012,1,.035)
    fr=(1-np.abs(n[:,2]))**2;li=cl(n@np.array([-.45,.75,.48]));a=DA*vis*(.5+1.15*li+1.1*fr);a=np.where(DK>=0,DA*.6,a)
    return x,y,np.full(N,.95)+np.abs(z-2.45)*1.6,a,DC,pr
# ---- Formationen des Schwarms: liefern x,y,s,a,c
R1,R2,R3=rg.random(N),rg.random(N),rg.random(N);V=rg.normal(0,1,(N,3))
L1=punkte(M1:=maske(['Ein Pilot','schreibt mir','einen Satz.'],142,y0=560),N);zl=((L1[:,1]-560)//(142*1.08)).astype(int).clip(0,2)
brt=[np.ptp(np.where(M1[int(560+i*153):int(560+(i+1)*153)].sum(0)>0)[0]) for i in range(3)];li0=[np.where(M1[int(560+i*153):int(560+(i+1)*153)].sum(0)>0)[0].min() for i in range(3)]
cum=np.concatenate([[0],np.cumsum(brt)])/sum(brt);WT=.55+1.75*(cum[zl]+(L1[:,0]-np.array(li0)[zl])/sum(brt))
def stift(t):
    k=cl((t-.55)/1.75);i=min(2,np.searchsorted(cum,k,'right')-1);u=(k-cum[i])*sum(brt)
    x=li0[i]+u;y=560+(i+.62)*153+18*np.sin(t*17);a=ss(.15,.55,t);return W/2+(x-W/2)*a if t<.55 else x,(820+(y-820)*a) if t<.55 else y
def f_satz(t):
    k=ss(0,.35,t-WT);sx,sy=stift(t);q=L1+(V[:,:2]*[22,34])*(1-k)[:,None];a=k*.62*(.8+.4*np.sin(t*5+R1*50));return q[:,0],q[:,1],.85+1.5*(1-k),a,np.tile(WARM,(N,1))
ITEMS=['Akkus geladen','Propeller geprüft','Luftraum frei','Wetter passt','Startplatz sicher']
def checkliste():
    f=72;m=np.zeros((H,W),np.float32);y0=690
    im=Image.new('L',(W,H));d=ImageDraw.Draw(im);ft=font(f,750)
    for i,s in enumerate(ITEMS):y=y0+i*142;d.rounded_rectangle([150,y,234,y+84],20,outline=255,width=7);d.text((282,y+2),s,font=ft,fill=255)
    d.rounded_rectangle([84,610,996,1430],56,outline=150,width=5)
    n1=int(N*.84);a=punkte(np.asarray(im,np.float32)/255,n1,.5);im=Image.new('L',(W,H));d=ImageDraw.Draw(im)
    for i in range(5):y=y0+i*142;d.line([(168,y+44),(188,y+66),(246,y+2)],fill=255,width=15,joint='curve')
    b=punkte(np.asarray(im,np.float32)/255,N-n1,.3);return np.concatenate([a,b]),np.arange(N)>=n1,np.concatenate([np.zeros(n1),((b[:,1]-y0+20)//142).clip(0,4)])
CP,CH,CI=checkliste();PE=rg.permutation(N);CP,CH,CI=CP[PE],CH[PE],CI[PE]
def f_liste(t):
    q=CP-[W/2,1020];w=.20*np.sin((t-C[1])*.75-.9);z=1400+q[:,0]*np.sin(w);x=W/2+1400*q[:,0]*np.cos(w)/z;y=1020+1400*q[:,1]/z
    on=ss(0,.16,t-(C[1]+.95+CI*B*.75));a=np.where(CH,on*(.8+1.6*np.exp(-np.maximum(t-(C[1]+.95+CI*B*.75),0)*6)),.42);c=np.where(CH[:,None],CY*.9+.1,WARM);return x,y,np.full(N,.9),a*(.8+.3*np.sin(t*4+R1*50)),c
def weg(u):return np.stack([(3.1*np.sin(u*6.2+2.9)*(.55+.6*u)),np.zeros_like(u),6.5+30*u],-1)
PU=np.array([.10,.27,.46,.66,.86]);ro=np.searchsorted([.62,.93],R3)   # 0 Linie 1 Pins 2 Funken
pi_=(R2*5).astype(int).clip(0,4);hy=rg.normal(0,1,(N,3))
def kam3(t):
    k=ss(C[2]-.5,C[3],t);m=ss(C[3]-.2,C[4]+.3,t);return np.array([0,6.0-1.4*k+5.5*m,-5+4.5*k-3*m]),-.27+.03*k+.08*m,.05*np.sin(t*.5)
def f_route(t):
    c,pi,ya=kam3(t);u=R1;P=weg(u)+hy*[.045,.02,.045];P[:,1]=hoehe(P[:,0],P[:,2])+.10;kopf=ss(C[2]+.15,C[2]+2.3,t)*1.03;a=np.where(u<kopf,.55+2.2*np.exp(-np.maximum(kopf-u,0)*26),0);col=np.tile(CY,(N,1))
    pw=weg(PU[pi_]);up=C[2]+.15+2.15*PU[pi_];on=ss(0,.35,t-up);ph=rg_pin;pw=pw+[1.15*(1),0,0]*np.where(pi_%2,1,-1)[:,None];h0=hoehe(pw[:,0],pw[:,2]);ring=R1<.45;rr=np.where(ring,.55+.02*hy[:,0],0);ang=R1*400
    Q=np.stack([pw[:,0]+rr*np.cos(ang)+np.where(ring,0,hy[:,0]*.085),h0+.1+np.where(ring,0,1.35*on+hy[:,1]*.085),pw[:,2]+rr*np.sin(ang)+np.where(ring,0,hy[:,2]*.085)],-1)
    st_=(~ring)&(R1<.6);Q[st_]=np.stack([pw[:,0],h0+.1+1.35*on*((R1-.45)/.15),pw[:,2]],-1)[st_]
    p=ro==1;P=np.where(p[:,None],Q,P);a=np.where(p,on*1.0,a);col=np.where(p[:,None],GOLD,col);a=np.where(ro==2,0,a);x,y,z=kam(P,c,pi,ya);return x,y,np.clip(9/np.maximum(z,.3),.8,4),a*np.clip(14/np.maximum(z,1),.5,2.2)*(z>.6),col
rg_pin=None
NL=1500;lx=rg.uniform(-17,17,NL);lz=rg.uniform(3,48,NL);lt=C[3]-.25+rg.random(NL)**.62*4.3;_s=rg.random(NL)<.35;lt=np.where(_s,rg.uniform(C[4]-1.5,C[5]-1,NL),lt);lt[:3]=[C[3]+.0,C[3]+.35,C[3]+.7];lx[:3]=[0,-2.2,2.4];lz[:3]=[9,13,16];lv=rg.uniform(1.1,2.3,NL);lc=np.where(rg.random((NL,1))<.2,CY,np.where(rg.random((NL,1))<.5,GOLD,WARM));LI=np.arange(N)%NL;LK=(np.arange(N)//NL)/(N/NL)
def f_auf(t):
    c,pi,ya=kam3(t);tt=t-lt[LI]-LK*.55;k=np.maximum(tt,0);X=lx[LI]+.35*np.sin(k*1.3+LI);Y=hoehe(lx[LI],lz[LI])+.15+lv[LI]*k**1.15;x,y,z=kam(np.stack([X,Y,lz[LI]],-1),c,pi,ya)
    kern=LK<.3;a=(tt>0)*np.where(kern,2.0,.55*(1-LK)**2)*ss(0,.25,tt);s=np.clip(13/np.maximum(z,.3),.9,5);return x+V[:,0]*s*.5,y+V[:,1]*s*.5,s,a*np.clip(12/np.maximum(z,1),.35,2)*(z>.6),lc[LI]
def dr4(t):return drohne(t,.75+.34*(t-C[4])*.5,.30+.05*np.sin(t*.8),850,W/2,930+14*np.sin(t*1.7),.03*np.sin(t*1.1))
def dr6(t):k=t-C[6];return drohne(t,-.62+.13*k,.24,800,W/2,1130+16*np.sin(t*1.6),.03*np.sin(t*1.2))
def f_dr4(t):return dr4(t)[:5]
def f_dr6(t):return dr6(t)[:5]
def rr(n,x0,y0,x1,y1,r):
    w,h=x1-x0-2*r,y1-y0-2*r;L=2*(w+h)+2*np.pi*r;u=rg.random(n)*L;P=np.zeros((n,2));s=[w,np.pi*r/2,h,np.pi*r/2,w,np.pi*r/2,h,np.pi*r/2];c=0
    for j,l in enumerate(s):
        i=(u>=c)&(u<c+l);v=u[i]-c;c+=l
        if j==0:P[i]=np.stack([x0+r+v,0*v+y0],1)
        if j==2:P[i]=np.stack([0*v+x1,y0+r+v],1)
        if j==4:P[i]=np.stack([x1-r-v,0*v+y1],1)
        if j==6:P[i]=np.stack([0*v+x0,y1-r-v],1)
        if j%2:cx,cy,a0=[(x1-r,y0+r,-np.pi/2),(x1-r,y1-r,0),(x0+r,y1-r,np.pi/2),(x0+r,y0+r,np.pi)][j//2];a=a0+v/r;P[i]=np.stack([cx+r*np.cos(a),cy+r*np.sin(a)],1)
    return P
SX0,SY0,SW,SH=203,290,674,1379;HP=rr(N,SX0-16,SY0-16,SX0+SW+16,SY0+SH+16,84);hs=R2>.55
def f_handy(t):
    k=t-C[5];d=np.where(hs,np.abs(V[:,2])*46+4,np.abs(V[:,2])*2.2);n=HP-[W/2,SY0+SH/2];n=n/np.linalg.norm(n,axis=1,keepdims=True);p=HP+n*d[:,None]+np.where(hs,1,0)[:,None]*np.stack([14*np.sin(t*1.2+R1*40),14*np.cos(t*1.0+R1*70)],1)
    la=np.arctan2(n[:,1],n[:,0]);a=np.where(hs,.20*np.exp(-d/50),.55)*(.7+.9*np.exp(-3*(1-np.cos(la-t*1.8))));return p[:,0],p[:,1],np.where(hs,1.3,.95),a,np.where((R3<.35)[:,None],CY,WARM)
FO=[f_satz,f_liste,f_route,f_auf,f_dr4,f_handy,f_dr6];DA_=[1.0,1.0,.9,1.9,1.0,1.1];ord_=[rg.random(N) for _ in FO]
def schwarm(t):
    for i in range(6):
        d=DA_[i];a=C[i+1]-d*(.55 if i!=3 else .35)
        if t<a:return FO[i](t)
        if t<a+d:
            A,Z=FO[i](t),FO[i+1](t);k=ss(0,.62,(t-a)/d-ord_[i]*.38);b=np.sin(np.pi*k);w=ord_[i]*6.28+t*2.2;amp=150 if i!=3 else 210
            x=A[0]*(1-k)+Z[0]*k+b*amp*(np.cos(w)*.6+V[:,0]*.45);y=A[1]*(1-k)+Z[1]*k+b*amp*(np.sin(w)*.6+V[:,1]*.45)
            return x,y,A[2]*(1-k)+Z[2]*k+b*.5,(A[3]*(1-k)+Z[3]*k)*(1-.35*b)+b*.05,A[4]*(1-k)[:,None]+Z[4]*k[:,None]
    return FO[6](t)
TX=[Text(['Checklisten','zum Übernehmen.'],108,330,C[1]+.15,C[2]-.45,[WH,CY]),Text(['Spots entlang','der Route.'],118,330,C[2]+.1,C[3]-.45,[WH,CY]),
 Text(['Noch ein','Wunsch.'],142,360,C[3]+.1,C[3]+2.35),Text(['Und noch','einer.'],142,360,C[3]+2.6,C[4]-.25),
 Text(['Gebaut aus','euren Ideen.'],142,330,C[6]+.25,C[6]+3.1,[WH,CY]),Text(['Welche','fehlt noch?'],142,330,C[6]+3.35,C[7]-.42,[WH,GOLD])]
logo=Image.open('logo1.png').convert('RGBA');top=Image.new('RGBA',(W,H));d=ImageDraw.Draw(top);d.rounded_rectangle([56,104,122,170],17,fill=(255,255,255,255));lg=logo.resize((int(50*logo.width/logo.height),50),3);top.alpha_composite(lg,(89-lg.width//2,112));d.text((136,114),'Hoverpoint',font=font(38,800),fill=(255,255,255,255));top=np.asarray(top,np.float32)/255
fu=Image.new('L',(W,H));d=ImageDraw.Draw(fu);ft=ImageFont.truetype('plex.ttf',27);s='Beispielroute, vereinfacht dargestellt.';d.text(((W-d.textlength(s,font=ft))/2,1726),s,font=ft,fill=255);fu=np.asarray(fu,np.float32)/255
rm=Image.new('L',(SW*2,SH*2));ImageDraw.Draw(rm).rounded_rectangle([0,0,SW*2-1,SH*2-1],136,fill=255);rm=np.asarray(rm.resize((SW,SH),1),np.float32)/255
vig=1-.35*ss(.55,1.25,np.hypot((np.arange(W)-W/2)/W,(np.arange(H)[:,None]-H/2)/H*1.1)*1.5)
def bild(n):
    t=n/FPS;I=np.zeros((H,W,3),np.float32);yy=np.linspace(0,1,H,dtype=np.float32)[:,None,None];I+=np.float32([.0015,.0045,.008])+np.float32([.0,.005,.009])*yy
    sterne(I,t,.35+.5*ss(C[2]-.5,C[2]+1,t));g3=ss(C[2]-.6,C[2]+.6,t)*(1-ss(C[5]-.4,C[5]+.3,t));c,pi,ya=kam3(t);gelaende(I,c,pi,ya,g3*.8,t)
    g6=ss(C[6]-.3,C[6]+.8,t)
    if g6>0:k=t-C[6];gelaende(I,np.array([.5*k-1,7.5,-3+.5*k]),-.16,.02*k,g6*.7,t,cy=H*.60)
    if C[4]-.3<t<C[5]+.3:
        x,y,s,a,cc=f_auf(t);x=x[::3];y=y[::3];g=ss(C[4]-.3,C[4]+.8,t)*(1-ss(C[5]-.5,C[5]+.2,t));splat(I,np.float32(x),np.float32(y),np.float32(s[::3]),np.float32(a[::3]*g*1.5*cl((y-1180)/260)*(LI[::3]%2)),np.float32(cc[::3]))
    x,y,s,a,cc=schwarm(t);splat(I,np.float32(x),np.float32(y),np.float32(s),np.float32(a),np.float32(cc))
    if t<C[1]-.1:
        sx,sy=stift(t);e=(1-ss(2.4,3.0,t));g=(1.0+.25*np.sin(t*9))*(1-.72*ss(.3,.7,t))*e*(.35+.65*ss(-.1,.35,t));licht(I,sx,sy,g)
        for j in range(1,14):
            if t-j*.018>.5:px,py=stift(t-j*.018);dot(I,px,py,7-j*.35,26*e*(1-j/14),GOLD)
    for dr,t0,t1,f in((dr4,C[4]+2.0,C[5]-.35,800),(dr6,C[6]+.6,9e9,760)):   # gruenes Blinklicht
        if t0<t<t1:
            ph=(t-t0)%(2*B);b=np.exp(-ph*7)*(ph<1)
            if b>.02:
                q=dr(t)[5](np.array([0,.085,.20]));dot(I,q[0],q[1],6,150*b,[.8,1,.85]);dot(I,q[0],q[1],30,700*b,GRN);dot(I,q[0],q[1],120,2600*b,GRN*.8)
    if t>C[6]+2.6:                                                     # das neue Licht
        k=ss(C[6]+2.6,C[6]+4.6,t);x=980-428*k+40*np.sin(t*1.5)*(1-ss(C[7]-.9,C[7]-.3,t)+.0);y=1700-881*k**.9;e=ss(C[7]-.55,C[7],t);licht(I,x,y,.5+.12*np.sin(t*7)+5*e**2,GOLD)
        for j in range(1,110):
            tj=t-j*.011;kk=ss(C[6]+2.6,C[6]+4.6,tj)
            if tj>C[6]+2.6:dot(I,980-428*kk+40*np.sin(tj*1.5),1700-881*kk**.9,2.0,2.6*(1-j/110)*(1-e),GOLD)
        I+=(np.float32([1.,.50,.24])*(1.2*e**2)+np.float32([6.,5.4,4.8])*e**5)
    for T in TX:T.draw(I,t)
    b1=cv2.resize(I,(W//4,H//4),interpolation=cv2.INTER_AREA);bl=cv2.GaussianBlur(b1,(0,0),3)*.22+cv2.GaussianBlur(b1,(0,0),11)*.16+cv2.GaussianBlur(b1,(0,0),34)*.10;I+=cv2.resize(bl,(W,H),interpolation=cv2.INTER_LINEAR)
    O=1-np.exp(-I*1.35*vig[:,:,None].astype(np.float32));O=O**(1/1.55)
    hk=ss(C[5]+.05,C[5]+.55,t)*(1-ss(C[6]-.45,C[6]-.1,t))
    if hk>0:
        i=int(cl((t-C[5]-.35)/2.9*1)*69);im=np.asarray(Image.open(f'sch/{i:03d}.png').convert('RGB').resize((SW,SH),1),np.float32)/255;a=(rm*hk)[:,:,None];O[SY0:SY0+SH,SX0:SX0+SW]=O[SY0:SY0+SH,SX0:SX0+SW]*(1-a)+im*.96*a;O=O*(1-fu[:,:,None]*hk)+fu[:,:,None]*hk*.85
    ta=top[:,:,3:]*(ss(.1,.6,t)*(1-ss(C[7]-.5,C[7]-.1,t)));O=O*(1-ta)+top[:,:,:3]*ta
    r=np.random.default_rng(n);O=O+r.normal(0,.0075,(H,W,1)).astype(np.float32);return (cl(O)*255+.5).astype(np.uint8)
if __name__=='__main__':
    import time;o=sys.argv[1];os.makedirs(o,exist_ok=True)
    if len(sys.argv)>4:fr=range(int(sys.argv[2]),F,int(sys.argv[3]))
    else:fr=[int(float(z)*FPS) for z in sys.argv[2].split(',')]
    for n in fr:
        z=time.time()
        if os.path.exists(f'{o}/{n:04d}.jpg') and len(sys.argv)>4:continue
        cv2.imwrite(f'{o}/{n:04d}.jpg',bild(n)[:,:,::-1],[1,96]);print(n,round(time.time()-z,2),flush=True)
