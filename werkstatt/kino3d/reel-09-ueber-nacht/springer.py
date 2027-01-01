# Fallschirmspringer: Flaechenfallschirm mit 9 Kammern, Leinen und Springer aus dem Pilotmodell. Oeffnung ueber Formschluessel.
from ort import *
def profil(m=15):
    # Umlauf: untere Nasenlippe -> Unterseite -> Hinterkante -> Oberseite -> obere Nasenlippe; (Tiefe 0..1, Hoehe)
    d=lambda u:.17*2.6*(.2969*u**.5-.1260*u-.3516*u*u+.2843*u**3-.1036*u**4)/.52
    a=[(u,-.012-.02*math.sin(math.pi*u)) for u in np.linspace(.07,1,m)];b=[(u,d(u)*.92+.004) for u in np.linspace(1,.0,m+5)[1:]];return a+b
SP,TI,RL=8.6,2.9,5.0
def bauen(farben,dunkel=(.02,.02,.025)):
    P=profil();np_=len(P);ne=9;sub=6;ns=ne*sub+1;V0=[];V1=[];V2=[];g=np.random.default_rng(4)
    for i in range(ns):
        q=i/(ns-1);c=q*ne;f=c%1;be=1-abs(2*f-1)**3 if 0<i<ns-1 else 0;th=(q-.5)*SP/RL;ta=1-.10*abs(2*q-1)**3
        for j,(u,h) in enumerate(P):
            hh=h*TI*(.78+.30*be) if j>=15 else h*TI-.05*be;r=RL+hh;y=(u-.32)*TI*ta;z=r*math.cos(th)-y*.10;V2.append((r*math.sin(th),y,z))
            k=g.uniform(-1,1,3)*.10;V1.append((.13*math.sin(th*9+j)+.22*math.sin(th)+k[0],(u-.32)*.55+.16*math.cos(i*1.7)+k[1],RL*.93+.75*(u-.5)*-1+.35*math.cos(i*.9)+k[2]));V0.append((k[0]*.5,.25+k[1]*.5,.1+k[2]*.6))
    F=[];MI=[]
    for i in range(ns-1):
        for j in range(np_-1):F.append((i*np_+j,i*np_+j+1,(i+1)*np_+j+1,(i+1)*np_+j));MI.append(farben[1][(i//sub)%len(farben[1])])
    for i in range(0,ns,sub):
        # Rippen schliessen die Kammern
        F.append(tuple(i*np_+j for j in range(np_)));MI.append(len(farben[0]) if 0<i<ns-1 else farben[1][0 if i==0 else -1])
    nk=len(V2)
    for i in range(0,ns,sub):
        for u0 in(.10,.36,.62,.88):
            j=min(range(15),key=lambda j:abs(P[j][0]-u0));a=i*np_+j;s_=1 if i>ns/2 else -1
            for W_ in((V0,V0),(V1,V1),(V2,V2)):
                pass
            b=len(V2)
            for V in(V0,V1,V2):
                o=Vector(V[a]);e=Vector((.19*s_,-.02+.10*(u0>.5),.42))
                if V is V0:e=Vector((0,.2,.1))
                d=(o-e).normalized() if (o-e).length>1e-6 else Vector((0,0,1));x=d.orthogonal().normalized();y=d.cross(x)
                for p in(o,e):
                    for w in range(3):V.append(tuple(p+(x*math.cos(w*2.094)+y*math.sin(w*2.094))*LD))
            for w in range(3):F.append((b+w,b+(w+1)%3,b+3+(w+1)%3,b+3+w));MI.append(len(farben[0])+1)
    M=[]
    for c in farben[0]:
        m=mat('schirm_',c,.55);t=nodes(m);p=pr(m);tr=N(m,'ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=(*[min(1,v*1.25) for v in c],1);mx=N(m,'ShaderNodeMixShader');mx.inputs[0].default_value=.5;co=N(m,'ShaderNodeTexCoord');b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.03;b.inputs['Strength'].default_value=.5;L(m,noi(m,co.outputs['Object'],5,5,.6,(1,.35,1)),b.inputs['Height']);L(m,b.outputs[0],p.inputs['Normal']);L(m,b.outputs[0],tr.inputs['Normal']);L(m,p.outputs[0],mx.inputs[1]);L(m,tr.outputs[0],mx.inputs[2]);L(m,mx.outputs[0],next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL').inputs[0]);M.append(m)
    M+=[mat('rippe',tuple(v*.5 for v in farben[0][0]),.8),mat('leine',(.55,.55,.52),.6)]
    me=bpy.data.meshes.new('schirm');me.from_pydata(V2,[],F);[me.materials.append(m) for m in M];me.polygons.foreach_set('material_index',MI);me.polygons.foreach_set('use_smooth',[len(f)==4 for f in F]);o=ob('schirm',me);o.shape_key_add(name='voll')
    for n,V in(('pack',V0),('wurst',V1)):k=o.shape_key_add(name=n);k.data.foreach_set('co',np.asarray(V,'f4').ravel())
    V3=[(a[0]*.52+b[0]*.48*.2,a[1]*.82,a[2]+.10*math.sin(i*.13)) for i,(a,b) in enumerate(zip(V2,V1))];k=o.shape_key_add(name='halb');k.data.foreach_set('co',np.asarray(V3,'f4').ravel());return o
LD=float(os.environ.get('LD',.006))
KP=None
def koerper():
    # ein Netz aus dem Pilotmodell: Unterarme hoch an die Steuerleinen, Beine leicht angewinkelt, Helm
    e,G=k7.pilot((0,0,0));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();V=[];F=[];MI=[];M={}
    for n,o in G.items():
        if o.type!='MESH' or o.parent is None or o.parent.name!='PILOT' or n in('Haar','Kappe','Schirm','Brauen','Kapuze','Sphere') or n.startswith(('KN','sn','Ta','Kr','Br')):continue
        q=o.evaluated_get(dg).to_mesh();w=o.matrix_world;k=len(V);V+=[w@v.co for v in q.vertices]
        for f in q.polygons:F.append(tuple(k+i for i in f.vertices));mm=q.materials[f.material_index].name if q.materials else 'p_ruck';MI.append(M.setdefault(mm,len(M)))
        o.evaluated_get(dg).to_mesh_clear()
    V=np.array([tuple(v) for v in V]);x,y,z=V.T;s=lambda a,b,v:(lambda k:k*k*(3-2*k))(np.clip((v-a)/(b-a),0,1))
    arm=s(.02,-.10,y)*(z>.95)*(z<1.34)*(np.hypot(x,y+.36)<.42);arm=np.where((np.abs(x)<.17)&(y>-.20),0,arm);ey,ez=-.03,1.12;a=arm*math.radians(-100);dy,dz=y-ey,z-ez;y1=ey+dy*np.cos(a)-dz*np.sin(a);z1=ez+dy*np.sin(a)+dz*np.cos(a);x1=x+arm*np.sign(x)*.14*np.clip(-dy/.3,0,1)
    b=s(.95,.80,z1)*(arm<.01);a=b*math.radians(-32);dy,dz=y1-0,z1-.92;y2=dy*np.cos(a)-dz*np.sin(a);z2=.92+dy*np.sin(a)+dz*np.cos(a);b=s(.56,.42,z)*(arm<.01);a=b*math.radians(48);ky,kz=-.22,.56;dy,dz=y2-ky,z2-kz;y3=ky+dy*np.cos(a)-dz*np.sin(a);z3=kz+dy*np.sin(a)+dz*np.cos(a)
    me=bpy.data.meshes.new('springer');me.from_pydata([tuple(v) for v in np.c_[x1,y3,z3-1.44]],[],F);FA=dict(p_jacke=(.05,.06,.07),p_jd=(.60,.16,.03),p_hose=(.05,.06,.07),p_ruck=(.03,.03,.035),p_gurt=(.05,.05,.05),p_haut=(.45,.27,.19),p_schuh=(.1,.1,.1),p_sohle=(.3,.3,.3),p_zip=(.1,.1,.1))
    for n in M:me.materials.append(mat('sp_'+n,FA.get(n,(.05,.05,.05)),.7))
    me.polygons.foreach_set('material_index',MI);me.polygons.foreach_set('use_smooth',[True]*len(F))
    for o in list(G.values())+[e]:
        try:bpy.data.objects.remove(o)
        except ReferenceError:pass
    for m in [m for m in bpy.data.materials if m.name.startswith('p_')]:bpy.data.materials.remove(m)
    return me
class Springer:
    def __init__(s,farben,helm=(.75,.20,.04)):
        global KP
        if KP is None or KP not in list(bpy.data.meshes):KP=koerper()
        s.w=ob('SPRINGER',None);s.s=bauen(farben);s.s.parent=s.w;s.k=ob('koerper',KP,s.w);bpy.ops.mesh.primitive_uv_sphere_add(radius=.135,segments=32,ring_count=20);h=bpy.context.object;h.scale=(.92,1.08,1);h.parent=s.k;h.location=(0,-.035,.235);h.data.materials.append(mat('helm',helm,.25));h.data.polygons.foreach_set('use_smooth',[True]*len(h.data.polygons))
    def setz(s,p,richt,x,fr=None,nick=0,roll=0):
        # x: Sekunden seit dem Ziehen (negativ: freier Fall)
        kb=s.s.data.shape_keys.key_blocks;a=ss(0,.16,x);b=ss(.14,.62,x);c=ss(.45,1.05,x);u=.10*math.exp(-max(0,x-1.05)*2.4)*math.sin(max(0,x-1.05)*9)*(x>1.05);kb['pack'].value=1-a;kb['wurst'].value=a*(1-b);kb['halb'].value=max(0,b*(1-c)+u);s.s.scale=(1+.0*u,)*3
        pe=.34*math.exp(-max(0,x-.5)*.9)*math.cos(max(0,x-.5)*3.2);f=1-ss(.05,.75,x);s.w.location=p;s.w.rotation_euler=(nick,roll,richt);s.k.rotation_euler=(1.35*f+pe*.9*(1-f),0,0);s.s.hide_render=False
        if fr is not None:kf(s.w,fr,'location','rotation_euler');kf(s.k,fr,'rotation_euler');[k.keyframe_insert('value',frame=fr) for k in(kb['pack'],kb['wurst'],kb['halb'])]
FB=[([(.80,.16,.03),(.85,.80,.70)],[0,0,1,0,0,0,1,0,0]),([(.02,.30,.36),(.90,.55,.08)],[0,1,0,1,0,1,0,1,0]),([(.75,.52,.04),(.55,.05,.04)],[0,0,0,1,1,1,0,0,0]),([(.10,.16,.48),(.85,.82,.76)],[1,0,0,1,1,1,0,0,1]),([(.50,.04,.10),(.90,.62,.10)],[0,1,1,0,0,0,1,1,0])]
