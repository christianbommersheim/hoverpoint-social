# Hoverpoint-Drohne: eigenes Modell einer klappbaren Kameradrohne (kein Nachbau eines Herstellermodells). Breite rund 1, Nase nach +y
from welt import *
def extr(name,qs,mt,par,sub=2,bev=0):
    "Koerper aus Querschnitten: qs=[(y,halbe Breite,z unten,z oben,Rundung)]"
    n=40;v=[];f=[]
    for y,w,zu,zo,e in qs:
        zc,zh=(zu+zo)/2,(zo-zu)/2
        for j in range(n):
            p=2*math.pi*j/n;c,s=math.cos(p),math.sin(p);v.append((w*math.copysign(abs(c)**e,c),y,zc+zh*math.copysign(abs(s)**e,s)))
    for i in range(len(qs)-1):
        for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    f+=[tuple(range(n)),tuple((len(qs)-1)*n+j for j in range(n))[::-1]]
    o=mesh(name,v,f,mt,True,par=par);m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=sub;return o
def korn(M,sc,st,dist=.002):
    "feine Spritzguss-Struktur und leicht wechselnde Rauheit"
    t=M.node_tree;b=t.nodes['Principled BSDF'];n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=3;co=t.nodes.new('ShaderNodeTexCoord');u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=st;u.inputs['Distance'].default_value=dist
    n2=t.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=9;n2.inputs['Detail'].default_value=6;mr=t.nodes.new('ShaderNodeMapRange');r=b.inputs['Roughness'].default_value
    for i,v in enumerate((.35,.65,r*.82,min(1,r*1.22))):mr.inputs[i+1].default_value=v
    for a,c in((co.outputs['Object'],n.inputs['Vector']),(n.outputs[0],u.inputs['Height']),(u.outputs[0],b.inputs['Normal']),(co.outputs['Object'],n2.inputs['Vector']),(n2.outputs[0],mr.inputs[0]),(mr.outputs[0],b.inputs['Roughness'])):t.links.new(a,c)
    return M
def kant(name,qs,mt,par,fase=.0022,seg=2):
    "Harte Flaechen mit feiner Fase: qs=[(y,[(x,z),...])], alle Querschnitte mit gleich vielen Punkten"
    n=len(qs[0][1]);v=[(x,y,z) for y,p in qs for x,z in p];f=[]
    for i in range(len(qs)-1):
        for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    f+=[tuple(range(n))[::-1],tuple((len(qs)-1)*n+j for j in range(n))]
    o=mesh(name,v,f,mt,True,par=par);bm=__import__('bmesh').new();bm.from_mesh(o.data);__import__('bmesh').ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    if fase:
        m=o.modifiers.new('b','BEVEL');m.width=fase;m.segments=seg;m.limit_method='ANGLE';m.angle_limit=math.radians(9)
    m=o.modifiers.new('n','WEIGHTED_NORMAL');m.keep_sharp=True;m.weight=80;return o
def quader(name,w,d,h,loc,mt,par,fase=.0016,oben=1.,vorn=1.):
    "Kiste mit Fase, oben und vorn verjuengbar"
    p=lambda k:[(-w/2*k,-h/2),(w/2*k,-h/2),(w/2*k*oben,h/2),(-w/2*k*oben,h/2)]
    o=kant(name,[(-d/2,p(1.)),(d/2,p(vorn))],mt,par,fase);o.location=loc;return o
OBJEKTIV=(0,.2520,-.0400)   # Mitte der Frontlinse im Drohnenraum
def huelle(name,ringe,mats,par,falz={},matidx=None,sub=3,kappen=(1,1),querfalz={},hart=0):
    "Glatte Schale aus einem Guss: Ringe gleicher Punktzahl, einzelne Laengslinien als Charakterkante (falz={Punkt:Schaerfe})"
    import bmesh
    n=len(ringe[0]);falz={k:1. for k in range(n)} if hart else falz
    R_=[list(map(Vector,r)) for r in ringe]
    def mitte(r):return sum(r,Vector())/len(r)
    if kappen[0]:c=mitte(R_[0]);R_=[[c+(p-c)*.55 for p in R_[0]]]+R_
    if kappen[1]:c=mitte(R_[-1]);R_=R_+[[c+(p-c)*.55 for p in R_[-1]]]
    v=[p for r in R_ for p in r];f=[];mi=[]
    for a in range(len(R_)-1):
        for k in range(n):f.append((a*n+k,a*n+(k+1)%n,(a+1)*n+(k+1)%n,(a+1)*n+k));mi.append(matidx(k) if matidx and 1<a<len(R_)-3 else 0)
    for a,q in((0,tuple(range(n))[::-1]),(len(R_)-1,tuple(range(n)))):
        c=len(v);v.append(mitte(R_[a]));m=n//2
        for k in range(0,n,2):f.append((c,a*n+k,a*n+(k+1)%n,a*n+(k+2)%n) if a else (c,a*n+(k+2)%n,a*n+(k+1)%n,a*n+k));mi.append(0)
    o=mesh(name,v,f,mats[0],True,par=par)
    for m in mats[1:]:o.data.materials.append(m)
    for p,m in zip(o.data.polygons,mi):p.material_index=m
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);cl=bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
    for e in bm.edges:
        a,b=e.verts[0].index,e.verts[1].index
        if max(a,b)<len(R_)*n and a%n==b%n and a%n in falz:e[cl]=falz[a%n]
        elif max(a,b)<len(R_)*n and a//n==b//n and a//n in querfalz:e[cl]=querfalz[a//n]
    bm.to_mesh(o.data);bm.free();m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=sub
    if hart:
        m=o.modifiers.new('b','BEVEL');m.width=hart;m.segments=2;m.limit_method='ANGLE';m.angle_limit=math.radians(13);m.use_clamp_overlap=True
        m=o.modifiers.new('n','WEIGHTED_NORMAL');m.keep_sharp=True;m.weight=90
    return o
def anlegen(o,ziel,ab):
    m=o.modifiers.new('w','SHRINKWRAP');m.target=ziel;m.wrap_method='NEAREST_SURFACEPOINT';m.wrap_mode='ABOVE_SURFACE';m.offset=ab;return o
def fuge(name,pts,ziel,par,mt,br=.0011,ab=.00015,zu=False,nah=Vector((0,0,1))):
    "Spaltmass: schmales Band, das sich an die Schale legt"
    P=[Vector(p) for p in pts];D_=[];N=len(P)
    for a in range(N if zu else N-1):
        p,q=P[a],P[(a+1)%N];k=max(2,int((q-p).length/.0025));D_+=[p.lerp(q,t/k) for t in range(k)]
    if not zu:D_.append(P[-1])
    v=[];n=len(D_)
    for a in range(n):
        t=(D_[(a+1)%n if zu else min(n-1,a+1)]-D_[(a-1)%n if zu else max(0,a-1)]).normalized();s=t.cross(nah).normalized()*br/2;v+=[D_[a]+s,D_[a]-s]
    f=[(2*a,2*a+1,(2*a+3)%(2*n),(2*a+2)%(2*n)) for a in range(n if zu else n-1)];return anlegen(mesh(name,v,f,mt,True,par=par),ziel,ab)
def feld(name,c,ex,ey,w,h,r,ziel,par,mt,ab=.0005):
    "Glasfeld mit runden Ecken, buendig auf der Schale"
    c,ex,ey=Vector(c),Vector(ex).normalized(),Vector(ey).normalized();R_=14;n=56;v=[c];f=[]
    def rand(a):
        x,y=math.cos(a),math.sin(a);e=2/ r;return math.copysign(abs(x)**(2/r),x)*w/2,math.copysign(abs(y)**(2/r),y)*h/2
    for i in range(1,R_+1):
        for j in range(n):x,y=rand(2*math.pi*j/n);v.append(c+ex*x*i/R_+ey*y*i/R_)
    for j in range(n):f.append((0,1+j,1+(j+1)%n))
    for i in range(R_-1):
        for j in range(n):f.append((1+i*n+j,1+(i+1)*n+j,1+(i+1)*n+(j+1)%n,1+i*n+(j+1)%n))
    return anlegen(mesh(name,v,f,mt,True,par=par),ziel,ab)
def drohne(par=None):
    from mathutils import Matrix
    g=empty('drohne',par)
    G=korn(mat('graphit','#6f787c',.44,**{'Coat Weight':.08,'Coat Roughness':.4}),1400,.035,.0006);G2=korn(mat('graphit2','#2f3639',.46),1400,.04,.0006);K=mat('schwarz','#0b0d0e',.40);FU=mat('fuge','#07090a',.8)
    AL=mat('alu','#b9c2c6',.20,1);AD=mat('aludunkel','#3d4447',.24,1);GL=mat('glas','#030507',.03,**{'Coat Weight':1.,'Coat Roughness':.015});KU=mat('kupfer','#7a4524',.35,1);LD=mat('ldm',em='#dffcff',es=7);SP=mat('spitze','#c4cdd0',.42)
    # ---- Rumpf in einem Stueck: 14 Punkte je Schnitt. 3/11 Taille, 5/9 Schulter
    def quer(y,w,zu,zo,sch=.72):
        h=zo-zu;t=zu+h*.44;h_=[(w*.62,zu),(w*.86,zu+h*.17),(w,t),(w*.955,zu+h*.70),(w*sch,zo),(w*.34,zo+h*.004)]
        return [(0,y,zu)]+[(x,y,z) for x,z in h_]+[(0,y,zo+h*.006)]+[(-x,y,z) for x,z in h_[::-1]]
    RU=huelle('rumpf',[quer(-.2360,.0700,-.0300,.0560,.74),quer(-.2230,.0830,-.0440,.0715,.74),quer(-.1300,.0850,-.0490,.0745,.73),quer(-.0200,.0850,-.0490,.0735,.71),quer(.0420,.0835,-.0480,.0690,.69),quer(.1150,.0760,-.0370,.0520,.68),quer(.1700,.0680,-.0130,.0390,.70),quer(.2120,.0590,-.0010,.0290,.72),quer(.2290,.0500,.0040,.0190,.78)],[G,G2],g,{},lambda k:1 if k in(0,1,12,13) else 0,2,(1,1),{1:1.,2:1.,5:1.,7:.9,8:1.,9:1.},.0016)
    ta=[];
    for y,w,zu,zo in((-.2230,.0830,-.0440,.0715),(-.1300,.0850,-.0490,.0745),(-.0200,.0850,-.0490,.0735),(.0420,.0835,-.0480,.0690),(.1150,.0760,-.0370,.0520),(.1700,.0680,-.0130,.0390),(.2120,.0590,-.0010,.0290)):ta.append((w,y,zu+(zo-zu)*.30))
    for s in(-1,1):fuge('nahtS',[(s*x,y,z) for x,y,z in ta],RU,g,FU,.0010,nah=Vector((s,0,0)))
    # Akku buendig: nur Spaltmass, Entriegelung an den Flanken, Taste und Leuchtpunkte
    fuge('nahtA',[(-.0560,-.2350,.054),(-.0565,-.2240,.0715),(-.0570,-.130,.0745),(-.0560,-.050,.0738),(-.0400,-.024,.0736),(.0400,-.024,.0736),(.0560,-.050,.0738),(.0570,-.130,.0745),(.0565,-.2240,.0715),(.0560,-.2350,.054)],RU,g,FU,.0013)
    for s in(-1,1):
        feld('griff',(s*.083,-.196,.034),(0,1,0),(0,0,1),.034,.013,4,RU,g,G2,.0004)
        for i in range(5):fuge('rf',[(s*.083,-.206+i*.005,.030),(s*.083,-.206+i*.005,.038)],RU,g,FU,.0011,.0006,nah=Vector((s,0,0)))
    feld('taste',(0,-.182,.074),(1,0,0),(0,1,0),.0170,.0170,2,RU,g,G2,.0005);feld('taste2',(0,-.182,.074),(1,0,0),(0,1,0),.0060,.0060,2,RU,g,AL,.0009)
    for i in range(4):feld('ld',(-.0150+i*.010,-.160,.074),(1,0,0),(0,1,0),.0058,.0020,3,RU,g,LD,.0006)
    for s in(-1,1):fuge('haube',[(s*.0400,-.018,.0735),(s*.0380,.040,.069),(s*.0300,.112,.0525),(s*.0140,.170,.0392)],RU,g,FU,.0010)
    # Hoverpoint-Logo als bedruckte Flaeche auf der Oberseite, Spitze zeigt zum Heck
    LM=mat('logo','#ffffff',.36);t=LM.node_tree;im=t.nodes.new('ShaderNodeTexImage');im.image=D.images.load(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'logo_drohne.png'));pb=t.nodes['Principled BSDF'];t.links.new(im.outputs['Color'],pb.inputs['Base Color']);t.links.new(im.outputs['Alpha'],pb.inputs['Alpha']);lb=.0860;lh=lb*1079/1299
    lo=feld('logo',(0,-.092,.0745),(1,0,0),(0,1,0),lb*1.16,lh*1.16,9,RU,g,LM,.0005);uv=lo.data.uv_layers.new()
    for l in lo.data.loops:x,y,_=lo.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(x/lb+.5,(y+.092)/lh+.5)
    im.extension='CLIP'
    # Kuehlschlitze hinten seitlich, fein
    for s in(-1,1):
        for i in range(9):fuge('kuehl',[(s*.080,-.060+i*.0062,-.020),(s*.080,-.0565+i*.0062,-.034)],RU,g,FU,.0024,.0002,nah=Vector((s,0,0)))
    # Sensorfenster buendig in Nase, Heck und Boden
    for s in(-1,1):
        feld('auge',(s*.0275,.1920,.0350),(1,0,0),(0,1,-.27),.0270,.0190,6,RU,g,GL,.0008);feld('augeR',(s*.0275,.1920,.0350),(1,0,0),(0,1,-.27),.0310,.0228,6,RU,g,K,.0004)
        feld('heck',(s*.0340,-.236,.030),(1,0,0),(0,0,1),.0240,.0130,6,RU,g,GL,.0006)
        for y in(-.085,-.020):feld('boden',(s*.024,y,-.048),(1,0,0),(0,1,0),.0170,.0170,2,RU,g,GL,.0006)
    feld('licht',(0,-.052,-.048),(1,0,0),(0,1,0),.0150,.0110,3,RU,g,mat('leucht','#d8dcd6',.3),.0006)
    # Schriftzug flach auf der Flanke
    for s in(-1,1):
        c=D.curves.new('schrift','FONT');c.body='HOVERPOINT';c.size=.0165;c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=3
        for p_ in('/home/claude/fett.ttf','/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'):
            if __import__('os').path.exists(p_):c.font=D.fonts.load(p_);break
        tmp=D.objects.new('t',c);bpy.context.collection.objects.link(tmp);bpy.context.view_layer.update();me=D.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()));D.objects.remove(tmp);me.materials.clear();me.materials.append(G2)
        Zv=Vector((s,0,.12)).normalized();Xv=Vector((0,s,0));M=Matrix((Xv,Zv.cross(Xv),Zv)).transposed().to_4x4();M.translation=Vector((s*.0865,-.105,.0300));me.transform(M);o=D.objects.new('schrift',me);bpy.context.collection.objects.link(o);o.parent=g;anlegen(o,RU,.0004)
    # ---- Arme: wachsen aus der Schulter, ein fliessender Koerper bis zum Motorbecher
    props=[]
    for sx in(-1,1):
        for sy in(-1,1):
            vo=sy>0;q=Vector((sx*.0690,.1080 if vo else -.1330,.0170 if vo else -.0150));p=Vector((sx*(.345 if vo else .335),.268 if vo else -.248,.0330 if vo else .0060));d=p-q;L=d.length
            zyl=lathe('gelenk',[(.0215,-.0225),(.0238,-.0200),(.0238,.0200),(.0215,.0225)] if vo else [(.0205,-.0200),(.0228,-.0175),(.0228,.0180),(.0205,.0200)],G,72,g);zyl.location=q;lathe('gelenkf',[(.0240 if vo else .0230,.0130),(.0240 if vo else .0230,.0139)],FU,72,zyl)
            dz=(.0226 if vo else .0201);lathe('gelenkd',[(.0120,dz-.0004),(.0120,dz+.0003),(.0112,dz+.0005)],G2,48,zyl)
            def rq(u,w,h,z):y=L*u;return[(0,y,z-h),(w*.58,y,z-h),(w*.94,y,z-h*.52),(w,y,z-h*.05),(w*.94,y,z+h*.40),(w*.55,y,z+h),(0,y,z+h),(-w*.55,y,z+h),(-w*.94,y,z+h*.40),(-w,y,z-h*.05),(-w*.94,y,z-h*.52),(-w*.58,y,z-h)]
            bo=.0075 if vo else .0050
            ar=huelle('arm',[rq(-.02,.0190,.0175,0),rq(.05,.0205,.0185,0),rq(.16,.0190,.0180,bo*.45),rq(.34,.0160,.0155,bo),rq(.58,.0135,.0132,bo*1.05),rq(.80,.0125,.0118,bo*.75),rq(.92,.0140,.0118,bo*.25),rq(1.,.0165,.0118,0)],[G],g,{},None,2,(1,0),{3:1.,7:.9},.0011);ar.location=q;ar.rotation_euler=d.to_track_quat('Y','Z').to_euler()
            mo=empty('mo',g);mo.location=p;lathe('becher',[(.0170,-.0290),(.0262,-.0190),(.0262,.0040),(.0246,.0062),(.0225,.0062)],G,10,mo,False);_m=D.objects[-1] if False else [o for o in mo.children if o.name.startswith('becher')][-1];_b=_m.modifiers.new('b','BEVEL');_b.width=.0012;_b.segments=2;_m.rotation_euler[2]=math.atan2(d.y,d.x)+math.pi/10;lathe('stator',[(.0208,.0050),(.0208,.0112)],KU,56,mo)
            e=empty('prop',mo);e.location=(0,0,.0108);lathe('glocke',[(.0236,0),(.0246,.0012),(.0246,.0118),(.0234,.0142),(.0160,.0156),(.0075,.0158),(.0070,.0200),(.0056,.0212)],AD,72,e);lathe('kante',[(.0247,.0100),(.0247,.0108)],AL,72,e)
            for k in range(9):a=2*math.pi*k/9;box('schlitz',.0072,.0030,.0010,(.0186*math.cos(a),.0186*math.sin(a),.0150),FU,e,.0004,a)
            for k in(0,1):
                st=28;m_=10;v=[];f=[]
                for i in range(st):
                    u=i/(st-1);r=.010+.180*u;ch=.0085+.0215*math.sin(min(1,u*2.4)*math.pi/2)*(1-.62*u**1.5)
                    if u>.93:ch*=1-.60*((u-.93)/.07)**1.6
                    tw=math.radians(23*(1-u)+6);sw=.016*u*u-.006*u;lift=.0050+.005*u**2
                    for j in range(m_):
                        a=2*math.pi*j/m_;x=ch*.5*math.cos(a);z=ch*.045*math.sin(a)+.05*ch*(1-(2*x/ch)**2);v.append((r,sw+x*math.cos(tw),.0165+lift+z+x*math.sin(tw)*(1 if sx*sy>0 else -1)))
                for i in range(st-1):
                    for j in range(m_):f.append((i*m_+j,i*m_+(j+1)%m_,(i+1)*m_+(j+1)%m_,(i+1)*m_+j))
                f.append(tuple((st-1)*m_+j for j in range(m_)))
                bl=mesh('blatt',v,f,K,True,par=e);bl.rotation_euler[2]=math.pi*k;bl.data.materials.append(SP)
                for pi,po in enumerate(bl.data.polygons):po.material_index=1 if pi//m_>=st-3 else 0
                kl=lathe('klapp',[(.0062,.0130),(.0068,.0142),(.0068,.0232),(.0056,.0246)],K,32,e);kl.location=(.0105*(1 if k==0 else -1),0,0);lathe('ks',[(.0026,.0244),(.0026,.0250)],AL,20,kl)
            na=box('nabe',.0230,.0110,.0080,(0,0,.0190),K,e,.0030)
            props.append((e,sx*sy))
            # Fuss waechst aus dem Becher
            tf=.052 if vo else .018;w=lambda a,c,z:[(0,-c,z),(a*.7,-c*.7,z),(a,0,z),(a*.7,c*.7,z),(0,c,z),(-a*.7,c*.7,z),(-a,0,z),(-a*.7,-c*.7,z)]
            fu=huelle('fuss',[w(.0125,.0150,-.0230),w(.0085,.0125,-.0310),w(.0062,.0100,-.0310-tf*.45),w(.0052,.0082,-.0310-tf*.92),w(.0040,.0066,-.0310-tf)],[G2],mo,{},None,1,(1,1),{1:1.,5:1.},.0007);fu.rotation_euler[2]=math.atan2(d.y,d.x)-math.pi/2
            le=lathe('led',[(.0112,-.0302),(.0196,-.0298),(.0206,-.0278)],mat('led',em='#35ff8a' if sy<0 else '#eaf6ff',es=16 if sy<0 else 20),48,mo)
    # ---- Kamera sitzt eng unter der Nase, Halterung als schlanker Buegel
    gi=empty('gimbal',g);gi.location=(0,.205,-.0400)
    hals=lathe('hals',[(.0190,.0220),(.0190,.0420),(.0150,.0480)],G2,56,gi);hals.location=(0,-.026,0)
    bg=lambda y,z,w,h:[(-w,y,z-h),(0,y,z-h*1.05),(w,y,z-h),(w*1.1,y,z),(w,y,z+h),(0,y,z+h*1.05),(-w,y,z+h),(-w*1.1,y,z)]
    huelle('ruecken',[[(x,-.0340+dy,z) for dy,z in((-.0060,-.0125),(0,-.0135),(.0060,-.0125),(.0072,0),(.0060,.0125),(0,.0135),(-.0060,.0125),(-.0072,0))] for x in(-.0470,-.0300,0,.0300,.0490)],[G2],gi,{},None,2,(1,1),{1:1.,5:1.},.0010)
    huelle('traeger',[bg(-.0260,.0110,.0130,.0135),bg(-.0300,-.0030,.0120,.0120),bg(-.0330,-.0060,.0110,.0100)],[G2],gi,{},None,2)
    for s in(-1,1):
        huelle('buegel',[[(s*.0480+dx,y,z) for dx,z in((-.0038,-h),(0,-h*1.06),(.0038,-h),(.0046,0),(.0038,h),(0,h*1.06),(-.0038,h),(-.0046,0))] for y,h in((-.0390,.0110),(-.0280,.0130),(-.0080,.0120),(.0080,.0140),(.0160,.0125))],[G2],gi,{},None,2,(1,1),{1:1.,2:1.,4:1.,5:1.},.0010)
        n=lathe('nick',[(.0138,-.0060),(.0150,-.0045),(.0150,.0040),(.0138,.0056)],G2,64,gi);n.location=(s*.0480,.0020,0);n.rotation_euler[1]=s*math.pi/2;lathe('nickd',[(.0095,.0054),(.0095,.0060)],AD,48,n)
    ka=empty('kamera',gi)
    def kq(y,w,h):
        c=min(w,h)*.30;return[(-w+c,y,-h),(0,y,-h),(w-c,y,-h),(w,y,-h+c),(w,y,h-c),(w-c,y,h),(0,y,h),(-w+c,y,h),(-w,y,h-c),(-w,y,-h+c)]
    huelle('kopf',[kq(-.0260,.0300,.0190),kq(-.0225,.0375,.0245),kq(-.0050,.0405,.0265),kq(.0200,.0405,.0265),kq(.0255,.0385,.0245)],[G2],ka,{},None,2,(1,1),{1:1.,2:1.,3:1.,4:1.,5:1.},.0014)
    fr=huelle('front',[kq(.0240,.0372,.0238),kq(.0270,.0372,.0238),kq(.0280,.0360,.0226)],[mat('frontglas','#060809',.09,**{'Coat Weight':1.,'Coat Roughness':.03})],ka,{},None,2,(1,1),{1:1.,2:1.,3:1.},.0008)
    ob=empty('ob',ka);ob.location=(0,.0275,0);ob.rotation_euler[0]=-math.pi/2
    lathe('tubus',[(.0212,-.004),(.0212,.0088),(.0200,.0108),(.0176,.0108),(.0160,.0082),(.0146,.0074),(.0140,.0050)],AD,96,ob);lathe('ring',[(.0177,.0109),(.0181,.0112),(.0196,.0112),(.0200,.0109)],AL,96,ob);lathe('innen',[(.0175,.0106),(.0160,.0080),(.0143,.0072)],K,96,ob)
    LG=mat('objglas','#120a3c',.03,.7,**{'Coat Weight':1.,'Coat Roughness':.012});L2=mat('objglas2','#06304a',.03,.6,**{'Coat Weight':1.,'Coat Roughness':.012})
    lathe('linse',[(.0145,.0068),(.0125,.0084),(.0098,.0096)],LG,80,ob);lathe('lring',[(.0100,.0094),(.0100,.0099),(.0094,.0101)],K,80,ob);lathe('linse2',[(.0095,.0096),(.0070,.0106),(.0035,.0112),(.0002,.0114)],L2,80,ob)
    for z,r_ in((.0125,.0052),(-.0125,.0038)):t_=lathe('neben',[(r_,0),(r_,.0016),(r_*.8,.0018)],K,40,ka);t_.location=(.0290,.0278,z);t_.rotation_euler[0]=-math.pi/2;lathe('nl',[(r_*.78,.0010),(r_*.4,.0021),(.0002,.0024)],GL,32,t_)
    return g,props,gi
if __name__=='__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;wo=D.worlds.new('w');sc.world=wo;wo.use_nodes=True;wo.node_tree.nodes['Background'].inputs[0].default_value=(.02,.028,.034,1)
    g,pr,gi=drohne();[setattr(e,'rotation_euler',(0,0,.7*i+.4)) for i,(e,s) in enumerate(pr)];mesh('b',[(-4,-4,-.0850),(4,-4,-.0850),(4,4,-.0850),(-4,4,-.0850)],[(0,1,2,3)],mat('bo','#1a2023',.35))
    def fl(loc,w,h,e,c):
        l=D.lights.new('l','AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=e;l.color=lin(c);o=D.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    fl((-1.6,-1.0,1.2),.5,1.6,44,'#ffe6cc');fl((1.6,.6,.9),.3,1.6,30,'#a9e4ff');fl((0,.8,1.8),1.4,.5,30,'#ffffff');fl((.3,2.2,.7),1.6,.5,26,'#ffffff')
    c=D.cameras.new('c');co=D.objects.new('c',c);bpy.context.collection.objects.link(co);sc.camera=co;c.lens=60;c.dof.use_dof=True
    r=sc.render;r.engine='CYCLES';sc.cycles.samples=40;sc.cycles.use_denoising=True;r.resolution_x=1000;r.resolution_y=560;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.6
    for i,(l,z) in enumerate([((.75,1.35,.42),(0,.02,0)),((.27,.74,.07),(0,.12,-.005)),((-.9,-1.2,.75),(0,0,0))]):
        co.location=l;co.rotation_euler=(Vector(z)-Vector(l)).to_track_quat('-Z','Y').to_euler();c.dof.focus_distance=(Vector(l)-Vector((0,.2,-.03) if i<2 else (0,0,0))).length;c.dof.aperture_fstop=5.6 if i!=1 else 7;r.filepath=sys.argv[1]+f'/dr{i}.png';bpy.ops.render.render(write_still=True)
