# python berge.py ORDNER BREITE SAMPLES AUS  "px,py,pz(ueber See)" "zx,zy,zz" brennweite
import bpy,sys,os,math,numpy as np,glob,time
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
ORT,BR,SPP,AUS=a[0],int(a[1]),int(a[2]),a[3];P=Vector(eval(a[4]));Z=Vector(eval(a[5]));F=float(a[6])
D=bpy.data;bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
E0,N0,LV=2622000,1149900,1578.
def dunst(mt,L=21000.):
    "Luftperspektive: Ferne mischt sich mit Himmelslicht"
    t=mt.node_tree;o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output);src=o.inputs[0].links[0].from_socket;cd=t.nodes.new('ShaderNodeCameraData');m=t.nodes.new('ShaderNodeMath');m.operation='DIVIDE';m.inputs[1].default_value=-L;t.links.new(cd.outputs['View Distance'],m.inputs[0]);e=t.nodes.new('ShaderNodeMath');e.operation='EXPONENT';t.links.new(m.outputs[0],e.inputs[0]);k=t.nodes.new('ShaderNodeMath');k.operation='SUBTRACT';k.inputs[0].default_value=1;t.links.new(e.outputs[0],k.inputs[1])
    lp=t.nodes.new('ShaderNodeLightPath');q=t.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';t.links.new(k.outputs[0],q.inputs[0]);t.links.new(lp.outputs['Is Camera Ray'],q.inputs[1]);em=t.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.42,.60,.86,1);em.inputs[1].default_value=.85;x=t.nodes.new('ShaderNodeMixShader');t.links.new(q.outputs[0],x.inputs[0]);t.links.new(src,x.inputs[1]);t.links.new(em.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0])
def netz(n,X,Y,H,img):
    r,c=H.shape;v=np.empty((r*c,3),'f4');v[:,0]=X.ravel();v[:,1]=Y.ravel();v[:,2]=H.ravel();i=np.arange(r*c).reshape(r,c);q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    me=D.meshes.new(n);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(q.size);me.loops.foreach_set('vertex_index',q.ravel().astype('i4'));me.polygons.add(len(q));me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype='i4'))
    me.update();me.polygons.foreach_set('use_smooth',np.ones(len(q),bool));uv=me.uv_layers.new();u=np.tile(np.linspace(0,1,c),(r,1));w=np.tile(np.linspace(1,0,r)[:,None],(1,c));uv.data.foreach_set('uv',np.stack([u.ravel()[q.ravel()],w.ravel()[q.ravel()]],-1).ravel().astype('f4'))
    o=D.objects.new(n,me);bpy.context.collection.objects.link(o);m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.92;b.inputs['Specular IOR Level'].default_value=.15
    x=t.nodes.new('ShaderNodeTexImage');x.image=D.images.load(os.path.abspath(img));x.extension='EXTEND';h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=1.10;h.inputs['Value'].default_value=.80;t.links.new(x.outputs[0],h.inputs['Color']);t.links.new(h.outputs[0],b.inputs['Base Color'])
    nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=.9;nz.inputs['Detail'].default_value=6;g=t.nodes.new('ShaderNodeNewGeometry');t.links.new(g.outputs['Position'],nz.inputs['Vector']);bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.5;bu.inputs['Distance'].default_value=.6;t.links.new(nz.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal']);dunst(m);me.materials.append(m);return o
def klein(e,n,g):
    p=f'{ORT}/ortho_{e}-{n}.jpg';from PIL import Image
    im=Image.open(p)
    if im.width<=g:return p
    q=f'{ORT}/k{g}_{e}-{n}.jpg'
    if not os.path.exists(q):im.resize((g,g),Image.LANCZOS).save(q,quality=93)
    return q
# Grosses Raster aus Kacheln zusammensetzen, damit keine Naehte entstehen
ks=[tuple(map(int,os.path.basename(f)[4:-4].split('-'))) for f in glob.glob(f'{ORT}/dem_*.npy')];e0=min(k[0] for k in ks);n1=max(k[1] for k in ks)+1;ne=max(k[0] for k in ks)-e0+1;nn=n1-min(k[1] for k in ks)
BW=float(os.environ.get('BW','1000'));BA=[]
from scipy.ndimage import maximum_filter,gaussian_filter
G=np.full((nn*500+1,ne*500+1),np.nan,'f4')
for e,n in ks:
    s=f'{ORT}/dsm_{e}-{n}.npy';h=np.load(f'{ORT}/dem_{e}-{n}.npy')
    if os.path.exists(s):
            q=np.load(s);q=np.maximum(np.maximum(q[::2,::2],q[1::2,1::2]),h);kr=np.clip(q-h,0,45);X_=(np.arange(500)*2+1)+e*1000-E0;Y_=(1000-np.arange(500)*2-1)+n*1000-N0;XX,YY=np.meshgrid(X_,Y_);dd=np.hypot(XX-P.x,YY-P.y);kr_=gaussian_filter(kr,.8);mx=(kr_==maximum_filter(kr_,size=3))&(kr>3.5)&(dd<BW)&(kr<42)
            img=np.asarray(__import__('PIL.Image',fromlist=['x']).open(f'{ORT}/ortho_{e}-{n}.jpg').resize((500,500))).astype('f4');gr_=(img[...,1]>=img[...,2]*1.0)&(img.mean(-1)<135);mx&=gr_
            for i_,j_ in zip(*np.nonzero(mx)):BA.append((X_[j_],Y_[i_],h[i_,j_]-LV,kr[i_,j_]))
            f_=np.clip((dd-BW*.93)/(BW*.07),0,1);h=h+np.where(q-h<45,q-h,0)*f_
    G[(n1-1-n)*500:(n1-n)*500,(e-e0)*500:(e-e0+1)*500]=h
G[-1]=G[-2];G[:,-1]=G[:,-2];G[~(G>100)]=np.nanmin(np.where(G>100,G,np.nan))
SEE=None
for e,n in ks:
    nah=os.path.exists(f'{ORT}/dsm_{e}-{n}.npy');mi=Vector((e*1000+500-E0-P.x,n*1000+500-N0-P.y,0));ab=mi.length;bl0=(Z-P);bl0.z=0;hin=mi.dot(bl0.normalized())<-900;st=25 if hin else 1 if nah and ab<1500 else 2 if ab<3000 else 5;r=slice((n1-1-n)*500,(n1-n)*500+1,st);c=slice((e-e0)*500,(e-e0+1)*500+1,st);H=G[r,c]-LV;k=H.shape[0];X,Y=np.meshgrid(np.linspace(0,1000,k)+e*1000-E0,np.linspace(1000,0,k)+n*1000-N0);netz(f't{e}-{n}',X,Y,H,klein(e,n,512 if hin else 4096 if ab<1300 else 2048 if ab<2600 else 1024))
# Wasser
nah=[k for k in ks if os.path.exists(f'{ORT}/dsm_{k[0]}-{k[1]}.npy')];r=G[(n1-1151)*500:(n1-1148)*500,(2620-e0)*500:(2624-e0)*500];hi,be=np.histogram(r,bins=np.arange(1500,1700,.25));pk=be[hi.argmax()];mk=abs(r-pk-.12)<.6;yy,xx=np.nonzero(mk);print('See',pk,'E',2620000+xx.min()*2,2620000+xx.max()*2,'N',1151000-yy.max()*2,1151000-yy.min()*2,mk.sum()*4/1e4,'ha')
lz=float(pk)+.55-LV;x0,x1,y0,y1=[v for v in(2620000+np.percentile(xx,.5)*2-E0-60,2620000+np.percentile(xx,99.5)*2-E0+60,1151000-np.percentile(yy,99.5)*2-N0-60,1151000-np.percentile(yy,.5)*2-N0+60)]
me=D.meshes.new('w');me.from_pydata([(x0,y0,lz),(x1,y0,lz),(x1,y1,lz),(x0,y1,lz)],[],[(0,1,2,3)]);o=D.objects.new('w',me);bpy.context.collection.objects.link(o);m=D.materials.new('w');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.010,.115,.135,1);b.inputs['Roughness'].default_value=.06;b.inputs['IOR'].default_value=1.33
g=t.nodes.new('ShaderNodeNewGeometry');last=None
for sca,st,di in((.22,.35,.22),(.045,.30,.7)):
    nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=sca;nz.inputs['Detail'].default_value=5;t.links.new(g.outputs['Position'],nz.inputs['Vector']);bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=st;bu.inputs['Distance'].default_value=di;t.links.new(nz.outputs[0],bu.inputs['Height'])
    if last:t.links.new(last.outputs[0],bu.inputs['Normal'])
    last=bu
t.links.new(last.outputs[0],b.inputs['Normal']);dunst(m);me.materials.append(m)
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
for x_,y_,z_,k_ in BA:
    d_=Vector((x_-P.x,y_-P.y,0));
    if d_.length>30 and d_.normalized().dot(blick)<float(os.environ.get('SICHT','.55')):continue
    o,hz=(KL if k_<9 else TR)[int(rg.integers(3))];q=D.objects.new('b',o);s_=k_/hz;q.scale=(s_*rg.uniform(.9,1.2),s_*rg.uniform(.9,1.2),s_*rg.uniform(1.,1.12));q.location=(x_+rg.uniform(-.8,.8),y_+rg.uniform(-.8,.8),z_-.3);q.rotation_euler=(rg.normal(0,.02),rg.normal(0,.02),rg.uniform(0,6.28));CB.objects.link(q);nb+=1
print('Baeume',len(BA),nb)
# Himmel, Sonne
w=D.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;x=t.nodes.new('ShaderNodeTexEnvironment');x.image=D.images.load('/home/claude/ph/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky.hdr');mp=t.nodes.new('ShaderNodeMapping');tc=t.nodes.new('ShaderNodeTexCoord');mp.inputs['Rotation'].default_value[2]=math.radians(float(os.environ.get('HR','150')));t.links.new(tc.outputs['Generated'],mp.inputs[0]);t.links.new(mp.outputs[0],x.inputs[0]);t.links.new(x.outputs[0],t.nodes['Background'].inputs[0]);t.nodes['Background'].inputs[1].default_value=.75
l=D.lights.new('s','SUN');l.energy=4.2;l.angle=.009;l.color=(1,.93,.82);o=D.objects.new('s',l);bpy.context.collection.objects.link(o);az=math.radians(float(os.environ.get('AZ','215')));el=math.radians(float(os.environ.get('EL','38')));o.rotation_euler=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler()
# Drohne
v0=set(D.objects);bpy.ops.import_scene.gltf(filepath='/home/claude/hoverpoint-social/werkstatt/kino3d/drohne-modell/hoverpoint-drohne.glb');neu=[o for o in D.objects if o not in v0];bpy.context.view_layer.update()
pt=[o.matrix_world@Vector(c) for o in neu if o.type=='MESH' for c in o.bound_box];gr=max(max(p[i] for p in pt)-min(p[i] for p in pt) for i in range(2));g=D.objects.new('drohne',None);bpy.context.collection.objects.link(g)
for o in neu:
    if o.parent is None:o.parent=g
g.scale=(.36/gr,)*3;v=(Z-P).normalized();DR=Vector(eval(a[7])) if len(a)>7 else P+v*1.5+Vector((-.12,0,-.13));g.location=DR;g.rotation_euler=(math.radians(-7),math.radians(3),-math.atan2(v.x,v.y)+math.radians(float(os.environ.get('DG','14'))))
cam=D.cameras.new('c');CO=D.objects.new('c',cam);bpy.context.collection.objects.link(CO);sc.camera=CO;CO.location=P;CO.rotation_euler=(Z-P).to_track_quat('-Z','Y').to_euler();cam.lens=F;cam.clip_start=.05;cam.clip_end=20000;cam.dof.use_dof=True;cam.dof.focus_distance=(DR-P).length;cam.dof.aperture_fstop=float(os.environ.get('BL','16'))
r=sc.render;r.engine='CYCLES';c=sc.cycles;c.samples=SPP;c.use_denoising=True;c.max_bounces=4;r.resolution_x=BR;r.resolution_y=round(BR/2.39/2)*2;r.use_persistent_data=False;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=float(os.environ.get('EX','0'))
vl=bpy.context.view_layer;w.mist_settings.start=300;w.mist_settings.depth=9000;w.mist_settings.falloff='LINEAR'
r.image_settings.file_format='PNG';t0=time.time();r.filepath=os.path.abspath(AUS);bpy.ops.render.render(write_still=True);print('BILD',round(time.time()-t0,1),'s')
