# Reel 8 "Sieben Tueren" in Blender/Cycles. Masse in Metern, Blick nach -y, +x liegt im Bild links. python3 t8.py A,B,C,D,E,F|alle|schnitt
# Umgebung wie film6.py: W, SP, NUR=Bildnummern, GPU=1, ZIEL. RS = Rasterweite der Reliefs (2 fein, 6 Probe). Bausteine: reel-06 (b6, film6), reel-07 (k7: wiese, pilot)
import sys,os;sys.path[:0]=['/home/claude/runden','/home/claude/klartext']
import film6,k7;from k7 import *
TU='/home/claude/tueren/';RS=int(os.environ.get('RS',2));GLUT=(1,.60,.26)
_mix=mixf
def mixf(m,f,a,b,typ='MIX'):return _mix(m,f,*[(q,)*3 if isinstance(q,(int,float)) else q for q in(a,b)],typ)
LW,LH,LT,ZS=1.02,2.42,.055,.07                 # Tuerblatt, Oberkante der Steinstufe
def himmel(hell=1.,sonne=4.,ex=0.,dreh=-50,hoch=9,tint=(1,1,1),sat=1.05,az=14):
    s=start('grasslands_sunset',dreh,hell,sat,tint);s.view_settings.exposure=ex;s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=2048;s.camera.data.clip_end=5000;s.cycles.adaptive_threshold=float(os.environ.get('RAU',.02));s.cycles.transparent_max_bounces=16
    if sonne:
        a,h=math.radians(az),math.radians(hoch);so=Vector((math.cos(a)*math.cos(h),math.sin(a)*math.cos(h),math.sin(h)));l=bpy.data.lights.new('so','SUN');l.energy=sonne;l.color=(1,.66,.36);l.angle=math.radians(1.5);ob('so',l).rotation_euler=(-so).to_track_quat('-Z','Y').to_euler()
    return s
# ---------- Bausteine der Tuer
def kast(c,g,m,par,fase=.004,quer=0,seed=0):
    # Quader mit echten Massen, Holzmaserung laeuft laengs (quer=1: waagerecht)
    x,y,z=[q/2 for q in g];V=[(a*x,b*y,c_*z) for c_ in(-1,1) for b in(-1,1) for a in(-1,1)];F=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)];me=bpy.data.meshes.new('k');me.from_pydata(V,[],F);u=me.uv_layers.new(name='UVMap');r=R(seed+int(abs(c[0]*97+c[2]*31+g[0]*13)*50)%9999).random(2)
    for f in me.polygons:
        n=f.normal
        for l in f.loop_indices:
            v=me.vertices[me.loops[l].vertex_index].co;a,b=((v.y,v.z) if abs(n.x)>.5 else (v.x,v.z) if abs(n.y)>.5 else (v.x,v.y))
            if quer:a,b=(b,a) if abs(n.x)<.5 else (a,b)
            u.data[l].uv=(a/1.1+r[0],b/1.1+r[1])
    me.materials.append(m);o=ob('k',me,par);o.location=c
    if fase:b=o.modifiers.new('b','BEVEL');b.width=fase;b.segments=3;b.harden_normals=True;me.polygons.foreach_set('use_smooth',[True]*6)
    return o
def noi(m,v,sc,d=4,ro=.55,st=None):
    n=N(m,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=ro
    if st:mp=N(m,'ShaderNodeMapping');mp.inputs['Scale'].default_value=st;L(m,v,mp.inputs[0]);v=mp.outputs[0]
    L(m,v,n.inputs['Vector']);return n.outputs[0]
def lack(n,farbe):
    # gestrichenes Eichenholz: Maserung schlaegt durch, Farbe an Kanten und unten abgeplatzt
    m=mat(n,farbe,.5);p=pr(m);uv=N(m,'ShaderNodeUVMap');d=PH+'oak_veneer_01/';ge=N(m,'ShaderNodeNewGeometry');po=ge.outputs['Position'];ho=bild(m,d+'Diffuse.jpg',uv.outputs[0],True);bw=N(m,'ShaderNodeRGBToBW');L(m,ho,bw.inputs[0]);ma=rng(m,bw.outputs[0],.12,.42,.62,1.15)
    f=mixf(m,1.0,farbe,ma,'MULTIPLY');f=mixf(m,rng(m,noi(m,po,2.3),.35,.7,0,.55),f,tuple(c*.55 for c in farbe))
    be=N(m,'ShaderNodeBevel');be.samples=4;be.inputs['Radius'].default_value=.011;dt=N(m,'ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';L(m,be.outputs[0],dt.inputs[0]);L(m,ge.outputs['Normal'],dt.inputs[1]);ka=rng(m,dt.outputs['Value'],.80,.985,.30,0)
    fl=math_(m,'ADD',noi(m,po,9,8,.68,(1,1,.28)),ka);sz=N(m,'ShaderNodeSeparateXYZ');L(m,po,sz.inputs[0]);fl=math_(m,'ADD',fl,rng(m,sz.outputs[2],.05,.55,.13,0));ab=rng(m,fl,.665,.69,0,1)
    f=mixf(m,ab,f,mixf(m,1.0,ho,(.62,.52,.42),'MULTIPLY'));L(m,f,p.inputs['Base Color']);L(m,mixf(m,ab,rng(m,noi(m,po,30),.3,.7,.34,.56),.78),p.inputs['Roughness'])
    b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.0012;b.inputs['Strength'].default_value=.55;L(m,bw.outputs[0],b.inputs['Height']);b2=N(m,'ShaderNodeBump');b2.invert=True;b2.inputs['Distance'].default_value=.0009;b2.inputs['Strength'].default_value=.9;L(m,ab,b2.inputs['Height']);L(m,b.outputs[0],b2.inputs['Normal']);L(m,b2.outputs[0],p.inputs['Normal']);return m
def bronze():
    m=mat('bronze',(.40,.235,.105),.34,1);p=pr(m);co=N(m,'ShaderNodeTexCoord');po=N(m,'ShaderNodeNewGeometry').outputs['Position'];at=N(m,'ShaderNodeVertexColor');at.layer_name='tief';t=at.outputs[0]
    pa=math_(m,'ADD',rng(m,t,.10,.50,.62,0),rng(m,noi(m,po,7,7,.65),.42,.72,-.16,.30));pa=math_(m,'MINIMUM',math_(m,'MAXIMUM',pa,0),1)
    f=mixf(m,rng(m,noi(m,po,40),.3,.7,0,1),(.42,.24,.10),(.58,.35,.155));f=mixf(m,pa,f,(.060,.072,.058));L(m,f,p.inputs['Base Color']);L(m,mixf(m,pa,1.0,.18),p.inputs['Metallic']);L(m,mixf(m,pa,rng(m,noi(m,po,55),.3,.7,.24,.42),.74),p.inputs['Roughness'])
    b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.0006;b.inputs['Strength'].default_value=.45;L(m,noi(m,po,210,4),b.inputs['Height']);L(m,b.outputs[0],p.inputs['Normal']);return m
def steinm():
    m=mat('stufe',(.3,.29,.27),.85);p=pr(m);co=N(m,'ShaderNodeTexCoord');mp=N(m,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(.8,)*3;L(m,co.outputs['Object'],mp.inputs[0]);d=PH+'rough_concrete/'
    F=lambda k:d+next(x for x in os.listdir(d) if x.startswith(k));po=N(m,'ShaderNodeNewGeometry').outputs['Position'];bi=bild(m,F('Diff'),mp.outputs[0],True);bi.node.projection='BOX';bi.node.projection_blend=.2;f=mixf(m,1.0,bi,(.62,.56,.48),'MULTIPLY');f=mixf(m,rng(m,noi(m,po,5,7,.65),.50,.66,0,.7),f,(.060,.070,.030));L(m,f,p.inputs['Base Color']);b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.006;b.inputs['Strength'].default_value=.6;L(m,noi(m,po,26,8,.7),b.inputs['Height']);L(m,b.outputs[0],p.inputs['Normal']);return m
def relief(n,m,par,c,bx=.62,hz=1.0,tief=.048):
    import cv2;h=cv2.imread(f'{TU}relief/{n}.png',-1).astype('f4')/65535;h=h[::RS,::RS];H_,B_=h.shape;X,Z=np.meshgrid(np.linspace(bx/2,-bx/2,B_),np.linspace(hz/2,-hz/2,H_));V=np.c_[X.ravel(),h.ravel()*tief,Z.ravel()].astype('f4');i=(np.arange(H_-1)[:,None]*B_+np.arange(B_-1)).ravel();F=np.c_[i,i+B_,i+B_+1,i+1]
    me=bpy.data.meshes.new('relief');me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(len(F)*4);me.loops.foreach_set('vertex_index',F.astype('i4').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,'i4'));me.polygons.foreach_set('loop_total',np.full(len(F),4,'i4'));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    gl=cv2.GaussianBlur(h,(0,0),24/RS);t=np.clip(.5+(h-gl)*2.2+(h-.35)*.35,0,1);me.color_attributes.new('tief','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[t.ravel(),t.ravel(),t.ravel(),np.ones(t.size)].astype('f4').ravel());me.materials.append(m);me.update();o=ob('relief',me,par);o.location=c;return o
def torus(r,d,m,par,c,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=d,major_segments=64,minor_segments=18);o=bpy.context.object;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.materials.append(m);o.parent=par;o.location=c;o.rotation_euler=rot;return o
def zyl(r,h,m,par,c,rot=(math.pi/2,0,0),fase=.002):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=64);o=bpy.context.object;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.materials.append(m);o.parent=par;o.location=c;o.rotation_euler=rot;b=o.modifiers.new('b','BEVEL');b.width=fase;b.segments=3;b.harden_normals=True;return o
def glutmat():
    m=bpy.data.materials.new('glut');t=nodes(m);t.nodes.clear();e=N(m,'ShaderNodeEmission');e.inputs[0].default_value=(*GLUT,1);e.inputs[1].default_value=0;o=N(m,'ShaderNodeOutputMaterial');L(m,e.outputs[0],o.inputs[0]);return m,e
FARBE=dict(gleis=(.115,.030,.024),fluss=(.020,.070,.090),turm=(.030,.045,.070),klinik=(.30,.27,.21),natur=(.032,.062,.030),strom=(.20,.115,.030),haus=(.085,.040,.022))
ALLE=['gleis','fluss','turm','klinik','natur','strom','haus'];MA={}
def gem():
    MA.clear();MA['br'],MA['st']=bronze(),steinm()
class Tuer:
    def __init__(s,n,ort,dreh=0,offen=0):
        s.n=n;e=s.e=ob('TUER_'+n,None);e.location=(*ort,0);e.rotation_euler=(0,0,dreh);m=lack('lack_'+n,FARBE[n]);br,st=MA['br'],MA['st'];i=ALLE.index(n)
        kast((0,.30,ZS-.09),(1.75,1.15,.18),st,e,.012);Z=lambda z:ZS+z
        # Zarge mit Kaempfer und Gesims
        for x in(1,-1):
            kast((x*(LW/2+.004+.08),-.03,Z(1.26)),(.16,.19,2.52),m,e,.005,0,i);kast((x*(LW/2+.004+.095),.072,Z(1.24)),(.085,.022,2.46),m,e,.006,0,i+3);kast((x*(LW/2+.088),.075,Z(.13)),(.17,.045,.26),m,e,.006,0,i+5)
        kast((0,-.03,Z(LH+.016+.09)),(LW+.36,.19,.18),m,e,.005,1,i);kast((0,.072,Z(LH+.10)),(LW+.20,.022,.09),m,e,.006,1,i);kast((0,-.005,Z(LH+.225)),(LW+.46,.30,.055),m,e,.010,1,i);kast((0,-.015,Z(LH+.27)),(LW+.40,.25,.035),m,e,.008,1,i+2)
        # Blatt am Scharnier (Scharnier bei +x, im Bild links)
        s.b=b=ob('BLATT',None,e);b.location=(LW/2,0,Z(.020));X=lambda x:x-LW/2;h=LH-.008;s.bz=ZS+.020
        kast((X(0),-LT/2,h/2),(LW-.004,.030,h),m,b,.002,0,i)
        for x in(1,-1):kast((X(x*(LW/2-.085-.002)),-LT/2,h/2),(.170,LT,h),m,b,.004,0,i+(x>0))
        for z,g in((.13,.26),(1.08,.20),(h-.085,.17)):kast((X(0),-LT/2,z),(LW-.344,LT,g),m,b,.004,1,i+int(z*9))
        kast((X(0),-LT/2+.012,.62),(.56,.030,.60),m,b,.012,0,i+7)
        for z0,z1 in((.26,.98),(1.18,h-.17)):
            for x in(1,-1):kast((X(x*(.340-.010)),-.010,(z0+z1)/2),(.020,.022,z1-z0),m,b,.006,0,i)
            for z in(z0+.010,z1-.010):kast((X(0),-.010,z),(.68,.022,.020),m,b,.006,1,i)
        s.rz=(1.18+h-.17)/2;relief(n,br,b,(X(0),-.012,s.rz));s.rz+=ZS+.02
        # Klopfer, Griff, Scharniere
        zyl(.044,.012,br,b,(X(0),.006,1.135));zyl(.020,.034,br,b,(X(0),.018,1.135));torus(.066,.0085,br,b,(X(0),.030,1.071),(math.pi/2-.10,0,0));zyl(.017,.012,br,b,(X(0),.008,1.004))
        zyl(.031,.008,br,b,(X(-.428),.004,1.06));zyl(.011,.050,br,b,(X(-.428),.028,1.06))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.031,segments=48,ring_count=24);o=bpy.context.object;o.scale=(1,.72,1);o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.materials.append(br);o.parent=b;o.location=(X(-.428),.066,1.06)
        kast((X(-.428),.003,.93),(.036,.006,.085),br,b,.003)
        for z in(.28,1.22,2.14):zyl(.011,.11,br,b,(.006,.012,z),(0,0,0))
        # Licht: gluehende Flaeche dahinter, schmaler Strahler im Spalt
        s.offen=offen
        if not offen:
            g,s.g=glutmat();me=bpy.data.meshes.new('g');a,c=LW/2+.02,LH+.02;me.from_pydata([(-a,-.075,ZS),(a,-.075,ZS),(a,-.075,ZS+c),(-a,-.075,ZS+c)],[],[(0,1,2,3)]);me.materials.append(g);ob('glut',me,e)
            me=bpy.data.meshes.new('r');me.from_pydata([(-a-.05,-.085,0),(a+.05,-.085,0),(a+.05,-.085,ZS+c+.05),(-a-.05,-.085,ZS+c+.05)],[],[(0,1,2,3)]);me.materials.append(m);ob('rueck',me,e)
        l=s.l=licht((0,-.030,ZS+.011),(0,1,ZS-.10),0,(LW-.03,.012),GLUT);l.parent=e
    def an(s,k,fr=None):
        if not s.offen:s.g.inputs[1].default_value=26*k
        s.l.data.energy=5*k
        if fr is not None:
            s.l.data.keyframe_insert('energy',frame=fr)
            if not s.offen:s.g.inputs[1].keyframe_insert('default_value',frame=fr)
def portal(T,hell=1.55,tiefe=1.12,weit=5.5,br=4.5,mitte=(0,1.15)):
    # Kasten hinter der Tuer; die Waende zeigen das Stadtbild auf einer gedachten Ebene, dadurch stimmt die Verschiebung
    m=bpy.data.materials.new('portal');t=nodes(m);t.nodes.clear();ge=N(m,'ShaderNodeNewGeometry');sp,si=N(m,'ShaderNodeSeparateXYZ'),N(m,'ShaderNodeSeparateXYZ');L(m,ge.outputs['Position'],sp.inputs[0]);L(m,ge.outputs['Incoming'],si.inputs[0]);ox,oy=T.e.location[:2];q=math_(m,'DIVIDE',math_(m,'SUBTRACT',sp.outputs[1],oy-weit),math_(m,'MAXIMUM',si.outputs[1],.05))
    x=math_(m,'SUBTRACT',sp.outputs[0],math_(m,'MULTIPLY',si.outputs[0],q));z=math_(m,'SUBTRACT',sp.outputs[2],math_(m,'MULTIPLY',si.outputs[2],q));u=math_(m,'ADD',math_(m,'DIVIDE',math_(m,'SUBTRACT',ox+mitte[0],x),br),.5);v=math_(m,'ADD',math_(m,'DIVIDE',math_(m,'SUBTRACT',z,mitte[1]),br*1.5),.5);co=N(m,'ShaderNodeCombineXYZ');L(m,u,co.inputs[0]);L(m,v,co.inputs[1]);b=bild(m,TU+'stadt.jpg',co.outputs[0],True);next(n for n in t.nodes if n.type=='TEX_IMAGE').extension='EXTEND'
    e=N(m,'ShaderNodeEmission');ga=N(m,'ShaderNodeGamma');ga.inputs[1].default_value=1.45;L(m,b,ga.inputs[0]);L(m,mixf(m,1.0,ga.outputs[0],(.93,.97,1.12),'MULTIPLY'),e.inputs[0]);e.inputs[1].default_value=hell;o=N(m,'ShaderNodeOutputMaterial');L(m,e.outputs[0],o.inputs[0]);a,c=LW/2+.03,LH+.03;V=[(x_*(a if y_==0 else a-.02),-.126+y_*(-tiefe),ZS+z_*(c if y_==0 else c-.03)) for y_ in(0,1) for x_,z_ in((-1,0),(1,0),(1,1),(-1,1))];me=bpy.data.meshes.new('p');me.from_pydata(V,[],[(4,5,6,7),(0,4,7,3),(1,2,6,5),(3,7,6,2)]);me.materials.append(m);p=ob('portal',me,T.e);p.visible_shadow=False
    kast((0,-.126-tiefe/2,ZS-.05),(LW+.04,tiefe,.10),MA['st'],T.e,.004);return e
def briefmat():
    m=mat('brief',(.72,.66,.54),.82);p=pr(m);uv=N(m,'ShaderNodeUVMap');L(m,bild(m,TU+'brief.png',uv.outputs[0],True),p.inputs['Base Color']);p.inputs['Subsurface Weight'].default_value=.0;po=N(m,'ShaderNodeTexCoord').outputs['Object'];b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.0003;b.inputs['Strength'].default_value=.4;L(m,noi(m,po,260,5),b.inputs['Height']);L(m,b.outputs[0],p.inputs['Normal']);return m
def brief(m,w=.235,h=.120,d=.0035,bau=.004,par=None):
    # liegt in der xy-Ebene, Schrift lesbar fuer den Blick nach -y
    n,k=14,8;V=[];F=[]
    for s_ in(1,0):
        for j in range(k+1):
            for i in range(n+1):
                x,y=(i/n-.5),(j/k-.5);r=(1-(2*x)**4)*(1-(2*y)**4);V.append((-x*w,-y*h*-1*-1,(d/2+bau*.5*r if s_ else -d/2)+bau*.8*(2*x)**2*.5))
    q=lambda s_,i,j:s_*(n+1)*(k+1)+j*(n+1)+i
    for j in range(k):
        for i in range(n):F.append((q(0,i,j),q(0,i+1,j),q(0,i+1,j+1),q(0,i,j+1)));F.append((q(1,i,j),q(1,i,j+1),q(1,i+1,j+1),q(1,i+1,j)))
    for i in range(n):F.append((q(0,i,0),q(1,i,0),q(1,i+1,0),q(0,i+1,0)));F.append((q(0,i,k),q(0,i+1,k),q(1,i+1,k),q(1,i,k)))
    for j in range(k):F.append((q(0,0,j),q(0,0,j+1),q(1,0,j+1),q(1,0,j)));F.append((q(0,n,j),q(1,n,j),q(1,n,j+1),q(0,n,j+1)))
    me=bpy.data.meshes.new('brief');me.from_pydata(V,[],F);u=me.uv_layers.new(name='UVMap')
    for f in me.polygons:
        ob_=f.vertices[0]<(n+1)*(k+1) and all(v<(n+1)*(k+1) for v in f.vertices)
        for l in f.loop_indices:
            v=me.vertices[me.loops[l].vertex_index].co;u.data[l].uv=(.5-v.x/w,.5-v.y/h) if ob_ else (.02,.5)
    me.materials.append(m);me.validate();bpy.context.view_layer.update();o=ob('brief',me,par);return o
def matte(ort,r=.42):
    # Landeplatz: Stoffscheibe mit Saum und Ring, leicht wellig
    m=mat('matte',(.018,.022,.026),.9);p=pr(m);co=N(m,'ShaderNodeTexCoord');ln=N(m,'ShaderNodeVectorMath');ln.operation='LENGTH';mu=N(m,'ShaderNodeVectorMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=(1,1,0);L(m,co.outputs['Object'],mu.inputs[0]);L(m,mu.outputs[0],ln.inputs[0]);d=ln.outputs['Value'];ri=math_(m,'LESS_THAN',math_(m,'ABSOLUTE',math_(m,'SUBTRACT',d,r*.80)),.016);L(m,mixf(m,ri,mixf(m,rng(m,noi(m,co.outputs['Object'],14),.4,.7,0,.5),(.016,.020,.024),(.045,.042,.036)),(.72,.27,.05)),p.inputs['Base Color']);b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.0004;b.inputs['Strength'].default_value=.5;L(m,noi(m,co.outputs['Object'],900,2),b.inputs['Height']);L(m,b.outputs[0],p.inputs['Normal'])
    V=[(0,0,0)];F=[];n,k=96,14;w=lambda a,q:.006*q*math.sin(a*3+1)+.004*q*q*math.sin(a*7)
    for j in range(1,k+1):
        for i in range(n):a=2*math.pi*i/n;q=j/k;V.append((r*q*math.cos(a),r*q*math.sin(a),w(a,q)*(q>.45)*(q-.45)/.55))
    for i in range(n):F.append((0,1+i,1+(i+1)%n))
    for j in range(k-1):
        for i in range(n):F.append((1+j*n+i,1+(j+1)*n+i,1+(j+1)*n+(i+1)%n,1+j*n+(i+1)%n))
    me=bpy.data.meshes.new('m');me.from_pydata(V,[],F);me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*len(F));o=ob('matte',me);o.location=ort;s=o.modifiers.new('s','SOLIDIFY');s.thickness=.004;bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.005,major_segments=96);q=bpy.context.object;q.location=ort;q.scale=(1,1,.8);q.data.materials.append(mat('saum',(.72,.27,.05),.7));return o
_fl=k7.flicken
k7.flicken=lambda sd,gr,n,lod,bl=0,ho=1.:_fl(sd,gr,n,lod,(1 if sd==21 else 0) if bl and gr<1 else bl,ho)   # kleine Kacheln: nur vereinzelt Loewenzahn
def rasen(x0,x1,y0,y1,weg,nah=None,hoch=.5,n=340,gr=.4):
    # Wiese mit Aussparungen: weg = Liste (x,y,halbe Breite, halbe Tiefe)
    wiese(x0,x1,y0,y1,gr=gr,n=int(n*gr*gr/2.56),nah=nah,hoch=hoch,frei=lambda x,y:any(abs(x-a)<b+gr*.5 and abs(y-c)<d+gr*.5 for a,c,b,d in weg))
    wiese_rand=0
REIHE=[(-1.22,-6.4),(-.34,-8.3),(.56,-10.0),(1.48,-11.7),(2.44,-13.3),(3.42,-14.9),(4.42,-16.5)]
def szene(k):
    A=[];JE=[];t0,t1=CU['ABCDEF'.index(k)],CU['ABCDEF'.index(k)+1];U=lambda t:(t-t0)/(t1-t0);W_=lambda t:t-t0
    if k=='A':
        s=himmel(.9,4.6,-.1);gem();T=[Tuer(n,REIHE[i],-.10) for i,n in enumerate(['turm','gleis','klinik','fluss','natur','strom','haus'])];DO=(.44,-3.25)
        rasen(-9,13,-34,0,[(x,y+.25,.85,.6) for x,y in REIHE]+[(*DO,.24,.24)],(-9,0,5),.5);grosswiese(-9,13,-34,0);matte((*DO,.045));d=Drohne((*DO,.050),math.pi+.35,led=2)
        def kam(t):q=ss(-.15,1.1,U(t));return Vector((.10-.10*q,.25-.25*q,1.05+.95*q))+hand(t,.004),(.10,-10,1.05+.25*q),30,5.6,(-.6,-7.5,1.4),0
        A.append(Kam(kam))
    if k=='B':
        s=himmel(.9,5.0,-.1);gem();D_=1.72;O=['gleis','fluss','turm','klinik','natur','strom','haus'];T=[Tuer(n,(-i*D_,0),0) for i,n in enumerate(O)]
        rasen(-15,6,-30,1.6,[(-i*D_,.25,.85,.6) for i in range(7)],(-4,1,9),.5);grosswiese(-15,6,-30,1.6);z=T[0].rz
        def kam(t):
            x=W_(t);f=lambda x:3*(.5*cl(x/6.2)+.5*sum(ss(a,a+1.15,x) for a in(.75,2.35,3.95))/3)
            p=-D_*f(x);return Vector((p+.42,1.86,z-.10))+hand(t,.004),(p-.14,0,z-.16),33,3.2,(p,.02,z),0
        A.append(Kam(kam))
    if k=='C':
        s=himmel(.42,1.1,.1,hoch=5,tint=(.95,.96,1.06));gem();e,_=vorlage('wooden_stool_01',(0,0,0),.35);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();z0=max(s.ray_cast(dg,Vector((x,y,2)),Vector((0,0,-1)))[1].z for x in np.linspace(-.05,.05,4) for y in np.linspace(-.05,.05,4));print('Hocker',round(z0,3),flush=True)
        P=[(-1.32,-5.0),(1.55,-5.6),(-2.95,-7.2),(.30,-9.4),(3.1,-8.0),(-1.45,-11.5),(1.9,-12.0)];T=[Tuer(n,P[i],[-.0,.0,.12,0,-.1,.15,0][i]) for i,n in enumerate(['klinik','fluss','turm','gleis','natur','strom','haus'])]
        rasen(-9,9,-26,1,[(x,y+.25,.85,.6) for x,y in P]+[(0,0,.16,.16)],(-4,1,4),.5);grosswiese(-9,9,-26,1)
        bm=briefmat();g=R(5);y=-.040
        for i in range(7):o=brief(bm,bau=.001);o.scale=(.72,)*3;o.rotation_euler=(-math.pi/2+.10,g.normal()*.02,g.normal()*.03);o.location=(.046+g.normal()*.003,y-i*.0046,z0+.0442)
        ga=mat('garn',(.42,.27,.13),.9);kast((.054,y-.0135,z0+.0445),(.0018,.042,.0905),ga,None,.0008)
        ph=telefon(TU+'schirm/47.jpg',(-.004,.014),.22,math.pi+.05);ph.location.z+=z0;pr(bpy.data.materials['schirm']).inputs['Emission Strength'].default_value=1.7;no=next(x for x in bpy.data.materials['schirm'].node_tree.nodes if x.type=='TEX_IMAGE')
        if os.path.exists(TU+'schirm/47.jpg'):bi=[bpy.data.images.load(f'{TU}schirm/{i:02d}.jpg') for i in range(48)];JE.append(lambda t:setattr(no,'image',bi[min(47,max(0,round(47*(W_(t)-.45)/3.3)))]))
        for i,q in enumerate(T):A.append(lambda t,fr,i=i,q=q:q.an(.0 if W_(t)<1.15+i*.33 else 1.5*ss(1.15+i*.33,1.45+i*.33,W_(t)),fr))
        licht((.55,.65,z0+.55),(0,0,z0+.06),3.2,.30,WARM,1.4);licht((-.6,.5,z0+.5),(0,0,z0+.06),.9,.5,(.80,.88,1))
        def kam(t):e=ss(0,.62,U(t));return Vector((mix(.10,.012,e),mix(.62,.435,e)-.012*U(t),z0+mix(.175,.128,e)))+hand(t,.0009),(mix(.02,-.002,e),.0,z0+mix(.092,.090,e)),45,5.0,(-.004,.018,z0+.08),0
        A.append(Kam(kam))
    if k=='D':
        s=himmel(.46,1.0,.35,hoch=5,tint=(.93,.95,1.08));gem();D_=1.80;O=['turm','fluss','gleis','klinik','natur','strom','haus'];T=[Tuer(n,(.25-i*D_,-i*.55),0) for i,n in enumerate(O)];[q.an(1.5) for q in T]
        rasen(-16,7,-30,3.2,[(.25-i*D_,-i*.55+.25,.85,.6) for i in range(7)],(-5,3,7),.42);grosswiese(-16,7,-30,3.2);bm=briefmat()
        for i,q in enumerate(T):
            b=brief(bm,.324,.185,.004,.007);z=R(40+i).random(6);tl=(.5,1.15,2.75,3.5,3.9,4.3,4.7)[i];x0,y0=q.e.location[:2]
            def fl(t,fr,b=b,z=z,tl=tl,x0=x0,y0=y0):
                x=W_(t)-tl;g=cl((x+1.7)/1.7);e=1-(1-g)**1.7;y=y0+mix(2.5,.52,e) if x<0 else y0+.52-.40*x;h=ZS+.007+.62*(1-ss(.15,1,g))*(.7+.5*z[0]);b.location=(x0+(z[1]-.5)*.16+(z[2]-.5)*.9*(1-e),max(y,y0-.20),h if y>y0-.19 else -3);f=1-g;b.rotation_euler=(-1.0*ss(0,.55,f)+.18*f*math.sin(t*4+z[3]*6),.45*f*math.sin(t*3.1+z[4]*6),(z[5]-.5)*.22+.9*f*(z[2]-.5));kf(b,fr,'location','rotation_euler')
            A.append(fl)
        def kam(t):q=ss(-.1,1.1,U(t));return Vector((-.15-1.75*q,2.35-.75*q,1.22-.06*q))+hand(t,.003),(-1.45-2.0*q,-.45-.85*q,.46),30,4.5,(-1.2-2.0*q,-.1-.9*q,.1),0
        A.append(Kam(kam))
    if k=='E':
        s=himmel(.30,.45,.1,hoch=5,tint=(.92,.95,1.08));gem();T=Tuer('turm',(0,-3.2),0,1);po=portal(T);pass
        rasen(-9,9,-26,2.4,[(0,-2.95,.85,.6)],(-3.5,2,5),.46);grosswiese(-9,9,-26,2.4)
        l=licht((0,-4.15,1.55),(0,0,.25),0,(.90,1.9),(1,.66,.38),1.9);l.visible_camera=False;dunst((0,-1.2,1.3),(5,3.2,2.8),.0015)
        # Tuerblatt bewegt sich minimal weiter: Beim Wechsel von bewegt zu still rechnet Cycles ein Bild mit falschem Licht
        def auf(t,fr):x=W_(t);w=1.41*ss(.35,3.7,x)+.003*max(0,x);T.b.rotation_euler=(0,0,w);kf(T.b,fr,'rotation_euler');l.data.energy=170*ss(.1,1.2,w);l.data.keyframe_insert('energy',frame=fr);T.an(1.4*(1-ss(0,.25,w)),fr)
        A.append(auf);zi=T.rz
        def kam(t):q=ss(-.05,1.1,U(t));return Vector((.10*(1-q),1.75-1.15*q,1.42+.10*q))+hand(t,.004),(0,-3.2,1.36+.06*q),35,4.0,(0,-3.1,1.4),0
        A.append(Kam(kam))
    if k=='F':
        s=himmel(.30,.45,.1,hoch=5,tint=(.92,.95,1.08));gem();P=[(.0,-7.0),(1.56,-7.6),(-1.56,-7.6),(2.74,-9.4),(-2.74,-9.4),(3.8,-11.8),(-3.8,-11.8)];T=[Tuer(n,P[i],-.11*(P[i][0]>0)*(P[i][0])+.11*(P[i][0]<0)*(-P[i][0]),i==0) for i,n in enumerate(['turm','fluss','klinik','gleis','natur','strom','haus'])];[q.an(1.4) for q in T[1:]];T[0].b.rotation_euler=(0,0,1.42);portal(T[0]);DO=(0,-1.10)
        rasen(-10,10,-28,1.4,[(x,y+.25,.85,.6) for x,y in P]+[(*DO,.24,.24)],(-4,1.4,4),.42);grosswiese(-10,10,-28,1.4)
        l=licht((0,-7.95,1.55),(0,-2,.25),130,(.90,1.9),(1,.66,.38),1.9);l.visible_camera=False;dunst((0,-3.2,1.4),(8,7,3.2),.003);matte((*DO,.05));d=Drohne((*DO,.055),math.pi+.32,led=3);licht((.9,.5,1.1),(*DO,.1),5,.6,(.80,.88,1))
        def kam(t):q=ss(-.1,1.15,U(t));return Vector((.16-.08*q,.62+.16*q,.50+.10*q))+hand(t,.003),(0,-3,mix(.95,1.06,q)),28,4.0,(0,-1.05,.12),0
        A.append(Kam(kam))
    return s,A,JE
def grosswiese(x0,x1,y0,y1):
    # weite Flaeche ringsum mit groesseren Flicken
    alt=[o for o in bpy.data.objects if o.name.startswith('boden')]
    for o in alt[1:]:o.hide_render=True
    wiese(-40,40,-96,2.4,n=300,hoch=.5,frei=lambda x,y:x0<x<x1 and y0<y<y1)
    for o in [o for o in bpy.data.objects if o.name.startswith('boden')][1:]:o.hide_render=True
film6.szene=szene
if __name__=='__main__':
    if os.environ.get('ZIEL'):os.makedirs(os.environ['ZIEL'],exist_ok=True)
    if sys.argv[1]=='schnitt':schnitt();sys.exit()
    for k in('ABCDEF' if sys.argv[1]=='alle' else sys.argv[1].split(',')):rechne(k)
