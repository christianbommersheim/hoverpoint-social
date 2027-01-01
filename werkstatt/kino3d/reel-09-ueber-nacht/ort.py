# Ort fuer Reel 9: Anhoehe mit Bank und Baum, Tal, Dorf am Gegenhang, Waelder, Himmel zu jeder Tageszeit (Poly Haven qwantani_*_puresky, CC0)
# Blick nach -y, +x liegt im Bild links. Sonne geht rechts unter (-x) und links auf (+x).
import sys,os;sys.path[:0]=['/home/claude/runden','/home/claude/klartext','/home/claude/tueren']
import t8,k7,film6;from t8 import *
from mathutils import noise
HD=os.environ.get('HD','8k');KI=(70,-700)
def hoe(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);s=lambda a,b,v:(lambda k:k*k*(3-2*k))(np.clip((v-a)/(b-a),0,1));d=-y
    z=-46*s(48,270,d)+34*s(430,760,d)+70*s(700,1500,d)*(.75+.35*np.sin(x/330+.6))+150*s(1250,2700,d)*(.62+.38*np.sin(x/520+2.1)*np.cos(x/231));w=s(70,260,d)
    return z+w*(5*np.sin(x/83+1)*np.cos(y/97)+2.5*np.sin(x/37)*np.sin(y/41+2))
# ---------- Tageszeiten: Himmel, Hoehe ueber Sonne, Staerke, Farbton, Sonne (Seitenwinkel, Hoehe, Kraft, Farbe), Dunst (Farbe, Reichweite), Fenster
ZEIT=dict(
 abend=dict(h='sunset',a=-15,el=6,st=.62,ti=(1.12,.98,.84),so=(-15,6.5,5.2,(1,.60,.28)),du=((1.0,.56,.30),.52,1500),li=.15),
 daemmer=dict(h='dusk_2',a=-20,el=0,st=.20,ti=(.92,.86,1.05),so=(-20,1,0,(1,.5,.3)),du=((.42,.30,.42),.16,1500),li=.8),
 nacht=dict(h='night',a=-150,el=0,st=.20,ti=(.50,.70,1.25),so=(38,38,.55,(.55,.72,1)),du=((.10,.16,.34),.10,1700),li=1.),
 dawn=dict(h='dawn',a=24,el=0,st=.42,ti=(1.0,.95,1.02),so=(24,4,1.3,(1,.6,.35)),du=((.72,.58,.58),.20,1500),li=.5),
 morgen=dict(h='morning',a=40,el=20,st=1.05,ti=(1.03,1.0,.95),so=(40,20,4.6,(1,.86,.66)),du=((.70,.80,.92),.55,2100),li=0.))
def welt(zeiten,ex=0.):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=start(f'qwantani_{ZEIT[zeiten[0]]["h"]}_puresky',0,1);s.view_settings.exposure=ex;s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=2048;s.camera.data.clip_end=9000;s.cycles.transparent_max_bounces=24;s.cycles.adaptive_threshold=float(os.environ.get('RAU',.02))
    w=s.world;t=w.node_tree;t.nodes.clear();W_={};v=None;DR={}
    for n in zeiten:
        z=ZEIT[n];e=N(w,'ShaderNodeTexEnvironment');e.image=bpy.data.images.load(f'{PH}qwantani_{z["h"]}_puresky/qwantani_{z["h"]}_puresky.hdr',check_existing=True);co=N(w,'ShaderNodeTexCoord');mp=N(w,'ShaderNodeMapping');mp.vector_type='POINT';mp.inputs['Rotation'].default_value=(0,0,math.radians(-36-(-90+z['a'])));L(w,co.outputs['Generated'],mp.inputs[0]);L(w,mp.outputs[0],e.inputs[0]);DR[n]=mp.inputs['Rotation']
        sk=N(w,'ShaderNodeVectorMath');sk.operation='SCALE';L(w,mixf(w,1.,e.outputs[0],z['ti'],'MULTIPLY'),sk.inputs[0]);sk.inputs['Scale'].default_value=0;W_[n]=(sk.inputs['Scale'],z['st'])
        if v is None:v=sk.outputs[0]
        else:a=N(w,'ShaderNodeVectorMath');a.operation='ADD';L(w,v,a.inputs[0]);L(w,sk.outputs[0],a.inputs[1]);v=a.outputs[0]
    bg=N(w,'ShaderNodeBackground');L(w,v,bg.inputs[0]);o=N(w,'ShaderNodeOutputWorld');L(w,bg.outputs[0],o.inputs[0])
    so=[]
    for i in(0,1):l=bpy.data.lights.new('so','SUN');l.angle=math.radians(1.1);so.append(ob('so',l))
    LU=[]
    def setz(g,fr=None,sonnen=None,stern=0):
        # g: Gewichte je Tageszeit; sonnen: zwei (Seitenwinkel,Hoehe,Kraft,Farbe)
        for n,(i,st) in W_.items():
            i.default_value=g.get(n,0)*st
            if fr is not None:i.keyframe_insert('default_value',frame=fr)
        if 'nacht' in DR:
            DR['nacht'].default_value[2]=math.radians(-36-(-90+ZEIT['nacht']['a']))+stern
            if fr is not None:DR['nacht'].keyframe_insert('default_value',frame=fr)
        ss_=sonnen or [(*ZEIT[n]['so'][:2],ZEIT[n]['so'][2]*k,ZEIT[n]['so'][3]) for n,k in g.items()][:2]
        for o,(a,h,e,f) in zip(so,ss_):
            a,h=math.radians(-90+a),math.radians(h);d=Vector((math.cos(a)*math.cos(h),math.sin(a)*math.cos(h),math.sin(h)));o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();o.data.energy=e;o.data.color=f
            if fr is not None:kf(o,fr,'rotation_euler');o.data.keyframe_insert('energy',frame=fr);o.data.keyframe_insert('color',frame=fr)
        gs=sum(g.values()) or 1;fa=[sum(ZEIT[n]['du'][0][c]*ZEIT[n]['du'][1]*k for n,k in g.items())/gs for c in range(3)];rw=sum(ZEIT[n]['du'][2]*k for n,k in g.items())/gs;li=sum(ZEIT[n]['li']*k for n,k in g.items())/gs
        for e,r in LU:
            e.inputs[0].default_value=(*fa,1);r.default_value=rw
            if fr is not None:e.inputs[0].keyframe_insert('default_value',frame=fr);r.keyframe_insert('default_value',frame=fr)
        for m,k in(('l0',10),('l1',7),('l2',13),('laterne',60)):
            m=bpy.data.materials.get(m)
            if m:
                i=pr(m).inputs['Emission Strength'];i.default_value=k*li*1.5
                if fr is not None:i.keyframe_insert('default_value',frame=fr)
    setz.luft=LU;return s,setz
def luft(m,LU):
    # Luftperspektive ohne Rauschen: Ferne mischt sich mit der Dunstfarbe
    t=nodes(m);out=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL' and x.inputs[0].is_linked);q=out.inputs[0].links[0].from_socket;cd=N(m,'ShaderNodeCameraData');d=math_(m,'DIVIDE',cd.outputs['View Distance'],1500);r=d.node.inputs[1];f=math_(m,'SUBTRACT',1,math_(m,'EXPONENT',math_(m,'MULTIPLY',d,-1)));lp=N(m,'ShaderNodeLightPath');f=math_(m,'MULTIPLY',f,lp.outputs['Is Camera Ray']);e=N(m,'ShaderNodeEmission');mx=N(m,'ShaderNodeMixShader');al=next((l.from_socket for l in t.links if l.to_socket.name=='Alpha'),None);f=math_(m,'MULTIPLY',f,al) if al else f;L(m,f,mx.inputs[0]);L(m,q,mx.inputs[1]);L(m,e.outputs[0],mx.inputs[2]);L(m,mx.outputs[0],out.inputs[0]);LU.append((e,r))
def holen(d,f):
    with bpy.data.libraries.load(f'{PH}{d}/{d}.blend') as(a,b):b.objects=[x for x in a.objects if f(x)]
    return [o for o in b.objects if o and o.type=='MESH']
def netz(n,V,F,m,mi=None):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(map(float,v)) for v in V],[],F)
    for q in(m if isinstance(m,list) else [m]):me.materials.append(q)
    if mi is not None:me.polygons.foreach_set('material_index',mi)
    return ob(n,me)
def streu(me,P,sch=True):
    # P: (x,y,z,groesse,dreh) als Flaechen-Instanzen
    V=[];F=[]
    for x,y,z,s,a in P:
        for i in range(4):b=a+math.pi/4+i*math.pi/2;V.append((x+s/2*2**.5*math.cos(b),y+s/2*2**.5*math.sin(b),z))
        F.append(tuple(range(len(V)-4,len(V))))
    q=bpy.data.meshes.new('t');q.from_pydata(V,[],F);t=ob('wald',q);t.instance_type='FACES';t.use_instance_faces_scale=True;t.instance_faces_scale=1;t.show_instancer_for_render=False;o=ob('b',me,t);o.location=(0,0,0);return o
def tal(setz,hinten=0):
    LU=setz.luft;g=np.random.default_rng(3);vor=set(bpy.data.materials)
    y=-46-3200*np.linspace(0,1,260)**1.7;x=np.linspace(-1,1,221);x=np.sign(x)*np.abs(x)**1.5;X,Y=np.meshgrid(x,y);X=X*(110+.62*(-Y))+.0;Z=hoe(X,Y)-.05;n=221
    b=mat('tal',(.05,.07,.02),1);pr(b).inputs['Specular IOR Level'].default_value=.1;ge=N(b,'ShaderNodeNewGeometry').outputs['Position'];vo=N(b,'ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=.0085;vo.inputs['Randomness'].default_value=.8;mp=N(b,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,.62,0);mp.inputs['Rotation'].default_value=(0,0,.35);L(b,ge,mp.inputs[0]);L(b,mp.outputs[0],vo.inputs['Vector']);sc=N(b,'ShaderNodeSeparateColor');L(b,vo.outputs['Color'],sc.inputs[0])
    f=mixf(b,rng(b,sc.outputs[0],.55,.56,0,1),(.050,.078,.018),(.105,.092,.035));f=mixf(b,rng(b,sc.outputs[1],.78,.79,0,1),f,(.085,.060,.036));f=mixf(b,rng(b,noi(b,ge,.02,6,.6),.35,.7,0,.6),f,(.036,.055,.014));f=mixf(b,rng(b,noi(b,ge,.5,4,.7),.3,.75,0,.45),f,(.075,.082,.03));L(b,f,pr(b).inputs['Base Color'])
    netz('tal',np.c_[X.ravel(),Y.ravel(),Z.ravel()],[(j*n+i,(j+1)*n+i,(j+1)*n+i+1,j*n+i+1) for j in range(259) for i in range(n-1)],b).data.polygons.foreach_set('use_smooth',[True]*(259*(n-1)))
    # Dorf: Bausteine aus Reel 08 (stadt.py), kleiner und auf den Gegenhang gesetzt
    T=open('/home/claude/tueren/stadt.py').read();T=T[T.index('WA=['):T.index('# Baeume')].replace('ORT=[];KI=(-22,-330)','ORT=[]').replace('range(2200)','range(900)').replace('**.62*300','**.62*150').replace('range(900):\n    r=g.random()**.6*290','range(260):\n    r=g.random()**.6*150').replace('i<110','i<36')
    ns=dict(globals(),hoe=lambda x,y:float(hoe(x,y)),KI=KI,g=np.random.default_rng(11),netz=netz);exec(T,ns);bpy.data.objects.remove(ns['ic'])
    # Waelder aus gescannten Fichten und Laubbaeumen
    FI=holen('fir_tree_01',lambda x:x.endswith(('_b_LOD2','_c_LOD2')) and 'twig' not in x);TS=holen('tree_small_02',lambda x:x=='tree_small_02_LOD1')
    for m in bpy.data.materials:
        if m.name.startswith('fir_tree_01_twig'):pass
    N_=60000;x=g.uniform(-1,1,N_);y=-60-2900*g.random(N_)**.75;x=x*(70+.42*-y);d=np.array([noise.noise(Vector((a/210,c/170,3.3)))+.35*noise.noise(Vector((a/50,c/50,1))) for a,c in zip(x,y)]);r=np.hypot(x-KI[0],y-KI[1]);ta=(d>.16)&(y<-250)&(r>190)&~((np.abs(x)<60)&(y>-520));he=(~ta)&(g.random(N_)<.03)&(y<-120)&(r>40);i1=np.where(ta)[0][:int(os.environ.get('WALD',16000))];i2=np.where(he)[0][:900];z=hoe(x,y)
    for k,me in enumerate(FI):j=i1[k::3];streu(me.data,[(x[q],y[q],z[q]-.4,g.uniform(.95,1.75),g.random()*6.3) for q in j])
    j=np.r_[i1[2::3],i2];streu(TS[0].data,[(x[q],y[q],z[q]-.3,g.uniform(1.6,3.2),g.random()*6.3) for q in j]);print('Baeume',len(i1)+len(i2),flush=True)
    for m in set(bpy.data.materials)-vor:
        if m.node_tree and m.name not in('l0','l1','l2','laterne'):luft(m,LU)
    return TS
BANK=(1.12,-5.6);BAUM=(4.3,-10.5)
def anhoehe(setz,TS,x0=-15,x1=15,y0=-47,y1=3.2,nah=(-9,1,3.6),hoch=.5,frei=(),n=340):
    rasen(x0,x1,y0,y1,[(BANK[0],BANK[1],.35,.2),*frei],nah,hoch,n)
    if x1<30:k7.wiese(-46,46,y0,y1,n=300,hoch=hoch,frei=lambda x,y:x0<x<x1 and y0<y<y1)
    for o in [o for o in bpy.data.objects if o.name.startswith('boden')]:bpy.data.objects.remove(o)
    er=bpy.data.materials['erde'];q=bpy.data.meshes.new('b');q.from_pydata([(-120,-46.3,-.03),(120,-46.3,-.03),(120,220,-.03),(-120,220,-.03)],[],[(0,1,2,3)]);q.materials.append(er);ob('boden',q)
    e,_=vorlage('wooden_picnic_table',(*BANK,0),BD,1);b=ob('baum',TS[0].data);b.location=(*BAUM,-.1);b.scale=(1.75,)*3;b.rotation_euler=(0,0,2.2);return e
BD=float(os.environ.get('BD',0))
# ---------- Kuppel aus Licht
class Kuppel:
    def __init__(s,r=38,c=(0,-6),farbe=(1,.36,.05)):
        m=bpy.data.materials.new('kuppel');t=nodes(m);t.nodes.clear();ou=N(m,'ShaderNodeOutputMaterial');tr=N(m,'ShaderNodeBsdfTransparent');em=N(m,'ShaderNodeEmission');lw=N(m,'ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;co=N(m,'ShaderNodeTexCoord');sp=N(m,'ShaderNodeSeparateXYZ');L(m,co.outputs['Object'],sp.inputs[0]);x,y,z=sp.outputs
        kant=math_(m,'POWER',lw.outputs['Facing'],4);la=math_(m,'ARCSINE',math_(m,'MINIMUM',math_(m,'DIVIDE',z,r),.9999));li=lambda v,n,b:math_(m,'LESS_THAN',math_(m,'ABSOLUTE',math_(m,'SUBTRACT',math_(m,'FRACT',math_(m,'MULTIPLY',v,n)),.5)),b)
        ring=li(la,18/math.pi,.014);mer=li(math_(m,'ADD',math_(m,'DIVIDE',math_(m,'ARCTAN2',y,x),2*math.pi),.5),48,.014);mer=math_(m,'MULTIPLY',mer,math_(m,'LESS_THAN',la,1.28));fu=math_(m,'EXPONENT',math_(m,'MULTIPLY',z,-.75));fu2=math_(m,'MULTIPLY',math_(m,'EXPONENT',math_(m,'MULTIPLY',z,-.12)),.16);ne=rng(m,noi(m,co.outputs['Object'],.11,5,.6),.35,.75,.25,1.5)
        q=math_(m,'ADD',math_(m,'MULTIPLY',kant,1.15),math_(m,'MULTIPLY',math_(m,'MAXIMUM',ring,mer),.30));q=math_(m,'MULTIPLY',math_(m,'ADD',q,.022),ne);q=math_(m,'ADD',q,math_(m,'ADD',math_(m,'MULTIPLY',fu,2.4),fu2));s.k=N(m,'ShaderNodeValue');s.k.outputs[0].default_value=1;L(m,math_(m,'MULTIPLY',q,s.k.outputs[0]),em.inputs[1])
        L(m,mixf(m,math_(m,'MINIMUM',math_(m,'MULTIPLY',q,.45),1),farbe,(1,.62,.25)),em.inputs[0]);ad=N(m,'ShaderNodeAddShader');L(m,tr.outputs[0],ad.inputs[0]);L(m,em.outputs[0],ad.inputs[1]);L(m,ad.outputs[0],ou.inputs[0])
        bpy.ops.mesh.primitive_uv_sphere_add(segments=192,ring_count=128,radius=r);o=s.o=bpy.context.object;import bmesh;bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.01],context='VERTS');bm.to_mesh(o.data);bm.free();o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.materials.append(m);o.visible_shadow=False;o.visible_diffuse=False;o.location=(*c,0)
        s.r,s.c=r,c;s.l=[]
        for i in range(12):a=i*math.pi/6;l=bpy.data.lights.new('ku','POINT');l.color=farbe;l.shadow_soft_size=1.5;l.energy=0;p=ob('ku',l);p.location=(c[0]+(r-1.5)*math.cos(a),c[1]+(r-1.5)*math.sin(a),1.6);s.l.append(p)
    def setz(s,h,k,fr=None,watt=7000):
        s.o.location.z=h;s.k.outputs[0].default_value=k
        for p in s.l:p.location.z=h+1.6;p.data.energy=watt*k
        if fr is not None:
            kf(s.o,fr,'location');s.k.outputs[0].keyframe_insert('default_value',frame=fr)
            for p in s.l:kf(p,fr,'location');p.data.keyframe_insert('energy',frame=fr)
