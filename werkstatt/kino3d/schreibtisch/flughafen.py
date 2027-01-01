# python berge.py ORDNER BREITE SAMPLES AUS  "px,py,pz(ueber See)" "zx,zy,zz" brennweite
import bpy,sys,os,math,numpy as np,glob,time
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
ORT,BR,SPP,AUS=a[0],int(a[1]),int(a[2]),a[3];F=25.
D=bpy.data;bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
sys.path.insert(0,'/home/claude/geo');import weg1 as W1;E0,N0,LV=W1.EC,W1.NC,0.
P=W1.drohne(8.)[0];Z=P+W1.DIR*1000;SCH=os.environ.get('SCH','')
if SCH:
    import urlaub as UR;P=UR.ORTE['d' if SCH=='e' else SCH];Z=P+UR.blick(SCH)*1000
def dunst(mt,L=26000.):
    "Luftperspektive: Ferne mischt sich mit Himmelslicht"
    t=mt.node_tree;o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output);src=o.inputs[0].links[0].from_socket;cd=t.nodes.new('ShaderNodeCameraData');m=t.nodes.new('ShaderNodeMath');m.operation='DIVIDE';m.inputs[1].default_value=-L;t.links.new(cd.outputs['View Distance'],m.inputs[0]);e=t.nodes.new('ShaderNodeMath');e.operation='EXPONENT';t.links.new(m.outputs[0],e.inputs[0]);k=t.nodes.new('ShaderNodeMath');k.operation='SUBTRACT';k.inputs[0].default_value=1;t.links.new(e.outputs[0],k.inputs[1])
    lp=t.nodes.new('ShaderNodeLightPath');q=t.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';t.links.new(k.outputs[0],q.inputs[0]);t.links.new(lp.outputs['Is Camera Ray'],q.inputs[1]);em=t.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.42,.60,.86,1);em.inputs[1].default_value=.85;x=t.nodes.new('ShaderNodeMixShader');t.links.new(q.outputs[0],x.inputs[0]);t.links.new(src,x.inputs[1]);t.links.new(em.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0])
def fels(t,b,h,g):
    N=t.nodes.new;L=t.links.new
    def bx(f,m,cs='sRGB'):
        q=N('ShaderNodeTexImage');q.image=D.images.load(glob.glob(f'/home/claude/ph/{f}.*')[0],check_existing=True);q.image.colorspace_settings.name=cs;q.projection='BOX';q.projection_blend=.35;mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/m,)*3;mp.inputs['Rotation'].default_value=(.15,.1,.4);L(g.outputs['Position'],mp.inputs[0]);L(mp.outputs[0],q.inputs[0]);return q.outputs[0]
    def mi(art,f,a,c):
        m=N('ShaderNodeMix');m.data_type='RGBA';m.blend_type=art
        for i,v in((0,f),(6,a),(7,c)):(L(v,m.inputs[i]) if hasattr(v,'node') else setattr(m.inputs[i],'default_value',v))
        return m.outputs[2]
    def grau(x):q=N('ShaderNodeRGBToBW');L(x,q.inputs[0]);return q.outputs[0]
    def mr(x,a,c,d,e):q=N('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';L(x,q.inputs[0]);[setattr(q.inputs[i+1],'default_value',v) for i,v in enumerate((a,c,d,e))];return q.outputs[0]
    gro,mit=bx('cliff_side/Diffuse',130.),bx('rock_face_03/Diffuse',34.);k=N('ShaderNodeValToRGB');L(grau(mi('OVERLAY',.75,gro,mit)),k.inputs[0]);e=k.color_ramp.elements;e[0].position=.05;e[0].color=(.10,.10,.095,1);e[1].position=.55;e[1].color=(.74,.71,.64,1);q=e.new(.22);q.color=(.40,.385,.35,1)
    # senkrechte Wasserstreifen und Baenke
    sp=N('ShaderNodeMapping');sp.inputs['Scale'].default_value=(.05,.05,.006);L(g.outputs['Position'],sp.inputs[0]);st=N('ShaderNodeTexNoise');st.inputs['Detail'].default_value=7;L(sp.outputs[0],st.inputs['Vector']);col=mi('MULTIPLY',.65,k.outputs[0],N('ShaderNodeCombineColor').outputs[0]);cc=[n for n in t.nodes if n.type=='COMBINE_COLOR'][0];w_=mr(st.outputs[0],.38,.62,.45,1.15);[L(w_,cc.inputs[i]) for i in range(3)]
    se=N('ShaderNodeSeparateXYZ');L(g.outputs['Normal'],se.inputs[0]);rn=N('ShaderNodeTexNoise');rn.inputs['Scale'].default_value=.035;rn.inputs['Detail'].default_value=8;L(g.outputs['Position'],rn.inputs['Vector']);ad=N('ShaderNodeMath');ad.operation='MULTIPLY_ADD';L(rn.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=.30;L(se.outputs[2],ad.inputs[2]);f0=mr(ad.outputs[0],.70,.90,.80,0.);cs=N('ShaderNodeSeparateColor');L(h.outputs[0],cs.inputs[0]);gd=N('ShaderNodeMath');gd.operation='SUBTRACT';L(cs.outputs[1],gd.inputs[0]);L(cs.outputs[0],gd.inputs[1]);f1=mr(gd.outputs[0],.004,.022,1.,0.);fm=N('ShaderNodeMath');fm.operation='MULTIPLY';L(f0,fm.inputs[0]);L(f1,fm.inputs[1]);f_=fm.outputs[0];L(mi('MIX',f_,h.outputs[0],col),b.inputs['Base Color'])
    di=N('ShaderNodeBump');di.inputs['Distance'].default_value=2.2;L(f_,di.inputs['Strength']);L(grau(mit),di.inputs['Height']);di.name='felsbump'
def netz(n,X,Y,H,img):
    r,c=H.shape;v=np.empty((r*c,3),'f4');v[:,0]=X.ravel();v[:,1]=Y.ravel();v[:,2]=H.ravel();i=np.arange(r*c).reshape(r,c);q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    me=D.meshes.new(n);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(q.size);me.loops.foreach_set('vertex_index',q.ravel().astype('i4'));me.polygons.add(len(q));me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype='i4'))
    me.update();me.polygons.foreach_set('use_smooth',np.ones(len(q),bool));uv=me.uv_layers.new();u=np.tile(np.linspace(0,1,c),(r,1));w=np.tile(np.linspace(1,0,r)[:,None],(1,c));uv.data.foreach_set('uv',np.stack([u.ravel()[q.ravel()],w.ravel()[q.ravel()]],-1).ravel().astype('f4'))
    o=D.objects.new(n,me);bpy.context.collection.objects.link(o);m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.92;b.inputs['Specular IOR Level'].default_value=.15
    x=t.nodes.new('ShaderNodeTexImage');x.image=D.images.load(os.path.abspath(img));x.extension='EXTEND';h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=1.10;h.inputs['Value'].default_value=.62;t.links.new(x.outputs[0],h.inputs['Color']);t.links.new(h.outputs[0],b.inputs['Base Color'])
    nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=.9;nz.inputs['Detail'].default_value=6;g=t.nodes.new('ShaderNodeNewGeometry');t.links.new(g.outputs['Position'],nz.inputs['Vector'])
    if SZ=='see':fels(t,b,h,g)
    bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.5;bu.inputs['Distance'].default_value=.6;t.links.new(nz.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal'])
    if 'felsbump' in t.nodes:t.links.new(t.nodes['felsbump'].outputs[0],bu.inputs['Normal'])
    dunst(m);me.materials.append(m);return o
def klein(e,n,g):
    p=f'{ORT}/ortho_{e}-{n}.jpg';from PIL import Image
    im=Image.open(p)
    if im.width<=g:return p
    q=f'{ORT}/k{g}_{e}-{n}.jpg'
    if not os.path.exists(q):im.resize((g,g),Image.LANCZOS).save(q,quality=93)
    return q
# Grosses Raster aus Kacheln zusammensetzen, damit keine Naehte entstehen
ks=[tuple(map(int,os.path.basename(f)[4:-4].split('-'))) for f in glob.glob(f'{ORT}/dem_*.npy')];e0=min(k[0] for k in ks);n1=max(k[1] for k in ks)+1;ne=max(k[0] for k in ks)-e0+1;nn=n1-min(k[1] for k in ks)
BW=float(os.environ.get('BW','1000'));SZ=W1.SZ;BA=[]
SZ=W1.SZ
from scipy.ndimage import maximum_filter,gaussian_filter
gruen=lambda m:gaussian_filter(m.astype('f4'),2.)>.62
G=np.full((nn*500+1,ne*500+1),np.nan,'f4')
for e,n in ks:
    s=f'{ORT}/dsm_{e}-{n}.npy';h=np.load(f'{ORT}/dem_{e}-{n}.npy')
    if os.path.exists(s):
            q=np.load(s);q=np.maximum(np.maximum(q[::2,::2],q[1::2,1::2]),h);kr=np.clip(q-h,0,45);X_=(np.arange(500)*2+1)+e*1000-E0;Y_=(1000-np.arange(500)*2-1)+n*1000-N0;XX,YY=np.meshgrid(X_,Y_);dd=np.hypot(XX-P.x,YY-P.y);kr_=gaussian_filter(kr,.8);mx=(kr_==maximum_filter(kr_,size=3))&(kr>3.5)&(dd<BW)&(kr<42)
            img=np.asarray(__import__('PIL.Image',fromlist=['x']).open(f'{ORT}/ortho_{e}-{n}.jpg').resize((500,500))).astype('f4');gr_=(img[...,1]>=img[...,2]*1.0)&(img.mean(-1)<(160 if SZ=='see' else 135));mx&=gr_
            for i_,j_ in zip(*np.nonzero(mx)):BA.append((X_[j_],Y_[i_],h[i_,j_]-LV,kr[i_,j_],img[i_,j_].mean()))
            f_=0. if BW>50 else 1.;h=h+np.where((q-h<45)&(gruen(gr_) if SZ=='zuerich' else True),q-h,0)*(f_ if SZ!='see' else np.maximum(f_,np.clip((dd-BW)/30,0,1)))
    G[(n1-1-n)*500:(n1-n)*500,(e-e0)*500:(e-e0+1)*500]=h
G[-1]=G[-2];G[:,-1]=G[:,-2];G[~(G>100)]=np.nanmin(np.where(G>100,G,np.nan))
SEE=None;KA={}
if SZ=='zuerich':import retusche;retusche.machen(ORT)
for e,n in ks:
    nah=os.path.exists(f'{ORT}/dsm_{e}-{n}.npy');mi=Vector((e*1000+500-E0-P.x,n*1000+500-N0-P.y,0));ab=mi.length;bl0=(Z-P);bl0.z=0;hin=False;st=25 if hin else 1 if nah and ab<900 else 2 if ab<1900 else 5 if ab<3800 else 10;st=st if ab<9000 else 20
    if os.environ.get('SPAR'):
        if ab>1500 and mi.normalized().dot(bl0.normalized())<.30:continue
        st=st*2 if st<4 else st
    r=slice((n1-1-n)*500,(n1-n)*500+1,st);c=slice((e-e0)*500,(e-e0+1)*500+1,st);H=G[r,c]-LV;k=H.shape[0];X,Y=np.meshgrid(np.linspace(0,1000,k)+e*1000-E0,np.linspace(1000,0,k)+n*1000-N0);KA[(e,n)]=netz(f't{e}-{n}',X,Y,H,klein(e,n,512 if hin else int(os.environ.get('ORTHO','8192')) if ab<1100 else 2048 if ab<1700 else 1024 if ab<3000 else 400))
if BW>50:
    # Baeume
    rg=np.random.default_rng(4);TR=[]
    def quell(f):
        with D.libraries.load(f'/home/claude/geo/{f}.blend',link=False) as (x_,y_):y_.meshes=x_.meshes
        return [(m_,max(v.co.z for v in m_.vertices)) for m_ in y_.meshes]
    TR=quell('fir_tree_01');KL=quell('fir_sapling_medium')
    for im in D.images:
        if '/textures/' in im.filepath:im.filepath='/home/claude/ph/'+im.filepath.split('ph/')[-1]
    for mt in {m for o,_ in TR+KL for m in o.materials if m}:dunst(mt)
    blick=(Z-P);blick.z=0;blick.normalize();nb=0;CB=D.collections.new('wald');sc.collection.children.link(CB)
    LA=quell('tree_small_02')+quell('island_tree_02') if SZ=='see' else []
    [dunst(m) for m in {m for o,_ in LA for m in o.materials if m}]
    for x_,y_,z_,k_,hl in BA:
        d_=Vector((x_-P.x,y_-P.y,0));
        if d_.length>60 and d_.normalized().dot(blick)<.25 and 'PANO' not in os.environ:continue
        o,hz=LA[int(rg.integers(len(LA)))] if LA and hl>66 else (KL if k_<9 or d_.length>160 else TR)[int(rg.integers(3))];q=D.objects.new('b',o);s_=k_/hz;q.scale=(s_*rg.uniform(.9,1.2),s_*rg.uniform(.9,1.2),s_*rg.uniform(1.,1.12));q.location=(x_+rg.uniform(-.8,.8),y_+rg.uniform(-.8,.8),z_-.3);q.rotation_euler=(rg.normal(0,.02),rg.normal(0,.02),rg.uniform(0,6.28));CB.objects.link(q);nb+=1
    print('Baeume',len(BA),nb)
if os.environ.get('SPAR'):
    for im in D.images:
        if im.size[0]>2048 or '/ph/' in im.filepath and im.size[0]>1024:im.scale(1024,1024);im.pack()
# Himmel, Sonne
w=D.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;x=t.nodes.new('ShaderNodeTexEnvironment');x.image=D.images.load('/home/claude/ph/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky.hdr');mp=t.nodes.new('ShaderNodeMapping');tc=t.nodes.new('ShaderNodeTexCoord');mp.inputs['Rotation'].default_value[2]=math.radians(float(os.environ.get('HR','150')));t.links.new(tc.outputs['Generated'],mp.inputs[0]);t.links.new(mp.outputs[0],x.inputs[0]);t.links.new(x.outputs[0],t.nodes['Background'].inputs[0]);t.nodes['Background'].inputs[1].default_value=.75
l=D.lights.new('s','SUN');l.energy=4.2;l.angle=.009;l.color=(1,.93,.82);o=D.objects.new('s',l);bpy.context.collection.objects.link(o);az=math.radians(float(os.environ.get('AZ','215')));el=math.radians(float(os.environ.get('EL','38')));o.rotation_euler=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler()
# Drohne
v0=set(D.objects);bpy.ops.import_scene.gltf(filepath='/home/claude/hoverpoint-social/werkstatt/kino3d/drohne-modell/hoverpoint-drohne.glb');neu=[o for o in D.objects if o not in v0];bpy.context.view_layer.update()
pt=[o.matrix_world@Vector(c) for o in neu if o.type=='MESH' for c in o.bound_box];gr=max(max(p[i] for p in pt)-min(p[i] for p in pt) for i in range(2));g=D.objects.new('drohne',None);bpy.context.collection.objects.link(g)
for o in neu:
    if o.parent is None:o.parent=g
g.scale=(.36/gr,)*3;v=(Z-P).normalized();DR=P;PRO=[o for o in neu if 'propeller' in o.name]
cam=D.cameras.new('c');CO=D.objects.new('c',cam);bpy.context.collection.objects.link(CO);sc.camera=CO;cam.lens=F;cam.clip_start=.05;cam.clip_end=20000;cam.dof.use_dof=True;cam.dof.focus_distance=1.7;cam.dof.aperture_fstop=float(os.environ.get('BL','16'))
r=sc.render;r.engine='CYCLES';import karte,shutil;karte.an(sc);c=sc.cycles;c.samples=SPP;c.use_denoising=True;c.max_bounces=4;r.resolution_x=BR;r.resolution_y=round(BR/2.39/2)*2;r.use_persistent_data=True;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=float(os.environ.get('EX','0'))
vl=bpy.context.view_layer;w.mist_settings.start=300;w.mist_settings.depth=9000;w.mist_settings.falloff='LINEAR'
r.image_settings.file_format='PNG';os.makedirs(AUS,exist_ok=True)
BA=W1.BA;WN=None
def grund(a,b):e,n=a+W1.EC,b+W1.NC;j,i=int((e-e0*1000)/2),int((n1*1000-n)/2);return float(G[i,j]) if 0<=i<G.shape[0] and 0<=j<G.shape[1] else None
if SZ=='zuerich':
    import gebaeude,flugzeug;gebaeude.bauen('/home/claude/geo/gebaeude_zuerich.npz',W1.EC,W1.NC,{k_:o_.data.materials[0] for k_,o_ in KA.items()},dunst);flugzeug.bauen(W1.EC,W1.NC,grund,dunst)
if SZ=='wind':
    import wka;wm=D.materials.new('wka');wm.use_nodes=True;q=wm.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.82,.84,.86,1);q.inputs['Roughness'].default_value=.4;t=wm.node_tree;ge=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.6,1.6,.10);t.links.new(ge.outputs['Object'],mp.inputs[0]);nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1.3;nz.inputs['Detail'].default_value=8;t.links.new(mp.outputs[0],nz.inputs['Vector']);cr=t.nodes.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].position=.28;e[0].color=(.60,.62,.62,1);e[1].position=.52;e[1].color=(.82,.84,.86,1);t.links.new(nz.outputs[0],cr.inputs[0]);t.links.new(cr.outputs[0],q.inputs['Base Color']);dunst(wm);WN=wka.bauen(W1,grund,1.,lambda p:p,None,wm,None)
if SZ=='see':
    lz=688.2;me=D.meshes.new('w');me.from_pydata([(-800,-1800,lz),(1340,-1800,lz),(1340,1690,lz),(-800,1690,lz)],[],[(0,1,2,3)]);bpy.context.collection.objects.link(D.objects.new('w',me));m=D.materials.new('w');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.010,.115,.135,1);b.inputs['Roughness'].default_value=.06;b.inputs['IOR'].default_value=1.33;q=t.nodes.new('ShaderNodeNewGeometry');last=None
    for sca,st,di in(((2.2,.55,.07),(.55,.60,.28)) if SCH in('b','c','e') else ())+((.22,.35,.22),(.045,.30,.7)):
        nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=sca;nz.inputs['Detail'].default_value=5;t.links.new(q.outputs['Position'],nz.inputs['Vector']);bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=st;bu.inputs['Distance'].default_value=di;t.links.new(nz.outputs[0],bu.inputs['Height'])
        if last:t.links.new(last.outputs[0],bu.inputs['Normal'])
        last=bu
    gf=t.nodes.new('ShaderNodeTexNoise');gf.inputs['Scale'].default_value=.035;gf.inputs['Detail'].default_value=7;t.links.new(q.outputs['Position'],gf.inputs['Vector']);cr=t.nodes.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].position=.36;e[0].color=(.006,.085,.110,1);e[1].position=.66;e[1].color=(.016,.150,.160,1);t.links.new(gf.outputs[0],cr.inputs[0]);t.links.new(cr.outputs[0],b.inputs['Base Color'])
    t.links.new(last.outputs[0],b.inputs['Normal']);dunst(m);me.materials.append(m)
    if SCH:import urlaub_dinge;DI=urlaub_dinge.bauen(SCH,UR,dunst,grund)
if SZ!='zuerich':W1.ZONE=[(9e4+i,9e4+i%2) for i in range(4)]
k=len(W1.ZONE);zo=[(*p,-25) for p in W1.ZONE]+[(*p,300) for p in W1.ZONE]
x=D.materials.new('zone');x.use_nodes=True;t=x.node_tree;t.nodes.clear();ou=t.nodes.new('ShaderNodeOutputMaterial');mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.085;e_=t.nodes.new('ShaderNodeEmission');e_.inputs[0].default_value=(1,.004,.004,1);e_.inputs[1].default_value=1.;t.links.new(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]);t.links.new(e_.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],ou.inputs[0])
me=D.meshes.new('zone');me.from_pydata(zo,[],[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]);me.materials.append(x);bpy.context.collection.objects.link(D.objects.new('zone',me));ZO=D.objects['zone'];o=ZO;o.visible_diffuse=False;o.visible_shadow=False
lm=D.materials.new('zk');lm.use_nodes=True;b=lm.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(1,.004,.004,1);b.inputs['Base Color'].default_value=(.2,0,0,1);b.inputs['Emission Strength'].default_value=1.;CU=[];KU=[];ZO.location.z=BA
for hh in(300,200,100,None):
    cu=D.curves.new('zk','CURVE');cu.dimensions='3D';cu.bevel_depth=.3
    if hh:sp=cu.splines.new('POLY');sp.points.add(k-1);[setattr(sp.points[i],'co',(*W1.ZONE[i],hh,1)) for i in range(k)];sp.use_cyclic_u=True
    else:
        GP=[]
        for i in range(k):
            u_,v_=Vector((*W1.ZONE[i],0)),Vector((*W1.ZONE[(i+1)%k],0));n_=max(1,round((v_-u_).length/20));GP+=[(u_+(v_-u_)*q/n_)[:2] for q in range(n_) if q==0 or (u_+(v_-u_)*q/n_-(W1.M if SZ=='zuerich' else Vector((0,0,0)))).length<420]
        for p in GP:sp=cu.splines.new('POLY');sp.points.add(1);sp.points[0].co=(*p,-20,1);sp.points[1].co=(*p,300,1)
    cu.materials.append(lm);o=D.objects.new('zk',cu);bpy.context.collection.objects.link(o);o.visible_diffuse=False;o.location.z=BA;CU.append(cu);KU.append(o)
FPS=float(os.environ.get('FPS','12'));r.use_motion_blur=True;r.motion_blur_shutter=.5;be=[CO,g]+PRO;PB={o.name:o.rotation_euler.copy() for o in PRO}
for o in PRO:o.rotation_mode='XYZ'
PB={o.name:o.rotation_euler.copy() for o in PRO}
LIN=bool(os.environ.get('LIN'));MASS=.36/gr
if LIN:
    bpy.context.view_layer.update()
    gi=D.objects['netz_gimbal'];mi_=[i for i,m in enumerate(gi.data.materials) if m.name.startswith('objglas')];V_=[g.matrix_world.inverted()@gi.matrix_world@gi.data.vertices[v].co for p in gi.data.polygons if p.material_index in mi_ for v in p.vertices];W1.LINSE=Vector([(min(v[i] for v in V_)+max(v[i] for v in V_))/2 for i in range(3)]);W1.LINSE.y=max(v.y for v in V_)
    for m in gi.data.materials:
        if m.name.startswith('objglas'):b_=m.node_tree.nodes['Principled BSDF'];[m.node_tree.links.remove(l_) for n_ in('Base Color','Normal','Roughness') for l_ in list(b_.inputs[n_].links)];b_.inputs['Base Color'].default_value=(.002,.003,.005,1);b_.inputs['Metallic'].default_value=0;b_.inputs['Roughness'].default_value=.06;b_.inputs['Specular IOR Level'].default_value=.18;b_.inputs['Coat Weight'].default_value=0
    bpy.ops.mesh.primitive_circle_add(radius=.0142,vertices=96,fill_type='NGON');o_=bpy.context.object;o_.parent=g;o_.location=(W1.LINSE.x,W1.LINSE.y+.0001,W1.LINSE.z);o_.rotation_euler=(math.pi/2,0,0);m=D.materials.new('tubus');m.use_nodes=True;b_=m.node_tree.nodes['Principled BSDF'];b_.inputs['Base Color'].default_value=(.004,.006,.010,1);b_.inputs['Roughness'].default_value=.12;b_.inputs['Specular IOR Level'].default_value=.25;o_.data.materials.append(m)      # glatte dunkle Scheibe, verdeckt die Streifen der Fassung
    for ri,(ra,fa,st) in enumerate(((.0140,(.55,.58,.60),.0006),(.0118,(.10,.35,.55),.0004),(.0096,(.50,.28,.10),.0004),(.0072,(.25,.12,.45),.0003),(.0048,(.08,.40,.38),.0003))):      # Linsenfassungen und Verguetung
        bpy.ops.mesh.primitive_torus_add(major_radius=ra,minor_radius=st,major_segments=96,minor_segments=10);o_=bpy.context.object;o_.parent=g;o_.location=(W1.LINSE.x,W1.LINSE.y+.0002,W1.LINSE.z);o_.rotation_euler=(math.pi/2,0,0);m=D.materials.new('fassung');m.use_nodes=True;b_=m.node_tree.nodes['Principled BSDF'];b_.inputs['Base Color'].default_value=(*fa,1);b_.inputs['Metallic'].default_value=1;b_.inputs['Roughness'].default_value=.25;o_.data.materials.append(m);[setattr(p_,'use_smooth',True) for p_ in o_.data.polygons]
    print('Linse BILDTEIL',W1.LINSE,'Radius',(max(v.x for v in V_)-min(v.x for v in V_))/2*MASS)
def pose(t):
    if LIN:
        c,z,d,p,nk,gz=W1.lin(t,MASS);CO.location=c;CO.rotation_euler=(z-c).to_track_quat('-Z','Y').to_euler();g.location=p;g.rotation_euler=(nk,0,gz);[setattr(o,'rotation_euler',(PB[o.name].x,PB[o.name].y,PB[o.name].z+(1 if i%2 else -1)*t*37)) for i,o in enumerate(PRO)];return d
    if SCH:
        a_,b_=UR.ZEIT[SCH];c,z,br,p,nk,ro,ku=UR.pose(SCH,t);CO.location=c;CO.rotation_euler=(z-c).to_track_quat('-Z','Y').to_euler();cam.lens=br;g.location=p;g.rotation_euler=(nk,ro,-math.radians(ku));[setattr(o,'rotation_euler',(PB[o.name].x,PB[o.name].y,PB[o.name].z+(1 if i%2 else -1)*t*37)) for i,o in enumerate(PRO)];return (p-c).length
    if BLT:
        c,z,up,d=W1.blatt(t);CO.location=c;CO.rotation_euler=W1.rot(z-c,up);p,nk=W1.drohne(min(t,W1.T_RAUS+.6));g.location=p;g.rotation_euler=(nk,W1.rolle(t),-math.atan2(W1.DIR.x,W1.DIR.y));[setattr(o,'rotation_euler',(PB[o.name].x,PB[o.name].y,PB[o.name].z+(1 if i%2 else -1)*t*37)) for i,o in enumerate(PRO)];return d
    c,z,d=W1.lage(t);CO.location=c;CO.rotation_euler=(z-c).to_track_quat('-Z','Y').to_euler();p,nk=W1.drohne(t);g.location=p;g.rotation_euler=(nk,W1.rolle(t),-math.atan2(W1.DIR.x,W1.DIR.y));[setattr(o,'rotation_euler',(PB[o.name].x,PB[o.name].y,PB[o.name].z+(1 if i%2 else -1)*t*37)) for i,o in enumerate(PRO)];return d
if 'PANO' in os.environ:      # Rundumbild vom Ort der Drohne beim Einfrieren, Umgebung fuer makro.py
    W=int(os.environ['PANO']);P_=W1.drohne(W1.T_RAUS)[0];g.hide_render=True;[setattr(o,'hide_render',True) for o in g.children_recursive];CO.location=P_;CO.rotation_euler=(math.pi/2,0,0);cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR';cam.dof.use_dof=False;cam.clip_start=1.;r.resolution_x=W;r.resolution_y=W//2;r.use_motion_blur=False
    for i,cu in enumerate(CU):cu.bevel_depth=.19 if i in(0,3) else .09
    for o in KU+[ZO]:o.scale.z=.46
    mx.inputs[0].default_value=.012
    if WN:wka.drehen(WN,W1.T_RAUS)
    r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16';r.filepath=f'/tmp/pano_{os.getpid()}.exr';t0=time.time();bpy.ops.render.render(write_still=True);shutil.copyfile(r.filepath,f'{AUS}/pano.t');os.replace(f'{AUS}/pano.t',f'{AUS}/pano.exr');i_=D.images.load(f'{AUS}/pano.exr');i_.scale(3072,1536);sc.render.image_settings.file_format='HDR';sc.render.image_settings.color_mode='RGB';i_.filepath_raw=f'{AUS}/klein.hdr';i_.file_format='HDR';i_.save();print('BILD pano',round(time.time()-t0,1),flush=True);sys.exit()
Q_=os.environ['SZ1'];BLT=bool(os.environ.get('BLATT'))
if BLT:
    from bpy_extras.object_utils import world_to_camera_view as wcv;import json;bpy.context.view_layer.update();W1.rad_waehlen([(n.matrix_world.translation.copy(),n.parent.rotation_euler[2],p) for n,p in WN])
for f in (range(*map(int,Q_.split(':'))) if ':' in Q_ else map(int,Q_.split(','))):
    t=f/FPS;zi=f'{AUS}/{f:04d}.png';sc.cycles.seed=f
    if (not SCH and not BLT and W1.anteil(t)<=0 and not LIN) or os.path.exists(zi):continue
    if SCH:DI(t)
    for o in be:o.animation_data_clear()
    for q in(-1,1,0):
        d=pose(t+q/FPS)
        for o in be:
            for p in('location','rotation_euler'):o.keyframe_insert(p,frame=10+q)
    for i,cu in enumerate(CU):cu.bevel_depth=max((.22 if i in(0,3) else .10)*(.8+.25*max(0,W1.puls(t)-.55)),min(8.,d*.0035))
    hz=.46+.54*W1.ss(400,1500,d)
    for o in KU+[ZO]:o.scale.z=hz
    pu=W1.puls(t);nz_=1-W1.ss(300,1100,d);mx.inputs[0].default_value=.085*(1-nz_)+nz_*(.006+.040*max(0,pu-.55));e_.inputs[1].default_value=.6+.3*pu;b.inputs['Emission Strength'].default_value=.40+.75*pu
    if WN and not BLT:wka.drehen(WN,t)
    if BLT:
        for q in(-1,1,0):
            wka.drehen(WN,W1.radzeit(t+q/FPS));[n.keyframe_insert('rotation_euler',frame=10+q) for n,_ in WN]
    cam.dof.use_dof=d<50 and SCH!='e';cam.clip_start=.05 if d<300 else 1.
    if LIN:cam.clip_start=.002;cam.dof.focus_distance=max(.02,d if d<1.2 else 1.7);cam.dof.aperture_fstop=16 if d>.3 else 16+(.3-d)*120
    if BLT:cam.dof.use_dof=False;cam.clip_start=.05;sc.frame_set(10);bpy.context.view_layer.update();json.dump([tuple(wcv(sc,CO,q_)) for q_ in W1.blattachse(t)],open(f'{AUS}/{f:04d}.json','w'))
    sc.frame_set(10);r.filepath=f'/tmp/{W1.SZ}_{os.getpid()}.png';t0=time.time();bpy.ops.render.render(write_still=True);shutil.copyfile(r.filepath,zi+'.t');os.replace(zi+'.t',zi);print('BILD',f,round(time.time()-t0,1),flush=True)
