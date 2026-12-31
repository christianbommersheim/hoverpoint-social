# Hoverpoint-Reel "Uhr": eigene runde Uhr (kein Markenvorbild), Handgelenk, Haut. Masse in Metern.
import bpy,math,numpy as np
from mathutils import Vector,Matrix
R='/home/claude/hoverpoint-social/werkstatt/'
def nt(m):return m.node_tree
def mat(n,c=(.5,.5,.5),r=.5,me=0,**k):
    m=bpy.data.materials.new(n)
    if not m.node_tree:m.use_nodes=True
    p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=me
    for a,v in k.items():p.inputs[a.replace('_',' ')].default_value=v
    return m
def pr(m):return next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
def N(m,t,**k):
    n=m.node_tree.nodes.new(t)
    for a,v in k.items():
        if hasattr(n,a) and a not in n.inputs:setattr(n,a,v)
        else:n.inputs[a.replace('_',' ')].default_value=v
    return n
def L(m,a,b):m.node_tree.links.new(a,b)
def bump(m,h,d,s=1,vor=None):
    b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=d;b.inputs['Strength'].default_value=s;L(m,h,b.inputs['Height'])
    if vor:L(m,vor,b.inputs['Normal'])
    L(m,b.outputs[0],pr(m).inputs['Normal']);return b.outputs[0]
def rauh(m,sc,a,b,det=4,dehn=(1,1,1)):
    c=N(m,'ShaderNodeTexCoord');mp=N(m,'ShaderNodeMapping');mp.inputs['Scale'].default_value=dehn;L(m,c.outputs['Object'],mp.inputs[0]);n=N(m,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;L(m,mp.outputs[0],n.inputs['Vector'])
    r=N(m,'ShaderNodeMapRange');r.inputs[3].default_value=a;r.inputs[4].default_value=b;L(m,n.outputs[0],r.inputs[0]);L(m,r.outputs[0],pr(m).inputs['Roughness']);return n
def obj(n,vs,fs,m,par=None,smooth=True,winkel=None):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(v) for v in vs],[],fs);me.materials.append(m);me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons));o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o)
    if par:o.parent=par
    if winkel:me.set_sharp_from_angle(angle=math.radians(winkel))
    return o
def dreh(n,prof,m,par,seg=192,winkel=28):
    # Profil (r,z) um z drehen
    vs=[];fs=[];k=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in prof:vs.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(seg):
        for j in range(k-1):p,q=i*k+j,((i+1)%seg)*k+j;fs.append((p,q,q+1,p+1))
    return obj(n,vs,fs,m,par,True,winkel)
def fase(o,w,s=3):
    b=o.modifiers.new('b','BEVEL');b.width=w;b.segments=s;b.limit_method='ANGLE';b.harden_normals=True;return o
def quader(n,sx,sy,sz,p,m,par,w=.0004,rot=None):
    v=[(x*sx/2,y*sy/2,z*sz/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];o=obj(n,v,f,m,par,True,30);o.location=p
    if rot:o.rotation_euler=rot
    return fase(o,w)
mm=.001
GR=.84   # Groesse der Uhr: 1 = 43 mm, .84 = 36 mm (Christian, 31.12.: 'Uhr ist zu gross')
def uhr(bild,rw=.0245,hell=2.2):
    rw=rw/GR
    U=bpy.data.objects.new('UHR',None);bpy.context.collection.objects.link(U)
    ti=mat('u_titan',(.42,.41,.39),.30,1);n=rauh(ti,900,.24,.40,3,(1,1,.03));bump(ti,n.outputs[0],.000006,.5)
    tp=mat('u_poliert',(.55,.54,.52),.09,1);ke=mat('u_keramik',(.006,.007,.008),.16,0,Coat_Weight=.5,Coat_Roughness=.05);rauh(ke,400,.12,.22)
    st=mat('u_strich',(.72,.73,.71),.45);oj=mat('u_orange',(.85,.19,.03),.4);sw=mat('u_schwarz',(.002,.002,.002),.3)
    ka=mat('u_kautschuk',(.016,.019,.021),.52,0,Sheen_Weight=.12);n=rauh(ka,1500,.46,.62);bump(ka,n.outputs[0],.00002,.35)
    # Gehaeuse: Boden, Flanke, polierte Fase
    dreh('geh',[(0,0),(15*mm,0),(17*mm,.35*mm),(19*mm,1.0*mm),(20.6*mm,2.2*mm),(21.4*mm,3.6*mm),(21.6*mm,5.0*mm),(21.6*mm,7.6*mm)],ti,U)
    dreh('fase',[(21.6*mm,7.6*mm),(21.5*mm,7.95*mm),(20.9*mm,8.55*mm),(20.6*mm,8.65*mm)],tp,U)
    # Luenette mit Minutenstrichen
    dreh('lue',[(20.6*mm,8.3*mm),(20.6*mm,8.95*mm),(20.35*mm,9.2*mm),(17.55*mm,9.75*mm),(17.3*mm,9.65*mm),(17.2*mm,9.0*mm)],ke,U)
    dreh('ring',[(20.62*mm,8.6*mm),(20.95*mm,8.75*mm),(20.95*mm,9.0*mm),(20.62*mm,9.1*mm)],tp,U)
    nei=math.atan2(-.55,2.8)
    for i in range(60):
        a=math.pi/2-2*math.pi*i/60;g=i%5==0
        if i%15==0 and i:continue
        r=(18.95 if not g else 18.75)*mm;l=(.9 if not g else 1.5)*mm;b=(.14 if not g else .32)*mm
        o=quader('mi',l,b,.05*mm,(r*math.cos(a),r*math.sin(a),(9.2+(20.35*mm-r)/(2.8*mm)*.55)*mm+.015*mm),st if i else oj,U,.00001);o.rotation_euler=Matrix.Rotation(a,3,'Z').to_euler();o.rotation_euler=(Matrix.Rotation(a,3,'Z')@Matrix.Rotation(-nei,3,'Y')).to_euler()
    for i,tx in((15,'15'),(30,'30'),(45,'45')):
        a=math.pi/2-2*math.pi*i/60;c=bpy.data.curves.new('t','FONT');c.body=tx;c.size=2.3*mm;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.02*mm;c.materials.append(st);o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);o.parent=U;o.location=(18.95*mm*math.cos(a),18.95*mm*math.sin(a),9.50*mm);e=Vector((math.cos(a),math.sin(a),0)).cross(Vector((0,0,1)));o.rotation_euler=(Matrix.Rotation(nei,3,e)).to_euler()
    # Bildschirm und Glas
    disp=bpy.data.materials.new('u_bild')
    if not disp.node_tree:disp.use_nodes=True
    p=pr(disp);p.inputs['Base Color'].default_value=(.0015,.0015,.002,1);p.inputs['Roughness'].default_value=.25
    im=N(disp,'ShaderNodeTexImage');im.name='BILD';im.image=bpy.data.images.load(bild);im.interpolation='Cubic';L(disp,im.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=hell
    ns=128;rs=16.6*mm;vs=[(0,0,9.05*mm)]+[(rs*math.cos(2*math.pi*i/ns),rs*math.sin(2*math.pi*i/ns),9.05*mm) for i in range(ns)];fs=[(0,i+1,(i+1)%ns+1) for i in range(ns)];o=obj('schirm',vs,fs,disp,U);uv=o.data.uv_layers.new(name='u')
    for l in o.data.loops:v=o.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(.5+v.x/rs/2,.5+v.y/rs/2)
    dreh('rand',[(16.55*mm,9.04*mm),(17.35*mm,9.04*mm)],sw,U)
    # Glas: duenne Schicht, nur Spiegelung und Durchsicht (rauschfrei, kein Kaustik-Rauschen)
    gl=bpy.data.materials.new('u_glas')
    if not gl.node_tree:gl.use_nodes=True
    t=gl.node_tree;t.nodes.clear();out=N(gl,'ShaderNodeOutputMaterial');tr=N(gl,'ShaderNodeBsdfTransparent');gs=N(gl,'ShaderNodeBsdfGlossy');gs.inputs['Roughness'].default_value=.02;fr=N(gl,'ShaderNodeFresnel');fr.inputs['IOR'].default_value=1.24;mx=N(gl,'ShaderNodeMixShader');L(gl,fr.outputs[0],mx.inputs[0]);L(gl,tr.outputs[0],mx.inputs[1]);L(gl,gs.outputs[0],mx.inputs[2]);L(gl,mx.outputs[0],out.inputs[0]);gs.inputs['Color'].default_value=(.82,.9,1,1)
    dreh('glas',[(0,10.25*mm)]+[(17.3*mm*math.sin(x*math.pi/2),(9.72+.53*math.cos(x*math.pi/2))*mm) for x in np.linspace(.05,1,24)],gl,U,winkel=None)
    # Krone und Druecker (Seite 3 Uhr)
    def knopf(w,r,l,m,rippen=0,ring=0):
        a=math.radians(w);e=bpy.data.objects.new('kn',None);bpy.context.collection.objects.link(e);e.parent=U;e.location=(21.2*mm*math.cos(a),21.2*mm*math.sin(a),5.4*mm);e.rotation_euler=(Matrix.Rotation(a,3,'Z')@Matrix.Rotation(math.pi/2,3,'Y')).to_euler()
        dreh('k',[(r*.7,-.5*mm),(r*.7,.6*mm),(r*.96,.6*mm),(r,.8*mm),(r,l-.35*mm),(r-.3*mm,l),(0,l+.05*mm)],m,e,64)
        for i in range(rippen):b=2*math.pi*i/rippen;o=quader('ri',.32*mm,.22*mm,l-1.3*mm,(r*math.cos(b),r*math.sin(b),(l+.4*mm)/2),m,e,.00008);o.rotation_euler=(0,0,b)
        if ring:dreh('kr',[(r+.02*mm,l-.75*mm),(r+.14*mm,l-.7*mm),(r+.14*mm,l-.45*mm),(r+.02*mm,l-.4*mm)],oj,e,64)
    knopf(0,2.9*mm,3.1*mm,ti,36,1);knopf(33,1.9*mm,2.2*mm,ti);knopf(-33,1.9*mm,2.2*mm,ti)
    # Band um das Handgelenk (Ebene y/z), Mitte des Gelenks bei z=-rw
    zc=-rw-.4*mm;rb=rw+1.9*mm
    def pfad(s):
        P=[(s*17.0*mm,3.9*mm),(s*20.5*mm,3.7*mm),(s*23.4*mm,1.6*mm)]
        a0=math.degrees(math.acos(max(-1,min(1,(-.004-zc)/rb))))
        for a in np.linspace(max(a0,62),182,26):P.append((s*rb*math.sin(math.radians(a)),zc+rb*math.cos(math.radians(a))))
        # glaetten
        P=np.array(P);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];q=np.linspace(0,d[-1],90);X=np.c_[np.interp(q,d,P[:,0]),np.interp(q,d,P[:,1])]
        for _ in range(10):X[1:-1]=.25*X[:-2]+.5*X[1:-1]+.25*X[2:]
        return X
    for s in(1,-1):
        X=pfad(s);T=np.gradient(X,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];No=np.c_[T[:,1],-T[:,0]]*(-s)
        prof=[]
        w0=11.2;prof=[(-w0,-.7),(-w0+.35,-1.25),(-w0+1,-1.45),(-7.6,-1.45),(-7.3,-.95),(-5.6,-.95),(-5.3,-1.45),(5.3,-1.45),(5.6,-.95),(7.3,-.95),(7.6,-1.45),(w0-1,-1.45),(w0-.35,-1.25),(w0,-.7),(w0,.9),(w0-.5,1.3),(-w0+.5,1.3),(-w0,.9)]
        vs=[];fs=[];k=len(prof)
        for i in range(len(X)):
            f=1-.10*min(1,i/45)
            for a,b in prof:vs.append((a*f*mm,X[i,0]-No[i,0]*b*mm*(1),X[i,1]-No[i,1]*b*mm))
        for i in range(len(X)-1):
            for j in range(k):fs.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
        fs+=[tuple(range(k)),tuple(range((len(X)-1)*k,len(X)*k))]
        o=obj('band',vs,fs,ka,U,True,35);bm=__import__('bmesh').new();bm.from_mesh(o.data);__import__('bmesh').ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();o.data.set_sharp_from_angle(angle=math.radians(35));fase(o,.00022,2)
        # Anstoesse
        for x in(-1,1):
            q=quader('horn',3.6*mm,9.5*mm,4.2*mm,(x*12.6*mm,s*18.6*mm,4.0*mm),ti,U,.0011);q.rotation_euler=(-s*.42,0,0)
    return U
A=Vector((-.5195,-.8203,-.2393)).normalized();C0=Vector((.165,-.2535,1.103));U1=A.cross(Vector((0,0,1))).normalized();U2=U1.cross(A)
if U1.x>0:pass
def haut(m0):
    m=mat('haut_neu',(.6,.4,.3),.45,0,Subsurface_Weight=.16,Subsurface_Scale=.006)
    pr(m).inputs['Subsurface Radius'].default_value=(1,.32,.16)
    t=N(m,'ShaderNodeTexImage');t.image=bpy.data.images.load(R+'kitz3d/meter/cc0/haut_m.png');c=N(m,'ShaderNodeNewGeometry')
    def no(sc,d=5):n=N(m,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;L(m,c.outputs['Position'],n.inputs['Vector']);return n.outputs[0]
    def mix(typ,f,a,b):
        x=N(m,'ShaderNodeMix');x.data_type='RGBA';x.blend_type=typ;(L(m,f,x.inputs[0]) if not isinstance(f,(int,float)) else x.inputs[0].__setattr__('default_value',f));L(m,a,x.inputs[6])
        if isinstance(b,tuple):x.inputs[7].default_value=b
        else:L(m,b,x.inputs[7])
        return x.outputs[2]
    def kurve(v,a,b,u=0,w=1):r=N(m,'ShaderNodeMapRange');r.inputs[1].default_value=a;r.inputs[2].default_value=b;r.inputs[3].default_value=u;r.inputs[4].default_value=w;L(m,v,r.inputs[0]);return r.outputs[0]
    f=mix('MULTIPLY',1.0,t.outputs[0],(.80,.71,.66,1));f=mix('MULTIPLY',kurve(no(70),.45,.72,0,.55),f,(1.0,.66,.58,1));f=mix('MULTIPLY',kurve(no(900,3),.5,.75,0,.35),f,(.72,.52,.42,1));L(m,f,pr(m).inputs['Base Color'])
    v=N(m,'ShaderNodeTexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=1100;L(m,c.outputs['Position'],v.inputs['Vector']);b=bump(m,v.outputs[0],.00016,.30);v2=N(m,'ShaderNodeTexVoronoi');v2.feature='DISTANCE_TO_EDGE';v2.inputs['Scale'].default_value=330;L(m,c.outputs['Position'],v2.inputs['Vector']);b=bump(m,v2.outputs[0],.00012,.18,b);bump(m,no(120,6),.0011,.45,b)
    L(m,kurve(no(400),.3,.7,.36,.52),pr(m).inputs['Roughness']);return m
def pilot(schirm=None):
    with bpy.data.libraries.load(R+'signal3d/meter/pilot.blend') as (a,b):b.objects=a.objects
    Ls=[o for o in b.objects if o]
    for o in Ls:bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update();G={o.name:o for o in Ls}
    # Aermel zurueckschieben, damit die Uhr auf der Haut sitzt
    for n in('Jacke','BundL'):
        o=G[n];M_=np.array(o.matrix_world);me=o.data;blocks=[me.vertices]+([k.data for k in me.shape_keys.key_blocks] if me.shape_keys else [])
        for vv in blocks:
            v=np.empty(len(vv)*3);vv.foreach_get('co',v);v=v.reshape(-1,3);w=v@M_[:3,:3].T+M_[:3,3];d=w-np.array(C0);t=d@np.array(A);q=d-np.outer(t,A);r=np.linalg.norm(q,axis=1);m=(w[:,0]>.08)&(r<.10)&(t>-.24)&(w[:,1]<-.02)
            u=np.clip((t+.24)/.22,0,1);s=.060*u*u*(3-2*u);dr=1+.10*u
            w2=np.array(C0)+np.outer(t-s,A)+q*dr[:,None];w[m]=w2[m];Mi=np.linalg.inv(M_);v=w@Mi[:3,:3].T+Mi[:3,3];vv.foreach_set('co',v.ravel().astype(np.float32))
        me.update()
    k=G['Koerper'];h=haut(None);k.data.materials[0]=h
    if schirm:
        m=bpy.data.materials['p_screen'];i=m.node_tree.nodes['BILD'];i.image=bpy.data.images.load(schirm)
    return G
def anlegen(U,G,dreh_=48,t=-.012,vor=.0245):
    # Uhr auf den Handruecken, zum Traeger gedreht
    w=math.radians(dreh_);n=(-U1 if (-U1).x>0 else U1)*math.cos(w)+(U2 if U2.z>0 else -U2)*math.sin(w);n.normalize();x=A.copy();y=n.cross(x);c=C0+A*t+U2*(.0035 if U2.z>0 else -.0035)+U1*(-.001)
    U.matrix_world=Matrix.Translation(c+n*(vor+.0006))@Matrix((x,y,n)).transposed().to_4x4()@Matrix.Diagonal((GR,GR,GR*.92,1));return x,y,n,c
def himmel(rot=-60,st=1,sonne=0):
    S=bpy.context.scene;w=bpy.data.worlds.new('w');S.world=w
    if not w.node_tree:w.use_nodes=True
    t=w.node_tree;e=t.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load('/home/claude/ph/hilly_terrain_01/hilly_terrain_01.hdr');b=next(n for n in t.nodes if n.type=='BACKGROUND');b.inputs[1].default_value=st;c=t.nodes.new('ShaderNodeTexCoord');m=t.nodes.new('ShaderNodeMapping');m.inputs['Rotation'].default_value=(0,0,-math.radians(rot));t.links.new(c.outputs['Generated'],m.inputs[0]);t.links.new(m.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],b.inputs[0]);w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=2048
    a=math.radians(-36+rot);return Vector((math.cos(a)*math.cos(.2),math.sin(a)*math.cos(.2),math.sin(.2)))
def bildner(B=540,H=960,sp=64,ex=0,look='AgX - Medium High Contrast'):
    S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=sp;S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=float(__import__('os').environ.get('RAUSCH','.02'));S.render.resolution_x=B;S.render.resolution_y=H;S.view_settings.view_transform='AgX';S.view_settings.look=look;S.view_settings.exposure=ex;S.cycles.max_bounces=8;S.cycles.transparent_max_bounces=24;S.cycles.caustics_reflective=False;S.cycles.caustics_refractive=False;S.cycles.sample_clamp_indirect=6
    S.render.image_settings.file_format='PNG'
    karte()
    cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);bpy.context.collection.objects.link(cam);S.camera=cam;cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.clip_start=.01;cd.clip_end=20000;cd.dof.use_dof=True;cd.dof.aperture_blades=9
    def shot(n,p,z,l,f=2.8,oben=None,fok=None,mb=False):
        p,z=Vector(p),Vector(z);v=(z-p).normalized();up=Vector(oben) if oben else Vector((0,0,1));r=v.cross(up).normalized();u=r.cross(v);cam.matrix_world=Matrix.Translation(p)@Matrix((r,u,-v)).transposed().to_4x4();cd.lens=l;cd.dof.aperture_fstop=f;cd.dof.focus_distance=(Vector(fok)-p).dot(v) if fok else (z-p).length;S.render.use_motion_blur=mb;S.render.filepath=n
        if n:bpy.ops.render.render(write_still=True)
    return shot

def haare(G,U,n=1500):
    # feine Haare auf Handruecken und Unterarm
    import random;rr=random.Random(3);k=G['Koerper'];M_=k.matrix_world;me=k.data;c=bpy.data.curves.new('haar','CURVE');c.dimensions='3D';c.bevel_depth=.000022;c.bevel_resolution=0;fl=[]
    aus=(-U1 if (-U1).x>0 else U1)
    for p in me.polygons:
        w=M_@p.center;t=(w-C0).dot(A)
        if -.09<t<.055 and w.x>.05 and (w-C0-A*t).length<.05 and (M_.to_3x3()@p.normal).dot(aus)>.25:fl.append((p,p.area))
    ges=sum(a for _,a in fl)
    for p,a in fl:
        z=n*a/ges;z=int(z)+(rr.random()<z%1);v=[M_@me.vertices[i].co for i in p.vertices];nn=(M_.to_3x3()@p.normal).normalized()
        for _ in range(z):
            u=[rr.random() for _ in v];s_=sum(u);o=sum((x*y for x,y in zip(v,u)),Vector())/s_;d=(A*rr.uniform(.6,1)+U2*rr.uniform(-.5,.3)).normalized();l=rr.uniform(.004,.009);sp=c.splines.new('POLY');sp.points.add(3)
            for i in range(4):f=i/3;q=o+d*l*f+nn*(.0016*math.sin(f*2.4));sp.points[i].co=(*q,1);sp.points[i].radius=1-.8*f
    m=mat('haar',(.16,.09,.05),.4);c.materials.append(m);h=bpy.data.objects.new('haar',c);bpy.context.collection.objects.link(h);return h

def karte():
    # Grafikkarte einschalten (nur mit GPU=1, z. B. auf Cloud Run); OptiX, sonst CUDA
    import os
    if os.environ.get('GPU')!='1':return 'CPU'
    p=bpy.context.preferences.addons['cycles'].preferences
    for art in('OPTIX','CUDA'):
        try:
            p.compute_device_type=art;p.refresh_devices();d=[x for x in p.devices if x.type==art]
        except Exception as e:print(art,e,flush=True);continue
        if d:
            for x in p.devices:x.use=x.type==art
            S=bpy.context.scene;S.cycles.device='GPU';S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.denoising_use_gpu=True;S.render.use_persistent_data=True;print('Karte',art,[x.name for x in d],flush=True);return art
    raise SystemExit('Keine Grafikkarte gefunden, Abbruch (spart Geld).')
