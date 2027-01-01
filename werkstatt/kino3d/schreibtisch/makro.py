# Flug um die stehende Drohne, in ihr Objektiv, bis auf die Pixel des Sensors. Eine Szene, kein Schnitt. Umgebung = Rundumbild der Landschaft (flughafen.py PANO).
# SZ=zuerich PANOF=pano.exr LICHT: AZ EL EX  python makro.py BREITE STRAHLEN ORDNER bilder(0..N bei FPS)
import bpy,sys,os,math,time,shutil,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import weg1 as W1
from mathutils import Vector,Matrix,Euler
from mathutils.noise import noise
D=bpy.data;K=10.;FPS=float(os.environ.get('FPS','24'));ss=W1.ss
# Zeiten in Sekunden ab T_RAUS
T_VORN,T_RUHE,T_GLAS,T_SENS=2.85,3.45,4.05,5.75
RL=.0152*K;LC=Vector((0,.2442*K,-.0400*K))      # Radius des Frontglases, Mitte der Frontebene (Drohnenmodell x K)
SEN=5.6                                         # Tiefe des Sensors in Linsenradien
def zahl():return round(T_SENS*FPS)
if __name__=='__main__':
    BR,SPP,OUT,WAS=int(sys.argv[1]),int(sys.argv[2]),os.path.abspath(sys.argv[3]),sys.argv[4];bl=list(range(*map(int,WAS.split(':')))) if ':' in WAS else[int(x) for x in WAS.split(',')];bl=[f for f in bl if not os.path.exists(f'{OUT}/{f:04d}.png')]
    if not bl:sys.exit()
    os.makedirs(OUT,exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    def mat(n,c,r=.5,m=0.,**k):
        x=D.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
        for a,v in k.items():b.inputs[a].default_value=v
        return x
    def korn(x,s=60,st=.10,di=.002,rs=(.75,1.3)):      # feine Struktur und fleckige Rauheit
        t=x.node_tree;N=t.nodes.new;L=t.links.new;b=t.nodes['Principled BSDF'];tc=N('ShaderNodeTexCoord');n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=6;L(tc.outputs['Object'],n.inputs['Vector']);u=N('ShaderNodeBump');u.inputs['Strength'].default_value=st;u.inputs['Distance'].default_value=di;L(n.outputs[0],u.inputs['Height']);L(u.outputs[0],b.inputs['Normal']);n2=N('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=s*.09;n2.inputs['Detail'].default_value=9;L(tc.outputs['Object'],n2.inputs['Vector']);mr=N('ShaderNodeMapRange');r=b.inputs['Roughness'].default_value;mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=r*rs[0];mr.inputs[4].default_value=min(1,r*rs[1]);L(n2.outputs[0],mr.inputs[0]);L(mr.outputs[0],b.inputs['Roughness']);return x
    def link(o,p=None):bpy.context.collection.objects.link(o);o.parent=p;return o
    # ---- Drohne, Nase +y, Massstab K, Bereich des Objektivs ausgeschnitten
    bpy.ops.import_scene.gltf(filepath='/home/claude/hoverpoint-social/werkstatt/kino3d/drohne-modell/hoverpoint-drohne.glb');neu=list(D.objects);DR=link(D.objects.new('dr',None));bpy.context.view_layer.update();pt=[o.matrix_world@Vector(c) for o in neu if o.type=='MESH' for c in o.bound_box];gr=max(max(p[i] for p in pt)-min(p[i] for p in pt) for i in range(2));MASS=.36/gr
    for o in neu:
        if o.parent is None:o.parent=DR
    DR.scale=(K,)*3;PRO=[o for o in neu if 'propeller' in o.name and o.type!='MESH'] or [o for o in neu if 'propeller' in o.name];PB={}
    for o in PRO:o.rotation_mode='XYZ';PB[o.name]=o.rotation_euler.copy()
    AX=link(D.objects.new('achse',None),None);AX.location=LC;AX.rotation_euler=(math.pi/2,0,0);AX.scale=(RL,)*3      # lokal: z = Tiefe INS Objektiv (-y), x = x, y = z
    def ausschnitt(m):
        t=m.node_tree;N=t.nodes.new;L=t.links.new;o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
        if not o.inputs[0].links:return
        src=o.inputs[0].links[0].from_socket;tc=N('ShaderNodeTexCoord');tc.object=AX;sp=N('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],sp.inputs[0]);c=N('ShaderNodeCombineXYZ');L(sp.outputs[0],c.inputs[0]);L(sp.outputs[1],c.inputs[1]);le=N('ShaderNodeVectorMath');le.operation='LENGTH';L(c.outputs[0],le.inputs[0]);a=N('ShaderNodeMath');a.operation='LESS_THAN';a.inputs[1].default_value=1.37;L(le.outputs['Value'],a.inputs[0]);x=N('ShaderNodeMixShader');L(a.outputs[0],x.inputs[0]);L(src,x.inputs[1]);L(N('ShaderNodeBsdfTransparent').outputs[0],x.inputs[2]);L(x.outputs[0],o.inputs[0])
    for o in neu:
        if o.type=='MESH' and o.name in('netz_gimbal','netz_drohne'):[ausschnitt(m) for m in o.data.materials if m and not m.name.startswith('_')]
    # ---- Objektiv. Masse in Linsenradien, Profil (Radius, Tiefe)
    def dreh(n,pr,mt,k=192,win=32,mod=None):
        v=[];f=[]
        for i,(r,z) in enumerate(pr):
            for j in range(k):
                a=2*math.pi*j/k;q=r+(mod(i,j) if mod else 0);v.append((q*math.cos(a),q*math.sin(a),z))
        m_=len(pr)
        for i in range(m_-1):f+=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for j in range(k)]
        me=D.meshes.new(n);me.from_pydata(v,[],f);me.materials.append(mt);[setattr(p,'use_smooth',True) for p in me.polygons];o=link(D.objects.new(n,me),AX);o.modifiers.new('e','EDGE_SPLIT').split_angle=math.radians(win);return o
    ALU=korn(mat('alu',(.30,.31,.33),.27,1.),90,.05);SCH=korn(mat('eloxal',(.016,.017,.019),.36,.0,**{'Specular IOR Level':.55}),120,.16);MAT=korn(mat('matt',(.0055,.0055,.006),.62,0),140,.25);STA=korn(mat('stahl',(.045,.047,.052),.30,1.),40,.05);MES=korn(mat('messing',(.42,.27,.11),.30,1.),80,.06)
    # aeussere Fassung: Raendelung, Fase, Schriftring
    dreh('raendel',[(1.385,1.1),(1.385,.16),(1.40,.14),(1.455,.13),(1.47,.11),(1.47,-.02),(1.455,-.04)],SCH,720,50,lambda i,j:(.012 if j%4 in(0,1) else -.006) if 3<=i<=5 else 0)
    dreh('fase',[(1.455,-.04),(1.425,-.075),(1.405,-.082)],ALU);dreh('front',[(1.405,-.082),(1.11,-.082),(1.095,-.074),(1.085,-.05)],SCH);dreh('trichter',[(1.085,-.05),(1.06,.02),(1.06,.05),(1.035,.055),(1.035,.10),(1.005,.105),(1.005,.18)],MAT);dreh('zierring',[(1.005,.10),(1.0,.092),(.985,.094),(.982,.12)],ALU)
    fo=D.fonts.load('/home/claude/mittel.ttf');GR=mat('gravur',(.62,.64,.65),.55)
    def schrift(tx,a0,si=.105,r=1.255,g=.072,mt=GR):
        for i,ch in enumerate(tx):
            if ch==' ':continue
            a=a0-(i-(len(tx)-1)/2)*g;c=D.curves.new('t','FONT');c.body=ch;c.font=fo;c.size=si;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.0008;c.materials.append(mt);o=link(D.objects.new('t',c),AX);o.matrix_local=Matrix.Translation((r*math.cos(a),-r*math.sin(a)*-1,-.0835))@Matrix.Rotation(a-math.pi/2,4,'Z')@Matrix.Diagonal((1,1,1,1))
            o.matrix_local=Matrix.Translation((-r*math.cos(a)*-1,r*math.sin(a),-.0835))@Matrix.Rotation(a-math.pi/2,4,'Z')
    # Blick von vorn: lokale x-Achse zeigt von vorn gesehen nach links, deshalb gespiegelt setzen
    TXT=link(D.objects.new('txt',None),AX);TXT.scale=(1,1,1)
    ax_=AX;
    def rund(tx,mitte,si=.100,r=1.255,g=.074):
        for i,ch in enumerate(tx):
            if ch==' ':continue
            a=math.radians(mitte)+(i-(len(tx)-1)/2)*g      # im Uhrzeigersinn von vorn gesehen
            c=D.curves.new('t','FONT');c.body=ch;c.font=fo;c.size=si;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.0008;c.materials.append(GR);o=link(D.objects.new('t',c),None)
            # Welt: Blickrichtung -y auf die Front, von vorn gesehen ist rechts = -x, oben = +z
            p=LC+Vector((-math.sin(a)*r,0,math.cos(a)*r))*RL+Vector((0,.0835*RL,0));o.matrix_world=Matrix.Translation(p)@Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))@Matrix.Rotation(-a,4,'Z')@Matrix.Scale(RL,4)
    rund('HOVERPOINT',0,.120,1.25,.098);rund('CINE 24 mm  f/2.8',180,.088,1.25,.064)
    # Tubus: gestuft, mattschwarz mit Streurillen, Halteringe mit Kerben
    def tub(z0,z1,r0,r1,n):
        pr=[]
        for i in range(n):u=i/n;z=z0+(z1-z0)*u;r=r0+(r1-r0)*u;h=(z1-z0)/n;pr+=[(r+.030,z),(r,z+h*.78),(r+.002,z+h*.86)]
        dreh('tub',pr+[(r1+.03,z1)],MAT,160)
    def halter(z,ri,ra,mt,h=.07,kerb=0):
        dreh('halter',[(ra,z),(ri+.02,z),(ri+.004,z+.008),(ri,z+.02),(ri,z+h),(ra,z+h+.005)],mt)
        for i in range(kerb):a=2*math.pi*(i+.25)/kerb;bpy.ops.mesh.primitive_cylinder_add(radius=.020,depth=.014,vertices=24);o=bpy.context.object;o.parent=AX;o.location=((ri+ra)/2*math.cos(a),(ri+ra)/2*math.sin(a),z-.002);o.data.materials.append(MAT)
    tub(.18,1.05,1.0,.93,15);halter(1.05,.86,1.0,SCH,.08,3);tub(1.13,1.85,.90,.80,12);halter(1.85,.70,.92,STA,.07,2);tub(1.92,2.62,.74,.66,12);halter(2.62,.60,.80,SCH,.06);halter(2.96,.60,.80,MES,.05);tub(3.01,3.7,.66,.74,12);halter(3.7,.70,.85,SCH,.07,3);tub(3.77,4.5,.78,.95,12);halter(4.5,.92,1.2,STA,.06)
    tub(4.56,5.25,1.05,1.5,10)
    # Glas: echte Linsen mit Brechung, Spiegelung nur an der Verguetung (wenige Prozent, farbig)
    def glas(n,z,R,sv,sh,di,farbe,st):
        M=D.materials.new(n);M.use_nodes=True;t=M.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new;o=N('ShaderNodeOutputMaterial');rf=N('ShaderNodeBsdfRefraction');rf.inputs['IOR'].default_value=1.24;rf.inputs['Roughness'].default_value=0;rf.inputs[0].default_value=(.985,.992,.988,1);gl=N('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.0;lw=N('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;cr=N('ShaderNodeValToRGB');L(lw.outputs['Facing'],cr.inputs[0]);e=cr.color_ramp.elements;e[0].position=.0;e[0].color=(*farbe[0],1);e[1].position=.75;e[1].color=(*farbe[1],1);L(cr.outputs[0],gl.inputs[0]);fr=N('ShaderNodeFresnel');fr.inputs[0].default_value=1.5;mu=N('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=st;L(fr.outputs[0],mu.inputs[0]);m1=N('ShaderNodeMixShader');L(mu.outputs[0],m1.inputs[0]);L(rf.outputs[0],m1.inputs[1]);L(gl.outputs[0],m1.inputs[2])
        lp=N('ShaderNodeLightPath');mx=N('ShaderNodeMath');mx.operation='MAXIMUM';L(lp.outputs['Is Shadow Ray'],mx.inputs[0]);L(lp.outputs['Is Diffuse Ray'],mx.inputs[1]);m2=N('ShaderNodeMixShader');L(mx.outputs[0],m2.inputs[0]);L(m1.outputs[0],m2.inputs[1]);L(N('ShaderNodeBsdfTransparent').outputs[0],m2.inputs[2]);L(m2.outputs[0],o.inputs[0])
        nr,na=40,160;v=[];f=[]
        for s_,zz,bo in((0,z,sv),(1,z+di,sh)):
            for i in range(nr+1):
                q=R*i/nr
                for j in range(na):a=2*math.pi*j/na;v.append((q*math.cos(a),q*math.sin(a),zz+bo*(q/R)**2))
        g=(nr+1)*na
        for i in range(nr):
            for j in range(na):a,b,c,d=i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j;f+=[(a,d,c,b) if i else (a,d,c,b),(g+a,g+b,g+c,g+d)]
        f+=[(nr*na+j,g+nr*na+j,g+nr*na+(j+1)%na,nr*na+(j+1)%na) for j in range(na)]
        me=D.meshes.new(n);me.from_pydata(v,[],f);me.materials.append(M);import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();[setattr(p,'use_smooth',True) for p in me.polygons];o_=link(D.objects.new(n,me),AX);o_.modifiers.new('e','EDGE_SPLIT').split_angle=math.radians(30);return o_
    GRU=((.16,.75,.42),(.55,.25,.85));MAG=((.75,.18,.55),(.25,.55,.95));BLA=((.40,.62,.95),(.80,.60,.92));AMB=((.95,.55,.16),(.3,.8,.6))
    glas('g1',-.02,1.0,.20,.11,.22,BLA,.95);glas('g2',.98,.90,-.16,.14,.10,GRU,.7);glas('g3',1.72,.74,.13,-.10,.20,MAG,.7);glas('g4',3.22,.68,-.10,.12,.10,AMB,.7);glas('g5',3.95,.80,.14,-.12,.20,GRU,.7)
    # Blende: neun gebogene Lamellen
    BL_=[];n=28
    for i in range(9):
        h=link(D.objects.new('h',None),AX);h.location=(0,0,2.80);h.rotation_euler[2]=2*math.pi*i/9;v=[];f=[]
        for k in range(n+1):
            a=math.radians(-62+124*k/n);ri,ra=.62,1.02
            for q in(ri,ra):v.append((q*math.sin(a),q*math.cos(a)-.62,.045*math.sin(a)))
        f=[(2*k,2*k+1,2*k+3,2*k+2) for k in range(n)];me=D.meshes.new('lam');me.from_pydata(v,[],f);me.materials.append(STA);[setattr(p,'use_smooth',True) for p in me.polygons];o=link(D.objects.new('lam',me),h);m=o.modifiers.new('s','SOLIDIFY');m.thickness=.006;BL_.append(o)
    # Sensor: Bild der Landschaft, das die Linsen auf den Kopf stellen, darunter Farbfilter und Mikrolinsen
    SW,SH=1.50,1.50*9/16;GO=korn(mat('gold',(.75,.50,.18),.25,1.),60,.04);PC=korn(mat('platine',(.008,.016,.014),.45,0),40,.1)
    def platte(n,w,h,z,mt,dz=.02):
        me=D.meshes.new(n);x,y=w/2,h/2;me.from_pydata([(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z),(-x,-y,z+dz),(x,-y,z+dz),(x,y,z+dz),(-x,y,z+dz)],[],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.materials.append(mt);o=link(D.objects.new(n,me),AX);m=o.modifiers.new('b','BEVEL');m.width=.004;m.segments=2;return o
    platte('traeger',3.4,3.0,SEN+.05,PC);platte('keramik',SW+.34,SH+.34,SEN+.022,SCH,.03)
    for s in(-1,1):
        for k in range(54):o=platte('bond',.010,.085,SEN+.012,GO,.008);o.location=(-SW/2+.02+k*(SW-.04)/53,s*(SH/2+.085),0)
    EBENE=D.meshes.new('sensor');EBENE.from_pydata([(-SW/2,-SH/2,SEN),(SW/2,-SH/2,SEN),(SW/2,SH/2,SEN),(-SW/2,SH/2,SEN)],[],[(0,1,2,3)]);uv=EBENE.uv_layers.new();[setattr(uv.data[i],'uv',q) for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)])];PXN=480
    x=D.materials.new('sensor');x.use_nodes=True;t=x.node_tree;b=t.nodes['Principled BSDF'];N=t.nodes.new;L=t.links.new;EBENE.materials.append(x);link(D.objects.new('sensor',EBENE),AX)
    b.inputs['Base Color'].default_value=(.02,.022,.03,1);b.inputs['Roughness'].default_value=.20;b.inputs['Metallic'].default_value=.0;b.inputs['Coat Weight'].default_value=.4;b.inputs['Coat Roughness'].default_value=.05
    # Bild auf dem Sensor aus dem Rundumbild rechnen (Blick der Drohne nach vorn)
    HDR=D.images.load(os.environ['PANOF']);hw,hh=HDR.size
    SB=f'/tmp/sensorbild_{os.getpid()}.png';P0,nk0=W1.drohne(W1.T_RAUS);GIER=math.atan2(W1.DIR.y,W1.DIR.x)
    def m(op,*v):
        q=N('ShaderNodeMath');q.operation=op
        for j,a in enumerate(v):(L(a,q.inputs[j]) if hasattr(a,'node') else setattr(q.inputs[j],'default_value',a))
        return q.outputs[0]
    u_=N('ShaderNodeUVMap');sp=N('ShaderNodeSeparateXYZ');L(u_.outputs[0],sp.inputs[0]);px,py=m('MULTIPLY',sp.outputs[0],float(PXN)),m('MULTIPLY',sp.outputs[1],float(PXN*SH/SW));ix,iy=m('FLOOR',px),m('FLOOR',py)
    # Pixelmitte -> Blickrichtung in der Landschaft -> Rundumbild. Bild steht auf dem Kopf.
    HF=math.tan(math.radians(36));cx=m('MULTIPLY',m('SUBTRACT',m('DIVIDE',m('ADD',ix,.5),float(PXN)),.5),2*HF);cy=m('MULTIPLY',m('SUBTRACT',m('DIVIDE',m('ADD',iy,.5),float(PXN*SH/SW)),.5),2*HF*SH/SW)
    # lokales x des Sensors = Welt x; Drohne blickt nach +y; Abbildung dreht beide Achsen um
    rc=N('ShaderNodeCombineXYZ');L(m('MULTIPLY',cx,-1.),rc.inputs[0]);rc.inputs[1].default_value=1.;L(m('ADD',m('MULTIPLY',cy,-1.),-.16),rc.inputs[2]);ro=N('ShaderNodeVectorRotate');ro.rotation_type='Z_AXIS';ro.inputs['Angle'].default_value=GIER-math.pi;L(rc.outputs[0],ro.inputs[0]);et=N('ShaderNodeTexEnvironment');et.image=HDR;L(ro.outputs[0],et.inputs[0])
    fx,fy=m('SUBTRACT',px,ix),m('SUBTRACT',py,iy);gx,gy=m('MODULO',ix,2.),m('MODULO',iy,2.);fr_=m('ABSOLUTE',m('SUBTRACT',gx,gy));cc=N('ShaderNodeCombineColor');ro_=m('MULTIPLY',gx,gy);bl_=m('MULTIPLY',m('SUBTRACT',1.,gx),m('SUBTRACT',1.,gy));L(m('ADD',.05,m('MULTIPLY',ro_,1.)),cc.inputs[0]);L(m('ADD',.07,m('MULTIPLY',fr_,.9)),cc.inputs[1]);L(m('ADD',.06,m('MULTIPLY',bl_,1.2)),cc.inputs[2])
    PIX=N('ShaderNodeValue');mi=N('ShaderNodeMix');mi.data_type='RGBA';L(PIX.outputs[0],mi.inputs[0]);mi.inputs[6].default_value=(.33,.33,.33,1);L(cc.outputs[0],mi.inputs[7]);r2=m('ADD',m('POWER',m('SUBTRACT',fx,.5),2.),m('POWER',m('SUBTRACT',fy,.5),2.));kup=N('ShaderNodeMapRange');kup.interpolation_type='SMOOTHSTEP';kup.inputs[1].default_value=.24;kup.inputs[2].default_value=.10;L(r2,kup.inputs[0]);kl=N('ShaderNodeMix');kl.data_type='FLOAT';L(PIX.outputs[0],kl.inputs[0]);kl.inputs[2].default_value=1.;L(kup.outputs[0],kl.inputs[3])
    mm=N('ShaderNodeVectorMath');mm.operation='MULTIPLY';L(et.outputs[0],mm.inputs[0]);L(mi.outputs[2],mm.inputs[1]);ms=N('ShaderNodeVectorMath');ms.operation='SCALE';L(mm.outputs[0],ms.inputs[0]);L(kl.outputs[0],ms.inputs['Scale']);L(ms.outputs[0],b.inputs['Emission Color']);EMS=b.inputs['Emission Strength'];EMS.default_value=2.4
    bu=N('ShaderNodeBump');bu.inputs['Distance'].default_value=.0016;L(PIX.outputs[0],bu.inputs['Strength']);L(m('SQRT',m('MAXIMUM',0.,m('SUBTRACT',.25,r2))),bu.inputs['Height']);L(bu.outputs[0],b.inputs['Normal'])
    # ---- Umgebung: Drohne steht fest mit Nase +y, die Landschaft wird gedreht
    wo=D.worlds.new('w');sc.world=wo;wo.use_nodes=True;t=wo.node_tree;tc=t.nodes.new('ShaderNodeTexCoord');ro=t.nodes.new('ShaderNodeVectorRotate');ro.rotation_type='Z_AXIS';ro.inputs['Angle'].default_value=GIER-math.pi;t.links.new(tc.outputs['Generated'],ro.inputs[0]);e_=t.nodes.new('ShaderNodeTexEnvironment');e_.image=HDR;t.links.new(ro.outputs[0],e_.inputs[0]);t.links.new(e_.outputs[0],t.nodes['Background'].inputs[0])
    az,el=math.radians(float(os.environ.get('AZ','215'))),math.radians(float(os.environ.get('EL','34')));SO=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)));DREH=Matrix.Rotation(-(GIER-math.pi/2),3,'Z');l=D.lights.new('s','SUN');l.energy=4.2;l.angle=.009;l.color=(1,.93,.82);o=link(D.objects.new('s',l));o.rotation_euler=(DREH@SO).to_track_quat('Z','Y').to_euler()
    # schwaches Licht hinter der Blende (Streulicht vom Sensor) und im Tubus
    def li(z,e,c,x=0,y=0,s=.25):l=D.lights.new('l','POINT');l.energy=e;l.color=c;l.shadow_soft_size=s*RL;o=link(D.objects.new('l',l),AX);o.location=(x,y,z);o.visible_transmission=False;o.visible_camera=False;return l
    L1=li(.62,2.2,(.80,.90,1.),.55,.5,.10);L2=li(2.25,1.1,(1.,.86,.70),-.35,.35,.08);L3=li(3.5,1.0,(.75,.88,1.),.3,-.35,.08);L4=li(4.9,1.0,(1.,.93,.84),-.5,.7,.2)
    # schwebende Pollen im Sonnenlicht, geben der Zeitlupe Tiefe
    WU=link(D.objects.new('wu',None));ST=link(D.objects.new('st',None));rg=np.random.default_rng(5);PO=mat('pollen',(.95,.93,.86),.8);PO.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.95,.85,1);PO.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.35;me=None
    for i in range(int(os.environ.get('POLLEN','130'))):
        if me is None:bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);o=bpy.context.object;me=o.data;me.materials.append(PO)
        else:o=link(D.objects.new('po',me))
        a=rg.uniform(-math.pi,math.pi);q=rg.uniform(2.2,9.5);o.parent=ST;o.location=LC+Vector((q*math.sin(a),q*math.cos(a),rg.uniform(-2.5,3.2)));o.scale=(rg.uniform(.006,.017),)*3
    # ---- Kamera
    cam=D.cameras.new('c');CO=link(D.objects.new('c',cam));sc.camera=CO;cam.clip_start=.0004;cam.clip_end=5000;CO.rotation_mode='QUATERNION';cam.dof.use_dof=True;cam.dof.aperture_blades=9
    C0,Z0=W1.nah(W1.T_RAUS);rel=(DREH@(C0-P0))*(K/MASS);bl0=(DREH@(Z0-C0)).normalized();ro0=math.atan2(-rel.x,rel.y);rad0=math.hypot(rel.x,rel.y);SEI=1. if ro0>0 else -1.
    # Stuetzpunkte zylindrisch um die Linse: Zeit, Winkel (0 = vor der Nase), Abstand, Hoehe
    r0=rel-LC;ro0=math.atan2(-r0.x,r0.y);ro0=ro0 if SEI>0 else ro0;rad0=math.hypot(r0.x,r0.y)
    STZ=[(0.,ro0,rad0,r0.z),(.80,SEI*1.95,7.2,1.9),(2.15,SEI*1.02,5.5,.58),(T_VORN,SEI*.22,2.6,-.12),(T_RUHE,0.,.62,0.)]
    def hermite(t):
        i=max(j for j in range(len(STZ)) if STZ[j][0]<=t or j==0);i=min(i,len(STZ)-2);g=lambda j,k:0. if j in(0,len(STZ)-1) and k!=2 else (STZ[min(j+1,len(STZ)-1)][k]-STZ[max(j-1,0)][k])/(STZ[min(j+1,len(STZ)-1)][0]-STZ[max(j-1,0)][0]);a,b=STZ[i],STZ[i+1];h=b[0]-a[0];u=(t-a[0])/h;return [(2*u**3-3*u*u+1)*a[k]+(u**3-2*u*u+u)*h*g(i,k)+(-2*u**3+3*u*u)*b[k]+(u**3-u*u)*h*g(i+1,k) for k in(1,2,3)]
    def tiefe(t):      # Ort auf der Linsenachse in Linsenradien, negativ = vor dem Glas
        a=-.62/RL
        if t<T_GLAS:u=(t-T_RUHE)/(T_GLAS-T_RUHE);return a+(-.30-a)*(1-(1-u)**2*(1-.0*u)) if False else -math.exp(math.log(-a)*(1-ss(0,1,u)*.999-.001*u)+math.log(.32)*(ss(0,1,u)*.999+.001*u))
        u=(t-T_GLAS)/(T_SENS-T_GLAS);rest=SEN+.32;d=math.exp(math.log(rest)*(1-u)**1.0*1.0+math.log(.020)*u) if False else None
        # gleichmaessig durch das Glas, dann logarithmisch auf die Pixel zu
        if u<.62:return -.32+(SEN-.75+.32)*(u/.62)**1.35
        w=(u-.62)/.38;return SEN-math.exp(math.log(.75)*(1-w)+math.log(.021)*w)
    def pose(t):
        if t<T_RUHE:
            a,rr,h=hermite(t);p=LC+Vector((-math.sin(a)*rr,math.cos(a)*rr,h));zi=Vector((0,.05*K,0)).lerp(LC,ss(1.6,2.8,t));f=bl0.lerp((zi-p).normalized(),ss(0,.75,t)).normalized();roll=.10*SEI*math.sin(math.pi*ss(.2,3.05,t));fo=(zi-p).length if t>.3 else 4.5;br=25+ (40-25)*ss(2.1,T_RUHE,t);ap=11.
        else:
            z=tiefe(t);wk=(ss(T_RUHE,T_GLAS,t))*(1-ss(T_GLAS+.55,T_SENS-.5,t));p=LC+Vector((.10*wk*math.sin(z*.9),0,.08*wk*math.cos(z*.8)))*RL+Vector((0,-z*RL,0));f=Vector((0,-1,0));f=(f+Vector((.03*wk*math.cos((t-.75)*2),0,.02*wk))).normalized();roll=math.pi*ss(T_GLAS+.35,T_SENS-.25,t)
            zf=-.05 if t<T_GLAS-.1 else 2.8 if z<2.2 else SEN;fo=max(.006,(zf-z)*RL);br=40+(24-40)*ss(T_GLAS-.25,T_GLAS+.35,t);ap=11. if t<T_GLAS else 30.
        q=f.to_track_quat('-Z','Y');from mathutils import Quaternion
        CO.location=p;CO.rotation_quaternion=q@Quaternion((0,0,1),roll);cam.lens=br;return p,fo,ap
    r=sc.render;r.engine='CYCLES';import karte;karte.an(sc);c=sc.cycles;c.samples=SPP;c.use_denoising=True;c.max_bounces=14;c.transmission_bounces=12;c.glossy_bounces=5;c.transparent_max_bounces=16;c.sample_clamp_indirect=4;c.caustics_refractive=True;c.caustics_reflective=False;r.resolution_x=BR;r.resolution_y=round(BR/2.39/2)*2;r.use_persistent_data=True;r.use_motion_blur=True;r.motion_blur_shutter=.5;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=float(os.environ.get('EX','0'));r.image_settings.file_format='PNG';be=[CO,ST,WU]+PRO
    # Rumpf an einem eigenen Gelenk, Gimbal und Objektiv stehen still
    PIV=Vector((0,.14*K,.01*K));WU=be[2]
    WU.location=PIV;bpy.context.view_layer.update()
    for o in neu:
        if o.parent is DR or o.parent==DR:
            if 'gimbal' in o.name:continue
            o.parent=WU;o.matrix_parent_inverse=WU.matrix_world.inverted()@DR.matrix_world
    nk=nk0
    for f in bl:
        t=f/FPS;c.seed=f
        for o in be:o.animation_data_clear()
        for k in(-1,1,0):
            p,fo,ap=pose(max(0,t+k/FPS));CO.keyframe_insert('location',frame=10+k);CO.keyframe_insert('rotation_quaternion',frame=10+k)
            # Bullet-Time: in 0,55 s von Echtzeit in extreme Zeitlupe, Rotoren drehen sichtbar langsam weiter, der Rumpf pendelt nach, die Kamera am Gimbal bleibt ruhig
            tt=max(0,t+k/FPS);u_=min(1,tt/.55);ph=2.6*tt+(37-2.6)*.55/3*(1-(1-u_)**3);w_=math.sin(math.pi*ss(0,T_RUHE,tt));WU.rotation_euler=(-.075*w_,SEI*.085*math.sin(2*math.pi*ss(0,T_RUHE,tt))*.8,0);WU.location=PIV+Vector((0,0,.10*w_));WU.keyframe_insert('rotation_euler',frame=10+k);WU.keyframe_insert('location',frame=10+k);ST.location=Vector((SEI*.5,-.9,.28))*(tt-T_GLAS/2);ST.keyframe_insert('location',frame=10+k)
            for i,o in enumerate(PRO):o.rotation_euler=(PB[o.name].x,PB[o.name].y,PB[o.name].z+(1 if i%2 else -1)*((W1.T_RAUS)*37+ph));o.keyframe_insert('rotation_euler',frame=10+k)
        z=tiefe(t) if t>=T_RUHE else -9;oe=.10+.56*ss(.6,2.3,z)
        for o in BL_:o.location=(0,oe+0.,0);o.rotation_euler[2]=.35-.30*ss(.6,2.3,z)
        PIX.outputs[0].default_value=ss(1.1,.35,SEN-z) if False else 1-ss(.10,.42,SEN-z)
        cam.dof.focus_distance=fo;cam.dof.aperture_fstop=ap*float(os.environ.get('BLF','1'));sc.view_settings.exposure=float(os.environ.get('EX','0'))+1.1*ss(-.9,.3,z)*(1-ss(3.2,4.4,z));sc.frame_set(10)
        r.filepath=f'/tmp/makro_{os.getpid()}.png';t0=time.time();bpy.ops.render.render(write_still=True);zi=f'{OUT}/{f:04d}.png';shutil.copyfile(r.filepath,zi+'.t');os.replace(zi+'.t',zi);print('BILD',f,round(time.time()-t0,1),flush=True)
