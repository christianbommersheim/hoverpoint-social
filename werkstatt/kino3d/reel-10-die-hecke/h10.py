# Reel 10 "Die Hecke" (Blender/Cycles). python3 h10.py A,B,C,D,E,F|alle|schnitt   Umgebung wie film6.py, HD=8k|1k Himmel, WALD=Zahl der Baeume
from garten import *
def sonne(a,h):
    z=ort.ZEIT['abend'];z['ti']=(1.0,.97,.98);z['st']=.78;z['a']=a;z['so']=(a,h,5.4,(1,.71,.44))
NAMEN='Koerper Kappe Schirm Haar Brauen Augel Auger Sphere Kragen Fernsteuerung PILOT griff Jacke Hose'.split()
def nachbar(ort_,dreh=0,nick=0,dr=0,hut=1):
    # zweite Person: gleiche Figur ohne Rucksack und Fernsteuerung, Strickjacke, Gartenhut
    for q in list(bpy.data.materials)+list(bpy.data.objects):
        if q.name.startswith('p_') or (isinstance(q,bpy.types.Object) and q.name.split('.')[0] in NAMEN):q.name='P1_'+q.name
    vor=set(bpy.data.materials);e,G=mann(ort_,dreh)
    for o in G.values():
        if o.name.split('.')[0] in('Ruck','Tasche','Gurt','griff','KN','sn','rz','Kappe','Schirm','Sphere','Zip','TaZ','KrZ','BrZ','TaG','KragenKante','Kapuze'):o.hide_render=True
    F=dict(p_jacke=(.25,.085,.05),p_jd=(.21,.072,.043),p_hose=(.20,.17,.125))
    for m in [m for m in bpy.data.materials if m not in vor]:
        k=m.name.split('.')[0]
        if k in F:
            i=pr(m).inputs['Base Color'];v=i.links[0].from_socket if i.is_linked else None;f=F[k]
            if v is not None:bw=N(m,'ShaderNodeRGBToBW');L(m,v,bw.inputs[0]);L(m,mixf(m,1.,f,rng(m,bw.outputs[0],0,.10,.65,1.25),'MULTIPLY'),i)
            else:i.default_value=(*f,1)
    if hut:
        h,q=vorlage('fishermans_hat',(0,0,0),math.pi,1.0);h.parent=e;h.location=(0,-.016,1.744);h.rotation_euler=(-.06,0,math.pi)
        if nick:p=Vector((0,.03,1.50));r=Matrix.Rotation(nick,3,'X');h.location=p+r@(Vector(h.location)-p);h.rotation_euler=(r@h.rotation_euler.to_matrix()).to_euler()
    e.scale=(.965,)*3
    if nick or dr:kopf(G,nick,dr)
    return e,G
def papier(ort_,rot,e=None):
    m=mat('papier',(.8,.8,.78),.85);p=pr(m);uv=N(m,'ShaderNodeUVMap');L(m,mixf(m,1.,bild(m,HE+'schirm/blatt.png',uv.outputs[0],True),(.86,.85,.81),'MULTIPLY'),p.inputs['Base Color']);n=12;V=[];U=[];F=[];w,h=.198,.280
    for j in range(n+1):
        for i in range(n+1):u,v=i/n,j/n;V.append(((u-.5)*w,-.152+v*h,.0045+.010*(1-v)**3*(.3+u)));U.append((u,v))
    for j in range(n):
        for i in range(n):q=j*(n+1)+i;F.append((q,q+1,q+n+2,q+n+1))
    me=bpy.data.meshes.new('blatt');me.from_pydata(V,[],F);u=me.uv_layers.new(name='UVMap')
    for l in me.loops:u.data[l.index].uv=U[l.vertex_index]
    me.polygons.foreach_set('use_smooth',[True]*len(F));me.materials.append(m);o=ob('blatt',me,e)
    if not e:o.location=Vector(ort_)-Vector((0,0,.0045));o.rotation_euler=(0,0,rot)
    return o
def klemmbrett(ort_,rot,sk=1.,bogen=True):
    e,_=vorlage('clipboard',(0,0,0),0,sk);e.location=ort_;e.rotation_euler=rot
    if bogen:papier((0,0,0),0,e)
    return e
CX=-1.15;TP=float(os.environ.get('TP',1.));SO=float(os.environ.get('SO',-100));EX=float(os.environ.get('EX',.0))
def szene(k):
    r=szene_(k)
    for m in bpy.data.materials:
        if m.name.split('.')[0] in('p_screen','P1_p_screen'):t=m.node_tree;t.nodes.clear();e=N(m,'ShaderNodeEmission');e.inputs[0].default_value=(.10,.22,.26,1);e.inputs[1].default_value=.8;L(m,e.outputs[0],N(m,'ShaderNodeOutputMaterial').inputs[0])
    return r
def szene_(k):
    A=[];JE=[];t0,t1=CU['ABCDEF'.index(k)],CU['ABCDEF'.index(k)+1];U=lambda t:(t-t0)/(t1-t0);X=lambda t:t-t0
    if k=='A':
        sonne(SO,14);s,setz=welt(['abend'],EX);TS=tal(setz);setz({'abend':1});garten(setz,TS,cx=CX);d=Drohne((0,0,0),0,led=3);d.w.rotation_mode='XYZ';props(d,A)
        def flug(t,fr):
            x=X(t);h=mix(1.30,1.90,ss(.7,3.3,x));d.w.location=Vector((CX+.05-.10*ss(0,4,x),-1.40-.60*ss(.2,3.4,x),h))+hand(t*1.5,.010);d.w.rotation_euler=(.05+.03*math.sin(t*1.7)+.05*ss(.3,1.5,x)*(1-ss(2.2,3.6,x)),.03*math.sin(t*1.3),math.pi+.30-.18*ss(0,4,x));kf(d.w,fr,'location','rotation_euler')
        A.append(flug);A.append(zeit)
        def kam(t):q=ss(-.2,1.15,U(t));return Vector((CX+.12-.10*q,.10-.35*q,1.42+.08*q))+hand(t,.004),(CX-.02,-10,1.72+.50*q),32,3.5,(CX,-2.6,1.5),0
        A.append(Kam(kam))
    if k=='B':
        sonne(SO,14);s,setz=welt(['abend'],EX);TS=tal(setz);setz({'abend':1});garten(setz,TS,cx=CX);gz=grenze();A.append(zeit);A.append(lambda t,fr:gz(.75*ss(2.1,3.3,X(t))*(1+.5*math.exp(-max(0,X(t)-3.0)*2)),fr))
        def kam(t):q=ss(.0,.62,U(t));r=ss(.55,1.1,U(t));return Vector((CX+.10,-2.1-.70*q,1.30+2.75*q+.06*r))+hand(t,.004),(CX-.05,-11,mix(1.25,.45,q)),27,5.6,(CX,mix(-4.6,-10,q),mix(1.3,.4,q)),0
        A.append(Kam(kam))
    if k=='C':
        sonne(SO,14);s,setz=welt(['abend'],EX);TS=tal(setz);setz({'abend':1});PD=(CX+.42,-2.75);garten(setz,TS,cx=CX,frei=[(*PD,.24,.24)]);matte((*PD,.045));mann((CX-.50,-2.45,0),.52,-.03,funke=True);d=Drohne((0,0,0),0,led=3);d.w.rotation_mode='XYZ';props(d,A);un=-d.unten+.052;A.append(zeit)
        def flug(t,fr):
            x=X(t);w=ss(.0,1.5,x);q=ss(1.0,4.3,x);h=mix(1.75,0,q);d.w.location=Vector((mix(CX-.05,PD[0],ss(.5,2.9,x)),mix(-3.3,PD[1],ss(.3,2.9,x)),un+h))+hand(t*1.6,.010*min(1,h*3))+Vector((.0004*x,.0002*x,0));d.w.rotation_euler=(.05*(1-q),.06*math.sin(w*math.pi)+.02*math.sin(t*1.3)*min(1,h*2),math.pi+.1+2.3*w);kf(d.w,fr,'location','rotation_euler')
        A.append(flug)
        def kam(t):q=ss(-.15,1.1,U(t));return Vector((CX+.10-.06*q,.75-.25*q,1.40-.08*q))+hand(t,.004),(CX,-10,1.50-.10*q),31,4.0,(CX,-2.7,.9),0
        A.append(Kam(kam))
    if k=='D':
        sonne(SO,14);s,setz=welt(['abend'],EX);TS=tal(setz);setz({'abend':.8});s.view_settings.exposure=-.25;garten(setz,TS,cx=CX,nah=False);e,os_=vorlage('outdoor_table_chair_set_01',(CX+.08,-1.50,0),math.pi/2)
        for o in os_:
            if '_chair_0' in o.name:o.hide_render=True;o.hide_viewport=True
        bpy.context.view_layer.update();tx,ty=CX+.02,-1.45;dg=bpy.context.evaluated_depsgraph_get();z0=max(s.ray_cast(dg,Vector((tx+a,ty+b,1.3)),Vector((0,0,-1)))[1].z for a in(-.06,-.02,.02,.05) for b in(-.03,.0,.03));print('Tisch',round(z0,3),flush=True)
        w,_=vorlage('watering_can_metal_01',(tx+.03,ty-.155,z0),math.pi/2+.25,1.0)
        ph=telefon(HE+'schirm/47.jpg',(tx,ty),.25,math.pi+.05);ph.location.z+=z0;pr(bpy.data.materials['schirm']).inputs['Emission Strength'].default_value=1.35;no=next(x for x in bpy.data.materials['schirm'].node_tree.nodes if x.type=='TEX_IMAGE')
        bi=[bpy.data.images.load(f'{HE}schirm/{i:02d}.jpg') for i in range(48)];JE.append(lambda t:setattr(no,'image',bi[min(47,max(0,round(47*(X(t)-.35)/3.2)))]))
        papier((tx+.030,ty+.235,z0+.0008),math.pi-.20);g,q=vorlage('stationery_supplies',(0,0,0),0)
        for o in q:
            if 'pen_fancy' in o.name:o.parent=None;o.location=(tx-.065,ty+.262,z0+.008);o.rotation_euler=(0,0,2.75)
            elif o.type=='MESH':o.hide_render=True
        licht((tx-.6,ty+.75,z0+.55),(tx,ty,z0+.07),2.6,.4,(1,.84,.66));A.append(zeit)
        def kam(t):e=ss(0,.62,U(t));return Vector((mix(tx+.10,tx+.008,e),mix(ty+.60,ty+.42,e)-.010*U(t),z0+mix(.30,.215,e)))+hand(t,.0009),(mix(tx-.01,tx-.001,e),ty,z0+mix(.070,.066,e)),45,9,(tx,ty+.01,z0+.075),0
        A.append(Kam(kam))
    if k=='E':
        s,setz=welt(['daemmer'],.15);setz({'daemmer':1.9});bl,l,yt=haustuer();e,G=mann((.30,-1.75,0),-.42);n,Gn=nachbar((-.12,yt-3.4,.12),math.pi);bl.rotation_mode='XYZ'
        kb=klemmbrett((0,-.37,1.14),(.75,0,math.pi),1.);kb.parent=e;tp,_=vorlage('potted_plant_04',(0,0,0),0,TP);tp.parent=n;tp.location=(0,-.37,1.06)
        def auf(t,fr):
            x=X(t);w=1.42*ss(2.35,4.5,x)+.003*max(0,x-2.3);bl.rotation_euler=(0,0,w);kf(bl,fr,'rotation_euler');q=ss(.55,2.2,x);n.location=Vector((mix(.10,-.13,q),mix(yt-3.4,yt-1.22,q)-.26*ss(2.2,3.1,x),.12+.012*abs(math.sin(x*5.2))*(1-ss(1.9,2.2,x))))+Vector((.003*math.sin(x*1.1),.002*x,0));kf(n,fr,'location');i=MA['klingel'].inputs['Emission Strength'];i.default_value=2.5+14*math.exp(-abs(x-.35)*9);i.keyframe_insert('default_value',frame=fr)
        A.append(auf)
        def kam(t):q=ss(-.1,1.1,U(t));return Vector((-.12+.05*q,.95-.45*q,1.50+.02*q))+hand(t,.004),(-.02,-10,1.16),32,2.0,(.25,-1.9,1.3),0
        A.append(Kam(kam))
    if k=='F':
        s,setz=welt(['morgen'],-.02);TS=tal(setz);setz({'morgen':1});CF=5.55;garten(setz,TS,cx=CF,nah=True);mann((CF-.52,-4.28,0),.12,-.34,funke=True);nachbar((CF+.42,-4.36,0),-.16,-.36);gz=grenze((.03,.75,.70),HH=1.12);A.append(lambda t,fr:gz(.55*(1-ss(.2,2.4,X(t))),fr));A.append(zeit);d=Drohne((0,0,0),0,led=3);d.w.rotation_mode='XYZ';props(d,A)
        def flug(t,fr):x=X(t);d.w.location=Vector((CF-.50+.25*math.sin(x*.35),-6.6-.08*x,3.30+.08*x))+hand(t*1.5,.010);d.w.rotation_euler=(.05+.02*math.sin(t*1.7),.03*math.sin(t*1.3),math.pi+.5-.12*x);kf(d.w,fr,'location','rotation_euler')
        A.append(flug)
        def kam(t):q=ss(-.1,1.15,U(t));return Vector((CF+.08-.06*q,-.35+.25*q,1.28+.04*q))+hand(t,.003),(CF-.35,-10,2.60+.12*q),30,5.0,(CF,-4.4,1.3),0
        A.append(Kam(kam))
    return s,A,JE
film6.szene=szene
if __name__=='__main__':
    if os.environ.get('ZIEL'):os.makedirs(os.environ['ZIEL'],exist_ok=True)
    if sys.argv[1]=='schnitt':schnitt();sys.exit()
    for k in('ABCDEF' if sys.argv[1]=='alle' else sys.argv[1].split(',')):rechne(k)
