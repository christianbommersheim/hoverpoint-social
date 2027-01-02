# Reel 11 "Der Schatten" (Blender/Cycles). python3 s11.py A,B,C,D,E,F|alle|schnitt   Umgebung wie film6.py, HD=8k|1k Himmel, WALD=Zahl der Baeume
from gehen import *
AZ=float(os.environ.get('AZ',-33))                                                   # Sonne rechts vorn, tief: Schatten fallen nach links zur Kamera
def licht_an(h=13,st=.50,kraft=5.6,a=AZ):
    z=ort.ZEIT['abend'];z['ti']=(1.08,.98,.88);z['st']=st;z['a']=a;z['so']=(a,h,kraft,(1,.64,.34))
    w=math.radians(-90+a);return Vector((math.cos(w),math.sin(w),0))
ort.BANK=BANK=(2.15,-6.3)
WEG=lambda y:-.25-.55*ss(-3,-9,y)+.5*math.sin((y+3)/9)-1.2*ss(-14,-40,y)                # Mitte des Feldwegs
def halb(y,g=0):return mix(2.15,1.35,ss(-5,-10,y))+g
def feldweg(PD=None):
    # trockener Feldweg: gescannte Erde, zwei Fahrspuren, flache Wellen, Steinchen, Grasbueschel am Rand
    m=tex('weg','dirt_floor',2.3,(.98,1.0,1.0),(.75,1),1.3,sat=.72);p=pr(m);ny=420;nx=90;V=[];F=[]
    ys=3.4-(50.)*np.linspace(0,1,ny)**1.55;nz_=lambda x,y,f,s:noise.noise(Vector((x*f,y*f,s)))
    for y in ys:
        c,h=WEG(y),halb(y)+.5
        for i in range(nx):
            u=i/(nx-1)*2-1;x=c+u*h;sp=sum(math.exp(-((x-c-q*.78)/.17)**2) for q in(-1,1));V.append((x,y,-.003+.007*nz_(x,y,.9,1)+.0035*nz_(x,y,3.3,2)+.0025*nz_(x,y,11,3)-.016*sp*(.6+.5*nz_(x,y,.5,7))-.05*ss(.80,1,abs(u))))
    for j in range(ny-1):
        for i in range(nx-1):q=j*nx+i;F.append((q,q+nx,q+nx+1,q+1))
    o=ort.netz('weg',V,F,m);o.data.polygons.foreach_set('use_smooth',[True]*len(F));g=R(31)
    st=mat('kiesel',(.30,.25,.19),.85);rauschen(st,40,.7,.95);K=[]
    for i in range(4):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=.5,location=(0,0,-60));b=bpy.context.object;ph_=g.random(3)*9
        for v in b.data.vertices:v.co*=1+.45*noise.noise(Vector(v.co)*1.7+Vector(ph_));v.co.z*=.62
        b.data.polygons.foreach_set('use_smooth',[True]*len(b.data.polygons));b.data.materials.append(st);K.append(b)
    for b in K:
        P=[]
        for _ in range(420):y=2.6-11*g.random()**1.3;x=WEG(y)+g.uniform(-1,1)*halb(y);P.append((x,y,.002,.004+.022*g.random()**5,g.random()*6.3))
        ort.streu(b.data,P)
    B=ort.holen('grass_medium_01',lambda x:'geonodes' not in x and x.endswith('LOD1') and any(k in x for k in('small','mid')))
    for b in B[:5]:
        v=np.empty(len(b.data.vertices)*3,'f4');b.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);v[:,:2]-=(v[:,:2].min(0)+v[:,:2].max(0))/2;b.data.vertices.foreach_set('co',v.ravel());P=[]
        for _ in range(330):
            y=3.-16*g.random()**1.2;s=g.choice((-1,1));e=halb(y);x=WEG(y)+s*(e-abs(g.normal())*.20+.14) if g.random()<.93 else WEG(y)+g.normal()*.5
            if PD and math.hypot(x-PD[0],y-PD[1])<.5:continue
            P.append((x,y,-.006,g.uniform(.35,.8),g.random()*6.3))
        ort.streu(b.data,P)
    return o
def rand():
    g=R(5);return [(WEG(y),y,halb(y)-.22+g.normal()*.09,.06) for y in np.arange(-46,3.4,.2)]
def platz(PD,h=13,ex=-.15,st=.50,frei=(),kraft=5.6):
    d=licht_an(h,st,kraft);s,setz=welt(['abend'],ex);TS=tal(setz);setz({'abend':1})
    so_=[o for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='SUN'];so_[0].data.angle=math.radians(.53);so_[1].data.energy=0;so_[1].hide_render=True;print('Sonne',[round(math.degrees(x)) for x in so_[0].rotation_euler],so_[0].data.energy,flush=True)
    k7.GRAS=1.9;anhoehe(setz,TS,nah=(-8,2.4,2.6),hoch=.30,frei=rand()+list(frei));feldweg(PD)
    if PD:matte((*PD,.022))
    return s,d
def unten(d):return -d.unten+.029
ri_=lambda v:math.atan2(v.x,-v.y)                                                     # Gehrichtung -> Drehung
def karte_(n,w,h,d,r,bildd,par,rau=.38,praeg=0):
    # Karte oder Schild mit runden Ecken, Druck oben
    import bmesh
    vs=[(sx*(w/2-r)+r*math.cos(math.radians(a0+90*i/10)),sy*(h/2-r)+r*math.sin(math.radians(a0+90*i/10))) for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for i in range(11)];k=len(vs);V=[(x,y,0) for x,y in vs]+[(x,y,d) for x,y in vs];F=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)];me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);u=me.uv_layers.new(name='UVMap')
    for l in me.loops:c=me.vertices[l.vertex_index].co;u.data[l.index].uv=(.5+c.x/w,.5+c.y/h)
    m=mat(n,(.8,.8,.8),rau,1 if praeg else 0);p=pr(m);uv=N(m,'ShaderNodeUVMap').outputs[0];co=N(m,'ShaderNodeTexCoord').outputs['Object'];b=bild(m,bildd,uv,True);bu=N(m,'ShaderNodeBump')
    if praeg:
        ws=N(m,'ShaderNodeMapping');ws.inputs['Scale'].default_value=(4,900,1);L(m,co,ws.inputs[0]);st=noi(m,ws.outputs[0],1.,3);L(m,mixf(m,b,(.03,.03,.03),(.62,.62,.61)),p.inputs['Base Color']);L(m,rng(m,st,.3,.7,.24,.42),p.inputs['Roughness']);bw=N(m,'ShaderNodeRGBToBW');L(m,b,bw.inputs[0]);bu.inputs['Distance'].default_value=.00025;bu.inputs['Strength'].default_value=.8;L(m,bw.outputs[0],bu.inputs['Height'])
    else:L(m,mixf(m,1.,b,(.60,.59,.57),'MULTIPLY'),p.inputs['Base Color']);L(m,rng(m,noi(m,co,60,5,.6),.3,.7,rau-.08,rau+.14),p.inputs['Roughness']);bu.inputs['Distance'].default_value=.00006;bu.inputs['Strength'].default_value=.4;L(m,noi(m,co,1400,2),bu.inputs['Height'])
    L(m,bu.outputs[0],p.inputs['Normal']);me.materials.append(m);o=ob(n,me,par);q=o.modifiers.new('b','BEVEL');q.width=min(d*.3,.0005);q.segments=3;q.limit_method='ANGLE';return o
def bogen(par,w=.210,h=.148):
    # Versicherungsbestaetigung: Papier, in der Mitte einmal gefaltet gewesen
    m=mat('police',(.8,.8,.78),.85);p=pr(m);uv=N(m,'ShaderNodeUVMap');L(m,mixf(m,1.,bild(m,SCH+'schirm/versicherung.png',uv.outputs[0],True),(.58,.575,.55),'MULTIPLY'),p.inputs['Base Color']);co=N(m,'ShaderNodeTexCoord').outputs['Object'];b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.0003;b.inputs['Strength'].default_value=.5;L(m,noi(m,co,38,5,.6),b.inputs['Height']);L(m,b.outputs[0],p.inputs['Normal']);n=40;V=[];U=[];F=[]
    for j in range(n+1):
        for i in range(n+1):x,y=i/n,j/n;V.append(((x-.5)*w,(y-.5)*h,.0012+.0055*abs(x-.5)*2*.35*(1+.5*math.sin(y*3))+.0032*math.exp(-abs(x-.5)*26)+.006*max(0,x-.72)**2*8*(1-y)));U.append((x,y))
    for j in range(n):
        for i in range(n):q=j*(n+1)+i;F.append((q,q+1,q+n+2,q+n+1))
    me=bpy.data.meshes.new('police');me.from_pydata(V,[],F);u=me.uv_layers.new(name='UVMap')
    for l in me.loops:u.data[l.index].uv=U[l.vertex_index]
    me.polygons.foreach_set('use_smooth',[True]*len(F));me.materials.append(m);return ob('police',me,par)
def tisch(s):
    # Hoehe der Tischplatte an der Arbeitsstelle
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();bx,by=BANK[0],BANK[1];z=[s.ray_cast(dg,Vector((bx+a,by+b,1.5)),Vector((0,0,-1)))[1].z for a in np.linspace(-.35,.35,9) for b in np.linspace(-.2,.2,9)];z0=float(np.percentile(z,90));print('Tisch',round(z0,3),round(max(z),3),flush=True);return bx,by,z0
def pilot(*a,**k):
    r=mann(*a,**k);o=r[1]['Jacke'];o.data=o.data.copy();ruecken_glatt(o);return r
def szene(k):
    r=szene_(k)
    for m in bpy.data.materials:
        if m.name.split('.')[0] in('p_screen','P1_p_screen'):t=m.node_tree;t.nodes.clear();e=N(m,'ShaderNodeEmission');e.inputs[0].default_value=(.10,.22,.26,1);e.inputs[1].default_value=.8;L(m,e.outputs[0],N(m,'ShaderNodeOutputMaterial').inputs[0])
    return r
def szene_(k):
    A=[];JE=[];t0,t1=CU['ABCDEF'.index(k)],CU['ABCDEF'.index(k)+1];U=lambda t:(t-t0)/(t1-t0);X=lambda t:t-t0
    if k=='A':
        PD=(.10,-2.55);s,S=platz(PD,13,.05);d=Drohne((0,0,0),0,led=3);d.w.rotation_mode='XYZ';props(d,A);P=Pruefer();G0=Vector((*PD,0))+S*10.9+Vector((-.05,.0,0));W=4.2
        def flug(t,fr):x=X(t);d.w.location=Vector((PD[0]-.10+.10*math.sin(x*.5),-3.45,1.74+.05*math.sin(x*.8)))+hand(t*1.5,.010);d.w.rotation_euler=(.03+.02*math.sin(t*1.7),.03*math.sin(t*1.3),math.pi+.35-.10*x);kf(d.w,fr,'location','rotation_euler')
        A.append(flug);A.append(lambda t,fr:P.setz(G0,ri_(-S),W*(1-(1-cl(X(t)/3.9))**1.5),W,fr,0,t=t))
        def kam(t):q=ss(-.2,1.15,U(t));return Vector((.06-.05*q,.30-.18*q,1.52-.06*q))+hand(t,.004),(.0,-10,.10-.35*q),31,4.5,(0,-3.1,.8),0
        A.append(Kam(kam))
    if k=='B':
        s,S=platz(None,11,.15);P=Pruefer();Z=Vector((-.10,-2.05,0));g=Vector((.42,.91,0)).normalized();W=2.0;G0=Z-g*W
        A.append(lambda t,fr:P.setz(G0,ri_(g),W*ss(-.9,2.15,X(t)),W,fr,0,t=t))
        def puls(x):x=(x-2.2)%.98;return (math.exp(-((x-.10)/.05)**2)+.6*math.exp(-((x-.33)/.06)**2))
        def kam(t):x=X(t);q=ss(-.1,1.1,U(t));p=puls(x)*ss(2.1,2.5,x);return Vector((.16-.06*q,.10-.24*q,.20+.02*q+.0025*p))+hand(t,.002),(-.14,-10,.50-.10*q),58+.6*p,4.0,(Z.x,Z.y+.15,.1),0
        A.append(Kam(kam))
    if k=='C':
        PD=(.02,-4.55);s,S=platz(PD,13,.1);pilot((.66,-2.75,0),-.24,-.02,funke=True);P=Pruefer();d=Drohne((0,0,0),0,led=3);d.w.rotation_mode='XYZ';props(d,A);un=unten(d)
        A.append(lambda t,fr:P.setz((-.68,-3.02),.20,0,0,fr,0,t=t))
        def flug(t,fr):x=X(t);q=ss(-.6,3.9,x);h=mix(1.9,0,q);d.w.location=Vector((PD[0]-.25*(1-q)**2,PD[1]-.4*(1-q)**2,un+h))+hand(t*1.6,.010*min(1,h*3))+Vector((.0004*x,.0002*x,0));d.w.rotation_euler=(.04*(1-q)+.02*math.sin(t*1.7)*min(1,h*2),.025*math.sin(t*1.3)*min(1,h*2),math.pi-.4+.03*x);kf(d.w,fr,'location','rotation_euler')
        A.append(flug)
        def kam(t):q=ss(-.15,1.1,U(t));return Vector((.02-.02*q,.55-.25*q,1.52-.05*q))+hand(t,.004),(0,-10,.95-.10*q),31,4.0,(0,-3.6,1),0
        A.append(Kam(kam))
    if k in('D','E'):
        s,S=platz(None,17,-.05,.55);bx,by,z0=tisch(s);P=Pruefer()
    if k=='D':
        by+=.02;dg=bpy.context.evaluated_depsgraph_get()
        def leg(o,ziel,rot,von,t_):
            zl=float(np.median([s.ray_cast(dg,Vector((ziel[0]+a,ziel[1]+b,1.2)),Vector((0,0,-1)))[1].z for a in np.linspace(-.035,.035,8) for b in np.linspace(-.02,.02,6)]));print('Hoehe',round(zl-z0,4),flush=True)
            e=ob('L',None);o.parent=e
            def f(t,fr):x=X(t)-t_;q=1-(1-cl(x/.62))**3;e.location=Vector((mix(von[0],ziel[0],q),mix(von[1],ziel[1],q),zl+.0004+.030*(1-q)**2+.00003*max(0,x)));e.rotation_euler=(0,0,rot+.5*(1-q)+.0004*x);kf(e,fr,'location','rotation_euler')
            A.append(f)
        leg(karte_('nachweis',.0856,.054,.0009,.0032,SCH+'schirm/nachweis.png',None),(bx+.053,by-.070),math.pi+.015,(bx+.35,by+.15),.25)
        leg(bogen(None,.168,.1184),(bx+.004,by+.054),math.pi-.012,(bx-.40,by+.05),.95)
        leg(karte_('plakette',.060,.024,.0012,.0022,SCH+'schirm/plakette.png',None,.3,1),(bx+.055,by+.142),math.pi+.02,(bx+.30,by+.30),1.65)
        leg(karte_('ausweis',.0856,.054,.0009,.0032,SCH+'schirm/ausweis.png',None),(bx-.050,by-.068),math.pi-.02,(bx-.32,by-.02),2.35)
        d=Drohne((bx+.03,by-.40,z0),math.pi+.35,led=2);G0=Vector((bx,by,0))+S*3.3+Vector((.1,-.2,0));A.append(lambda t,fr:P.setz(G0,ri_(-S),0,0,fr,0,t=t))
        def kam(t):q=ss(-.1,1.1,U(t));return Vector((bx+.03-.03*q,by+.385-.04*q,z0+.41-.03*q))+hand(t,.0010),(bx,by-.022,z0),40,8.,(bx,by+.01,z0),0
        A.append(Kam(kam))
    if k=='E':
        yl=by+.02;xl=bx;ph=telefon(SCH+'schirm/47.jpg',(xl,yl),.24,math.pi+.05);ph.location.z+=z0-.0003;pr(bpy.data.materials['schirm']).inputs['Emission Strength'].default_value=1.0;no=next(x for x in bpy.data.materials['schirm'].node_tree.nodes if x.type=='TEX_IMAGE')
        bi=[bpy.data.images.load(f'{SCH}schirm/{i:02d}.jpg') for i in range(48)];JE.append(lambda t:setattr(no,'image',bi[min(47,max(0,round(47*(X(t)-.35)/3.0)))]))
        vorlage('modified_thermos',(xl+.022,yl-.088,z0),.9,.80);c=karte_('nachweis',.0856,.054,.0009,.0032,SCH+'schirm/nachweis.png',None);c.location=(xl+.085,yl+.075,z0+.0006);c.rotation_euler=(0,0,math.pi+.35);c=karte_('ausweis',.0856,.054,.0009,.0032,SCH+'schirm/ausweis.png',None);c.location=(xl-.088,yl+.070,z0+.0006);c.rotation_euler=(0,0,math.pi-.30)
        # Schatten liegt auf dem Handy und gibt nach dem Scan das Licht frei
        q_=Vector((S.y,-S.x,0));G0=Vector((xl,yl,0))+S*1.45;W=1.9;A.append(lambda t,fr:P.setz(G0+q_*.05,ri_(q_),W*ss(3.15,5.6,X(t)),W,fr,0,t=t));licht((xl-.5,yl+.8,z0+.5),(xl,yl,z0+.07),1.3,.4,(1,.90,.78))
        def kam(t):e=ss(0,.62,U(t));return Vector((mix(xl+.10,xl+.008,e),mix(yl+.56,yl+.375,e)-.010*U(t),z0+mix(.23,.150,e)))+hand(t,.0009),(mix(xl-.01,xl-.001,e),yl,z0+mix(.085,.078,e)),44,11,(xl,yl,z0+.08),0
        A.append(Kam(kam))
    if k=='F':
        PD=(.10,-4.4);s,S=platz(PD,12,.1);pilot((.72,-2.95,0),.06,-.02,funke=True);d=Drohne((0,0,0),0,led=2);d.w.location=(PD[0],PD[1],unten(d));d.w.rotation_euler=(0,0,math.pi-.3);P=Pruefer();g=Vector((-.10,-1,0)).normalized();W=7.;G0=Vector((-.52,-4.25,0))
        A.append(lambda t,fr:P.setz(G0,ri_(g),1.16*(X(t)+.75),W,fr,ss(.50,1.55,X(t))*(1-.0*X(t)),.9*math.sin(max(0,X(t)-1.1)*5.2)*ss(1.1,1.5,X(t))*(1-ss(2.6,3.2,X(t))),t=t))
        def kam(t):q=ss(-.1,1.15,U(t));return Vector((.03-.02*q,.35+.12*q,1.50+.03*q))+hand(t,.003),(-.02,-10,1.95+.10*q),31,5.0,(-.3,-5,1.3),0
        A.append(Kam(kam))
    return s,A,JE
film6.szene=szene
if __name__=='__main__':
    if os.environ.get('ZIEL'):os.makedirs(os.environ['ZIEL'],exist_ok=True)
    if sys.argv[1]=='schnitt':schnitt();sys.exit()
    for k in('ABCDEF' if sys.argv[1]=='alle' else sys.argv[1].split(',')):rechne(k)
