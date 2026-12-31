# Freitags-Reel "Landebahn zu" in Blender/Cycles. Masse in Metern, Blick nach -y ins Abendlicht (+x liegt links im Bild).
# python3 lb.py A,G,B,C,D,E,F|alle|schnitt   Umgebung: W, SP, NUR=Bildnummern, GPU=1, ZIEL, RAU
# Bausteine: ../reel-06-zehntausend-runden/blender (b6, film6, look) und ../reel-07-klartext/k7.py (Pilot, Gras)
import sys,os,random;sys.path[:0]=['/home/claude/klartext','/home/claude/runden','/home/claude/tisch3d']
import k7,film6,look,shutil,time;from k7 import *
LB='/home/claude/landebahn/';BT=60/116.2;T=[b*BT for b in(0,8,20,26,36,50,58)]      # Handy bekommt 7,2 s: gleicher See, diesmal mit Hoverpoint
# Schluessel: Beginn, Ende (s) und Bildbereich. A See, G Bahn (Lichter aus), B Pilot, C leere Bahn, D Kamera steigt, E Handy, F Ende
ZE=dict(A=(0,2.0),G=(2.0,T[1]),B=(T[1],T[2]),C=(T[2],T[3]),D=(T[3],T[4]),E=(T[4],T[5]),F=(T[5],T[6]))
PLAN=dict(A=(0,48),G=(48,99),B=(99,248),C=(248,322),D=(322,446),E=(446,620),F=(620,719))
import inspect;exec(inspect.getsource(b6.telefon).replace('=.0716,.1465,','=.0730,.1580,').replace('sb=w-.0052','sb=w-.0042').replace('992/485','2576/1159'),globals())     # Handy im Seitenverhaeltnis der echten Screenshots
HD='small_harbour_sunset';SAZ,SEL=-97.,4.2      # gewuenschte Sonnenrichtung in der Szene
def welt(ex=-1.2,sonne=3.2,hell=1.,az=SAZ,el=None,saett=1.05,HD=HD,tint=(.93,.99,1.12)):
    bi=bpy.data.images.load(f'{PH}{HD}/{HD}.hdr');w,h=bi.size;p=np.empty(w*h*4,'f4');bi.pixels.foreach_get(p);l=p.reshape(h,w,4)[...,:3].sum(-1);j,i=np.unravel_index(l.argmax(),l.shape);a0=2*math.pi*((i+.5)/w-.5);x0,y0=math.cos(a0),-math.sin(a0);ist=math.degrees(math.atan2(y0,x0));hoch=180*((j+.5)/h-.5)
    s=start(HD,ist-az,hell,saett,tint);s.view_settings.exposure=ex;s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=2048;s.camera.data.clip_end=20000;s.camera.data.clip_start=.02;s.cycles.transparent_max_bounces=24;s.cycles.adaptive_threshold=float(os.environ.get('RAU',.02));s.cycles.sample_clamp_direct=40
    print('Sonne im Foto',round(ist,1),round(hoch,1),flush=True);el=hoch if el is None else el;d=Vector((math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el))))
    q=bpy.data.lights.new('so','SUN');q.energy=sonne;q.color=(1,.66,.36);q.angle=math.radians(.9);o=ob('so',q);o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();return s
# ---------- Rauschen und Netze
def ra(x,y,s=1.,seed=0,n=5):
    g=R(seed);r=np.zeros_like(x,dtype='f8');a=1.;t=0
    for i in range(n):
        for _ in range(3):w=g.random()*6.283;p=g.random()*6.283;r+=a*np.sin((x*math.cos(w)+y*math.sin(w))*s*2**i*g.uniform(.8,1.25)+p)
        t+=a*3;a*=.55
    return r/t*1.8
def gitter(n,X,Y,Z,m,uv=1.):
    r,c=Z.shape;v=np.stack([X,Y,Z],-1).reshape(-1,3).astype('f4');i=np.arange(r*c).reshape(r,c);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);me=bpy.data.meshes.new(n);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(q.size);me.loops.foreach_set('vertex_index',q.ravel().astype('i4'));me.polygons.add(len(q));me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype='i4'));me.polygons.foreach_set('use_smooth',np.ones(len(q),bool));me.update();me.validate();me.materials.append(m);return ob(n,me)
def tex(m,name,was,vec,farbe=False):
    d=PH+name+'/';return bild(m,d+next(x for x in os.listdir(d) if x.startswith(was)),vec,farbe)
def ort_(m,sk,dreh=0):
    g=N(m,'ShaderNodeNewGeometry');mp=N(m,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/sk,)*3;mp.inputs['Rotation'].default_value=(0,0,dreh);L(m,g.outputs['Position'],mp.inputs[0]);return mp.outputs[0],g
def rau_(m,vec,sc,d=5,ro=.5):n=N(m,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=ro;L(m,vec,n.inputs['Vector']);return n.outputs[0]
def nml(m,name,vec,st=1.):n=N(m,'ShaderNodeNormalMap');n.inputs['Strength'].default_value=st;L(m,tex(m,name,'nor_gl',vec),n.inputs['Color']);return n.outputs[0]
def luft(m,Lg=5200.,farbe=(.80,.50,.30),st=.55):
    # Luftperspektive nur fuer Kamerastrahlen
    t=nodes(m);o=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output);src=o.inputs[0].links[0].from_socket;c=N(m,'ShaderNodeCameraData');k=math_(m,'SUBTRACT',1.,math_(m,'EXPONENT',math_(m,'DIVIDE',c.outputs['View Distance'],-Lg)));lp=N(m,'ShaderNodeLightPath');e=N(m,'ShaderNodeEmission');e.inputs[0].default_value=(*farbe,1);e.inputs[1].default_value=st;x=N(m,'ShaderNodeMixShader');L(m,math_(m,'MULTIPLY',k,lp.outputs['Is Camera Ray']),x.inputs[0]);L(m,src,x.inputs[1]);L(m,e.outputs[0],x.inputs[2]);L(m,x.outputs[0],o.inputs[0]);return m
def leucht(n,c,st):
    m=mat(n,(0,0,0),.5);p=pr(m);p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=st;return m
# ---------- See
def hoehe(x,y):
    # Ufer: Wasserlinie bei y=0 mit Buchten, danach flacher Strand und Boeschung
    b=y+1.3*ra(x,x*0+3,.22,3,3)+.35*ra(x,y,.9,4,3);z=np.where(b<0,b*.10,.045*b+.0022*np.clip(b,0,60)**2);return np.minimum(z,3.2+.25*ra(x,y,.08,6,3))+.035*ra(x,y,1.6,5,4)*np.clip((b+1)/3,0,1)+.006*ra(x,y,9.,8,3)
def hz(x,y):return float(hoehe(np.array([x*1.]),np.array([y*1.]))[0])
def strand():
    m=mat('sand',(.3,.25,.2),.9);p=pr(m);v,g=ort_(m,2.2);v2,_=ort_(m,3.1,.7);s=N(m,'ShaderNodeSeparateXYZ');L(m,g.outputs['Position'],s.inputs[0]);n=rau_(m,g.outputs['Position'],.8,6,.6);z=math_(m,'ADD',s.outputs[2],math_(m,'MULTIPLY',math_(m,'SUBTRACT',n,.5),.10))
    nass=rng(m,z,.015,.11,1,0);laub=rng(m,z,.30,.75,0,1);f=mixf(m,laub,tex(m,'damp_beach_sand','Diffuse',v,True),tex(m,'brown_mud_leaves_01','Diffuse',v2,True));f=mixf(m,1.,f,mixf(m,nass,(1.05,1.0,.95),(.36,.34,.33)),'MULTIPLY');L(m,f,p.inputs['Base Color']);L(m,math_(m,'SUBTRACT',.88,math_(m,'MULTIPLY',nass,.70)),p.inputs['Roughness']);no=N(m,'ShaderNodeMix');no.data_type='VECTOR';L(m,laub,no.inputs[0]);L(m,nml(m,'damp_beach_sand',v,1.2),no.inputs[4]);L(m,nml(m,'brown_mud_leaves_01',v2,1.2),no.inputs[5]);L(m,no.outputs[1],p.inputs['Normal'])
    x=np.linspace(-26,26,1041);y=np.r_[np.linspace(-9,14,461),np.linspace(14.3,60,90)];X,Y=np.meshgrid(x,y);gitter('strand',X,Y,hoehe(X,Y),m)
    x=np.linspace(-300,300,301);y=np.linspace(-9,120,120);X,Y=np.meshgrid(x,y);gitter('strand2',X,Y,hoehe(X,Y)-.05-.3*(np.abs(X)<25.5)*(Y<59),m);return m
WZ=[]
def wasser(t0,wind=1.):
    m=mat('wasser',(.010,.020,.022),.035);p=pr(m);p.inputs['IOR'].default_value=1.33;g=N(m,'ShaderNodeNewGeometry');za=N(m,'ShaderNodeValue');WZ.append(za);last=None;cd=N(m,'ShaderNodeCameraData')
    for sc,di,ve in((.16,.16,.25),(.9,.045,.55),(4.2,.0085,1.1),(15,.0016,2.0)):
        mp=N(m,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(sc*.55,sc*1.25,sc);mp.inputs['Rotation'].default_value=(0,0,.25*ve);L(m,g.outputs['Position'],mp.inputs[0]);n=N(m,'ShaderNodeTexNoise');n.noise_dimensions='4D';n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=2.5;n.inputs['Distortion'].default_value=.35;L(m,mp.outputs[0],n.inputs['Vector']);L(m,math_(m,'MULTIPLY',za.outputs[0],ve),n.inputs['W'])
        b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=di*wind;L(m,rng(m,cd.outputs['View Distance'],3/sc,260/sc,1.,.04) if sc>1 else rng(m,cd.outputs['View Distance'],50,900,1.,.35),b.inputs['Strength']);L(m,n.outputs[0],b.inputs['Height'])
        if last:L(m,last.outputs[0],b.inputs['Normal'])
        last=b
    L(m,last.outputs[0],p.inputs['Normal']);L(m,rng(m,cd.outputs['View Distance'],20,500,.03,.16),p.inputs['Roughness'])
    # flacher Rand: Grund scheint durch
    t=nodes(m);o=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL');at=N(m,'ShaderNodeAttribute');at.attribute_name='tief';tr=N(m,'ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.80,.86,.82,1);gl=N(m,'ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.03;L(m,last.outputs[0],gl.inputs['Normal']);fr=N(m,'ShaderNodeFresnel');fr.inputs[0].default_value=1.33;L(m,last.outputs[0],fr.inputs['Normal']);a=N(m,'ShaderNodeMixShader');L(m,fr.outputs[0],a.inputs[0]);L(m,tr.outputs[0],a.inputs[1]);L(m,gl.outputs[0],a.inputs[2]);x=N(m,'ShaderNodeMixShader');L(m,at.outputs['Fac'],x.inputs[0]);L(m,a.outputs[0],x.inputs[1]);L(m,p.outputs[0],x.inputs[2]);L(m,x.outputs[0],o.inputs[0]);luft(m,9000)
    x=np.linspace(-40,40,321);y=np.linspace(-9,6,121);X,Y=np.meshgrid(x,y);q=gitter('wasser_nah',X,Y,X*0,m);q.data.attributes.new('tief','FLOAT','POINT').data.foreach_set('value',np.clip(-hoehe(X,Y)/.55,0,1).astype('f4').ravel())
    for a,b,c,d in((-2500,2500,-440,-9),(-2500,-40,-9,6),(40,2500,-9,6)):q=bpy.data.meshes.new('w');q.from_pydata([(a,c,0),(b,c,0),(b,d,0),(a,d,0)],[],[(0,1,2,3)]);q.materials.append(m);q.attributes.new('tief','FLOAT','POINT').data.foreach_set('value',np.ones(4,'f4'));ob('wasser',q)
    return lambda t,fr:(setattr(za.outputs[0],'default_value',t-t0),za.outputs[0].keyframe_insert('default_value',frame=fr))
# ---------- Pflanzen
def rohre(S,k=5):
    # S: Liste (p0,p1,r0,r1)
    A=np.array([(*a,*b,r,q) for a,b,r,q in S],'f4');n=len(A);d=A[:,3:6]-A[:,:3];d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;h=np.where(np.abs(d[:,2:3])>.9,np.array([[1,0,0.]]),np.array([[0,0,1.]]));u=np.cross(d,h);u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-9;w=np.cross(d,u);an=np.arange(k)*2*math.pi/k;ri=u[:,None]*np.cos(an)[None,:,None]+w[:,None]*np.sin(an)[None,:,None]
    V=np.stack([A[:,None,:3]+ri*A[:,6,None,None],A[:,None,3:6]+ri*A[:,7,None,None]],1).reshape(-1,3);i=np.arange(n)[:,None]*2*k;j=np.arange(k)[None];q=np.stack([i+j,i+(j+1)%k,i+k+(j+1)%k,i+k+j],-1).reshape(-1,4);return V,q
def netz(n,V,q,m,glatt=True):
    me=bpy.data.meshes.new(n);me.vertices.add(len(V));me.vertices.foreach_set('co',np.asarray(V,'f4').ravel());me.loops.add(q.size);me.loops.foreach_set('vertex_index',q.ravel().astype('i4'));me.polygons.add(len(q));me.polygons.foreach_set('loop_start',np.arange(0,q.size,q.shape[1],dtype='i4'));me.polygons.foreach_set('use_smooth',np.full(len(q),glatt));me.update();me.materials.append(m);return me
def kahl(seed,h=14.,tiefe=6,m=None):
    # kahler Winterbaum (Erle/Birke) aus Aesten
    g=random.Random(seed);S=[]
    def ast(p,d,l,r,e):
        n=4 if e<2 else 3
        for i in range(n):
            d=(d+Vector((g.gauss(0,.10+.05*e),g.gauss(0,.10+.05*e),g.gauss(.05,.07)))).normalized();q=p+d*l/n;r2=r*(.86 if e else .84);S.append((p[:],q[:],r,r2));p,r=q,r2
            if e<tiefe and (i or e):
                for _ in range(2 if e<3 else g.choice((1,2,2))):
                    a=g.random()*6.283;s=g.uniform(.45,.95) if e else g.uniform(.6,1.1);u=d.orthogonal().normalized();v=d.cross(u);ast(p,(d*math.cos(s)+(u*math.cos(a)+v*math.sin(a))*math.sin(s)+Vector((0,0,.12))).normalized(),l*g.uniform(.42,.62),r*g.uniform(.42,.6),e+1)
    ast(Vector((0,0,-.02*h)),Vector((g.gauss(0,.04),g.gauss(0,.04),1)),h*.62,h*(.0125 if tiefe>5 and h>2 else .017),0);V,q=rohre(S,4 if tiefe>5 else 3);z=V[:,2].max();return netz('baum',V*h/z,q,m)
def rinde():m=mat('rinde',(.055,.040,.030),.9);co,_=ort_(m,1);L(m,mixf(m,rau_(m,co,3,4),(.030,.022,.017),(.13,.10,.078)),pr(m).inputs['Base Color']);return m
def schilf(seed,n=70,br=1.0,m=None):
    g=R(seed);S=[];B=[];F=[]
    def blatt(p,d,l,b):
        s=np.cross(d,(0,0,1.));s/=np.linalg.norm(s)+1e-6;i0=len(B);k=7
        for i in range(k+1):t=i/k;w=b*math.sin(math.pi*min(1,t*.85+.15))**.7*(1-t*.6);c=p+d*l*t+np.array((0,0,-.55*l*t*t));B.append(c-s*w);B.append(c+s*w)
        for i in range(k):a=i0+2*i;F.append((a,a+1,a+3,a+2))
    for _ in range(n):
        p=np.array((*g.uniform(-br,br,2),-.4));h=g.uniform(1.5,2.6);nei=np.array((g.normal(.10,.09),g.normal(0,.09),0));P=[p+np.array((0,0,h*t))+nei*h*t*t for t in np.linspace(0,1,7)]
        for a,b in zip(P,P[1:]):S.append((a,b,.0042,.0034))
        for t in g.uniform(.3,.92,5):
            a=g.random()*6.283;blatt(p+np.array((0,0,h*t))+nei*h*t*t,np.array((math.cos(a)*.75,math.sin(a)*.75,.75)),g.uniform(.25,.5),.009)
        if g.random()<.75:
            for _ in range(34):a=g.random()*6.283;t=g.random();blatt(P[-1]+np.array((nei[0]*.2*t,nei[1]*.2*t,.24*t-.06)),np.array((math.cos(a)*.35+.25,math.sin(a)*.35,.75)),g.uniform(.05,.13)*(1.1-.6*t),.0028)
    V,q=rohre(S,3);k=len(V);return netz('schilf',np.r_[V,np.array(B)],np.r_[q,np.array(F)+k],m)
def stroh():
    m=mat('stroh',(.42,.30,.15),.75);v,_=ort_(m,1);f=mixf(m,rau_(m,v,2.3,3),(.26,.17,.08),(.60,.46,.25));p=pr(m);L(m,f,p.inputs['Base Color']);t=N(m,'ShaderNodeBsdfTranslucent');L(m,f,t.inputs[0]);x=N(m,'ShaderNodeMixShader');x.inputs[0].default_value=.55;L(m,p.outputs[0],x.inputs[1]);L(m,t.outputs[0],x.inputs[2]);L(m,x.outputs[0],next(q for q in m.node_tree.nodes if q.type=='OUTPUT_MATERIAL').inputs[0]);return m
def gras_trocken(sat=.75,hue=.445,val=1.5):
    for m in bpy.data.materials:
        if not m.name.startswith('grass_medium') or 'tr' in m or not m.node_tree:continue
        t=m.node_tree;p=next((x for x in t.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if not p or not p.inputs['Base Color'].is_linked:continue
        m['tr']=1;q=p.inputs['Base Color'].links[0].from_socket;h=N(m,'ShaderNodeHueSaturation');h.inputs['Hue'].default_value=hue;h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val;L(m,q,h.inputs['Color']);L(m,mixf(m,.35,h.outputs[0],(.42,.31,.16)),p.inputs['Base Color'])
def graeser(orte,lod='LOD0',n=130,gr=1.1,hoch=.9,sorten=3):
    CA.clear();S=[flicken(40+i,gr,n,lod,0,hoch) for i in range(sorten)];gras_trocken();g=R(9)
    for x,y in orte:o=ob('gras',S[g.integers(sorten)]);o.location=(x,y,hz(x,y)-.02);o.rotation_euler=(0,0,g.random()*6.28);o.scale=(g.uniform(.8,1.25),)*3
def see(k,hin=True):
    strand();A=[wasser(ZE[k][0])];g=R(21);st=stroh();S=[schilf(i,80,.9,st) for i in range(4)]
    for s in(1,-1):
        for i in range(70):
            y=-1.2-abs(g.normal(0,2.2));x=s*(1.9-.16*y+abs(g.normal(0,1))*2.2+i*.12);o=ob('schilf',S[g.integers(4)]);o.location=(x,y,min(0,hz(x,y)));o.rotation_euler=(0,0,g.random()*6.28);o.scale=(g.uniform(.8,1.12),)*3
    for x,y,q in((1.05,-2.3,.72),(1.7,-1.7,.8),(-1.55,-3.6,.8),(2.3,-3.2,1),(-2.3,-4.4,1),(-2.0,-2.6,.85))if k!='E' else():o=ob('schilf',S[g.integers(4)]);o.location=(x,y,-.25);o.scale=(q*.6,q*.6,q);o.rotation_euler=(0,0,g.random()*6)
    P=[(x,y) for x in np.arange(-13,13,.95) for y in np.arange(4.2,13,.95)];P=[(x+g.normal(0,.25),y+g.normal(0,.25)) for x,y in P if ra(np.array([x]),np.array([y]),.5,31,3)[0]+(y-6.5)*.22+abs(x)*.05>.15];graeser(P)
    kies(g);
    if hin:ferne(k in 'DEF')          # A und B ohne Flughafen, sonst verraten die Lichter die Aufloesung
    return A
def kies(g,n=900):
    m=mat('kies',(.22,.20,.18),.55);oi=N(m,'ShaderNodeObjectInfo');L(m,mixf(m,oi.outputs['Random'],(.10,.095,.09),(.42,.36,.30)),pr(m).inputs['Base Color']);bs=[]
    for i in range(4):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1,location=(0,0,-60));b=bpy.context.object;c=np.empty(len(b.data.vertices)*3,'f4');b.data.vertices.foreach_get('co',c);c=c.reshape(-1,3);c*=(1+.22*ra(c[:,0]*2+i,c[:,1]*2+c[:,2],1.3,i,3))[:,None]*np.array((1,.75,.5));b.data.vertices.foreach_set('co',c.astype('f4').ravel());b.data.polygons.foreach_set('use_smooth',[True]*len(b.data.polygons));b.data.materials.append(m);bs.append(b.data)
    for i in range(n):x=g.normal(0,4);y=abs(g.normal(0,1.6))-.6;r=.003+.010*g.random()**4;o=ob('kies',bs[i%4]);o.location=(x,y,hz(x,y)+r*.2);o.scale=(r,)*3;o.rotation_euler=(g.normal(0,.3),g.normal(0,.3),g.random()*6.28)
# ---------- Gegenufer, Felder, Flughafen in der Ferne
RW=-1500.                                    # Schwelle der Bahn; die Bahn liegt in Verlaengerung ueber den See
def lampen(n,P,r,m,seg=1):
    if not len(P):return
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=seg,radius=r,location=(0,0,0));b=bpy.context.object;b.data.materials.append(m);me=bpy.data.meshes.new(n);me.from_pydata([tuple(p) for p in P],[],[]);o=ob(n,me);b.parent=o;o.instance_type='VERTS';o.show_instancer_for_render=False;return o
def ferne(flughafen=True):
    g=R(5);b=np.linspace(-1,1,241);x=np.sign(b)*np.abs(b)**2.2*7000;y=-np.r_[np.linspace(424,470,24),np.linspace(480,9000,300)];X,Y=np.meshgrid(x,y);Z=np.clip((-Y-424)*.10,-.4,2.0)+.6*ra(X,Y,.006,2,3)*np.clip((-Y-440)/200,0,1)
    m=mat('felder',(.1,.09,.05),.95);v,ge=ort_(m,1);vo=N(m,'ShaderNodeTexVoronoi');vo.distance='CHEBYCHEV';vo.inputs['Scale'].default_value=.0036;L(m,v,vo.inputs['Vector']);se=N(m,'ShaderNodeSeparateColor');L(m,vo.outputs['Color'],se.inputs[0]);f=mixf(m,rng(m,se.outputs[0],.45,.55,0,1),(.050,.062,.022),(.105,.078,.048));f=mixf(m,rng(m,se.outputs[1],.6,.7,0,1),f,(.150,.115,.062));f=mixf(m,.55,f,mixf(m,rau_(m,v,.03,7,.65),(.4,.4,.4),(1.5,1.5,1.5)),'MULTIPLY');L(m,f,pr(m).inputs['Base Color']);luft(m);gitter('felder',X,Y,Z,m)
    ri=luft(rinde());BA=[kahl(60+i,1,6,ri) for i in range(6)];bu=[kahl(80+i,1,4,ri) for i in range(3)]
    n=0
    for i in range(1500):
        x=g.uniform(-420,420);y=-430-abs(g.normal(0,26));d=ra(np.array([x]),np.array([0.]),.02,12,3)[0]
        if g.random()>.60+.35*d:continue
        o=ob('ba',BA[g.integers(6)]);h=g.uniform(9,17)*(1+.12*d);o.scale=(h*g.uniform(.85,1.15),h*g.uniform(.85,1.15),h);o.location=(x,y,.6);o.rotation_euler=(0,0,g.random()*6.28);n+=1
    for i in range(900):x=g.uniform(-420,420);o=ob('bu',bu[g.integers(3)]);h=g.uniform(2,5);o.scale=(h*1.5,h*1.5,h);o.location=(x,-428-abs(g.normal(0,14)),.3);o.rotation_euler=(0,0,g.random()*6.28)
    for i in range(26):          # Feldgehoelze und Hecken, Anfluggrundlinie bleibt frei
        cx=g.choice((-1,1))*g.uniform(170,1500);cy=-g.uniform(700,5200);w=g.random()*3.14;l=g.uniform(40,220)
        for j in range(int(l/5)):q=g.uniform(-l,l);o=ob('ba',BA[g.integers(6)]);h=g.uniform(8,15);o.scale=(h,h,h);o.location=(cx+math.cos(w)*q+g.normal(0,5),cy+math.sin(w)*q*.4+g.normal(0,5),1.6);o.rotation_euler=(0,0,g.random()*6.28)
    if flughafen:airport(g)
def kasten(n,x,y,z,a,b,c,m):bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+c/2));o=bpy.context.object;o.name=n;o.scale=(a,b,c);bpy.ops.object.transform_apply(location=False,scale=True);o.data.materials.append(m);return o
def airport(g):
    be=luft(mat('beton_f',(.24,.23,.21),.75));w=luft(mat('strich_f',(.75,.74,.70),.6));z0=2.4;LE=3000
    kasten('bahn',0,RW-LE/2,z0,60,LE,.10,be);kasten('rollweg',190,RW-LE/2,z0,28,LE,.09,be);kasten('vorfeld',420,RW-1500,z0,330,900,.09,be)
    for i in range(8):kasten('rq',95,RW-60-i*410,z0,170,26,.095,be)
    for i in range(12):kasten('kl',-22+4*i,RW-28,z0+.1,1.9,40,.02,w)
    for i in range(58):kasten('ml',0,RW-90-i*50,z0+.1,1.2,30,.02,w)
    ws=luft(leucht('l_weiss',(1,.86,.62),60));gr=luft(leucht('l_gruen',(.10,1,.45),60));bl=luft(leucht('l_blau',(.10,.28,1),45));ro=luft(leucht('l_rot',(1,.05,.02),70));P=[]
    for i in range(51):P+=[(-31,RW-i*60,z0+.9),(31,RW-i*60,z0+.9)]
    lampen('rand',P,1.0,ws);lampen('mitte',[(0,RW-i*30,z0+.6) for i in range(100)],.42,ws);lampen('schwelle',[(-30+3*i,RW+2,z0+.8) for i in range(21)],.62,gr)
    lampen('anflug',[(x,RW+30*i,z0+2.0) for i in range(1,31) for x in((-1.6,0,1.6) if i%5 else np.linspace(-15,15,11))],.55,ws);lampen('roll',[(x,RW-i*45,z0+.6) for i in range(66) for x in(174,206)],.45,bl)
    # Empfangsgebaeude, Turm, Hallen: neutrale Formen
    pu=luft(mat('putz',(.36,.36,.36),.7));gl=mat('glasband',(.03,.04,.05),.15);v,_=ort_(gl,1);br=N(gl,'ShaderNodeTexBrick');br.inputs['Scale'].default_value=.25;L(gl,v,br.inputs[0]);p=pr(gl);p.inputs['Emission Color'].default_value=(1,.72,.38,1);L(gl,rng(gl,rau_(gl,v,.09,2),.42,.6,.5,5.5),p.inputs['Emission Strength']);luft(gl)
    for i in range(5):kasten('halle',560,RW-1130-i*165,z0,70,150,14+2*(i%2),pu);kasten('band',524.6,RW-1130-i*165,z0+3,.5,146,6,gl);kasten('bandv',560,RW-1130-i*165+75.2,z0+3,66,.5,6,gl)
    bpy.ops.mesh.primitive_cylinder_add(radius=5,depth=44,location=(330,RW-820,z0+22));bpy.context.object.data.materials.append(pu);bpy.ops.mesh.primitive_cone_add(radius1=7,radius2=10.5,depth=7,location=(330,RW-820,z0+47.5));bpy.context.object.data.materials.append(gl);bpy.ops.mesh.primitive_cylinder_add(radius=11,depth=1.4,location=(330,RW-820,z0+51.7));bpy.context.object.data.materials.append(pu);lampen('turm',[(330,RW-820,z0+56)],1.0,ro)
    f=flieger();
    for i in range(6):o=ob('fl',f);o.location=(470,RW-1090-i*150,z0);o.rotation_euler=(0,0,0)
    na=luft(leucht('l_natrium',(1,.55,.20),45));lampen('vorfeldlicht',[(280+60*(i%2),RW-1050-i*75,z0+22) for i in range(12)],.9,na)
def flieger():
    import flugzeug as fz;ms=dict(rumpf=fz.rumpf(),fluegel=fz.stoff('fz_fluegel',(.50,.52,.54),.32,.15),metall=fz.stoff('fz_metall',(.55,.56,.58),.25,.6),dunkel=fz.stoff('fz_dunkel',(.02,.02,.022),.5));f=fz.stoff('fz_f',(.13,.16,.20),.25,0,.5);return fz.modell(f,ms)
def zone(yv=-150,hoch=260,halb=1000,st=1.):
    # amtliche Form in Verlaengerung der Bahn: gerade Kante quer ueber dem Wasser
    m=bpy.data.materials.new('zone');t=nodes(m);t.nodes.clear();ou=N(m,'ShaderNodeOutputMaterial');tr=N(m,'ShaderNodeBsdfTransparent');em=N(m,'ShaderNodeEmission');em.inputs[0].default_value=(1,.045,.012,1);g=N(m,'ShaderNodeNewGeometry');s=N(m,'ShaderNodeSeparateXYZ');L(m,g.outputs['Position'],s.inputs[0]);x,y,z=s.outputs;k=N(m,'ShaderNodeValue');k.name='kraft';k.outputs[0].default_value=st
    li=lambda v,w,b:math_(m,'LESS_THAN',math_(m,'ABSOLUTE',math_(m,'SUBTRACT',math_(m,'FRACT',math_(m,'ADD',math_(m,'DIVIDE',v,w),.5)),.5)),b/w/2);auf=math_(m,'MULTIPLY',k.outputs[0],1.);fr=rng(m,math_(m,'DIVIDE',z,hoch),0,1,1,0);fr=math_(m,'POWER',fr,2.2);fu=math_(m,'POWER',rng(m,z,0,9,1,0),2.5)
    r=math_(m,'ADD',math_(m,'MULTIPLY',math_(m,'MAXIMUM',li(z,20,.16),li(math_(m,'ADD',x,y),20,.16)),.55),math_(m,'ADD',.16,math_(m,'MULTIPLY',fu,1.5)));L(m,math_(m,'MULTIPLY',math_(m,'MULTIPLY',r,fr),auf),em.inputs[1]);ad=N(m,'ShaderNodeAddShader');tr.inputs[0].default_value=(1,.93,.90,1);L(m,tr.outputs[0],ad.inputs[0]);L(m,em.outputs[0],ad.inputs[1]);L(m,ad.outputs[0],ou.inputs[0])
    ye=RW-3000-5000;V=[];F=[]
    for (a,b),(c,d) in(((-halb,yv),(halb,yv)),((halb,yv),(halb,ye)),((-halb,ye),(-halb,yv))):i=len(V);V+=[(a,b,0),(c,d,0),(c,d,hoch),(a,b,hoch)];F.append((i,i+1,i+2,i+3))
    me=bpy.data.meshes.new('zone');me.from_pydata(V,[],F);me.materials.append(m);o=ob('ZONE',me);o.visible_shadow=False;o.visible_diffuse=False
    ka=leucht('kante',(1,.20,.05),5);kb=kasten('kante',0,yv,.02,2*halb,.35,.12,ka);kb.visible_shadow=False;return o,k,ka,kb
# ---------- Landebahn aus der Naehe
def bahn(k,nass=.55):
    g=R(2);BR=45;LN=2400;m=mat('bahn',(.2,.2,.2),.8);p=pr(m);v,ge=ort_(m,6.0);v2,_=ort_(m,2.6,.4);s=N(m,'ShaderNodeSeparateXYZ');L(m,ge.outputs['Position'],s.inputs[0]);x,y=s.outputs[0],s.outputs[1];wp=ge.outputs['Position']
    f=mixf(m,.8,tex(m,'concrete_floor_worn_001','Diffuse',v,True),tex(m,'asphalt_02','Diffuse',v2,True));f=mixf(m,1.,f,mixf(m,rau_(m,wp,.12,6,.62),(.30,.32,.36),(.62,.63,.66)),'MULTIPLY')
    fu=lambda a,w,b:math_(m,'LESS_THAN',math_(m,'ABSOLUTE',math_(m,'SUBTRACT',math_(m,'FRACT',math_(m,'DIVIDE',a,w)),.5)),b/w/2);fug=math_(m,'MAXIMUM',fu(math_(m,'ADD',x,3.75),7.5,.035),fu(y,7.5,.035));f=mixf(m,math_(m,'MULTIPLY',fug,.8),f,(.012,.012,.013))
    # Gummiabrieb: lange dunkle Spuren links und rechts der Mitte
    mp=N(m,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(2.2,.012,1);L(m,wp,mp.inputs[0]);gu=rng(m,rau_(m,mp.outputs[0],1.,6,.7),.44,.62,0,1);ab=math_(m,'ABSOLUTE',x);gu=math_(m,'MULTIPLY',gu,rng(m,math_(m,'ABSOLUTE',math_(m,'SUBTRACT',ab,4.2)),1.0,5.0,1,0));f=mixf(m,math_(m,'MULTIPLY',gu,.72),f,(.012,.012,.013));L(m,f,p.inputs['Base Color'])
    pf=rng(m,rau_(m,wp,.035,5,.5),.44,.66,.05,nass);L(m,math_(m,'SUBTRACT',.78,math_(m,'MULTIPLY',pf,1.12)),p.inputs['Roughness']);bu=N(m,'ShaderNodeBump');bu.inputs['Distance'].default_value=.004;L(m,math_(m,'SUBTRACT',1.,pf),bu.inputs['Strength']);L(m,rau_(m,wp,55,4),bu.inputs['Height']);L(m,bu.outputs[0],p.inputs['Normal'])
    kasten('bahn',0,-LN/2+60,-.2,BR+15,LN,.2,m)
    # Markierungen: abgenutzte Farbe
    q=mat('farbe',(.62,.61,.57),.55);vq,gq=ort_(q,1);o=next(z for z in nodes(q).nodes if z.type=='OUTPUT_MATERIAL');mx=N(q,'ShaderNodeMixShader');L(q,rng(q,rau_(q,vq,7,8,.75),.30,.40,.25,1),mx.inputs[0]);tr=N(q,'ShaderNodeBsdfTransparent');L(q,tr.outputs[0],mx.inputs[1]);L(q,pr(q).outputs[0],mx.inputs[2]);L(q,mx.outputs[0],o.inputs[0]);L(q,mixf(q,rau_(q,vq,.8,5),(.50,.49,.46),(.70,.69,.65)),pr(q).inputs['Base Color'])
    def fl(x0,x1,y0,y1):me=bpy.data.meshes.new('f');me.from_pydata([(x0,y0,.004),(x1,y0,.004),(x1,y1,.004),(x0,y1,.004)],[],[(0,1,2,3)]);me.materials.append(q);ob('f',me)
    for i in range(46):fl(-.45,.45,-70-i*50-30,-70-i*50)
    for i in range(6):
        for sx in(1,-1):fl(sx*(2.6+3.4*i)-.9,sx*(2.6+3.4*i)+.9,-50,-20)
    for sx in(1,-1):
        fl(sx*22.2-.45,sx*22.2+.45,-LN+60,60);fl(sx*9-1.6,sx*9+1.6,-215,-155)
        for j in range(3):fl(sx*(9+j*2.6)-.9,sx*(9+j*2.6)+.9,-395,-372)
    # Leuchten: Gehaeuse am Rand, flache Leuchten in der Mitte
    al=mat('gehaeuse',(.75,.45,.05),.45,0);du=mat('fuss',(.05,.05,.05),.5);LI=mat('lampe',(.5,.5,.5),.15);pl=pr(LI);ge=N(LI,'ShaderNodeNewGeometry');sp=N(LI,'ShaderNodeSeparateXYZ');L(LI,ge.outputs['Position'],sp.inputs[0]);sw=N(LI,'ShaderNodeValue');L(LI,math_(LI,'MULTIPLY',math_(LI,'GREATER_THAN',sp.outputs[1],sw.outputs[0]),420),pl.inputs['Emission Strength']);pl.inputs['Emission Color'].default_value=(1,.80,.52,1)
    def teil(fu_,m_,**kw):fu_(**kw);o=bpy.context.object;o.data.materials.append(m_);o.data.polygons.foreach_set('use_smooth',[len(z.vertices)==4 for z in o.data.polygons]);return o
    C=bpy.ops.mesh.primitive_cylinder_add
    for i in range(38):
        for sx in(1,-1):
            for r,h,z,m_ in((.17,.03,.015,du),(.045,.26,.15,du),(.12,.10,.32,al),(.11,.16,.45,LI)):teil(C,m_,vertices=20,radius=r,depth=h,location=(sx*24.6,-6-i*60,z))
    for i in range(150):teil(C,du,vertices=20,radius=.15,depth=.024,location=(.75,-9-i*15,.012));teil(C,LI,vertices=16,radius=.085,depth=.045,location=(.75,-9-i*15+.05,.015))
    # Gras neben der Bahn und Horizont
    er=mat('rasen',(.06,.065,.028),.95);v,_=ort_(er,1);L(er,mixf(er,rau_(er,v,.35,8,.7),(.035,.040,.015),(.15,.115,.055)),pr(er).inputs['Base Color']);luft(er);me=bpy.data.meshes.new('r');me.from_pydata([(-6000,-9000,-.10),(6000,-9000,-.10),(6000,200,-.10),(-6000,200,-.10)],[],[(0,1,2,3)]);me.materials.append(er);ob('r',me)
    CA.clear();S=[flicken(50+i,1.7,150,'LOD2',0,.75) for i in range(3)];gras_trocken()
    for sx in(1,-1):
        for i in range(60):
            for j in range(9):o=ob('g',S[g.integers(3)]);o.location=(sx*(31.0+j*1.5),2-i*1.6,-.10);o.rotation_euler=(0,0,g.random()*6.28)
    ri=luft(rinde());BA=[kahl(60+i,1,5,ri) for i in range(5)]
    for i in range(1300):x=g.uniform(-1100,1100);h=g.uniform(8,16);o=ob('ba',BA[g.integers(5)]);o.scale=(h,h,h);o.location=(x,-2750-g.uniform(0,90),0);o.rotation_euler=(0,0,g.random()*6.28)
    # Windsack
    kasten('mast',-37,-62,0,.12,.12,6.2,mat('mast',(.6,.6,.6),.4,.6));V=[];F=[];n=20;rot=[mat('sack_o',(.80,.16,.02),.8),mat('sack_w',(.75,.74,.70),.8)];w=(math.cos(-.5),math.sin(-.5))
    for i in range(26):
        t=i/25;r=.45-.25*t;cx=-37+w[0]*3.4*t;cy=-62+w[1]*3.4*t;cz=6.0-.95*t**1.6+.05*math.sin(t*9)
        for j in range(n):a=j/n*2*math.pi;rr=r*(1+.05*math.sin(3*a+t*14));V.append((cx-w[1]*rr*math.cos(a),cy+w[0]*rr*math.cos(a),cz+rr*math.sin(a)))
    MI=[]
    for i in range(25):
        for j in range(n):F.append((i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j));MI.append((i//5)%2)
    me=bpy.data.meshes.new('sack');me.from_pydata(V,[],F);[me.materials.append(z) for z in rot];me.polygons.foreach_set('material_index',MI);me.polygons.foreach_set('use_smooth',[True]*len(F));ob('sack',me);return sw
def led(d,an=1):
    # Positionslichter der Drohne leicht an
    for o in d.neu:
        if o.type=='MESH':
            for q in o.material_slots:
                if q.material and q.material.name.startswith('led') and pr(q.material):pr(q.material).inputs['Emission Strength'].default_value=8*an
def still(d,w=(.4,1.9,2.6,.9)):
    for x,n in zip(w,list(d.p)):d.p[n].rotation_euler=(0,0,x)
def fluglage(d,f,A):
    d.w.rotation_mode='XYZ'
    def g(t,fr):p,r=f(t);d.w.location=Vector(p)+hand(t*1.5,.006);d.w.rotation_euler=(r[0]+.02*math.sin(t*1.7),r[1]+.02*math.sin(t*1.3),r[2]);kf(d.w,fr,'location','rotation_euler')
    A.append(g)
def szene(k):
    t0,t1=ZE[k];U=lambda t:(t-t0)/(t1-t0);A=[];JE=[]
    if k in'GC':
        s=welt(float(os.environ.get('BEX',-1.5 if k=='G' else -1.3)),0,1.,float(os.environ.get('BAZ',180)),HD=os.environ.get('BHD','rural_winter_roadside'),tint=(.90,.98,1.16));sw=bahn(k)
        if k=='G':
            def aus(t,fr):q=ss(.35,1.75,t-t0);sw.outputs[0].default_value=mix(-2400,40,q**.35);sw.outputs[0].keyframe_insert('default_value',frame=fr)
            A.append(aus);A.append(Kam(lambda t:(Vector((0,20-3*U(t),4.6))+hand(t,.010),(0,-300,9.5),62,8,(0,-160,0),0)))
        else:
            sw.outputs[0].default_value=1e5;A.append(Kam(lambda t:(Vector((0,14-22*U(t),mix(1.1,3.4,ss(0,1,U(t)))))+hand(t,.006),(0,-200-22*U(t),mix(5.5,8,U(t))),50,8,(0,-60-22*U(t),0),0)))
        return s,A,JE
    if k=='A':
        s=welt();A+=see(k);d=Drohne((0,0,0));props(d,A);led(d);fluglage(d,lambda t:((.05,-.35-.25*t,.45+.52*t+.10*t*t),(.05,0,math.pi+.45)),A)
        A.append(Kam(lambda t:(Vector((-.10,1.15,.72+.10*t))+hand(t,.005),(.02,-3,1.0+.62*t),36,3.2,(.05,-.35-.25*t,.5+.55*t),0)))
    if k=='B':
        s=welt();A+=see(k);pilot((.42,2.7,hz(.42,2.7)-.01),.06);d=Drohne((0,0,0));props(d,A);led(d,3);fluglage(d,lambda t:((-.75-.35*(t-t0),-9.5-1.2*(t-t0),4.0+1.15*(t-t0)),(.07,0,math.pi+.2)),A)
        def kam(t):q=ss(-.1,1.1,U(t));return Vector((.10,8.2-1.2*q,2.15+.10*q))+hand(t,.006),(-.10,-8,3.1+1.7*q),36,4.0,(.42,2.7,1.4),0
        A.append(Kam(kam))
    if k=='D':
        s=welt(-1.55);A+=see(k);o,kr,ka,kb=zone();ri=rinde()
        for i,(x,y,h) in enumerate(((5.6,-1.2,13),(-6.4,-3.0,15),(9.5,-6,16),(-10.5,-1.0,14),(7.6,1.8,12))):b=ob('uferbaum',kahl(30+i,h,6,ri));b.location=(x,y,hz(x,y) if y>-3 else -.1);b.rotation_euler=(0,0,i*1.7)
        d=Drohne((0,0,0));props(d,A);led(d,6);fluglage(d,lambda t:((-13,-172,46),(0,0,math.pi)),A)
        def an(t,fr):q=ss(1.7,3.0,t-t0);kr.outputs[0].default_value=q*2.6;kr.outputs[0].keyframe_insert('default_value',frame=fr);p=pr(ka).inputs['Emission Strength'];p.default_value=7*q;p.keyframe_insert('default_value',frame=fr);kb.scale=(max(.0001,ss(1.75,2.7,t-t0)),1 if t-t0>1.76 else .001,1 if t-t0>1.76 else .001);kf(kb,fr,'scale')
        A.append(an)
        def kam(t):q=ss(-.05,.92,U(t));return Vector((.4,9-3*q,1.9+56*q))+hand(t,.02),(60*q,-430-700*q,8-22*q),mix(33,42,q),8,(0,-150,10),0
        A.append(Kam(kam))
    if k=='E':
        s=welt(-1.0,2.6);A+=see(k);z=hz(0,1.9);d=Drohne((-.02,1.80,z-.004),2.95);still(d);ph=telefon(LB+'schirm/47.jpg',(-.012,2.075),.30,math.pi-.10);ph.location.z+=hz(-.012,2.075)-.004
        # Schaerfe auf dem Handy; Blick nach -y, das Handy zeigt nach +y
        no=next(x for x in bpy.data.materials['schirm'].node_tree.nodes if x.type=='TEX_IMAGE');pr(bpy.data.materials['schirm']).inputs['Emission Strength'].default_value=2.2;bi=[bpy.data.images.load(f'{LB}schirm/{i:02d}.jpg') for i in range(48)];JE.append(lambda t:setattr(no,'image',bi[min(47,max(0,round(47*cl((t-t0-2.7)/1.1))))]))
        licht((.7,2.9,z+.7),(0,2,z+.05),2.2,.5,(.85,.92,1))
        def kam(t):e=.42*ss(0,.30,U(t))+.58*ss(.44,.66,U(t));n=ss(.46,.70,U(t));return Vector((mix(-.13,-.018,e),mix(2.68,2.49,e)-.115*n,z+mix(.20,.130,e)-.030*n))+hand(t,.0008),(mix(-.03,-.010,e),2.06,z+mix(.090,.080,e)-.022*n),52,7,(-.012,2.08,z+.075-.03*n),0
        A.append(Kam(kam))
    if k=='F':
        s=welt();A+=see(k);z=hz(-.12,1.5);d=Drohne((-.12,1.5,z-.004),math.pi+.5);still(d);led(d,0)
        f=ob('flieger',flieger());li_=[leucht('n_rot',(1,.03,.02),220),leucht('n_gruen',(.03,1,.25),220),leucht('n_weiss',(1,.95,.85),420)]
        for x,y,zz,q in((-22,17.6,6.2,0),(-22,-17.6,6.2,1),(-37.4,0,4.6,2),(-15,0,6.4,0)):bpy.ops.mesh.primitive_uv_sphere_add(radius=.16,location=(x,y,zz));o=bpy.context.object;o.data.materials.append(li_[q]);o.parent=f
        # Landeanflug weit hinter dem Gegenufer, quer durchs Bild
        def fl(t,fr):x=t-t0;p=Vector((21-1.0*x,-140-58*x,2.4+.0524*(1360-58*x)));f.location=p;f.rotation_euler=(.01*math.sin(x*1.3),-.05,-math.pi/2);kf(f,fr,'location','rotation_euler')
        A.append(fl);A.append(Kam(lambda t:(Vector((-.02,2.55-.10*ss(0,1,U(t)),z+.22+.05*U(t)))+hand(t,.002),(-.06,-3,z+.86),36,11,(-.12,1.4,z+.08),0)))
    return s,A,JE
def rechne(k):
    a,b=PLAN[k];F=list(range(a,b));ZI=os.environ.get('ZIEL');ti,tn=int(os.environ.get('CLOUD_RUN_TASK_INDEX',0)),int(os.environ.get('CLOUD_RUN_TASK_COUNT',1))
    if os.environ.get('NUR'):F=[i for i in map(int,os.environ['NUR'].replace(';',',').split(',')) if a<=i<b]
    F=[i for i in F if i in TEIL];da=lambda i:f'{ZI or AUS}/f{i:04d}.jpg';F=[i for i in F if os.environ.get('NEU') or not os.path.exists(da(i))]
    if not F:return
    Z=time.time();WZ.clear();s,A,JE=szene(k);s.cycles.use_animated_seed=False
    for i in sorted({j for f in F for j in(f-1,f,f+1,f+2)}):
        for g in A:g(max(ZE[k][0],i/FPS),i)
    lin_alle();s.render.motion_blur_position='START';print(k,'Aufbau',round(time.time()-Z,1),'s',flush=True)
    for i in F:
        Z=time.time();s.frame_set(i)
        for g in JE:g(i/FPS)
        s.cycles.seed=i;f=f'{AUS}/f{i:04d}.png';s.render.filepath=f;bpy.ops.render.render(write_still=True);look.ent(f,f[:-3]+'jpg',i,W)
        if ZI:shutil.copyfile(f[:-3]+'jpg',da(i))
        os.remove(f);print('BILD',k,i,round(time.time()-Z,1),'s',flush=True)
if __name__=='__main__':
    if os.environ.get('ZIEL'):os.makedirs(os.environ['ZIEL'],exist_ok=True)
    if sys.argv[1]=='schnitt':film6.schnitt();sys.exit()
    G=dict(A=1.,G=.7,B=1.,C=.7,D=1.,E=1.,F=1.);al=[i for k in 'AGBCDEF' for i in range(*PLAN[k])]
    if os.environ.get('NUR'):al=[i for i in al if str(i) in os.environ['NUR'].replace(';',',').split(',')]
    ge=np.cumsum([G[next(k for k in PLAN if PLAN[k][0]<=i<PLAN[k][1])] for i in al]);ti,tn=int(os.environ.get('CLOUD_RUN_TASK_INDEX',0)),int(os.environ.get('CLOUD_RUN_TASK_COUNT',1));TEIL={i for i,w in zip(al,ge) if ti<=(w-1e-6)/ge[-1]*tn<ti+1}
    for k in('AGBCDEF' if sys.argv[1]=='alle' else sys.argv[1].split(',')):rechne(k)
