import bpy,sys,math,numpy as np,random
from mathutils import Vector
K=sys.argv[1];q=float(sys.argv[2]);spp=int(sys.argv[3]);out=sys.argv[4]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;W,H=1.08,1.35
def mat(name,img=None,col=(1,1,1),rough=.4,spec=.4,alpha=False,coat=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Coat Weight'].default_value=coat
    if img:
        i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load('/home/claude/tv/d/'+img);i.interpolation='Cubic';i.extension='EXTEND'
        t.links.new(i.outputs['Color'],b.inputs['Base Color'])
        if alpha:t.links.new(i.outputs['Alpha'],b.inputs['Alpha'])
        # feine Papierstruktur
        no=t.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=260;bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.035;bu.inputs['Distance'].default_value=.002
        t.links.new(no.outputs['Fac'],bu.inputs['Height']);t.links.new(bu.outputs['Normal'],b.inputs['Normal'])
    return m
def netz(name,fx,m,nx=160,ny=200,solid=0):
    v=[];uv=[];fa=[]
    for j in range(ny+1):
        for i in range(nx+1):
            u,w=i/nx,j/ny;v.append(fx(u,w));uv.append((u,w))
    for j in range(ny):
        for i in range(nx):
            a=j*(nx+1)+i;fa.append((a,a+1,a+nx+2,a+nx+1))
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],fa);l=me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth=True
        for li,vi in zip(p.loop_indices,p.vertices): l.data[li].uv=uv[vi]
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);me.materials.append(m)
    return o
PAP=mat('pap',col=(.86,.84,.79),rough=.7)
def z0(x): return .062*(1-math.exp(-x/.05))*(1-.62*(x/W)**1.3)+.004
def seite(rechts,m,dz=0,extra=None,rand=0,name='s'):
    def f(u,w):
        x=u*(W+rand) if rechts else (u-1)*(W+rand)
        z=z0(min(abs(x),W))+dz+.006*math.sin(3*w+1.2*u)*u*(1 if rechts else 1)
        if extra:z+=extra(u,w)
        return (x,(w-.5)*H,z)
    return netz(name,f,m)
# Tisch: Nussholz
tm=mat('holz',rough=.42,spec=.45);t=tm.node_tree;b=t.nodes['Principled BSDF']
co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(9,.9,1);mp.inputs['Rotation'].default_value=(0,0,.12)
n1=t.nodes.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=3;n1.inputs['Detail'].default_value=9;n1.inputs['Distortion'].default_value=1.1
cr=t.nodes.new('ShaderNodeValToRGB');e=cr.color_ramp.elements;e[0].position=.3;e[0].color=(.045,.018,.008,1);e[1].position=.72;e[1].color=(.26,.12,.052,1)
t.links.new(co.outputs['Object'],mp.inputs['Vector']);t.links.new(mp.outputs['Vector'],n1.inputs['Vector']);t.links.new(n1.outputs['Fac'],cr.inputs['Fac']);t.links.new(cr.outputs['Color'],b.inputs['Base Color'])
bu=t.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.12;bu.inputs['Distance'].default_value=.01;t.links.new(n1.outputs['Fac'],bu.inputs['Height']);t.links.new(bu.outputs['Normal'],b.inputs['Normal'])
bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,-.034));bpy.context.object.data.materials.append(tm)
def box(loc,dim,m,bev=.01,rot=0,par=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=(0,0,rot));o=bpy.context.object;o.scale=dim;bpy.ops.object.transform_apply(location=False,rotation=False)
    mo=o.modifiers.new('b','BEVEL');mo.width=bev;mo.segments=5;o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    if par:o.parent=par
    return o
if K=='1':
    e=bpy.data.objects.new('heft',None);sc.collection.objects.link(e)
    def deck(dz,ecke):
        def f(u,w):
            s=max(0,(u-.62)/.38)*max(0,(.30-w)/.30)
            return ((u-.5)*W,(w-.5)*H,dz+.012*(1-math.exp(-u/.03))+ecke*(s**1.4)+.004*math.sin(5*w+2*u))
        return f
    for k in range(7):
        o=netz('blatt',deck(-.026+k*.0036,.012*k/7),PAP,60,70);o.parent=e;o.location.x=.0015*(k%3)
    o=netz('titel',deck(.001,.085),mat('t','d1.png',rough=.27,spec=.5,coat=.25));o.parent=e
    # Heftklammern am Ruecken
    e.rotation_euler=(0,0,math.radians(2.6));e.location=(-.012,.0,0)
    # Fernbedienung
    sw=mat('sw',col=(.018,.019,.022),rough=.32,spec=.5);gr=mat('gr',col=(.09,.095,.1),rough=.5);ro=mat('ro',col=(.7,.01,.02),rough=.35);ge=mat('ge',col=(.9,.6,.0),rough=.35);bl=mat('bl',col=(.01,.12,.6),rough=.35);gn=mat('gn',col=(.01,.35,.08),rough=.35)
    r=bpy.data.objects.new('fb',None);sc.collection.objects.link(r)
    box((0,0,.012),(.17,.66,.05),sw,.022,par=r)
    for i in range(3):
        for j in range(5): box(((i-1)*.045,.10-j*.052,.040),(.03,.026,.012),gr,.005,par=r)
    for i,m in enumerate([ro,gn,ge,bl]): box((-.055+i*.0367,-.2,.040),(.024,.014,.012),m,.004,par=r)
    box((-.045,.255,.040),(.03,.03,.012),ro,.008,par=r)
    r.location=(.625,-.47,0);r.rotation_euler=(0,0,math.radians(-9))
    # Popcorn
    wt=bpy.data.textures.new('w','CLOUDS');wt.noise_scale=.011;pc=mat('pc',col=(.93,.78,.47),rough=.75);random.seed(4)
    for cx,cy in [(-.575,.62),(-.53,.735),(-.60,-.30),(-.585,-.64),(-.49,-.715),(.585,.64),(.60,.25),(.12,.728)]:
        for _ in range(7):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=random.uniform(.011,.019),location=(cx+random.uniform(-.019,.019),cy+random.uniform(-.017,.017),-.018+random.uniform(0,.018)))
            o=bpy.context.object;o.data.materials.append(pc);bpy.ops.object.shade_smooth();dm=o.modifiers.new('d','DISPLACE');dm.texture=wt;dm.texture_coords='GLOBAL';dm.strength=.016;dm.mid_level=.4;o.scale=(1,random.uniform(.7,1.2),random.uniform(.7,1.1))
    cx,cy,ortho=.022,0,1.235
else:
    L,R={'2':('d2.png','d3p.png'),'3':('d2.png','d3loch.png'),'4':('d4.png','d5.png'),'5':('d4.png','d5.png')}[K]
    for k in range(4):
        seite(True,PAP,-.004-.006*k,rand=.004+.004*k);seite(False,PAP,-.004-.006*k,rand=.004+.004*k)
    seite(False,mat('l',L,rough=.36,spec=.42))
    if 'loch' in R:
        d=np.load('/home/claude/tv/d/dist.npy');h,wd=d.shape;rng=np.random.default_rng(3);ph=rng.uniform(0,6.3,6)
        def ex(u,w):
            dd=d[min(h-1,int((1-w)*(h-1))),min(wd-1,int(u*(wd-1)))]*4/2160*W
            th=math.atan2(w-.47,u-.5);s=sum(math.sin(k*th+ph[k-2])/k**.5 for k in range(2,8))
            return .006+(.030+.020*s if s>-1 else .01)*math.exp(-dd/.045)
        seite(True,mat('unter','d3u.png',rough=.3,spec=.45),-.002)
        netzo=seite(True,mat('r',R,rough=.4,spec=.4,alpha=True),.002,ex)
        fm=mat('front','d3f.png',rough=.4,spec=.3,alpha=True)
        def fr(u,w): return (u*W,(w-.5)*H,z0(u*W)+(.075 if w<.5 else .068))
        if K=='3':netz('front',fr,fm,40,50)
    else: seite(True,mat('r',R,rough=.36,spec=.42))
    s=1 if K in'35' else -1
    cx,cy,ortho=s*(W/2+.004),0,1.4425
def licht(loc,ziel,size,en,col):
    l=bpy.data.lights.new('l','AREA');l.size=size;l.energy=en;l.color=col;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(ziel)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
licht((cx-2.3,cy+1.5,1.9),(cx,cy,0),0.8,88,(1,.89,.74))
licht((cx+2.0,cy-1.2,2.6),(cx,cy,0),2.5,24,(.80,.89,1))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.97,.93,1);w.node_tree.nodes['Background'].inputs[1].default_value=.36
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co
dist=5.0;ti=math.radians(7 if K=='1' else 4)
c.sensor_fit='VERTICAL';hh=ortho*1.25 if K=='1' else ortho
c.angle=2*math.atan(hh/2/dist)
co.location=(cx,cy-dist*math.sin(ti),dist*math.cos(ti));co.rotation_euler=(ti,0,0)
sc.render.engine='CYCLES';sc.cycles.samples=spp;sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.03;sc.cycles.transparent_max_bounces=12;sc.cycles.max_bounces=3
sc.render.resolution_x=1080;sc.render.resolution_y=1350;sc.render.resolution_percentage=int(q*100)
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=float(sys.argv[5]) if len(sys.argv)>5 else 0
sc.render.image_settings.file_format='PNG';sc.render.filepath=out
bpy.ops.render.render(write_still=True)
