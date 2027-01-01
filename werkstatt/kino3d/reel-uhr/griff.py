# Neue Hand rechnerisch an die Fernsteuerung anlegen -> griff.json (Wurzelmatrix Armrahmen->Welt, Knochenwinkel)
import json;from arm import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
bpy.ops.wm.read_factory_settings(use_empty=True);A_=Arm();D={b.name:np.array(b.matrix_local) for b in A_.r.data.bones};LN={b.name:b.length for b in A_.r.data.bones};PA={b.name:(b.parent.name if b.parent else None) for b in A_.r.data.bones};T=np.array(A_.T)
RC=np.array((0,-.36,1.12));RCR=np.array(Matrix.Rotation(math.pi,3,'Z')@Matrix.Rotation(.50,3,'X'));KA=[((0,0,0),(.093,.056,.013),.011),((.071,-.030,-.017),(.018,.029,.013),.011),((-.071,-.030,-.017),(.018,.029,.013),.011)]
def sdf(p):
    d=[]
    for c,h,r in KA:q=np.abs(p-np.array(c))-(np.array(h)-r);d.append(np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r)
    return np.min(d,0)
ger=lambda p:(p-RC)@RCR
FI=('ze','mi','ri','kl')
def winkel(x):
    w={'arm':(0,0,0),'hand':tuple(x[6:9])}
    for i,f in enumerate(FI):a,b,s=x[9+3*i:12+3*i];w[f+'1']=(-a,0,s);w[f+'2']=(-b,0,0);w[f+'3']=(-.62*b,0,0)
    w['da1']=tuple(x[21:24]);w['da2']=(x[24],0,0);w['da3']=(x[25],0,0);return w
def fk(x):
    M=np.eye(4);M[:3,:3]=Ro.from_rotvec(x[3:6]).as_matrix()@R0;M[:3,3]=P0+x[:3]*.1;G={};w=winkel(x)
    for b in('arm','hand',*[f+j for f in FI+('da',) for j in'123']):
        L_=D[b] if PA[b] is None else np.linalg.inv(D[PA[b]])@D[b];R_=np.eye(4);R_[:3,:3]=Ro.from_euler('xyz',w[b]).as_matrix();G[b]=(M@T if PA[b] is None else G[PA[b]])@L_@R_
    P={b:np.array((g[:3,3],g[:3,3]+g[:3,1]*LN[b])) for b,g in G.items()};return M,P
S_=lambda q:np.array((-q[0],q[1],q[2]))
ZT={'da':S_((.0600,.0215,.0415)),'ze':S_((.040,.038,-.0225)),'mi':S_((.032,.018,-.0222)),'ri':S_((.032,-.004,-.0222)),'kl':S_((.040,-.024,-.0212))};RA={'da':.0092,'ze':.0082,'mi':.0084,'ri':.0080,'kl':.0070}
# Unterarm wie bisher im Aermel: Achse A durch C0
a_=np.array(A);u=np.array(U1)*(-1 if U1.x>0 else 1)
x0=a_;n0=np.array((.35,-.10,.93));n0-=x0*(n0@x0);n0/=np.linalg.norm(n0);R0=np.stack((x0,np.cross(n0,x0),n0),1);P0=np.array(C0)+a_*-.025+n0*.024
def res(x):
    M,P=fk(x);e=[]
    for f in FI+('da',):
        pts=np.array([P[f+'1'][0],P[f+'2'][0],P[f+'3'][0],P[f+'3'][1]]);G=ger(pts);z=G[3]-ZT[f];e+=list(z*(95 if f=='da' else 30))
        q=np.linspace(0,1,6)[:,None];seg=np.concatenate([G[j]*(1-q)+G[j+1]*q for j in range(3)]);d=sdf(seg)-RA[f]*np.where(np.arange(18)<6,1.15,1);e+=list(np.minimum(d,0)*300)
        if f!='da':e+=list((sdf(G[2:4])-RA[f])*80);e+=list(np.maximum(0,G[:,1]-.052)*150)
        else:dt=G[3]-G[1];dt/=np.linalg.norm(dt);t=S_((-.42,.86,.12));t/=np.linalg.norm(t);e+=[max(0,.93-dt@t)*25]
    W=P['hand'][0];k=np.array([P[f+'1'][0]*(1-q)+W*q for f in FI for q in(0,.35,.7)]);e+=list(np.minimum(sdf(ger(k))-.0145,0)*300)
    # Unterarm: Ellbogen auf der alten Achse
    el=M[:3,3]+M[:3,:3]@np.array((-.20,0,-.024));t=el-np.array(C0);e+=list((t-a_*(t@a_))*28);e+=[(x[0]*a_[0]+x[1]*a_[1]+x[2]*a_[2])*.5]
    lim=lambda q,l,h,w:(max(0,l-q)+max(0,q-h))*w
    e+=[lim(x[6],-.5,.75,8),lim(x[7],-.05,.05,40),lim(x[8],-.35,.35,8)]+[x[6]*.25,x[7]*.06,x[8]*.25]+list((M[:3,2]-np.array((.15,.25,.95)))*.25)
    for i in range(4):a,b,s=x[9+3*i:12+3*i];e+=[lim(a,-.05,1.3,8),lim(b,.10,1.65,8),lim(s,-.28,.28,12),s*.5]
    for i in range(3):e+=[(x[12+3*i]-x[9+3*i])*.35,(x[13+3*i]-x[10+3*i])*.35]
    e+=list(x[21:24]*.7)+[lim(x[24],-.1,.8,8),lim(x[25],-.1,.9,8)];return np.array(e)
be=None
for a,b,h in((.5,.9,.3),(.8,1.1,0),(.4,.7,.1),(.6,.9,.2),(.3,1.3,.5),(.9,.6,.3),(.2,.5,-.2),(1.1,1.2,.4)):
    x=np.zeros(26);x[6]=h;x[9:21]=np.tile((a,b,0),4);x[24:26]=.2;r=least_squares(res,x,max_nfev=250);print(round(r.cost,3))
    if be is None or r.cost<be.cost:be=r
M,P=fk(be.x);w=winkel(be.x);print({f:np.round(ger(P[f+'3'][1])-ZT[f],4).tolist() for f in ZT});print({f:round(1000*float((sdf(ger(np.array([P[f+j][1] for j in'123'])))-RA[f]).min()),1) for f in ZT});print({k:np.round(np.degrees(v)).tolist() for k,v in w.items()});json.dump({'M':M.tolist(),'w':{k:[math.degrees(float(q)) for q in v] for k,v in w.items()}},open('griff.json','w'))
