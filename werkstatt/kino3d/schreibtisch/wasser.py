# Unter Wasser: python wasser.py BREITE STRAHLEN ORDNER bilder ; 28 Bilder bei 24/s. Eintauchen, Blasen, Drehung nach oben, Auftauchen
import bpy,sys,os,math,time,shutil,numpy as np
from mathutils import Vector
BR,SPP,OUT,W=int(sys.argv[1]),int(sys.argv[2]),os.path.abspath(sys.argv[3]),sys.argv[4];bl=list(range(*map(int,W.split(':')))) if ':' in W else[int(x) for x in W.split(',')];bl=[f for f in bl if not os.path.exists(f'{OUT}/{f:04d}.png')]
if not bl:sys.exit()
os.makedirs(OUT,exist_ok=True);FPS=float(os.environ.get('FPS','24'));D=bpy.data;bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def link(o):bpy.context.collection.objects.link(o);return o
DU=28/24
# Wasseroberflaeche von unten: Wellengitter mit echter Brechung, darueber heller Himmel
n=420;R=9.;x=np.linspace(-R,R,n);X,Y=np.meshgrid(x,x);rg=np.random.default_rng(1);Z=np.zeros_like(X)
for i in range(46):a=rg.uniform(0,6.28);k=rg.uniform(1.2,11);Z+=.045/k**1.15*np.sin(k*(X*math.cos(a)+Y*math.sin(a))+rg.uniform(0,6.28))
v=np.stack([X,Y,Z],-1).reshape(-1,3);ix=np.arange(n*n).reshape(n,n);q=np.stack([ix[:-1,:-1],ix[:-1,1:],ix[1:,1:],ix[1:,:-1]],-1).reshape(-1,4);me=D.meshes.new('o');me.from_pydata(v.tolist(),[],q.tolist());[setattr(p,'use_smooth',True) for p in me.polygons];OB=link(D.objects.new('o',me))
def nebel(mt,L_=3.4):      # Wasser schluckt Licht: mit dem Abstand ins Tuerkis
    t=mt.node_tree;N=t.nodes.new;L=t.links.new;o=next(k for k in t.nodes if k.type=='OUTPUT_MATERIAL');s=o.inputs[0].links[0].from_socket;cd=N('ShaderNodeCameraData');m=N('ShaderNodeMath');m.operation='DIVIDE';m.inputs[1].default_value=-L_;L(cd.outputs['View Distance'],m.inputs[0]);e=N('ShaderNodeMath');e.operation='EXPONENT';L(m.outputs[0],e.inputs[0]);k=N('ShaderNodeMath');k.operation='SUBTRACT';k.inputs[0].default_value=1;L(e.outputs[0],k.inputs[1]);lp=N('ShaderNodeLightPath');f=N('ShaderNodeMath');f.operation='MULTIPLY';L(k.outputs[0],f.inputs[0]);L(lp.outputs['Is Camera Ray'],f.inputs[1]);em=N('ShaderNodeEmission');g=N('ShaderNodeNewGeometry');sp=N('ShaderNodeSeparateXYZ');L(g.outputs['Incoming'],sp.inputs[0]);cr=N('ShaderNodeValToRGB');mr=N('ShaderNodeMapRange');mr.inputs[1].default_value=1;mr.inputs[2].default_value=-1;L(sp.outputs[2],mr.inputs[0]);L(mr.outputs[0],cr.inputs[0]);el=cr.color_ramp.elements;el[0].position=.1;el[0].color=(.000,.018,.030,1);el[1].position=.95;el[1].color=(.10,.62,.66,1);z=el.new(.52);z.color=(.006,.155,.185,1);L(cr.outputs[0],em.inputs[0]);mx=N('ShaderNodeMixShader');L(f.outputs[0],mx.inputs[0]);L(s,mx.inputs[1]);L(em.outputs[0],mx.inputs[2]);L(mx.outputs[0],o.inputs[0])
m=D.materials.new('o');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new;gl=N('ShaderNodeBsdfGlass');gl.inputs['IOR'].default_value=1.33;gl.inputs['Roughness'].default_value=0;L(gl.outputs[0],N('ShaderNodeOutputMaterial').inputs[0]);nebel(m,6.);me.materials.append(m)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=40);o=bpy.context.object;m=D.materials.new('t');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(0,.02,.03,1);nebel(m);o.data.materials.append(m)      # Tiefe ringsum
for v_ in o.data.vertices:
    if v_.co.z>-.01:v_.co.z=-.01
wo=D.worlds.new('w');sc.world=wo;wo.use_nodes=True;t=wo.node_tree;e=t.nodes.new('ShaderNodeTexEnvironment');e.image=D.images.load('/home/claude/ph/kloofendal_48d_partly_cloudy_puresky/kloofendal_48d_partly_cloudy_puresky.hdr');t.links.new(e.outputs[0],t.nodes['Background'].inputs[0]);t.nodes['Background'].inputs[1].default_value=1.3
# Lichtbahnen
m=D.materials.new('s');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new;tc=N('ShaderNodeTexCoord');sp=N('ShaderNodeSeparateXYZ');L(tc.outputs['UV'],sp.inputs[0])
def ma(op,*w):
    o=N('ShaderNodeMath');o.operation=op
    for j,a in enumerate(w):(L(a,o.inputs[j]) if hasattr(a,'node') else setattr(o.inputs[j],'default_value',a))
    return o.outputs[0]
al=ma('MULTIPLY',ma('POWER',ma('SINE',ma('MULTIPLY',sp.outputs[0],math.pi)),2.5),ma('MULTIPLY',ma('POWER',sp.outputs[1],1.6),.10));mx=N('ShaderNodeMixShader');L(al,mx.inputs[0]);L(N('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]);em=N('ShaderNodeEmission');em.inputs[0].default_value=(.45,.95,.95,1);em.inputs[1].default_value=1.1;L(em.outputs[0],mx.inputs[2]);L(mx.outputs[0],N('ShaderNodeOutputMaterial').inputs[0]);ST=[]
for i in range(26):
    bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.data.materials.append(m);a=rg.uniform(-1.3,1.3);r=rg.uniform(1.6,6.);p=Vector((math.sin(a)*r,math.cos(a)*r,0));d=Vector((-.28,.10,-1)).normalized();le=rg.uniform(3,6);w=rg.uniform(.10,.45);qx=Vector((math.cos(a),-math.sin(a),0))
    for v_,(u_,h_) in zip(o.data.vertices,((-.5,1),(.5,1),(-.5,0),(.5,0))):v_.co=p+qx*(u_*w*(1+.5*h_))+d*(le*h_)
    uv=o.data.uv_layers[0].data
    for l_ in o.data.loops:uv[l_.index].uv=((0,0),(1,0),(0,1),(1,1))[l_.vertex_index]
    ST.append(o)
# Blasen
m=D.materials.new('b');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new;lw=N('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;rd=ma('ADD',ma('POWER',lw.outputs['Facing'],2.6),.05);e2=N('ShaderNodeEmission');e2.inputs[0].default_value=(.62,.97,1,1);e2.inputs[1].default_value=.95;m1=N('ShaderNodeMixShader');L(rd,m1.inputs[0]);L(N('ShaderNodeBsdfTransparent').outputs[0],m1.inputs[1]);L(e2.outputs[0],m1.inputs[2]);g2=N('ShaderNodeBsdfGlossy');g2.inputs['Roughness'].default_value=.02;m2=N('ShaderNodeMixShader');m2.inputs[0].default_value=.14;L(m1.outputs[0],m2.inputs[1]);L(g2.outputs[0],m2.inputs[2]);L(m2.outputs[0],N('ShaderNodeOutputMaterial').inputs[0]);nebel(m,6.);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1);o=bpy.context.object;BM=o.data;BM.materials.append(m);[setattr(p,'use_smooth',True) for p in BM.polygons];o.hide_render=True;BB=[]
for i in range(1500):
    o=link(D.objects.new('b',BM));r=abs(rg.normal(0,.55))+.05;a=rg.uniform(0,6.28);s=.0035*math.exp(rg.normal(0,.75));BB.append((o,Vector((r*math.cos(a),r*math.sin(a)+.35,-rg.uniform(.05,1.75))),min(s,.028),rg.uniform(0,6.28),rg.uniform(.25,.7),rg.uniform(.7,1.)))
cam=D.cameras.new('c');CO=link(D.objects.new('c',cam));sc.camera=CO;cam.lens=21;cam.clip_start=.01;cam.dof.use_dof=True;cam.dof.focus_distance=.9;cam.dof.aperture_fstop=9
def pose(t):
    g=t/DU;h=-.12-1.35*ss(-.35,.42,g)*1.0+1.44*ss(.40,1.06,g);p=Vector((.05*math.sin(4*g),.25*g,h));nei=math.radians(-78+118*ss(.02,.62,g)-32*ss(.66,1.,g));f=Vector((.05,math.cos(nei),math.sin(nei)));CO.location=p;CO.rotation_euler=f.to_track_quat('-Z','Y').to_euler();CO.rotation_euler.rotate_axis('Z',.18*math.sin(math.pi*ss(0,.9,g)))
r=sc.render;r.engine='CYCLES';import karte;karte.an(sc);c=sc.cycles;c.samples=SPP;c.use_denoising=True;c.max_bounces=12;c.transmission_bounces=10;c.transparent_max_bounces=30;c.sample_clamp_indirect=5;r.resolution_x=BR;r.resolution_y=round(BR/2.39/2)*2;r.use_persistent_data=True;r.use_motion_blur=True;r.motion_blur_shutter=.5;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.5;r.image_settings.file_format='PNG'
for f in bl:
    t=f/FPS;c.seed=f
    for q_ in(-1,1,0):
        u=max(0,t+q_/FPS);pose(u);CO.keyframe_insert('location',frame=10+q_);CO.keyframe_insert('rotation_euler',frame=10+q_)
        for o,p,s,a,v_,e_ in BB:o.location=p+Vector((.02*math.sin(7*u+a),.02*math.cos(6*u+a),v_*u*1.1+(-.9*math.exp(-3.5*u)+.9)*-.25));o.keyframe_insert('location',frame=10+q_)
    for o,p,s,a,v_,e_ in BB:k=s*(1+.1*math.sin(20*t+a));o.scale=(k,k,k*e_);o.hide_render=o.location.z>-.02 or (o.location-CO.location).length<.06
    sc.frame_set(10);r.filepath=f'/tmp/wa_{os.getpid()}.png';t0=time.time();bpy.ops.render.render(write_still=True);zi=f'{OUT}/{f:04d}.png';shutil.copyfile(r.filepath,zi+'.t');os.replace(zi+'.t',zi);print('BILD',f,round(time.time()-t0,1),flush=True)
