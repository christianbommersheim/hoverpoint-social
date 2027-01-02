# Reel 12 "Die Sanduhr" (Blender/Cycles). python3 s12.py A,B,C,D,E,F|alle|schnitt   Umgebung wie film6.py
# Masse in Metern. Kamera blickt nach +y. Sanduhr haengt in zwei Ringen auf Rollen und dreht sich in der Bildebene (um y).
import sys,os;sys.path.insert(0,'/home/claude/runden')
import film6;from film6 import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt
SU='/home/claude/sanduhr/';R=np.random.default_rng;DR=float(os.environ.get('DREH',163))
# ---------- Form des Glases: Innenradius ueber dem Abstand s vom Hals
_s=[0,.03,.08,.16,.26,.36,.44,.54,.62,.68];_r=[.016,.022,.070,.190,.318,.386,.402,.390,.366,.352]
ri=PchipInterpolator(_s,_r);SE=.68;ZP=1.036;C0=Vector((0,0,ZP));RG=.885
def ob(n,me,par=None):
    o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o)
    if par:o.parent=par
    return o
def netz(n,V,F,m,glatt=True):
    me=bpy.data.meshes.new(n);fuell(me,V,F);me.materials.append(m);return me
def fuell(me,V,F,glatt=True):
    V=np.asarray(V,'f4');F=np.asarray(F,'i4');k=F.shape[1];me.clear_geometry();me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(len(F)*k);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*k,k,'i4'));me.polygons.foreach_set('loop_total',np.full(len(F),k,'i4'));me.polygons.foreach_set('use_smooth',np.full(len(F),glatt));me.update(calc_edges=True)
def gitter(a,b,zu=True):
    # Vierecke eines Gitters a (Ringe) mal b (Punkte je Ring, geschlossen)
    i=np.arange(a-1)[:,None]*b;j=np.arange(b if zu else b-1)[None];k=(j+1)%b;return np.stack([i+j,i+k,i+b+k,i+b+j],-1).reshape(-1,4)
def rot(n,P,m,par=None,k=128,zu=False,achse='z',scharf=40):
    # Drehkoerper aus Profil (r,z)
    P=np.asarray(P,float);P=np.vstack([P,P[:1]]) if zu else P;a=np.arange(k)*2*np.pi/k;X=P[:,0][:,None]*np.cos(a);Y=P[:,0][:,None]*np.sin(a);Z=np.repeat(P[:,1][:,None],k,1);V=np.stack([X,Y,Z] if achse=='z' else [X,Z,-Y],-1).reshape(-1,3);me=netz(n,V,gitter(len(P),k)[:,::-1],m);o=ob(n,me,par)
    if scharf:me.set_sharp_from_angle(angle=math.radians(scharf))
    return o
def kasten(ort,gr,m,par=None,ry=0,fase=.002):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,0));o=bpy.context.object;o.scale=gr;bpy.ops.object.transform_apply(location=False,scale=True);o.location=ort;o.rotation_euler=(0,ry,0);o.data.materials.append(m);b=o.modifiers.new('b','BEVEL');b.width=min(fase,min(gr)*.3);b.segments=3
    if par:o.parent=par
    return o
def noi(m,v,sc,d=2,r=.5):n=N(m,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=r;L(m,v,n.inputs['Vector']);return n.outputs[0]
# ---------- Materialien
def m_sand():
    m=mat('sand',(.5,.35,.2),.85);p=pr(m);co=N(m,'ShaderNodeTexCoord').outputs['Object'];v=N(m,'ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=620;L(m,co,v.inputs['Vector']);s=N(m,'ShaderNodeSeparateColor');L(m,v.outputs['Color'],s.inputs[0])
    c=mixf(m,s.outputs[0],(.37,.215,.098),(.66,.47,.27));c=mixf(m,rng(m,s.outputs[1],.86,.90,0,1),c,(.17,.095,.05));c=mixf(m,rng(m,s.outputs[2],.90,.93,0,.8),c,(.80,.70,.55));c=mixf(m,rng(m,noi(m,co,9,4),.35,.65,0,.35),c,(.30,.17,.08));L(m,c,p.inputs['Base Color']);b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.0011;b.inputs['Strength'].default_value=.75;b.invert=True;L(m,v.outputs['Distance'],b.inputs['Height']);L(m,b.outputs[0],p.inputs['Normal']);L(m,rng(m,s.outputs[1],0,1,.45,.95),p.inputs['Roughness']);return m
def m_korn(i):
    c=[(.60,.41,.22),(.42,.25,.12),(.74,.58,.38)][i];m=mat('korn%d'%i,c,[.5,.6,.3][i]);pr(m).inputs['Specular IOR Level'].default_value=.5;return m
def m_glas():
    m=mat('glas',(1,1,1),.0);p=pr(m);p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.45;p.inputs['Base Color'].default_value=(.985,.995,.99,1);t=nodes(m);out=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL');lp=N(m,'ShaderNodeLightPath');tr=N(m,'ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.95,.965,.96,1);mx=N(m,'ShaderNodeMixShader');L(m,math_(m,'MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']),mx.inputs[0]);L(m,p.outputs[0],mx.inputs[1]);L(m,tr.outputs[0],mx.inputs[2]);L(m,mx.outputs[0],out.inputs[0]);return m
def m_metall(n,c,a,b,fleck):
    m=mat(n,c,.3,1);p=pr(m);co=N(m,'ShaderNodeTexCoord').outputs['Object'];f=noi(m,co,7,7,.62);L(m,mixf(m,rng(m,f,.42,.66,0,1),c,fleck),p.inputs['Base Color']);L(m,rng(m,noi(m,co,23,6,.6),.3,.7,a,b),p.inputs['Roughness']);bu=N(m,'ShaderNodeBump');bu.inputs['Distance'].default_value=.0003;bu.inputs['Strength'].default_value=.35;L(m,noi(m,co,160,5,.6),bu.inputs['Height']);L(m,bu.outputs[0],p.inputs['Normal']);return m
def m_holz():
    m=mat('nussbaum',(.1,.05,.03),.4);p=pr(m);co=N(m,'ShaderNodeTexCoord').outputs['Object'];mp=N(m,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.3,1.3,1.3);L(m,co,mp.inputs[0]);d=PH+'dark_wood/'
    def T(k,f=False):
        i=N(m,'ShaderNodeTexImage');i.image=bpy.data.images.load(d+next(x for x in os.listdir(d) if x.startswith(k)),check_existing=True);i.image.colorspace_settings.name='sRGB' if f else 'Non-Color';i.projection='BOX';i.projection_blend=.2;L(m,mp.outputs[0],i.inputs['Vector']);return i.outputs[0]
    L(m,mixf(m,1.,T('Diffuse',True),(1.0,.72,.50),'MULTIPLY'),p.inputs['Base Color']);L(m,rng(m,T('Rough'),0,1,.18,.75),p.inputs['Roughness']);b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.0012;b.inputs['Strength'].default_value=.5;L(m,T('Displacement') if any(x.startswith('Disp') for x in os.listdir(d)) else T('Rough'),b.inputs['Height']);L(m,b.outputs[0],p.inputs['Normal']);p.inputs['Coat Weight'].default_value=.25;p.inputs['Coat Roughness'].default_value=.25;return m
# ---------- Halle: Foto als Welt, der Boden daraus auf eine echte Flaeche projiziert
def halle(hell=1.,ex=0.,dreh=None,hk=1.62,bg=1.9):
    dr=DR if dreh is None else dreh;s=start('old_hall',dr,hell,.80,(1.05,1.0,.93));s.view_settings.exposure=ex;c=s.cycles;c.max_bounces=16;c.transmission_bounces=16;c.transparent_max_bounces=24;c.glossy_bounces=5;c.diffuse_bounces=4;c.adaptive_threshold=float(os.environ.get('RAU',.02));s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=2048;s.camera.data.clip_end=200
    m=mat('boden',(.3,.3,.3),.4);p=pr(m);g=N(m,'ShaderNodeNewGeometry').outputs['Position'];a=N(m,'ShaderNodeVectorMath');a.operation='SUBTRACT';L(m,g,a.inputs[0]);a.inputs[1].default_value=(0,0,hk);mp=N(m,'ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,math.radians(dr));L(m,a.outputs[0],mp.inputs[0]);e=N(m,'ShaderNodeTexEnvironment');e.image=bpy.data.images.load(f'{PH}old_hall/old_hall.hdr',check_existing=True);L(m,mp.outputs[0],e.inputs[0]);h=N(m,'ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=.80;h.inputs['Value'].default_value=bg;L(m,e.outputs[0],h.inputs['Color']);L(m,mixf(m,1.,h.outputs[0],(1.05,1.,.93),'MULTIPLY'),p.inputs['Base Color']);L(m,rng(m,noi(m,g,3,6,.6),.3,.7,.26,.50),p.inputs['Roughness']);p.inputs['Specular IOR Level'].default_value=.35
    bu=N(m,'ShaderNodeBump');bu.inputs['Distance'].default_value=.0008;bu.inputs['Strength'].default_value=.4;L(m,noi(m,g,60,6,.6),bu.inputs['Height']);L(m,bu.outputs[0],p.inputs['Normal']);le=N(m,'ShaderNodeVectorMath');le.operation='LENGTH';L(m,g,le.inputs[0]);L(m,rng(m,le.outputs[1],3.6,6.2,1,0),p.inputs['Alpha']);rot('boden',[(0.001,0),(3,0),(6.3,0)],m,k=96).data.flip_normals();return s
def strahlen(ziel=(0,0,1.0),watt=900,von=(-2.6,3.4,3.9),dicht=.0035):
    licht(von,ziel,watt,.22,(1,.80,.56),math.radians(38),'SPOT');
    for l in(licht((2.6,2.6,2.9),ziel,38,(.5,1.6),(.72,.85,1),2.2),licht((1.6,-3.0,2.6),ziel,26,1.2,(1,.90,.78),2.4)):l.visible_glossy=False;l.visible_transmission=False;l.visible_camera=False
    if dicht:dunst((0,1.0,1.94),(5.6,5.6,3.8),dicht,(1,.95,.88))
# ---------- Sanduhr
def uhr(deckel=0):
    M=dict(g=m_glas(),me=m_metall('messing',(.62,.41,.16),.20,.42,(.28,.17,.07)),ei=m_metall('eisen',(.085,.080,.076),.36,.62,(.15,.085,.05)),h=m_holz());G=ob('UHR',None);G.location=C0;q=np.r_[np.linspace(-SE,-.1,70),np.linspace(-.1,.1,60)[1:-1],np.linspace(.1,SE,70)];I=ri(abs(q));dicke=.0055+.006*np.exp(-(q/.05)**2)
    rot('glas',np.r_[np.c_[I,q],np.c_[I+dicke,q][::-1]],M['g'],G,224,True,scharf=60)
    def platte(sg,loch):
        z=lambda a:sg*(SE+a);P=[(loch,z(.004)),(.452,z(.004)),(.462,z(.010)),(.466,z(.018)),(.460,z(.026)),(.456,z(.030)),(.456,z(.040)),(.448,z(.050)),(.436,z(.054)),(loch,z(.054))]
        rot('platte',P if sg>0 else P[::-1],M['h'],G,160,True,scharf=28);rot('fassung',[(.359,z(-.020)),(.372,z(-.020)),(.378,z(-.012)),(.378,z(.0035)),(.359,z(.0035))][::sg],M['me'],G,160,True,scharf=35)
    platte(1,.0005);platte(-1,.346)
    D=ob('DECKEL',None,G);D.location=(0,.352,-SE-.029);P=[(.0005,-.025),(.338,-.025),(.344,-.020),(.344,.020),(.338,.025),(.0005,.025)];d=rot('deckel',P,M['h'],D,160,True,scharf=28);d.location=(0,-.352,0);r_=rot('deckelring',[(.300,-.027),(.318,-.027),(.318,-.025),(.300,-.025)],M['me'],D,160,True);r_.location=(0,-.352,0);r_=rot('deckelring',[(.300,.025),(.318,.025),(.318,.027),(.300,.027)],M['me'],D,160,True);r_.location=(0,-.352,0);k_=rot('griff',[(.0005,-.060),(.018,-.058),(.022,-.046),(.012,-.034),(.020,-.025),(.0005,-.025)],M['me'],D,48);k_.location=(0,-.352,0);D.rotation_euler=(deckel,0,0)
    for sx in(-1,1):
        for a in(52,-52) if 0 else (0,):rot('stab',[(.0005,-.682),(.016,-.682),(.016,-.650),(.009,-.640),(.009,-.03),(.015,-.022),(.015,.022),(.009,.03),(.009,.640),(.016,.650),(.016,.682),(.0005,.682)],M['me'],G,40).location=(sx*.436,0,0)
    for sy in(-1,1):
        y=sy*.505;rot('ring',[(RG,y-.022),(RG+.030,y-.022),(RG+.030,y+.022),(RG,y+.022)],M['ei'],G,256,True,'y',35)
        for i in range(60):
            a=i*math.pi/30;l=.022 if i%5==0 else .012;o=kasten(((RG+.015)*math.sin(a),y+sy*.0226,(RG+.015)*math.cos(a)),(.005 if i%5==0 else .0025,.002,l),M['me'],G,a,.0005)
        for sz in(-1,1):
            for sx in(-1,1):kasten((sx*.20,sy*.487,sz*(SE+.095)),(.030,.012,.205),M['ei'],G,0,.002);kasten((sx*.20,sy*.455,sz*(SE+.029)),(.030,.075,.008),M['ei'],G)
    for a in(0,38,142,180,218,322):o=rot('quer',[(.0005,-.5),(.011,-.5),(.011,.5),(.0005,.5)],M['ei'],G,32,False,'y');o.location=((RG+.012)*math.cos(math.radians(a)),0,(RG+.012)*math.sin(math.radians(a)))
    RO=[]
    for sy in(-1,1):
        y=sy*.505;kasten((0,y,.045),(1.42,.11,.09),M['h'],None,0,.006)
        for sx in(-1,1):
            x=sx*.458;e=ob('ROLLE',None);e.location=(x,y,.175);rot('rolle',[(.0005,-.026),(.052,-.026),(.058,-.022),(.058,.022),(.052,.026),(.0005,.026)],M['me'],e,64,False,'y');RO.append(e)
            for s2 in(-1,1):kasten((x,y+s2*.036,.140),(.050,.008,.110),M['ei']);rot('achse',[(.0005,s2*.050-.006),(.013,s2*.050-.006),(.013,s2*.050+.006),(.0005,s2*.050+.006)],M['me'],None,24,False,'y').location=(x,y,.175)
    for sx in(-1,1):kasten((sx*.62,0,.035),(.09,1.1,.07),M['h'],None,0,.006)
    return G,D,RO,M
# ---------- Sand
def welle(x,y,a=.004,s=0):return a*(np.sin(x*23+1.3+s)*np.cos(y*19+.4)+.5*np.sin(x*47+y*31+2.1+s)+.3*np.cos(y*83-x*61+s))
class Sandbett:
    # ruhender Sand in einer Kugel: H(r,x,y)->Hoehe s-Richtung. unten=True: Boden bei SE, sonst Hals
    def __init__(s,G,unten,m,nr=150,nf=420):s.o=ob('sand',bpy.data.meshes.new('sand'),G);s.o.data.materials.append(m);s.u=unten;s.nr,s.nf=nr,nf;s.sg=-1 if unten else 1
    def setz(s,H):
        a=np.arange(s.nf)*2*np.pi/s.nf;c,d=np.cos(a),np.sin(a);S_=np.linspace(.004,SE-.002,500);rr=ri(S_)-.0006;z=s.sg*S_;E=np.array(H(rr[:,None]*c,rr[:,None]*d))-z[:,None]   # >0: Oberflaeche liegt ueber dem Glaspunkt
        k=np.argmax((E<0) if not s.u else (E>0),0);k=np.maximum(k,1);e0=E[k-1,np.arange(s.nf)];e1=E[k,np.arange(s.nf)];f=np.clip(e0/(e0-e1+1e-12),0,1);sb=S_[k-1]+f*(S_[k]-S_[k-1]);rb=ri(sb)-.0006
        u=(np.arange(s.nr)/(s.nr-1))**.8;X=(u[:,None]*rb)*c;Y=(u[:,None]*rb)*d;Z=np.array(H(X,Y));Z[-1]=s.sg*sb;V=[np.stack([X,Y,Z],-1)];en=SE-.001 if s.u else .0
        for j in range(1,41):q=sb+(en-sb)*(j/40);r=ri(q)-.0006;V.append(np.stack([r*c,r*d,s.sg*q],-1)[None])
        V.append(np.stack([0*c,0*d,np.full(s.nf,s.sg*en)],-1)[None]);V=np.concatenate(V);F=gitter(len(V),s.nf);fuell(s.o.data,V.reshape(-1,3),F);s.o.update_tag();s.ob=V[:s.nr].reshape(-1,3)
def kegel(n,V,par=None):pass
class Sandfluss:
    # bewegter Sand beim Drehen: Gitter im Glas, Menge bleibt erhalten, Oberflaeche je Kugel als Hoehe in der Welt
    def __init__(s,G,m,d=.0055):
        s.o=ob('fluss',bpy.data.meshes.new('fluss'),G);s.o.data.materials.append(m);s.d=d;a=np.arange(-.412,.412+d,d);b=np.arange(-SE-d,SE+2*d,d);s.x,s.y,s.z=np.meshgrid(a,a,b,indexing='ij');s.a0,s.b0=a[0],b[0];s.in_=np.minimum(ri(np.minimum(abs(s.z),SE))-.0012-np.hypot(s.x,s.y),SE-.001-abs(s.z));s.v=d**3
    def setz(s,w,teile):
        # teile: Liste (Kugel -1 oder 1, Volumen, Form(xw,yw)->Hoehenabzug)
        from skimage.measure import marching_cubes
        xw=s.x*math.cos(w)+s.z*math.sin(w);zw=-s.x*math.sin(w)+s.z*math.cos(w);f=np.full(s.x.shape,-1.,'f4');s.c={}
        for k,vol,form in teile:
            M=(s.z*k>=0);q=zw-form(xw,s.y);J=M&(s.in_>0);n=int(vol/s.v)
            if n<30:continue
            a=q[J];n=min(n,len(a)-2);c=np.partition(a,n)[n];s.c[k]=c;f[M]=np.minimum(s.in_[M],(c-q[M])*.85)
        V,F,_,_=marching_cubes(f,0,spacing=(s.d,)*3);V+=[s.a0,s.a0,s.b0];fuell(s.o.data,V,F);s.o.update_tag()
class Koerner:
    # einzelne Koerner als Punkt-Instanzen auf einer Flaeche oder im Flug
    def __init__(s,n,r,par=None,streck=1,seed=5):
        g=R(seed);s.T=[]
        for i in range(6):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=r*(.55+.22*i));b=bpy.context.object
            for v in b.data.vertices:v.co*=g.uniform(.7,1.2);v.co.z*=streck
            b.data.materials.append(KM[i%3]);o=ob('k',bpy.data.meshes.new('k'),par);b.parent=o;b.location=(0,0,0);o.instance_type='VERTS';o.show_instancer_for_render=False;s.T.append(o)
        s.n=n
    def setz(s,P):
        for i,o in enumerate(s.T):
            q=np.asarray(P[i::6],'f4');me=o.data
            if len(me.vertices)!=len(q):me.clear_geometry();me.vertices.add(len(q))
            me.vertices.foreach_set('co',q.ravel());me.update();o.update_tag()
class Strahl:
    # fallender Sand: oben dichter Faden, unten einzelne Koerner mit Bewegungsstrich, dazu Spritzer
    def __init__(s,n=3200,r=.00062):s.g=R(3).random((n,5));s.q=R(4).standard_normal((n,2));s.a=Koerner(n,r,None,9);s.sp=R(6).random((520,6));s.b=Koerner(520,r,None,1.5,7);s.k=rot('faden',[(1,0),(1,-.02)],KM[0],None,20);s.kn=20
    def setz(s,t,z0,z1,st,x0=0.,ab=None,bis=None):
        h=max(.02,z0-z1);T=math.sqrt(2*h/9.81)*.92;u=np.mod(s.g[:,0]+t/T,1);z=z0-.72*u*T-.5*9.81*(u*T)**2*.86;w=.0026+.0075*u;P=np.c_[x0+s.q[:,0]*w,s.q[:,1]*w,z];weg=(s.g[:,1]>st)|(z<z1)
        if bis is not None:weg|=z<bis                                     # Spitze des Strahls
        if ab is not None:weg|=z>ab                                        # Ende des Strahls
        P[weg]=(0,0,-60);s.a.setz(P)
        q=s.sp;u=np.mod(q[:,0]+t*2.6,1);tt=u/2.6;v=.10+.55*q[:,1]**2;a=q[:,2]*6.283;P=np.c_[x0+np.cos(a)*(v*tt*.7+.01),np.sin(a)*(v*tt*.7+.01),z1+.004+(.25+1.1*q[:,3])*tt-.5*9.81*tt*tt];P[(q[:,4]>st*1.2)|(P[:,2]<z1-.03)|(bis is not None and bis>z1+.01)]=(0,0,-60);s.b.setz(P)
        L_=.16;zz=np.linspace(0,1,14);rr=.0085*st**.5*(1-zz)**1.1+.0002;V=[(x0+r*math.cos(b),r*math.sin(b),z0+.004-L_*y) for y,r in zip(zz,rr) for b in np.arange(s.kn)*2*np.pi/s.kn];fuell(s.k.data,V,gitter(14,s.kn));s.k.hide_render=st<.03 or (ab is not None and ab<z0-.01);s.k.location=(0,0,0)
def haube(d,G,ms,menge,zmin,n=10000,mitte=.020):
    # Sand, der auf der stillen Drohne liegen bleibt
    for o in d.neu:o.hide_set(False)
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();sz=bpy.context.scene;N_={o.name for o in d.neu};st=.0028;X=np.arange(-.29,.29,st);Y=np.arange(-.24,.24,st);Z=np.full((len(X),len(Y)),np.nan);c=d.w.matrix_world.translation
    for i,x in enumerate(X):
        for j,y in enumerate(Y):
            p=Vector((c.x+x,c.y+y,c.z+.20));ok,l,nn,_,o,_=sz.ray_cast(dg,p,Vector((0,0,-1)),distance=.25)
            if ok and o.name in N_ and nn.z>.72 and l.z>zmin:Z[i,j]=l.z
    ok=~np.isnan(Z);Zf=np.where(ok,Z,0);gx,gy=np.gradient(Zf,st);ok&=np.hypot(gx,gy)<1.1;di=distance_transform_edt(ok)*st;g_=np.hypot(X[:,None],Y[None]);t=np.minimum(menge*(.0022+.0016*np.sin(X[:,None]*71)*np.cos(Y[None]*63)+mitte*np.exp(-(g_/.045)**2)),np.maximum(0,di-st)*.75);ok&=t>.0003
    ix=-np.ones(Z.shape,int);ix[ok]=np.arange(ok.sum());I,J=np.where(ok);V=np.c_[c.x+X[I],c.y+Y[J],Z[ok]+t[ok]];a,b,e,f=ix[:-1,:-1],ix[1:,:-1],ix[1:,1:],ix[:-1,1:];m=(a>=0)&(b>=0)&(e>=0)&(f>=0);F=np.stack([a[m],b[m],e[m],f[m]],-1);me=netz('haube',V,F,ms);o=ob('haube',me);g=R(8);k=g.integers(len(V),size=n);P=V[k]+np.c_[g.normal(size=(n,2))*.0012,np.full(n,.0002)];Koerner(n,.00055,None,1,9).setz(P);print('Haube',len(V),flush=True);return o
def karte12(bildd,ort,rotn,gr=.105):
    m=mat('karte',(.8,.8,.8),.55);p=pr(m);uv=N(m,'ShaderNodeUVMap').outputs[0];co=N(m,'ShaderNodeTexCoord').outputs['Object'];b=bild(m,SU+'schirm/'+bildd+'.png',uv,True);st=rng(m,noi(m,co,90,6,.65),.50,.70,0,.5);L(m,mixf(m,st,mixf(m,1.,b,(.72,.71,.69),'MULTIPLY'),(.50,.36,.21)),p.inputs['Base Color']);bu=N(m,'ShaderNodeBump');bu.inputs['Distance'].default_value=.0003;bu.inputs['Strength'].default_value=.3;L(m,noi(m,co,240,4),bu.inputs['Height']);L(m,bu.outputs[0],p.inputs['Normal'])
    n=24;V=[];U=[]
    for j in range(n+1):
        for i in range(n+1):x,y=i/n-.5,j/n-.5;V.append((x*gr,y*gr,.0035*(x*x*4+y*.6*x)));U.append((i/n,j/n))
    F=gitter(n+1,n+1,False);me=netz('karte',V,F,m);u=me.uv_layers.new(name='UVMap');vi=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',vi);u.data.foreach_set('uv',np.array(U,'f4')[vi].ravel());o=ob('karte',me);o.location=ort;o.rotation_euler=rotn;q=o.modifiers.new('s','SOLIDIFY');q.thickness=.0011;q.offset=-1;return o
# ---------- Szenen
LA,LC=.150,.172                                                      # Sandhoehe ueber dem Glasboden in A und C
V1,V2=.060,.004                                                      # Sandmengen beim Drehen
DZ=ZP-SE+.146                                                        # Unterkante der Drohne im Sand
def steht(alt=1,led=1,gier=.42):
    d=Drohne((0,0,DZ),math.pi+gier,(alt,)*4,led);d.w.rotation_mode='XYZ';d.w.rotation_euler=(.05,-.075,math.pi+gier)
    for i,n in enumerate(d.p):d.p[n].rotation_euler=(0,0,(.7,2.2,1.2,.2)[i])
    return d
def unten(L_,t=0):return lambda x,y:-SE+L_+welle(x,y,.0035)+.022*np.exp(-((np.hypot(x,y)-.17)/.07)**2)-.010*np.exp(-(np.hypot(x,y)/.06)**2)+.012*np.clip(np.hypot(x,y)/.38,0,1)**3
def oben(s0,tr=1):return lambda x,y:s0+.52*np.hypot(x,y)-.035*np.exp(-np.hypot(x,y)/.05)*tr+welle(x,y,.0015)
def sze(k):
    A=[];JE=[];t0,t1=CU['ABCDEF'.index(k)],CU['ABCDEF'.index(k)+1];U=lambda t:(t-t0)/(t1-t0);X=lambda t:t-t0;global KM
    s=halle(float(os.environ.get('HELL',.55)),0);KM=[m_korn(i) for i in range(3)];SA=m_sand()
    if k in'ABCD':
        G,D,RO,M=uhr();d=steht();B=Sandbett(G,True,SA,*((260,900) if k=='B' else (190,540)));O=Sandbett(G,False,SA,90,300);S=Strahl()
    if k=='A':
        strahlen();haube(d,G,SA,.7,ZP-SE+LA)
        def sand(t):q=U(t);B.setz(unten(LA+.004*q));O.setz(oben(.085-.012*q));S.setz(t,ZP-.005,DZ+.078,1.)
        JE.append(sand)
        def kam(t):q=ss(-.1,1.15,U(t));return Vector((-.42+.16*q,-3.05+.62*q,1.22-.06*q))+hand(t,.004),(.0,0,1.06-.13*q),40+3*q,4.,(0,-.15,.55),0
        A.append(Kam(kam))
    if k=='B':
        strahlen((0,0,.5),700,dicht=0);KA=[]
        zs=ZP-SE+LA
        for n,x,y,z,ry,rz in(('versicherung',-.030,-.262,.006,.10,.12),('nachweis',.052,-.195,.034,-.12,-.16),('erlaubnis',-.045,-.130,.066,.07,.12)):KA.append((x,y));karte12(n,(x,y,zs+z+.006),(math.radians(68),ry,rz))
        def H(L_):
            f=unten(L_)
            def h(x,y):
                z=f(x,y)+.075*np.clip((y+.27)/.20,0,1)**1.3*np.exp(-(x/.20)**2)*(y<.1)
                for a,b in KA:z=z+.016*np.exp(-(((x-a)/.055)**2+((y-b-.012)/.022)**2))
                return z+welle(x*3,y*3,.0009)
            return h
        g=R(12);W_=g.random((90000,4))
        def sand(t):
            q=U(t);h=H(LA-.012+.022*ss(0,1,q));B.setz(h);O.setz(oben(.02));r=.36*np.sqrt(W_[:,0]);a=W_[:,1]*6.283;x=r*np.cos(a);y=r*np.sin(a);y=-abs(y)*.95;z=h(x,y)+.0002;P=np.c_[x,y,z+ZP];KO.setz(P)
            u=np.mod(W_[:2600,2]+X(t)*2.1,1);x=.17*(W_[:2600,0]-.5)*1.5;y=-.30+.24*W_[:2600,1];zb=h(x,y)+ZP;z=zb+.34*(1-u*u);P=np.c_[x,y,z];P[W_[:2600,3]>.38]=(0,0,-60);FL.setz(P);S.setz(t,ZP-.005,DZ+.078,1.)
        KO=Koerner(90000,.00062,None,1,13);FL=Koerner(2600,.00048,None,2.6,14);JE.append(sand)
        def kam(t):q=ss(-.1,1.1,U(t));return Vector((.045-.05*q,-.740+.045*q,zs+.230-.030*q))+hand(t,.0012),(.003,-.20,zs+.052+.010*q),53,7.,(.0,-.215,zs+.045),0
        A.append(Kam(kam))
    if k=='C':
        strahlen((0,0,.7),800,dicht=.006);haube(d,G,SA,1.25,ZP-SE+LC);f=unten(LC)
        g=R(12);W_=g.random((60000,2));r=.37*np.sqrt(W_[:,0]);a=W_[:,1]*6.283;x,y=r*np.cos(a),r*np.sin(a);KO=Koerner(60000,.0006,None,1,13);st=lambda t:mix(1,.05,ss(.3,3.6,X(t)))
        def sand(t):B.setz(f);O.setz(oben(mix(.055,-.005,ss(0,4,X(t)))));KO.setz(np.c_[x,y,f(x,y)+ZP+.0002]);S.setz(t,ZP-.005,DZ+.085,st(t))
        JE.append(sand)
        def kam(t):q=ss(.05,.80,U(t));return Vector((.10+.08*q,-1.55+.10*q,mix(1.12,.92,q)))+hand(t,.0016),(.0,0,mix(.99,.60,q)),mix(50,56,q),5.6,(0,mix(0,-.06,q),mix(1.,.5,q)),0
        A.append(Kam(kam))
    if k=='D':
        strahlen((0,0,.6),700,dicht=.005);haube(d,G,SA,1.25,ZP-SE+LC,3000);f=unten(LC);B.setz(f);O.setz(oben(.012));JE.append(lambda t:S.setz(t,ZP-.005,DZ+.085,.10))
        hx,hy=-.02,-1.02;e,_=vorlage('wooden_stool_01',(hx,hy),.3);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();z0=float(np.median([s.ray_cast(dg,Vector((hx+a,hy+b,1.0)),Vector((0,0,-1)))[1].z for a in np.linspace(-.08,.08,7) for b in np.linspace(-.08,.08,7)]));print('Hocker',round(z0,3),flush=True)
        hh=lambda x,y:s.ray_cast(dg,Vector((x,y,1.0)),Vector((0,0,-1)))[1].z
        ph=telefon(SU+'schirm/71.jpg',(hx,hy-.045),.24,-.05);bpy.context.view_layer.update();yk=hy-.045-.071*math.sin(.24);zk=max(hh(hx+a,yk+b) for a in np.linspace(-.034,.034,9) for b in(-.004,0,.004));ph.location.z+=zk-.0006;pr(bpy.data.materials['schirm']).inputs['Emission Strength'].default_value=1.15;no=next(x for x in bpy.data.materials['schirm'].node_tree.nodes if x.type=='TEX_IMAGE');bi=[bpy.data.images.load(f'{SU}schirm/{i:02d}.jpg') for i in range(72)];JE.append(lambda t:setattr(no,'image',bi[min(71,max(0,round(71*X(t)/4.9)))]))
        e,os_=vorlage('Lantern_01',(hx+.030,hy+.045,z0),.4);bpy.context.view_layer.update();Q=np.array([o.matrix_world@Vector(c) for o in os_ if o.type=='MESH' for c in o.bound_box]);print('Laterne',Q.min(0).round(3),Q.max(0).round(3),flush=True)
        licht((hx-.6,hy-.5,z0+.6),(hx,hy,z0+.07),1.6,.4,(1,.92,.82))
        def kam(t):e=ss(0,.60,U(t));return Vector((mix(hx+.11,hx+.010,e),mix(hy-.60,hy-.375,e)+.010*U(t),z0+mix(.215,.130,e)))+hand(t,.0009),(mix(hx+.01,hx,e),hy,z0+mix(.092,.078,e)),46,7.,(hx,hy-.045,z0+.075),0
        A.append(Kam(kam))
    if k in'EF':
        G,D,RO,M=uhr();d=Drohne((0,0,0),math.pi+.42,(0,)*4,2);d.w.rotation_mode='XYZ';F_=Sandfluss(G,SA,float(os.environ.get('FEIN',.0055)));S=Strahl(3600)
        for i,n in enumerate(list(d.p)):A.append(lambda t,fr,i=i,n=n:dreh(d,n,i+(1.13*fr if k=='F' else .2*max(0,X(t)+.1)**1.6*24*.35 if X(t)<1.0 else 2.2+1.13*(fr-(t0+1.)*24))*(-1)**i,fr))
        mh=(d.unten+.071)/2 if 0 else .036
    if k=='E':
        strahlen((0,0,1.1),900);wi=lambda t:math.pi*ss(.45,3.75,X(t))**1.0;om=lambda t:(wi(t+.02)-wi(t-.02))/.04
        def sd(w):return .545 if w<=0 else mix(mix(.545,.415,ss(0,1.15,w)),.520,ss(1.95,3.05,w))
        pos=lambda t:C0+Vector((-sd(wi(t))*math.sin(wi(t)),0,-sd(wi(t))*math.cos(wi(t))));ab=lambda t:cl((X(t)-3.10)/2.1)
        def dr(t,fr):
            w=wi(t);G.rotation_euler=(0,w,0);kf(G,fr,'rotation_euler');q=ss(.35,1.1,X(t));v=(pos(t+.04)-pos(t-.04))/.08;d.w.location=pos(t)+Vector((0,0,-d.unten-.036))+hand(t*1.7,.004*q);d.w.rotation_euler=(.05*(1-q)+.02*math.sin(t*1.9)*q,-.075*(1-q)+.10*v.x*q,math.pi+.42+1.15*ss(.25,1.15,w)*(1-ss(1.95,2.9,w)));kf(d.w,fr,'location','rotation_euler')
            for r_ in RO:r_.rotation_euler=(0,-w*(RG+.03)/.058,0);kf(r_,fr,'rotation_euler')
        A.append(dr)
        def sand(t):
            w=wi(t);la=math.tan(math.radians(25)*cl(abs(om(t))/1.6));m=.030*ab(t)**1.3;up=ss(2.4,3.1,w);f1=lambda x,y:-la*x*(1-up)+welle(x,y,.0028,t*.6)-up*.06*np.exp(-np.hypot(x,y)/.06)*cl(m*200)+up*.10*np.hypot(x,y);f2=lambda x,y:-la*x*(1-up)+welle(x,y,.002,1)-up*.55*np.hypot(x,y);F_.setz(w,[(-1,V1-m,f1),(1,V2+m,f2)])
            an=X(t)-3.05
            if an>0:zb=F_.c.get(1,-.66)+ZP;S.setz(t,ZP-.005,zb,min(1,an*3),0.,None,max(zb,ZP-.5*9.81*an*an-.7*an))
            else:S.setz(t,ZP,ZP-.3,0)
        JE.append(sand)
        # Koerner, die beim Losfliegen von der Drohne rieseln
        W_=R(21).random((2600,5));RI=Koerner(2600,.0008,None,4,15)
        def riesel(t):
            x=X(t)-.35-W_[:,0]*1.3;c=pos(t);P=np.c_[c.x+(W_[:,1]-.5)*.40,c.y+(W_[:,2]-.5)*.30,c.z+.0-4.9*x*x-.02];P[(x<0)|(x>.16+.08*W_[:,3])]=(0,0,-60);RI.setz(P)
        JE.append(riesel)
        def kam(t):q=ss(-.1,1.1,U(t));return Vector((.10-.20*q,-4.05+.25*q,1.30+.05*q))+hand(t,.004),(.0,0,1.20),41,4.5,(0,-.2,1.0),0
        A.append(Kam(kam))
    if k=='F':
        strahlen((0,0,1.7),1100);G.rotation_euler=(0,math.pi,0);D.rotation_euler=(float(os.environ.get('DK',1.50)),0,0);ho=lambda t:ZP+.520+1.02*ss(-.35,4.6,X(t))**1.1
        def fl(t,fr):x=X(t);d.w.location=Vector((.02*math.sin(x),0,ho(t)-d.unten-.036))+hand(t*1.6,.006);d.w.rotation_euler=(.03*math.sin(t*1.7),.025*math.sin(t*1.3),math.pi+.42-.16*x);kf(d.w,fr,'location','rotation_euler')
        A.append(fl)
        def sand(t):m=.030+.010*U(t);F_.setz(math.pi,[(-1,V1-m,lambda x,y:welle(x,y,.0025,2)-.08*np.exp(-np.hypot(x,y)/.06)+.45*np.hypot(x,y)),(1,V2+m,lambda x,y:-.55*np.hypot(x,y)+welle(x,y,.0015,1))]);S.setz(t,ZP-.005,F_.c[1]+ZP,1.)
        JE.append(sand)
        def kam(t):q=ss(-.1,1.15,U(t));return Vector((-.22+.20*q,-2.35+.45*q,1.45+.42*q))+hand(t,.004),(.0,0,1.53+.80*q),35,4.,(0,-.1,ho(t)),0
        A.append(Kam(kam))
    return s,A,JE
film6.szene=sze
if __name__=='__main__':
    if os.environ.get('ZIEL'):os.makedirs(os.environ['ZIEL'],exist_ok=True)
    if sys.argv[1]=='schnitt':schnitt();sys.exit()
    for k in('ABCDEF' if sys.argv[1]=='alle' else sys.argv[1].split(',')):rechne(k)
