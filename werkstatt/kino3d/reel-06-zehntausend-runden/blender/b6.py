# Reel 6 "Zehntausend Runden" in Blender/Cycles. Masse in Metern, Drohne 35 cm. python3 b6.py EINSTELLUNGEN   W Breite, SP Strahlen, GPU=1
import bpy,math,os,sys,time,numpy as np
from mathutils import Vector,Matrix,Euler
PH='/home/claude/ph/';HI='/home/claude/runden/';W=int(os.environ.get('W',1080));SP=int(os.environ.get('SP',256));K=.5;FPS=24
AUS=os.environ.get('AUS','/tmp/b6');os.makedirs(AUS,exist_ok=True)
def nodes(m):
    if not m.node_tree:m.use_nodes=True
    return m.node_tree
def mat(n,c=(.5,.5,.5),r=.5,me=0,**k):
    m=bpy.data.materials.new(n);p=pr(m) if nodes(m) else 0;p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=me
    for a,v in k.items():p.inputs[a.replace('_',' ')].default_value=v
    return m
def pr(m):return next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
def N(m,t,**k):
    n=nodes(m).nodes.new(t)
    for a,v in k.items():
        if hasattr(n,a) and a not in n.inputs:setattr(n,a,v)
        else:n.inputs[a.replace('_',' ')].default_value=v
    return n
def L(m,a,b):nodes(m).links.new(a,b)
def math_(m,op,a,b=None,c=None):
    n=N(m,'ShaderNodeMath');n.operation=op
    for i,x in enumerate((a,b,c)):
        if x is None:continue
        if isinstance(x,(int,float)):n.inputs[i].default_value=x
        else:L(m,x,n.inputs[i])
    return n.outputs[0]
def rng(m,v,a,b,c,d):n=N(m,'ShaderNodeMapRange');[n.inputs[i+1].__setattr__('default_value',x) for i,x in enumerate((a,b,c,d))];L(m,v,n.inputs[0]);return n.outputs[0]
def mixf(m,f,a,b,typ='MIX'):
    x=N(m,'ShaderNodeMix');x.data_type='RGBA';x.blend_type=typ
    for i,q in((0,f),(6,a),(7,b)):
        if isinstance(q,(int,float)):x.inputs[i].default_value=q
        elif isinstance(q,tuple):x.inputs[i].default_value=(*q,1)[:4]
        else:L(m,q,x.inputs[i])
    return x.outputs[2]
def bild(m,f,vec=None,farbe=False):
    i=N(m,'ShaderNodeTexImage');i.image=bpy.data.images.load(f,check_existing=True);i.image.colorspace_settings.name='sRGB' if farbe else 'Non-Color'
    if vec:L(m,vec,i.inputs['Vector'])
    return i.outputs[0]
def karte():
    s=bpy.context.scene;s.cycles.device='CPU'
    if os.environ.get('GPU')!='1':return
    p=bpy.context.preferences.addons['cycles'].preferences
    for t in('OPTIX','CUDA'):
        try:p.compute_device_type=t;p.get_devices()
        except Exception:continue
        d=[x for x in p.devices if x.type==t]
        if d:
            for x in p.devices:x.use=x.type==t
            s.cycles.device='GPU';print('KARTE',t,[x.name for x in d],flush=True);return
    print('KEINE GRAFIKKARTE',flush=True);sys.exit(9)
def start(hdri,dreh,hell,saett=1,tint=(1,1,1)):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';karte();c=s.cycles;c.samples=SP;c.use_adaptive_sampling=True;c.adaptive_threshold=.012;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=8;c.volume_bounces=0;c.sample_clamp_indirect=6;c.caustics_reflective=c.caustics_refractive=False
    s.render.resolution_x=W;s.render.resolution_y=W*16//9;s.render.resolution_percentage=100;s.render.use_persistent_data=True;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.5;s.render.fps=FPS;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.file_format='PNG'
    w=bpy.data.worlds.new('w');s.world=w;nodes(w);t=w.node_tree;bg=next(x for x in t.nodes if x.type=='BACKGROUND');e=N(w,'ShaderNodeTexEnvironment');e.image=bpy.data.images.load(f'{PH}{hdri}/{hdri}.hdr');co=N(w,'ShaderNodeTexCoord');mp=N(w,'ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,math.radians(dreh));L(w,co.outputs['Generated'],mp.inputs[0]);L(w,mp.outputs[0],e.inputs[0]);h=N(w,'ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=saett;L(w,e.outputs[0],h.inputs['Color']);L(w,mixf(w,1.0,h.outputs[0],tint,'MULTIPLY'),bg.inputs[0]);bg.inputs[1].default_value=hell
    cd=bpy.data.cameras.new('k');cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.clip_start=.002;cd.dof.use_dof=True;cd.dof.aperture_blades=9;cd.dof.aperture_rotation=.3;o=bpy.data.objects.new('k',cd);bpy.context.collection.objects.link(o);s.camera=o;return s
def kamera(p,z,lens,blende,fokus,roll=0):
    o=bpy.context.scene.camera;p,z,fokus=map(Vector,(p,z,fokus));v=(z-p).normalized();r=v.cross(Vector((0,0,1))).normalized();u=r.cross(v);q=Matrix((r,u,-v)).transposed()@Matrix.Rotation(roll,3,'Z');o.location=p;o.rotation_euler=q.to_euler();o.data.lens=lens;o.data.dof.aperture_fstop=blende;o.data.dof.focus_distance=(fokus-p).dot(v)
def licht(p,z,watt,gr,farbe,spreiz=math.pi,typ='AREA'):
    l=bpy.data.lights.new('l',typ);l.energy=watt;l.color=farbe
    if typ=='AREA':l.shape='RECTANGLE';l.size,l.size_y=(gr if isinstance(gr,tuple) else (gr,gr));l.spread=spreiz
    else:l.spot_size=spreiz;l.spot_blend=.5;l.shadow_soft_size=gr
    o=bpy.data.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(z)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
# ---------- Material des Blatts: matter Kunststoff mit feinen Kratzern, Staub, hellen Stellen
def blattmat(alt=1):
    m=mat('blatt_'+('alt' if alt else 'neu'),(.022,.024,.027),.42);co=N(m,'ShaderNodeTexCoord');mp=N(m,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(2.5,10,1);mp.inputs['Location'].default_value=(.5,.5,0);L(m,co.outputs['Object'],mp.inputs[0]);p=pr(m)
    korn=N(m,'ShaderNodeTexNoise');korn.inputs['Scale'].default_value=1100;korn.inputs['Detail'].default_value=2;L(m,co.outputs['Object'],korn.inputs['Vector']);b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.00004;b.inputs['Strength'].default_value=.35;L(m,korn.outputs[0],b.inputs['Height'])
    if not alt:L(m,b.outputs[0],p.inputs['Normal']);L(m,rng(m,korn.outputs[0],.3,.7,.34,.44),p.inputs['Roughness']);return m
    s=N(m,'ShaderNodeSeparateColor');L(m,bild(m,HI+'spur.png',mp.outputs[0]),s.inputs[0]);kr,st,wo=s.outputs
    f=mixf(m,math_(m,'MULTIPLY',kr,.34),(.022,.024,.027),(.55,.55,.53));f=mixf(m,math_(m,'MULTIPLY',st,.30),f,(.40,.35,.27));f=mixf(m,rng(m,wo,.45,.85,0,.22),f,(.16,.14,.115));L(m,f,p.inputs['Base Color'])
    L(m,math_(m,'ADD',rng(m,wo,.3,.8,.36,.60),math_(m,'MULTIPLY',kr,.18)),p.inputs['Roughness']);b2=N(m,'ShaderNodeBump');b2.invert=True;b2.inputs['Distance'].default_value=.00009;b2.inputs['Strength'].default_value=.5;L(m,kr,b2.inputs['Height']);L(m,b.outputs[0],b2.inputs['Normal']);L(m,b2.outputs[0],p.inputs['Normal']);return m
def rauschen(m,sc,a,b,d=.00003):
    p=pr(m);co=N(m,'ShaderNodeTexCoord');n=N(m,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=5;L(m,co.outputs['Object'],n.inputs['Vector']);L(m,rng(m,n.outputs[0],.3,.7,a,b),p.inputs['Roughness']);q=N(m,'ShaderNodeTexNoise');q.inputs['Scale'].default_value=1700;L(m,co.outputs['Object'],q.inputs['Vector']);bu=N(m,'ShaderNodeBump');bu.inputs['Distance'].default_value=d;bu.inputs['Strength'].default_value=.3;L(m,q.outputs[0],bu.inputs['Height']);L(m,bu.outputs[0],p.inputs['Normal'])
class Drohne:
    def __init__(s,ort=(0,0,0),dreh=0,alt=(1,1,1,1),led=0):
        vor=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=HI+'hoverpoint-drohne.glb');neu=[o for o in bpy.data.objects if o not in vor];s.w=bpy.data.objects.new('D',None);bpy.context.collection.objects.link(s.w);s.neu=neu
        for o in neu:
            if not o.parent:o.parent=s.w
        s.w.scale=(K,)*3;s.p={}
        for o in neu:
            if o.name.startswith('propeller_'):o.rotation_mode='XYZ';s.p[o.name.split('.')[0][10:]]=o
        A_,B_=blattmat(1),blattmat(0)
        for i,(n,o) in enumerate(sorted(s.p.items(),key=lambda x:x[0]!='vorn_links')):
            for k in o.children:
                for q in k.material_slots:
                    if q.material and q.material.name.split('.')[0]=='schwarz':q.material=A_ if alt[i] else B_
        for m in {q.material for o in neu if o.type=='MESH' for q in o.material_slots if q.material}:
            n=m.name.split('.')[0]
            if n in('graphit','graphit2'):rauschen(m,60,.34,.50)
            if n=='alu' or n=='aludunkel':rauschen(m,90,.22,.38)
            if m.name.startswith('led') and pr(m):pr(m).inputs['Emission Strength'].default_value=led
        bpy.context.view_layer.update();s.unten=min((o.matrix_world@Vector(c)).z for o in neu if o.type=='MESH' for c in o.bound_box);s.w.location=Vector(ort)+Vector((0,0,-s.unten));s.w.rotation_euler=(0,0,dreh);bpy.context.view_layer.update()
        s.h=s.p['vorn_links'].matrix_world.translation.copy()
    def nur(s,o):
        for q in s.neu:
            if q.type=='MESH' and q.parent!=o:q.hide_render=True
    def dreh(s,n,w,v=0):   # Winkel w, Geschwindigkeit v rad je Bild (Bewegungsunschaerfe)
        o=s.p[n]
        for f in(0,1,2):o.rotation_euler=(0,0,w+v*(f-1));o.keyframe_insert('rotation_euler',frame=f)
        lin(o)
def lin(o):
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for b in st.channelbags:
                for c in b.fcurves:
                    for p in c.keyframe_points:p.interpolation='LINEAR'
def bank(sx=1.7,sy=.85,y=.0,mass=1.1):
    m=mat('holz',(.4,.3,.2),.5);co=N(m,'ShaderNodeTexCoord');mp=N(m,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/mass,)*3;mp.inputs['Rotation'].default_value=(0,0,math.pi/2);L(m,co.outputs['Object'],mp.inputs[0]);d=PH+'wood_planks_dirt/';p=pr(m)
    F=lambda k:d+next(x for x in os.listdir(d) if x.startswith(k))
    L(m,mixf(m,1.0,bild(m,F('Diffuse'),mp.outputs[0],True),(.92,.90,.88),'MULTIPLY'),p.inputs['Base Color']);L(m,rng(m,bild(m,F('Rough'),mp.outputs[0]),0,1,.12,.92),p.inputs['Roughness']);n=N(m,'ShaderNodeNormalMap');n.inputs['Strength'].default_value=.9;L(m,bild(m,F('nor_gl'),mp.outputs[0]),n.inputs['Color']);L(m,n.outputs[0],p.inputs['Normal'])
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,y,-.021));o=bpy.context.object;o.scale=(sx,sy,.042);bpy.ops.object.transform_apply(location=False,scale=True);b=o.modifiers.new('b','BEVEL');b.width=.004;b.segments=3;o.data.materials.append(m);return o
def vorlage(n,ort,rot=0,skala=1,lieg=None):
    with bpy.data.libraries.load(f'{PH}{n}/{n}.blend') as(a,b):b.objects=a.objects
    os_=[o for o in b.objects if o and o.type in('MESH','EMPTY')];e=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(e)
    for o in os_:
        bpy.context.collection.objects.link(o)
        if not o.parent:o.parent=e
    e.scale=(skala,)*3;e.rotation_euler=(lieg or (0,0,0))[:2]+(rot,) if lieg else (0,0,rot);bpy.context.view_layer.update();z=min((o.matrix_world@Vector(c)).z for o in os_ if o.type=='MESH' for c in o.bound_box);e.location=(ort[0],ort[1],-z+(ort[2] if len(ort)>2 else 0));return e,os_
def staub(box,n,r0,r1,seed=3,farbe=(.8,.72,.6),fall=None):
    g=np.random.default_rng(seed);m=mat('staub',farbe,.9);p=pr(m);p.inputs['Subsurface Weight'].default_value=0;p.inputs['Transmission Weight'].default_value=0
    # halb durchscheinend, damit er im Gegenlicht leuchtet
    t=nodes(m);out=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL');tr=N(m,'ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=(*farbe,1);ad=N(m,'ShaderNodeAddShader');L(m,p.outputs[0],ad.inputs[0]);L(m,tr.outputs[0],ad.inputs[1]);L(m,ad.outputs[0],out.inputs[0])
    bs=[]
    for i in range(3):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(0,0,-50));b=bpy.context.object
        for v in b.data.vertices:v.co*=g.uniform(.55,1.3)
        b.data.materials.append(m);b.hide_render=False;bs.append(b)
    ps=g.uniform([box[0],box[2],box[4]],[box[1],box[3],box[5]],(n,3))
    if fall:ps=fall(ps,g)
    for i in range(n):o=bpy.data.objects.new('s',bs[i%3].data);r=r0+(r1-r0)*g.random()**4;o.scale=(r,)*3;o.location=ps[i];o.rotation_euler=g.uniform(0,6,3);bpy.context.collection.objects.link(o)
def dunst(ort,gr,dichte,farbe=(1,.95,.88)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=ort);o=bpy.context.object;o.scale=gr;m=bpy.data.materials.new('dunst');t=nodes(m);t.nodes.clear();v=N(m,'ShaderNodeVolumeScatter');v.inputs['Density'].default_value=dichte;v.inputs['Anisotropy'].default_value=.55;v.inputs['Color'].default_value=(*farbe,1);u=N(m,'ShaderNodeOutputMaterial');L(m,v.outputs[0],u.inputs['Volume']);o.data.materials.append(m);o.visible_shadow=False;return o
def telefon(bildd,ort,neig,dreh):
    e=bpy.data.objects.new('TEL',None);bpy.context.collection.objects.link(e);w,h,d,r=.0716,.1465,.0080,.0105
    def platte(w,h,d,r,m,z,fase,uv=False):
        import bmesh;vs=[]
        for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
            for i in range(17):a=math.radians(a0+90*i/16);vs.append((cx+r*math.cos(a),cy+r*math.sin(a)))
        n=len(vs);V=[(x,y,z-d/2) for x,y in vs]+[(x,y,z+d/2) for x,y in vs];F=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)];me=bpy.data.meshes.new('t');me.from_pydata(V,[],F);me.materials.append(m);o=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(o);o.parent=e
        if uv:
            u=me.uv_layers.new(name='u')
            for l in me.loops:v=me.vertices[l.vertex_index].co;u.data[l.index].uv=(.5+v.x/w,.5+v.y/h)
        if fase:b=o.modifiers.new('b','BEVEL');b.width=fase;b.segments=5;b.limit_method='ANGLE';b.harden_normals=True;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=math.radians(35))
        return o
    al=mat('rahmen',(.055,.06,.065),.30,1);rauschen(al,300,.24,.36);platte(w,h,d,r,al,0,.0022);sg=mat('front',(.002,.002,.0022),.05);platte(w-.0016,h-.0016,.0004,r-.0008,sg,d/2+.0001,.00015)
    m=mat('schirm',(.002,.002,.002),.07);p=pr(m);uv=N(m,'ShaderNodeUVMap');L(m,bild(m,bildd,uv.outputs[0],True),p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=1.5;p.inputs['Specular IOR Level'].default_value=.25;sb=w-.0052;platte(sb,sb*992/485,.0001,r-.0030,m,d/2+.00036,0,True)
    kn=mat('knopf',(.06,.065,.07),.3,1)
    for y,l in((.030,.009),(.012,.020)):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(w/2+.0002,y,0));o=bpy.context.object;o.scale=(.0010,l,.0026);o.parent=e;o.data.materials.append(kn);b=o.modifiers.new('b','BEVEL');b.width=.2;b.segments=3
    R_=Matrix.Rotation(dreh,3,'Z')@Matrix.Rotation(math.pi/2-neig,3,'X');e.rotation_euler=R_.to_euler();tief=min((R_@Vector((sx*w/2,sy*h/2,sz*d/2))).z for sx in(-1,1) for sy in(-1,1) for sz in(-1,1));e.location=(ort[0],ort[1],-tief+.0002);return e
v3=lambda h,x,y,z:h+Vector((x,-z,y))*K      # Umrechnung aus der three.js-Fassung
WARM=(1,.80,.58);KALT=(.62,.78,1)
def werkstatt(hell=.30,dreh=None):return start('workshop',float(os.environ.get('DREH',dreh if dreh is not None else 250)),hell,.62,(1.12,1.0,.84))
def werkzeug(weg=()):
    if 'vise' not in weg:vorlage('bench_vice_01',(.42,.30),-.6)
    if 'oel' not in weg:vorlage('small_oil_can_01',(-.36,.27),2.2)
    if 'kasten' not in weg:vorlage('metal_toolbox',(.02,.40),.12)
    vorlage('combination_wrench',(.24,-.06),.5);vorlage('screwdrivers_02',(-.28,-.02),1.9)
def baue(k):
    if k=='A':
        s=werkstatt(.05,200);d=Drohne((0,0,.3));d.nur(d.p['vorn_links']);h=d.h;d.dreh('vorn_links',1.80,.054);kamera(v3(h,.250,.060,.180),v3(h,.02,.024,.128),55,16,v3(h,.055,.024,.135),-.30)
        licht(h+Vector((-.75,.80,.62)),h,9,.07,WARM,.55);licht(h+Vector((.1,-.6,.5)),h,.05,.4,KALT);staub((h.x-.42,h.x+.18,h.y-.26,h.y+.16,h.z-.16,h.z+.18),16000,.00005,.00034);dunst(h,(1.2,1.2,.9),.012)
    if k in('B1','B2','B3'):
        hd,dr,he,sa,ti=dict(B1=('meadow_2',0,1.0,1.1,(1,1,1)),B2=('autumn_meadow',0,1.0,1.2,(1.1,1,.85)),B3=('horn-koppe_snow',0,1.0,.9,(.97,1,1.06)))[k]
        s=start(hd,float(os.environ.get('DREH',dr)),he,sa,ti);d=Drohne((0,0,1.5));h=d.h
        for i,n in enumerate(d.p):d.dreh(n,[.35,.1,1.2][int(k[1])-1]+i,.31*(-1)**i)
        kamera(v3(h,-.33,.036,.43),v3(h,.03,.036,-.05),49,4.5,v3(h,-.03,.02,.03))
        g=np.random.default_rng(5)
        if k=='B2':
            m=mat('laub',(.62,.22,.03),.6);m2=mat('laub2',(.70,.42,.05),.6)
            for q in(m,m2):
                t=nodes(q);tr=N(q,'ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=(.9,.40,.04,1);mx=N(q,'ShaderNodeMixShader');mx.inputs[0].default_value=.45;L(q,pr(q).outputs[0],mx.inputs[1]);L(q,tr.outputs[0],mx.inputs[2]);L(q,mx.outputs[0],next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL').inputs[0])
            n=14;V=[];F=[]
            for i in range(n+1):
                t=i/n;b=.42*math.sin(math.pi*t)**.8*(1-.25*t)+(.05*math.sin(t*38) if 0<i<n else 0)
                for x in(-1,-.5,0,.5,1):V.append((x*b,t-.5,abs(x)*b*.45+.35*(t-.5)**2))
            for i in range(n):
                for j in range(4):F.append((i*5+j,i*5+j+1,i*5+j+6,i*5+j+5))
            for q in(m,m2):me=bpy.data.meshes.new('b');me.from_pydata(V,[],F);me.materials.append(q);me.polygons.foreach_set('use_smooth',[True]*len(F));q['m']=me.name
            for i in range(46):o=bpy.data.objects.new('b',bpy.data.meshes[(m,m2)[i%2]['m']]);o.scale=(g.uniform(.016,.034),)*3;o.location=h+Vector((g.uniform(-.35,.30),g.uniform(-.16,.75),g.uniform(-.34,.36)));o.rotation_euler=g.uniform(0,6.2,3);bpy.context.collection.objects.link(o)
        if k=='B3':
            staub((h.x-.6,h.x+.6,h.y-.20,h.y+1.6,h.z-.6,h.z+.6),5200,.0006,.0024,8,(.92,.95,1))
    if k in('C','E','F'):
        s=werkstatt({'C':.22,'E':.22,'F':.34}[k]);bank(2.0,1.7,-.42);d=Drohne((0,0,0),0,(0 if k!='C' else 1,1,1,1));h=d.h;werkzeug(('kasten',))
        if k=='C':
            d.dreh('vorn_links',.95);kamera(v3(h,-.170,.150,.225),v3(h,-.076,.045,.096),51,11,v3(h,-.070,.022,.098));licht(h+Vector((-.25,.16,.045)),v3(h,-.075,.02,.11),5.5,(.10,.03),(1,.90,.76),1.2);licht(h+Vector((-.8,.7,.6)),h,16,.25,WARM);licht(h+Vector((.4,-.5,.5)),h,.5,.4,KALT);staub((h.x-.3,h.x+.3,h.y-.25,h.y+.3,.005,.25),900,.00004,.00018)
        if k=='E':
            p=d.p['vorn_links'];w=2.1;d.dreh('vorn_links',w,.05);p.location.z+=.25/1.6
            for f,z in((0,.012),(1,0),(2,-.012)):p.location.z=p.location.z;p.keyframe_insert('location',frame=f)
            kamera(v3(h,-.38,.135,.60),v3(h,.02,.075,0),50,7,h);licht(h+Vector((-.85,.75,.55)),h,20,.18,WARM,1.6);licht(h+Vector((.6,-.7,.6)),h,1.4,.5,KALT);staub((h.x-.5,h.x+.6,h.y-.4,h.y+.6,.005,.5),3200,.00005,.00026);dunst((0,0,.45),(2.2,1.8,1.1),.012)
        if k=='F':
            ho=.155;d.w.rotation_euler=(.02,-.03,math.pi+.42);d.w.location=(-.01,.02,-d.unten+ho)
            for i,n in enumerate(d.p):d.dreh(n,i,1.13*(-1)**i)
            kamera((-.045,-.86,.125),(0,0,.200),40,3.2,(0,-.09,ho+.03));licht((-.95,.85,.95),(0,0,.1),24,.22,WARM,1.2);licht((.8,-.7,.9),(0,0,.1),2.5,.6,KALT)
            def raus(p,g):
                r=np.hypot(p[:,0],p[:,1])+.02;q=p.copy();e=g.uniform(.10,.55,len(p));q[:,0]=p[:,0]/r*(.05+e);q[:,1]=p[:,1]/r*(.05+e)*.9;q[:,2]=.004+(e**1.6)*g.random(len(p))**1.6*.42;return q
            staub((-.4,.4,-.4,.4,0,.1),16000,.00008,.00050,4,fall=raus);dunst((0,0,.5),(2.4,1.8,1.2),.012)
    if k=='D':
        s=werkstatt(.34);bank();Drohne((.23,.27,0),2.6);vorlage('metal_toolbox',(-.03,.16),.06);telefon(HI+'schirm/47.jpg',(-.018,.028),.26,-.10)
        a=Drohne((0,0,0));p=a.p['vorn_links'];q=p.children[0];mw=q.matrix_world.copy()
        for o in a.neu:
            if o!=q and o.type=='MESH':o.hide_render=True;o.hide_viewport=True
        a.w.location-=Vector((a.h.x,a.h.y,0));bpy.context.view_layer.update();z=min((q.matrix_world@Vector(c)).z for c in q.bound_box);a.w.location+=Vector((.045,-.082,-z));a.w.rotation_euler=(0,0,0);bpy.context.view_layer.update();c=a.p['vorn_links'].matrix_world.translation;a.w.location+=Vector((.050-c.x,-.085-c.y,0));a.dreh('vorn_links',.30)
        vorlage('screwdrivers_02',(-.15,-.03),1.2);licht((-.75,.72,.62),(0,0,.08),42,.20,WARM,1.4);licht((.6,-.7,.7),(0,0,.08),2.2,.6,(.85,.92,1));staub((-.3,.35,.08,.5,.005,.45),1500,.00005,.00024);dunst((0,.1,.5),(2.4,1.8,1.2),.010);kamera((.016,-.36,.140),(-.004,.02,.072),52,6.3,(-.018,.022,.08))
    return s
if __name__=='__main__':
    for k in sys.argv[1:]:
        t=time.time();s=baue(k);s.frame_set(1);f=f'{AUS}/{k}.png';s.render.filepath=f;bpy.ops.render.render(write_still=True);print('BILD',k,round(time.time()-t,1),'s',flush=True)
        if os.environ.get('ZIEL'):import shutil;os.makedirs(os.environ['ZIEL'],exist_ok=True);shutil.copy(f,os.environ['ZIEL'])
