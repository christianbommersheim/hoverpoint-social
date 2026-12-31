# Eigener leichter Hubschrauber, kein Muster eines Herstellers, keine echte Kennung. Nase +y, Rotormast bei 0/0
from uhr import *
def heli(rotor=0.0):
    H=bpy.data.objects.new('HELI',None);bpy.context.collection.objects.link(H)
    la=mat('h_lack',(.62,.62,.60),.28,0,Coat_Weight=1,Coat_Roughness=.04);ro=mat('h_rot',(.42,.018,.012),.28,0,Coat_Weight=1,Coat_Roughness=.04);gl=mat('h_glas',(.008,.012,.016),.04,0,Coat_Weight=1);du=mat('h_dunkel',(.018,.018,.02),.5);me=mat('h_metall',(.35,.35,.36),.35,1)
    li=mat('h_licht',(1,1,1),.4);pr(li).inputs['Emission Color'].default_value=(1,.93,.8,1);pr(li).inputs['Emission Strength'].default_value=900
    bl=mat('h_blitz',(1,1,1),.4);pr(bl).inputs['Emission Color'].default_value=(1,.12,.08,1);pr(bl).inputs['Emission Strength'].default_value=120
    # Rumpf: Spanten (y, Mitte z, halbe Breite, Hoehe oben, Hoehe unten, Exponent)
    P=[(3.25,-1.62,.04,.04,.04,2),(3.15,-1.58,.32,.26,.22,2.1),(2.9,-1.50,.56,.46,.34,2.2),(2.4,-1.38,.76,.74,.46,2.4),(1.8,-1.28,.86,.98,.56,2.6),(1.0,-1.22,.90,1.02,.62,2.8),(.2,-1.20,.90,1.02,.64,2.9),(-.6,-1.18,.88,1.0,.62,2.8),(-1.3,-1.05,.76,.86,.60,2.5),(-1.9,-.86,.52,.62,.50,2.2),(-2.5,-.70,.33,.42,.36,2),(-3.4,-.60,.235,.27,.27,2),(-4.6,-.50,.195,.21,.21,2),(-5.9,-.38,.15,.16,.16,2),(-6.15,-.36,.05,.06,.06,2)]
    ys=[p[0] for p in P];from numpy import interp
    q=np.r_[np.linspace(3.25,2.3,16),np.linspace(2.2,-2.6,50),np.linspace(-2.8,-6.15,22)];K=44;vs=[];fs=[];rev=ys[::-1]
    I=lambda k,y:float(interp(y,rev,[p[k] for p in P][::-1]))
    X=np.array([[I(k,y) for k in range(1,6)] for y in q])
    for _ in range(3):X[1:-1]=.25*X[:-2]+.5*X[1:-1]+.25*X[2:]
    for y,(zc,b,o,u,e) in zip(q,X):
        for i in range(K):
            a=2*math.pi*i/K;c,s=math.cos(a),math.sin(a);vs.append((b*math.copysign(abs(c)**(2/e),c),y,zc+(o if s>0 else u)*math.copysign(abs(s)**(2/e),s)))
    for j in range(len(q)-1):
        for i in range(K):fs.append((j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i))
    fs+=[tuple(range(K)),tuple(range((len(q)-1)*K,len(q)*K))]
    o=obj('rumpf',vs,fs,la,H);o.data.materials.append(gl);o.data.materials.append(ro);o.data.materials.append(du)
    for p in o.data.polygons:
        c=p.center;h=c.z;mi=0
        if h<-1.52+max(0,-c.y-.5)*.33 and c.y<3.1:mi=2
        if c.y<-4.9:mi=2
        if c.y>.95 and h>-1.36+(.0 if c.y>2 else (2-c.y)*.12) and h<-.62+0*(c.y) and abs(c.x)>.05:mi=1
        if c.y>1.9 and h>-1.42 and abs(c.x)>.045:mi=1
        for a,b in((.78,.02),(-.12,-.9)):
            if b<c.y<a and -1.22<h<-.52 and abs(c.x)>.5:mi=1
        p.material_index=mi
    # Triebwerksverkleidung, Mast, Auspuff
    def ei(n,p,s,m,par=H):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=18);e=bpy.context.object;e.name=n;e.parent=par;e.location=p;e.scale=s;e.data.materials.append(m);e.data.polygons.foreach_set('use_smooth',[True]*len(e.data.polygons));return e
    ei('trieb',(0,-.75,-.12),(.62,1.55,.40),la);ei('mastv',(0,-.05,.10),(.24,.42,.36),ro)
    for s in(-1,1):
        c=quader('ein',.12,.42,.24,(s*.52,.05,-.06),du,H,.03);a=dreh('ausp',[(.10,0),(.13,0),(.14,.5),(.12,.5),(.10,.05)],me,H,24);a.location=(s*.30,-1.95,-.02);a.rotation_euler=(1.35,0,s*.35)
    dreh('mast',[(.0,-.1),(.075,-.1),(.075,.55),(.17,.58),(.17,.70),(.0,.74)],me,H,24)
    # Leitwerk
    def platte(n,pts,d,m):
        k=len(pts);v=[(x*1,y,z) for x in(-d/2,d/2) for y,z in pts];f=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)];return fase(obj(n,v,f,m,H,True,30),.02)
    platte('fin',[(-5.5,-.28),(-6.35,.95),(-6.75,.95),(-6.35,-.42)],.09,ro);platte('fin2',[(-5.7,-.46),(-6.35,-1.05),(-6.6,-1.05),(-6.35,-.42)],.07,ro)
    h=quader('hoehe',2.1,.42,.05,(0,-4.95,-.42),la,H,.02)
    for s in(-1,1):quader('end',.04,.62,.55,(s*1.05,-5.0,-.38),ro,H,.015)
    tr=bpy.data.objects.new('HR',None);bpy.context.collection.objects.link(tr);tr.parent=H;tr.location=(.22,-6.30,.42)
    for i in range(2):b=quader('hb',.02,.17,1.75,(0,0,0),du,tr,.008);b.rotation_euler=(i*math.pi/2,0,0)
    # Kufen
    def rohr(pts,r,m):
        c=bpy.data.curves.new('r','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;s=c.splines.new('NURBS');s.points.add(len(pts)-1)
        for p,x in zip(s.points,pts):p.co=(*x,1)
        s.use_endpoint_u=True;s.order_u=3;c.materials.append(m);o=bpy.data.objects.new('r',c);bpy.context.collection.objects.link(o);o.parent=H
    for s in(-1,1):
        rohr([(s*1.08,2.75,-2.30),(s*1.08,2.45,-2.52),(s*1.08,2.0,-2.55),(s*1.08,0,-2.55),(s*1.08,-1.5,-2.55),(s*1.08,-1.8,-2.55)],.045,du)
        for y in(1.35,-.95):rohr([(0,y,-1.78),(s*.55,y,-1.82),(s*.98,y,-2.05),(s*1.08,y,-2.52)],.038,du)
    # Rotor: vier Blaetter mit Durchbiegung
    rt=bpy.data.objects.new('ROTOR',None);bpy.context.collection.objects.link(rt);rt.parent=H;rt.location=(0,0,.64);rt.rotation_euler=(-.06,0,rotor)
    for i in range(4):
        vs=[];n=22
        for j in range(n):
            r=.25+4.95*j/(n-1);z=.02+.26*(r/5.2)**2;t=.14*(1-r/5.2);w=.15 if r>.9 else .07
            for a,b in((-w,0),(-w*.3,.018),(w,.0),(-w*.3,-.018)):vs.append((r,a*math.cos(t)-b*math.sin(t),z+a*math.sin(t)+b))
        f=[(j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k) for j in range(n-1) for k in range(4)]+[(n*4-4,n*4-3,n*4-2,n*4-1)];o=obj('blatt',vs,f,du,rt);o.rotation_euler=(0,0,i*math.pi/2)
    ei('schein',(0,2.75,-1.93),(.10,.05,.10),li);ei('blitz',(0,-.7,-1.86),(.07,.07,.06),bl)
    H['rotor']=1;return H,rt,tr
def drehen(rt,tr,f=1,om=.95):
    # Bewegungsunschaerfe: om = Winkel je Bild
    for o,ax,w in((rt,2,om),(tr,0,om*2.3)):
        r0=o.rotation_euler[ax]
        for k in(-1,0,1,2):o.rotation_euler[ax]=r0+w*k;o.keyframe_insert('rotation_euler',frame=f+k)
        try:fc=o.animation_data.action.fcurves
        except Exception:fc=[c for l in o.animation_data.action.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
        for c in fc:
            for p in c.keyframe_points:p.interpolation='LINEAR'
def drohne(sc=.36):
    vor=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=R+'kino3d/drohne-modell/hoverpoint-drohne.glb');neu=[o for o in bpy.data.objects if o not in vor];D=bpy.data.objects.new('DROHNE',None);bpy.context.collection.objects.link(D)
    for o in neu:
        if o.parent is None:o.parent=D
    D.scale=(sc,)*3;bpy.context.view_layer.update();return D,neu
