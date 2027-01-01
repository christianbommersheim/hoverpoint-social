# Neuer Arm mit Hand (CC0 Blender Studio), anliegende Uhr, Aermel, Haare.
# Armrahmen: Ursprung = Uhrboden auf dem Handruecken; X zur Hand (3 Uhr), Y zur Kleinfingerseite (12 Uhr), Z vom Handruecken weg. Meter.
import random
from uhr import *
import uhr as U_
HG=np.array((.3745,-.0615,.886));ABST=.030
from scipy.spatial import ConvexHull
def rahmen(v):
    # Achse des Unterarms am Handgelenk, flache Seite des Querschnitts
    k=lambda z:v[abs(v[:,2]-z)<.004].mean(0)
    x=k(.895)-k(.945);x/=np.linalg.norm(x);c=HG-x*ABST
    t=(v-c)@x;s=v[abs(t)<.006]-c;s=s-np.outer(s@x,x);w,e=np.linalg.eigh(np.cov(s.T));n=e[:,1];n=n if n[0]>0 else -n;m=s.mean(0);return x,np.cross(n,x),n,c+m
def huelle(P):return P[ConvexHull(P).vertices]
class Arm:
    def __init__(s,name='ARM',spiegel=False):
        with bpy.data.libraries.load('/home/claude/uhr/arm_rig.blend') as (a,b):b.objects=a.objects
        s.o=next(x for x in b.objects if x.type=='MESH');s.r=next(x for x in b.objects if x.type=='ARMATURE')
        for q in(s.o,s.r):bpy.context.collection.objects.link(q)
        s.w=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(s.w);v=np.empty(len(s.o.data.vertices)*3);s.o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);s.v0=v
        x,y,n,c=rahmen(v);R_=np.stack((x,y,n));q=(v-c)@R_.T
        N0=q[np.hypot(q[:,0],q[:,1])<.011][:,2].max()-.0005;c=c+n*N0;q[:,2]-=N0;s.q=q;s.T=Matrix(R_.tolist()).to_4x4()@Matrix.Translation(-Vector(c));s.r.parent=s.w;s.r.matrix_parent_inverse=Matrix();s.r.matrix_local=s.T
        if spiegel:s.w.scale=(1,-1,1)
        s.sub=s.o.modifiers.new('s','SUBSURF');s.sub.levels=0;s.sub.render_levels=1;s.r.hide_render=True
        for p in s.r.pose.bones:p.rotation_mode='XYZ'
        s.o.data.materials.clear();s.o.data.materials.append(haut2())
    def pose(s,P,fr=None):
        # P: Knochen -> (Beugen, Spreizen, Drehen) in Grad
        for k,g in P.items():
            p=s.r.pose.bones[k];p.rotation_euler=[math.radians(a) for a in(g if isinstance(g,(tuple,list)) else (g if k[:2]=='da' or k=='hand' else -g,0,0))]
            if fr is not None:p.keyframe_insert('rotation_euler',frame=fr)
    def lage(s,M,fr=None):
        sp=s.w.scale.copy();l,r,_=M.decompose();s.w.location=l;s.w.rotation_mode='QUATERNION';s.w.rotation_quaternion=r
        if fr is not None:s.w.keyframe_insert('location',frame=fr);s.w.keyframe_insert('rotation_quaternion',frame=fr)
    def druck(s,inner,bw,r=.0185):
        # Haut gibt unter Gehaeuse und Band nach
        q=s.q.copy();rr=np.hypot(q[:,0],q[:,1]);m=(rr<r)&(q[:,2]>-.02);f=np.clip((r-rr)/.0035,0,1);f=f*f*(3-2*f);z=q[:,2];zi=np.minimum(z,-.00015);q[m,2]=(z*(1-f)+zi*f)[m]
        # Band: Abstand zur inneren Bandlinie entlang des Strahls von der Gelenkmitte
        mi=inner.mean(0);a=np.arctan2(inner[:,1]-mi[1],inner[:,0]-mi[0]);ra=np.hypot(inner[:,0]-mi[0],inner[:,1]-mi[1]);i=np.argsort(a);a,ra=a[i],ra[i];d=q[:,1:]-mi;aa=np.arctan2(d[:,1],d[:,0]);rv=np.hypot(*d.T);rb=np.interp(aa,np.r_[a-2*np.pi,a,a+2*np.pi],np.r_[ra,ra,ra])
        g=np.clip((bw/2+.0025-abs(q[:,0]))/.003,0,1);g=g*g*(3-2*g);z_=np.minimum(rv,rb-.0002);k=(abs(q[:,0])<bw/2+.003)&(rv>.01);nr=rv*(1-g)+z_*g;q[k,1:]=(mi+d*(nr/np.maximum(rv,1e-6))[:,None])[k]
        T=np.array(s.T.inverted());v=q@T[:3,:3].T+T[:3,3];s.o.data.vertices.foreach_set('co',v.ravel().astype('f'));s.o.data.update();s.q=q
def haut2():
    m=mat('haut2',(.6,.4,.3),.45,0,Subsurface_Weight=.22,Subsurface_Scale=.0055);p=pr(m);p.inputs['Subsurface Radius'].default_value=(1,.30,.14);p.inputs['Specular IOR Level'].default_value=.42
    c=N(m,'ShaderNodeTexCoord').outputs['Object']
    def no(sc,d=5,ro=.5):n=N(m,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=ro;L(m,c,n.inputs['Vector']);return n.outputs[0]
    def kurve(v,a,b,u=0,w=1):r=N(m,'ShaderNodeMapRange');r.inputs[1].default_value=a;r.inputs[2].default_value=b;r.inputs[3].default_value=u;r.inputs[4].default_value=w;L(m,v,r.inputs[0]);return r.outputs[0]
    def mix(typ,f,a,b):
        x=N(m,'ShaderNodeMix');x.data_type='RGBA';x.blend_type=typ
        if isinstance(f,(int,float)):x.inputs[0].default_value=f
        else:L(m,f,x.inputs[0])
        for k,q in((6,a),(7,b)):
            if isinstance(q,tuple):x.inputs[k].default_value=(*q,1)
            else:L(m,q,x.inputs[k])
        return x.outputs[2]
    at=lambda n:(lambda q:(setattr(q,'attribute_name',n),q.outputs['Fac'])[1])(N(m,'ShaderNodeAttribute'))
    na,ro=at('nagel'),at('rot')
    f=mix('MIX',kurve(no(28,4),.3,.7),(.44,.235,.140),(.56,.325,.210));f=mix('MIX',kurve(no(75,5),.50,.75,0,.45),f,(.52,.20,.125));f=mix('MULTIPLY',kurve(no(650,2),.62,.74,0,.30),f,(.62,.42,.32))
    f=mix('MIX',kurve(ro,0,1,0,.42),f,(.52,.175,.115))
    f=mix('MIX',na,f,(.62,.345,.265));L(m,f,p.inputs['Base Color'])
    v=N(m,'ShaderNodeTexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=1250;wr=N(m,'ShaderNodeVectorMath',operation='ADD');nz=N(m,'ShaderNodeTexNoise');nz.inputs['Scale'].default_value=500;L(m,c,nz.inputs['Vector']);sk=N(m,'ShaderNodeVectorMath',operation='SCALE');sk.inputs['Scale'].default_value=.0009;L(m,nz.outputs['Color'],sk.inputs[0]);L(m,c,wr.inputs[0]);L(m,sk.outputs[0],wr.inputs[1]);L(m,wr.outputs[0],v.inputs['Vector'])
    gl=kurve(na,0,1,1,0)
    def bp(h,d,st,vor=None):
        b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=d;q=N(m,'ShaderNodeMath',operation='MULTIPLY');L(m,gl,q.inputs[0]);q.inputs[1].default_value=st;L(m,q.outputs[0],b.inputs['Strength']);L(m,h,b.inputs['Height'])
        if vor:L(m,vor,b.inputs['Normal'])
        return b.outputs[0]
    b=bp(kurve(v.outputs[0],0,.25),.00005,.55);b=bp(no(260,6,.6),.00030,.28,b);L(m,b,p.inputs['Normal'])
    r=kurve(no(300),.3,.7,.40,.54);x=N(m,'ShaderNodeMix');L(m,na,x.inputs[0]);L(m,r,x.inputs[2]);x.inputs[3].default_value=.26;L(m,x.outputs[0],p.inputs['Roughness']);return m
def uhr_an(A_,bild,hell=2.2):
    alt=set(bpy.data.objects);U=uhr(bild,hell=hell)
    for o in [o for o in bpy.data.objects if o not in alt and o.name.startswith(('band','horn'))]:bpy.data.objects.remove(o)
    U.parent=A_.w;U.scale=(GR,GR,GR*.92);g=GR
    q=A_.q;s=q[(abs(q[:,0])<.0095)];P=s[:,1:]
    c0=P.mean(0);H=huelle(P);d=H-c0;H=c0+d*(1+.00035/np.linalg.norm(d,axis=1))[:,None]
    st=np.array([(y*.0178,.0030) for y in(-1,1)]);HH=huelle(np.r_[H,st])
    # Ringlinie dicht abtasten, oberes Stueck zwischen den Stegen entfaellt
    i=np.argmin(np.linalg.norm(HH-st[1],axis=1));HH=np.roll(HH,-i,0);j=np.argmin(np.linalg.norm(HH-st[0],axis=1));z1=HH[:j+1];z2=np.r_[HH[j:],HH[:1]];Z=z1 if z1[:,1].mean()<z2[:,1].mean() else z2[::-1]
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Z,axis=0),axis=1))];n_=240;t=np.linspace(0,l[-1],n_);X=np.c_[np.interp(t,l,Z[:,0]),np.interp(t,l,Z[:,1])]
    for _ in range(60):X[1:-1]=.25*X[:-2]+.5*X[1:-1]+.25*X[2:]
    Tn=np.gradient(X,axis=0);Tn/=np.linalg.norm(Tn,axis=1)[:,None];No=np.c_[Tn[:,1],-Tn[:,0]];No*=np.sign(((X-c0)*No).sum(1))[:,None]
    B0=.0168;dk=.0023;ka=bpy.data.materials['u_kautschuk'];vs=[];fs=[]
    pf=[(-1,.10),(-.985,.55),(-.93,.90),(-.84,1.0),(-.80,.93),(-.76,1.0),(-.4,1.07),(0,1.10),(.4,1.07),(.76,1.0),(.80,.93),(.84,1.0),(.93,.90),(.985,.55),(1,.10),(.95,0),(-.95,0)];k=len(pf)
    for i in range(n_):
        u=min(t[i],l[-1]-t[i]);b=(B0-.0022*min(1,u/.035))/2;h=dk*(1+.35*math.exp(-(u/.006)**2))
        for a,z in pf:p=X[i]+No[i]*z*h;vs.append((a*b,p[0],p[1]))
    for i in range(n_-1):
        for j in range(k):fs.append((i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k))
    fs+=[tuple(range(k)),tuple(range((n_-1)*k,n_*k))];o=obj('band2',vs,fs,ka,A_.w,True,40);bm=__import__('bmesh').new();bm.from_mesh(o.data);__import__('bmesh').ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    # Schlaufen auf der 6-Uhr-Seite
    yb=Z[0][0];
    for u0 in(.030,.041):
        i0=int(np.argmin(abs((t if X[0,0]<0 else l[-1]-t)-u0)));vs=[];fs=[];idx=range(i0-5,i0+6)
        for e,i in enumerate(idx):
            f=1-.25*(abs(e-5)/5)**4;b=B0/2*.95
            for a,z in((-1.06,-.1),(-1.06,1.1),(-.9,1.42*f),(.9,1.42*f),(1.06,1.1),(1.06,-.1)):p=X[i]+No[i]*z*dk;vs.append((a*b,p[0],p[1]))
        m_=len(idx)
        for i in range(m_-1):
            for j in range(5):fs.append((i*6+j,(i+1)*6+j,(i+1)*6+j+1,i*6+j+1))
        o=obj('schl',vs,fs,ka,A_.w,True,50);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.0009;bv=o.modifiers.new('b','BEVEL');bv.width=.0003;bv.segments=3
    # Anstoesse: geschwungen aus der Flanke zum Steg
    ti=bpy.data.materials['u_titan'];tp=bpy.data.materials['u_poliert']
    for sx in(-1,1):
        for sy in(-1,1):
            C=np.array([(.0125,.0052),(.0150,.0054),(.0172,.0047),(.0188,.0034),(.0196,.0019)]);tt=np.linspace(0,1,24);ix=np.linspace(0,1,5);Cx=np.c_[np.interp(tt,ix,C[:,0]),np.interp(tt,ix,C[:,1])]
            for _ in range(14):Cx[1:-1]=.25*Cx[:-2]+.5*Cx[1:-1]+.25*Cx[2:]
            tg=np.gradient(Cx,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];nn=np.c_[-tg[:,1],tg[:,0]];vs=[];fs=[]
            for i in range(24):
                u=tt[i];bx=.0013*(1-.18*u);hz=.0019*(1-.42*u);xm=.0100-.0002*u
                for w in range(16):
                    a=2*math.pi*w/16;ca,sa=math.cos(a),math.sin(a);e=.55;px=abs(ca)**e*math.copysign(1,ca)*bx;pz=abs(sa)**e*math.copysign(1,sa)*hz;p=Cx[i]+nn[i]*pz;vs.append((sx*(xm+px),sy*p[0],p[1]))
            for i in range(23):
                for w in range(16):fs.append((i*16+w,(i+1)*16+w,(i+1)*16+(w+1)%16,i*16+(w+1)%16))
            fs+=[tuple(range(16)),tuple(range(23*16,24*16))];o=obj('horn2',vs,fs,ti,A_.w,True,50);bm=__import__('bmesh').new();bm.from_mesh(o.data);__import__('bmesh').ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
            q_=dreh('stift',[(0,0),(.00055,0),(.00065,.0001),(.00065,.0003),(0,.0003)],tp,A_.w,32);q_.location=(sx*.0113,sy*.0184,.0029);q_.rotation_euler=(0,sx*math.pi/2,0)
    A_.druck(X,B0);return U
def aermel(A_,m,von=-.058,bis=-.26,seed=2):
    # Jackenaermel mit Buendchen und Falten, Querschnitt folgt dem Arm
    from mathutils import noise
    q=A_.q;vs=[];fs=[];nr=150;ns=128;u=np.linspace(0,1,nr)
    for i in range(nr):
        x=von+(bis-von)*u[i];s=q[abs(q[:,0]-x)<.006][:,1:]
        if len(s)<8:break
        c=s.mean(0);H=huelle(s);d=H-c;a=np.arctan2(d[:,1],d[:,0]);r=np.hypot(*d.T);o=np.argsort(a);a,r=a[o],r[o];k=min(1,max(0,(u[i]*(von-bis)-.026)/.012));k=k*k*(3-2*k);luft=.0035+.0085*k
        for j in range(ns):
            w=2*math.pi*j/ns-math.pi;R_=np.interp(w,np.r_[a-2*np.pi,a,a+2*np.pi],np.r_[r,r,r])*.35+r.mean()*.65*1.0;R_=max(R_,np.interp(w,np.r_[a-2*np.pi,a,a+2*np.pi],np.r_[r,r,r]))
            f=noise.noise(Vector((x*38+seed,math.cos(w)*1.1,math.sin(w)*1.1)))*.0075+abs(noise.noise(Vector((x*75,math.cos(w)*1.6+4,math.sin(w)*1.6))))*-.0045;f+=math.sin(x*520+2*math.sin(w+seed)+3*noise.noise(Vector((w,x*20,1))))*.0016
            rr=R_+luft+k*f+(1-k)*.0003*math.sin(w*60);vs.append((x,c[0]+math.cos(w)*rr,c[1]+math.sin(w)*rr))
    n=len(vs)//ns
    for i in range(n-1):
        for j in range(ns):fs.append((i*ns+j,(i+1)*ns+j,(i+1)*ns+(j+1)%ns,i*ns+(j+1)%ns))
    o=obj('aermel',vs,fs,m,A_.w,True);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.0018;s.offset=1;b=o.modifiers.new('ss','SUBSURF');b.levels=0;b.render_levels=1;return o
def haare2(A_,n=1300,seed=3):
    rr=random.Random(seed);me=A_.o.data;q=A_.q;c=bpy.data.curves.new('haar2','CURVE');c.dimensions='3D';c.bevel_depth=.000018;c.bevel_resolution=0;T=np.array(A_.T)[:3,:3];fl=[]
    for p in me.polygons:
        k=q[list(p.vertices)].mean(0)
        if not -.16<k[0]<.075:continue
        nn=T@np.array(p.normal)
        if nn[2]<.05 or np.hypot(k[0],k[1])<.0215 or (abs(k[0])<.0095):continue
        d=(1.0 if k[0]<.02 else .30)*min(1,(nn[2]-.05)*1.8);fl.append((p.vertices[:],nn,p.area*d))
    ges=sum(f[2] for f in fl)
    for V,nn,a in fl:
        z=n*a/ges;z=int(z)+(rr.random()<z%1)
        for _ in range(z):
            u=np.array([rr.random() for _ in V]);o=(q[list(V)]*u[:,None]).sum(0)/u.sum();d=np.array((rr.uniform(.35,.8),rr.uniform(.3,1.0),0));d-=nn*(d@nn);d/=np.linalg.norm(d);l=rr.uniform(.005,.0105)*(1 if o[0]<.02 else .6);b_=rr.uniform(-.5,.5);qv=np.cross(nn,d);sp=c.splines.new('POLY');sp.points.add(4)
            for i in range(5):f=i/4;k=o+d*l*f+qv*l*.25*b_*f*f+nn*(.0019*math.sin(f*2.5)-.0001);sp.points[i].co=(*k,1);sp.points[i].radius=1-.85*f
    m=mat('haar2',(.10,.055,.03),.42);c.materials.append(m);h=bpy.data.objects.new('haar2',c);bpy.context.collection.objects.link(h);h.parent=A_.w;return h
# Haltungen (Beugen, Spreizen, Drehen)
LOCKER={'ze1':(-22,0,10),'ze2':30,'ze3':16,'mi1':(-32,0,3),'mi2':38,'mi3':20,'ri1':(-40,0,-4),'ri2':42,'ri3':22,'kl1':(-46,0,-12),'kl2':42,'kl3':22,'da1':(4,0,12),'da2':12,'da3':14,'hand':(6,0,0)}
FAUST={'ze1':(-58,0,8),'ze2':72,'ze3':38,'mi1':(-64,0,3),'mi2':78,'mi3':40,'ri1':(-68,0,-3),'ri2':78,'ri3':40,'kl1':(-70,0,-8),'kl2':74,'kl3':38,'da1':(16,0,14),'da2':24,'da3':26,'hand':(8,0,0)}
ZEIGEN={**FAUST,'ze1':(4,0,4),'ze2':6,'ze3':4,'da1':(14,0,20),'da2':20,'da3':22,'hand':(0,0,0)}
def ohnearme(G,links=True,rechts=True,x0=.10):
    # alte Haende und Unterarme aus dem Koerper nehmen
    import bmesh
    k=G['Koerper'];M_=k.matrix_world
    if k.data.shape_keys:k.shape_key_clear() if 0 else None
    b=bmesh.new();b.from_mesh(k.data);weg=[]
    for v in b.verts:
        w=M_@v.co;s=1 if w.x>0 else -1;q=Vector((w.x*s,w.y,w.z));d=q-C0;t=d.dot(A)
        if (links if s>0 else rechts) and t>-.17 and (d-A*t).length<.13 and q.y<-.03 and q.z>.95:weg.append(v)
    bmesh.ops.delete(b,geom=weg,context='VERTS');b.to_mesh(k.data);b.free()
