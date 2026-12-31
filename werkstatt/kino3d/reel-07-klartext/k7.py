# Reel 7 "Klartext" in Blender/Cycles. Masse in Metern, Blick nach -y ins Abendlicht. python3 k7.py A,B,C,D,E,F|alle|schnitt
# Umgebung wie film6.py: W, SP, NUR=Bildnummern, GPU=1, ZIEL. Bausteine: ../reel-06-zehntausend-runden/blender (b6, film6)
import sys,os;sys.path.insert(0,'/home/claude/runden')
import film6;from film6 import *
KL='/home/claude/klartext/';R=np.random.default_rng;DR=60;VOL=float(os.environ.get('VOL',.0004))
SONNE=Vector((math.cos(math.radians(-96))*math.cos(.2),math.sin(math.radians(-96))*math.cos(.2),math.sin(.2)))
YW=-58.                                    # Abstand der Wand
def welt(dreh=DR,hell=1.,sonne=6.,ex=-.45):
    s=start('hilly_terrain_01',dreh,hell);s.view_settings.exposure=ex;s.world.cycles.sampling_method='MANUAL';s.world.cycles.sample_map_resolution=2048;s.camera.data.clip_end=5000;s.cycles.transparent_max_bounces=16;s.cycles.adaptive_threshold=float(os.environ.get('RAU',.02))
    so=Matrix.Rotation(math.radians(DR-dreh),3,'Z')@SONNE;l=bpy.data.lights.new('so','SUN');l.energy=sonne;l.color=(1,.72,.42);l.angle=math.radians(1.2);o=bpy.data.objects.new('so',l);bpy.context.collection.objects.link(o);o.rotation_euler=(-so).to_track_quat('-Z','Y').to_euler();return s
def ob(n,me,par=None):
    o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o)
    if par:o.parent=par
    return o
# ---------- Wiese: vier dichte Flicken aus gescannten Halmen, als Flaechen-Instanzen
def flicken(seed,gr,n,lod,blumen=0,hoch=1.):
    # ein Netz aus vielen Bueschel-Kopien (numpy), Kante gr Meter
    g=R(seed);teile=[];mats=[]
    def hole(d,f):
        with bpy.data.libraries.load(f'{PH}{d}/{d}.blend') as(a,b):b.objects=[x for x in a.objects if f(x)]
        return [o for o in b.objects if o and o.type=='MESH']
    X=hole('grass_medium_01',lambda x:'geonodes' not in x and x.endswith(lod) and any(k in x for k in('mid','small','tall')))+hole('grass_medium_02',lambda x:x[-2:] in('_a','_b','_c'));B=hole('dandelion_01',lambda x:x.endswith('LOD1')) if blumen else []
    V=[];F=[];U=[];M=[];off=0
    for q in range(n+blumen):
        o=(X if q<n else B)[g.integers(len(X if q<n else B))];me=o.data;k=len(me.vertices)
        if 'c' not in o:
            v=np.empty(k*3,'f4');me.vertices.foreach_get('co',v);me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('loops',t);lv=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',lv);u=np.empty(len(me.loops)*2,'f4');me.uv_layers[0].data.foreach_get('uv',u);CA[o.name]=(v.reshape(-1,3),lv[t].reshape(-1,3),u.reshape(-1,2)[t]);o['c']=1
            m=me.materials[0]
            if m not in mats:mats.append(m)
        v,f,u=CA[o.name];a=g.random()*6.283;s=g.uniform(.65,1.35);c,si=math.cos(a)*s,math.sin(a)*s;w=np.c_[v[:,0]*c-v[:,1]*si,v[:,0]*si+v[:,1]*c,v[:,2]*s*g.uniform(.8,1.3)*hoch];w[:,0]+=w[:,2]*g.uniform(-.25,.25)+g.uniform(-gr/2,gr/2);w[:,1]+=w[:,2]*g.uniform(-.25,.25)+g.uniform(-gr/2,gr/2)
        V.append(w);F.append(f+off);U.append(u);M.append(np.full(len(f),mats.index(me.materials[0]),'i4'));off+=k
    V=np.concatenate(V);F=np.concatenate(F);U=np.concatenate(U);me=bpy.data.meshes.new('flicken');me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f4').ravel());me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',F.astype('i4').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,'i4'));me.polygons.foreach_set('loop_total',np.full(len(F),3,'i4'));me.polygons.foreach_set('material_index',np.concatenate(M));me.uv_layers.new(name='UVMap').data.foreach_set('uv',U.astype('f4').ravel());[me.materials.append(m) for m in mats];me.update();return me
CA={}
def wiese(x0,x1,y0,y1,gr=1.6,n=420,nah=None,hoch=1.,frei=None,mitte=0):
    # nah=(y0,y1): dort feine Halme mit Blumen
    CA.clear();g=R(7);sorten=[[flicken(i,gr*1.15,n,'LOD2',0,hoch) for i in range(4)]]
    if nah:sorten.append([flicken(20+i,gr*1.15,int(n*1.5),'LOD0',5,hoch) for i in range(3)])
    P=[[[] for _ in s] for s in sorten];y=y0
    while y<y1:
        x=x0
        while x<x1:
            k=1 if nah and nah[0]<=y+gr/2<=nah[1] and abs(x+gr/2)<nah[2] else 0
            if not(frei and frei(x+gr/2,y+gr/2)):P[k][g.integers(len(sorten[k]))].append((x+gr/2,y+gr/2,g.integers(4)*math.pi/2+g.uniform(-.2,.2),g.uniform(.9,1.15)))
            x+=gr
        y+=gr
    for so,pp in zip(sorten,P):
        for me,p in zip(so,pp):
            if not p:continue
            V=[];F=[]
            for x,y,a,s in p:
                h=s/2
                for i in range(4):b=a+math.pi/4+i*math.pi/2;V.append((x+h*2**.5*math.cos(b),y+h*2**.5*math.sin(b),-.015))
                F.append(tuple(range(len(V)-4,len(V))))
            q=bpy.data.meshes.new('t');q.from_pydata(V,[],F);t=ob('traeger',q);t.instance_type='FACES';t.use_instance_faces_scale=True;t.instance_faces_scale=1;t.show_instancer_for_render=False;ob('fl',me,t)
    er=mat('erde',(.030,.036,.012),1);pr(er).inputs['Specular IOR Level'].default_value=0;q=bpy.data.meshes.new('b');q.from_pydata([(-400,-400,-.02),(400,-400,-.02),(400,60,-.02),(-400,60,-.02)],[],[(0,1,2,3)]);q.materials.append(er);ob('boden',q)
    for m in bpy.data.materials:                       # Halme: etwas trockener und durchscheinend
        if m.name.startswith('grass_medium') and 'sphere' not in m.name:
            t=m.node_tree;out=next((x for x in t.nodes if x.type=='OUTPUT_MATERIAL' and x.inputs[0].is_linked),None);bi_=next((x for x in t.nodes if x.type=='TEX_IMAGE' and x.image and 'diff' in x.image.name.lower()),None)
            if not out or not bi_ or 'hell' in m:continue
            m['hell']=1;q=out.inputs[0].links[0].from_socket;h=N(m,'ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=.92;h.inputs['Value'].default_value=GRAS;h.inputs['Hue'].default_value=.488;L(m,bi_.outputs[0],h.inputs['Color']);tr=N(m,'ShaderNodeBsdfTranslucent');L(m,h.outputs[0],tr.inputs[0]);al=N(m,'ShaderNodeBsdfTransparent');mi=N(m,'ShaderNodeMixShader');al_=next((l.from_socket for l in t.links if l.to_socket.name=='Alpha'),None)
            if al_:L(m,al_,mi.inputs[0])
            else:mi.inputs[0].default_value=1
            L(m,al.outputs[0],mi.inputs[1]);L(m,tr.outputs[0],mi.inputs[2]);mx=N(m,'ShaderNodeMixShader');mx.inputs[0].default_value=.55;L(m,q,mx.inputs[1]);L(m,mi.outputs[0],mx.inputs[2]);L(m,mx.outputs[0],out.inputs[0])
GRAS=float(os.environ.get('GRAS',2.2))
# ---------- Buchstaben
def stein():
    # dunkler, verwitterter Stahl: grob, mittel, fein; oben Nebel statt harter Kante
    m=mat('stein',(.05,.052,.055),.5,.55);p=pr(m);co=N(m,'ShaderNodeTexCoord');oi=N(m,'ShaderNodeObjectInfo');ad=N(m,'ShaderNodeVectorMath');ad.operation='MULTIPLY_ADD';L(m,oi.outputs['Random'],ad.inputs[0]);ad.inputs[1].default_value=(37,51,23);L(m,co.outputs['Object'],ad.inputs[2])
    def no(sc,d=5,ro=.5):n=N(m,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=ro;L(m,ad.outputs[0],n.inputs['Vector']);return n.outputs[0]
    a,b,c=no(1.7),no(7,8,.65),no(60,4)
    f=mixf(m,rng(m,a,.35,.7,0,1),(.040,.043,.047),(.105,.098,.088));f=mixf(m,rng(m,b,.56,.70,0,.75),f,(.150,.062,.026));L(m,f,p.inputs['Base Color']);L(m,rng(m,b,.35,.7,.30,.72),p.inputs['Roughness']);L(m,rng(m,b,.52,.66,.85,.1),p.inputs['Metallic'])
    bu=N(m,'ShaderNodeBump');bu.inputs['Distance'].default_value=.02;bu.inputs['Strength'].default_value=.35;L(m,b,bu.inputs['Height']);b2=N(m,'ShaderNodeBump');b2.inputs['Distance'].default_value=.004;b2.inputs['Strength'].default_value=.4;L(m,c,b2.inputs['Height']);L(m,bu.outputs[0],b2.inputs['Normal']);L(m,b2.outputs[0],p.inputs['Normal']);return m
def nebel(m,h0,h1):
    # ueber h0 loest sich die Wand im Dunst auf
    t=nodes(m);out=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL');g=N(m,'ShaderNodeNewGeometry');s=N(m,'ShaderNodeSeparateXYZ');L(m,g.outputs['Position'],s.inputs[0]);n=N(m,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=.10;n.inputs['Detail'].default_value=5;L(m,g.outputs['Position'],n.inputs['Vector']);z=math_(m,'MULTIPLY_ADD',n.outputs[0],-16,math_(m,'ADD',s.outputs[2],8));k=N(m,'ShaderNodeMapRange');k.interpolation_type='SMOOTHERSTEP';k.inputs[1].default_value=h0;k.inputs[2].default_value=h1;L(m,z,k.inputs[0]);tr=N(m,'ShaderNodeBsdfTransparent');mx=N(m,'ShaderNodeMixShader');L(m,k.outputs[0],mx.inputs[0]);L(m,pr(m).outputs[0],mx.inputs[1]);L(m,tr.outputs[0],mx.inputs[2]);L(m,mx.outputs[0],out.inputs[0])
GL={}
def glyph(ch,m,tief=.30):
    if ch in GL:return GL[ch]
    fo=bpy.data.fonts.load(KL+'ArchivoBlack-Regular.ttf',check_existing=True);c=bpy.data.curves.new('g','FONT');c.font=fo;c.body=ch;c.size=1;c.extrude=tief/2;c.bevel_depth=.012;c.bevel_resolution=1;c.resolution_u=5;o=ob('g',c);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o)
    v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);x0,x1=v[:,0].min(),v[:,0].max();b=x1-x0;y0,y1=v[:,1].min(),v[:,1].max();hm=.686;mx,my=(x0+x1)/2,hm/2
    v[:,0]-=mx;v[:,1]-=my;v/=hm;v=np.c_[-v[:,0],v[:,2],v[:,1]].astype('f4')          # Vorderseite zeigt nach +y (zur Kamera), 1 hoch
    me.vertices.foreach_set('co',v.ravel());me.materials.clear();me.materials.append(m);me.polygons.foreach_set('use_smooth',[False]*len(me.polygons));me.update();GL[ch]=(me,b/hm);return GL[ch]
KLEIN=['B0000/27 NOTAMN Q)EDXX/QRRCA/IV/BO/W/000/025','E)TEMPO RESTRICTED AREA ACT','AIP SUP VFR ENR 1.6-9','GND-FL065 HX','CTR(D) 2500FT AMSL','TMA RMZ TMZ TRA ED-R','F)GND G)1000FT AGL','WEF 0600 TIL UFN EST','NfL 2-000-27 §21H ABS.3','UAS OPR BLW 400FT AGL','PJE WI 3NM RAD','H24 SR-SS PPR O/R','FIS FVK ATS ATZ FIR UIR','QNH QFE MSL ALT HGT','OBST LGT U/S','BVLOS EVLOS STS-01 PDRA','C)NIL D)DLY 0700-1500','ICAO DOC 8126 ANNEX 15']
REIHEN=[.8,.8,.8,('CTR',5.2),.8,.8,1.5,.8,('NOTAM',6.0),.8,.8,1.5,.8,('NfL',5.2),.8,.8,1.5,.8,.8,.8,1.5,.8,.8]      # von unten nach oben
def wand(m,breite=40.,grund=.15):
    GL.clear();E=[];z=grund;g=R(4);nr=0
    def text(h,b):
        nonlocal nr;o='';w=0
        while w<b*1.02:
            t=KLEIN[nr%len(KLEIN)];nr+=1;t=t.replace(' ','  ')+'  /  '
            for ch in t:
                o+=ch;w+=(h*.32 if ch==' ' else glyph(ch,m)[1]*h+.07*h)
                if w>=b*1.02:break
        return o
    def zeile(o,h,x0,x1,z):
        o=o.strip();ws=[h*.32 if c==' ' else glyph(c,m)[1]*h for c in o];sp=(x1-x0-sum(ws))/max(1,len(o)-1);x=x0
        for c,w in zip(o,ws):
            if c!=' ':E.append((c,h,Vector((-(x+w/2),YW+g.normal()*.05*h,z+h/2))))
            x+=w+sp
    H=breite/2
    for r in REIHEN:
        if isinstance(r,tuple):
            t,h=r;w=sum(glyph(c,m)[1]*h for c in t)+.10*h*(len(t)-1);a=-w/2+(0 if t=='NOTAM' else 1.5 if t=='NfL' else -1.5);zeile(t,h,a,a+w,z)
            n=int(h//1.04);hh=(h-(n-1)*.24)/n
            for i in range(n):
                zz=z+i*(hh+.24)
                for l,q in((-H,a-.7),(a+w+.7,H)):
                    if q-l>1:zeile(text(hh,q-l),hh,l,q,zz)
            z+=h+.30
        else:zeile(text(r,breite),r,-H,H,z);z+=r+.24
    out=[]
    for i,(c,h,p) in enumerate(E):
        o=ob('L',glyph(c,m)[0]);o.scale=(h,h*(.38 if h>2 else 1),h);o.location=p;out.append(dict(o=o,p=p,h=h,z=g.random(8)))
    print('Buchstaben',len(out),'Hoehe',round(z,1),flush=True);return out
RISS=[[(-2.5,0),(-1.2,4.2),(-3.4,8.0),(.6,12.2),(-1.6,16.5),(2.6,21),(1.2,26),(4.5,33)],[(-3.4,8.0),(-8,11),(-11,16),(-17,19)],[(.6,12.2),(6.5,13.6),(10,18.4),(18,21)],[(-1.2,4.2),(6,6.4),(12,5.4),(19,9)],[(-1.6,16.5),(-6,21.5),(-9,28)]]
def rissinfo(x,z):
    # Abstand zum naechsten Riss, Weglaenge ab Fusspunkt (0..1), Seite
    be=(1e9,0,1,None);v0=[0,.24,.36,.12,.50]
    for pf,o in zip(RISS,v0):
        l=o
        for a,b in zip(pf,pf[1:]):
            a_,b_=np.array(a),np.array(b);d=b_-a_;n=np.hypot(*d);k=np.clip(((x-a_[0])*d[0]+(z-a_[1])*d[1])/n**2,0,1);q=a_+d*k;ab=math.hypot(x-q[0],z-q[1])
            if ab<be[0]:be=(ab,l+k*n/46,1 if d[0]*(z-a_[1])-d[1]*(x-a_[0])>0 else -1,(q,np.array([-d[1],d[0]])/n))
            l+=n/46
    return be
def risse(LE):
    # Buchstaben auf dem Riss halbieren, jede Haelfte bekommt eine eigene Seite
    import bmesh;neu=[]
    for e in LE:
        ab,s,se,(q,n)=rissinfo(e['p'].x,e['p'].z);e.update(ab=ab,s=s,n=Vector((n[0],0,n[1]))*se)
        if ab<e['h']*.42:
            h=e['h']
            for hs in(1,-1):
                bm=bmesh.new();bm.from_mesh(e['o'].data);sc=e['o'].scale;co=Vector(((q[0]-e['p'].x)/sc[0],0,(q[1]-e['p'].z)/sc[2]));no=Vector((n[0],.25*e['z'][0]-.1,n[1])).normalized();r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_inner=hs>0,clear_outer=hs<0);k=[x for x in r['geom_cut'] if isinstance(x,bmesh.types.BMEdge)]
                if k:bmesh.ops.holes_fill(bm,edges=k,sides=0)
                if len(bm.faces)<3:bm.free();continue
                me=bpy.data.meshes.new('h');bm.to_mesh(me);bm.free();me.materials.append(e['o'].data.materials[0]);o=ob('H',me);o.scale=sc;o.location=e['p'];neu.append(dict(e,o=o,n=Vector((n[0],0,n[1]))*hs,ab=0,z=np.roll(e['z'],hs+2)))
            e['o'].hide_render=True;e['weg']=1
    return [e for e in LE if 'weg' not in e]+neu
def bruch(e,k,stark=1.):
    # Versatz und Drehung bei Rissfortschritt k (0..1.3)
    a=ss(0,.16,k-e['s']*.8);w=math.exp(-(e['ab']/2.6)**1.3)*a*stark;z=e['z'];d=e['n']*(.42*w+.20*w*z[0])+Vector((0,(z[1]-.35)*1.1*w,-.10*w*z[2]));return d,Vector(((z[3]-.5)*.55*w,(z[4]-.5)*.42*w,(z[5]-.5)*.55*w))
def dunstkasten(d=VOL):
    if d>0:o=dunst((0,-45,24),(110,110,50),d,(1,.93,.84));next(x for x in o.data.materials[0].node_tree.nodes if x.type=='VOLUME_SCATTER').inputs['Anisotropy'].default_value=.72
def pilot(ort,dreh=0):
    with bpy.data.libraries.load('/home/claude/hoverpoint-social/werkstatt/signal3d/meter/pilot.blend') as(a,b):b.objects=a.objects
    e=ob('PILOT',None);G={}
    for o in b.objects:
        if not o:continue
        bpy.context.collection.objects.link(o);G[o.name]=o
        if not o.parent:o.parent=e
    e.location=ort;e.rotation_euler=(0,0,dreh)
    for n,sa,va in(('p_jacke',.42,.50),('p_jd',.40,.62)):
        m=bpy.data.materials[n];i=pr(m).inputs['Base Color'];h=N(m,'ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sa;h.inputs['Value'].default_value=va
        if i.is_linked:L(m,i.links[0].from_socket,h.inputs['Color'])
        else:h.inputs['Color'].default_value=i.default_value
        L(m,h.outputs[0],i)
    return e,G
def props(d,A):
    for i,n in enumerate(list(d.p)):A.append(lambda t,fr,i=i,n=n:dreh(d,n,i+1.13*fr*(-1)**i,fr))
def szene(k):
    A=[];JE=[];t0,t1=CU['ABCDEF'.index(k)],CU['ABCDEF'.index(k)+1];U=lambda t:(t-t0)/(t1-t0)
    if k in 'ABCE':
        s=welt();m=stein();nebel(m,29,39);LE=wand(m);eb=ob('WAND',None)
        if k in 'AB':
            for e in LE:e['o'].parent=eb
        dunstkasten(VOL*(2.4 if k=='C' else 1))
    if k=='A':
        wiese(-34,34,-92,-6,n=300)
        def senk(t,fr):x=t-t0;eb.location=(0,0,34*(1-ss(-1.1,3.5,x))**1.15+.10*math.exp(-max(0,x-3.5)*9)*math.sin(max(0,x-3.5)*40)*(x>3.5));kf(eb,fr,'location')
        A.append(senk);d=Drohne((0,0,0));d.w.rotation_mode='XYZ';props(d,A)
        def flug(t,fr):x=t-t0;d.w.location=Vector((-.12+.05*math.sin(x*.8),-1.55-.05*x,2.42))+hand(t*1.5,.008);d.w.rotation_euler=(.05+.02*math.sin(t*1.7),.03*math.sin(t*1.3),math.pi+.30-.05*x);kf(d.w,fr,'location','rotation_euler')
        A.append(flug);A.append(Kam(lambda t:(Vector((.10,.05,2.30+.04*U(t)))+hand(t,.004),(0,-10,3.55+.25*ss(0,1,U(t))),33,4.0,(-.08,-1.5,2.4),0)))
    if k=='B':
        wiese(-34,34,-92,9,n=360,nah=(-14,9,9),hoch=.62);e,G=pilot((.35,-13,0),.05)
        def kam(t):q=ss(0,1,U(t));return Vector((1.2-.9*q,2.0+4.5*q,1.35+6.6*q))+hand(t,.006),(mix(.6,.2,q),-13,mix(5.0,7.0,q)),30-2*q,4.5,(.35,-13,1.2),0
        A.append(Kam(kam))
    if k=='C':
        LE=risse(LE);wiese(-34,34,-92,-26,n=360,nah=(-46,-26,9));pilot((-1.5,-39,0),-.05);RK=lambda t:1.35*ss(.25,4.6,t-t0)
        def br(t,fr):
            q=RK(t)
            for e in LE:
                if e['ab']<9:d,r=bruch(e,q,1+.9*ss(3.0,5.2,t-t0));o=e['o'];o.location=e['p']+d;o.rotation_euler=r;kf(o,fr,'location','rotation_euler')
        A.append(br)
        ST=[e for e in LE if e['ab']<1.2];g=R(3);qi=g.integers(len(ST),size=60000)
        def split(p,z,t):
            x=t-t0;k_=qi[:len(p)] if len(p)<=len(qi) else np.resize(qi,len(p));S=np.array([[*ST[i]['p'],ST[i]['s']] for i in k_]);ta=.25+4.35*np.clip(S[:,3]*.8/1.35+.08,0,1)+z[:,0]*1.2;a=x-ta;q=np.c_[S[:,0]+(z[:,1]-.5)*1.2,S[:,1]+(z[:,2]-.3)*1.2,S[:,2]+(z[:,3]-.5)*.9];q[:,0]+=(z[:,1]-.5)*1.6*np.maximum(a,0);q[:,1]+=(z[:,2]+.2)*2.2*np.maximum(a,0);q[:,2]-=4.2*np.maximum(a,0)**2;q[(a<0)|(q[:,2]<.05)]=(0,0,-80);return q
        JE.append(Wolke(5200,.004,.075,(0,1,0,1,0,1),split,6,(.10,.085,.07),pot=5).setz)
        def kam(t):q=ss(0,1,U(t));return Vector((-.2-.7*q,-31.5-1.6*q,1.15+.25*q))+hand(t,.005),(-1.3+.8*q,-58,12.6+.8*q),27,4.5,(-1.5,-39,1.2),0
        A.append(Kam(kam))
    if k=='E':
        LE=risse(LE);wiese(-34,34,-92,-14,n=360,nah=(-32,-14,9))
        for e in LE:
            z=e['z'];p=e['p'];b,r=bruch(e,1.35,1.9);e['b'],e['r']=b,r;e['ta']=-.35+.055*math.hypot(p.x*.8,(p.z-12)*.75)*(.6+.8*z[6])+.5*z[0]*(e['h']<2)+(.55 if e['h']>2 else 0);e['v']=(5.6+2.6*z[1])*(1.15 if e['h']>2 else 1)
        def fall(t,fr):
            for e in LE:
                x=max(0,t-t0-e['ta']);z=e['z'];p=e['p']+e['b'];an=1-math.exp(-x*1.1);H=max(.075*e['h'],p.z-e['v']*(x-(1-math.exp(-x*1.4))/1.4));li=ss(1.6*e['h']+.3,.075*e['h'],H);w=(1-li)*an;f=1.5+1.3*z[2];o=e['o']
                am=1.5*w;o.location=(p.x+am*math.sin(x*f+z[3]*6)-am*math.sin(z[3]*6)+(z[4]-.5)*x*1.1*(1-.7*li)+.10*p.x*an,p.y+((.6+2.6*z[5])*x*.55+(z[2]-.35)*x*(1.6 if e['h']>2 else .5))*(1-.5*li)+.6*w*math.cos(x*f*.9),H)
                rx=e['r'].x+an*(1.15*math.sin(x*f+z[3]*6+1.2))+(z[7]-.5)*x*1.1;ry=e['r'].y+an*.8*math.sin(x*f*.8+z[4]*6);rz=e['r'].z+(z[2]-.5)*x*1.8+(z[6]-.5)*3.2*an
                zi=math.pi/2*(1 if z[7]>.5 else -1);o.rotation_euler=(mix(rx,zi,li),mix(ry,0,li),rz);kf(o,fr,'location','rotation_euler')
        A.append(fall)
        def kam(t):q=ss(0,1,U(t));return Vector((.5-.5*q,-20-2.5*q,1.7+.5*q))+hand(t,.005),(0,-58,12.0-5.0*q),29,5.6,(0,-48,6),0
        A.append(Kam(kam))
    if k=='D':
        s=welt(DR+205,1.0,2.6);e,os_=vorlage('tree_stump_01',(0,.10,-.10),float(os.environ.get('ST',.6)),1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        z0=0
        for x in np.linspace(-.05,.03,5):
            h=[bpy.context.scene.ray_cast(dg,Vector((x,.02,3)),Vector((0,0,-1)))[1].z];z0=max(z0,*h)
        print('Stumpf oben',round(z0,3),flush=True);wiese(-9,9,-3.0,26,n=420,nah=(-3,5,4),hoch=.9,mitte=z0);m=stein();GL.clear();M=[]
        for c,x,y,h,r in(('C',-.105,.105,.150,math.pi+.22),('T',.008,.120,.150,math.pi-.05),('R',.158,.112,.150,math.pi-.25)):o=ob('L',glyph(c,m)[0]);o.scale=(h,)*3;o.location=(x,y,z0+h/2-.003);o.rotation_euler=(0,0,r)
        ph=telefon(KL+'schirm/47.jpg',(-.012,.038),.24,-.07);ph.location.z+=z0
        pr(bpy.data.materials['schirm']).inputs['Emission Strength'].default_value=2.1
        no=next(x for x in bpy.data.materials['schirm'].node_tree.nodes if x.type=='TEX_IMAGE')
        if os.path.exists(KL+'schirm/47.jpg'):
            bi=[bpy.data.images.load(f'{KL}schirm/{i:02d}.jpg') for i in range(48)];JE.append(lambda t:setattr(no,'image',bi[min(47,max(0,round(47*ss(.9,2.9,t-t0))))]))
        licht((-.75,.62,z0+.50),(0,.05,z0+.05),15,.22,WARM,1.4);licht((.55,-.75,z0+.6),(0,.02,z0+.06),2.6,.6,(.90,.94,1))
        def kam(t):e=ss(0,.62,U(t));return Vector((mix(.10,.012,e),mix(-.56,-.365,e)+.012*U(t),z0+mix(.20,.135,e)))+hand(t,.0009),(mix(.02,-.004,e),.02,z0+mix(.084,.076,e)),52,6.3,(-.012,.03,z0+.08),0
        A.append(Kam(kam))
    if k=='F':
        s=welt();wiese(-40,60,-150,6,n=300,nah=(-14,6,9));m=stein();GL.clear();g=R(12)
        for i in range(70):
            h=.8 if i%9 else 2.2;o=ob('L',glyph('NOTAMCTRFLEDXQ0125'[i%18],m)[0]);o.scale=(h,)*3;o.location=(g.uniform(-16,14),-g.uniform(13,70),.10*h);o.rotation_euler=(math.pi/2*(1 if i%2 else -1)+g.uniform(-.15,.15),g.uniform(-.1,.1),g.random()*6.2)
        # Kontrollzone als Glasturm, 40 m Halbmesser, 26 m rechts neben der Drohne
        RA,ZX,ZY=40,-54,-92;m=bpy.data.materials.new('zone');t=nodes(m);t.nodes.clear();ou=N(m,'ShaderNodeOutputMaterial');tr=N(m,'ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.74,.90,1,1);gl=N(m,'ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.03;em=N(m,'ShaderNodeEmission');em.inputs[0].default_value=(.06,.38,.95,1);lw=N(m,'ShaderNodeLayerWeight');lw.inputs[0].default_value=.35
        ge=N(m,'ShaderNodeNewGeometry');sp=N(m,'ShaderNodeSeparateXYZ');L(m,ge.outputs['Position'],sp.inputs[0]);z=sp.outputs[2];kant=math_(m,'POWER',lw.outputs['Facing'],5);ring=math_(m,'LESS_THAN',math_(m,'ABSOLUTE',math_(m,'SUBTRACT',math_(m,'FRACT',math_(m,'DIVIDE',z,15)),.5)),.006);fu=rng(m,z,0,5,1.0,0)
        L(m,math_(m,'ADD',math_(m,'ADD',math_(m,'MULTIPLY',kant,1.3),math_(m,'MULTIPLY',ring,.9)),math_(m,'ADD',math_(m,'MULTIPLY',fu,.8),.035)),em.inputs[1]);mx=N(m,'ShaderNodeMixShader');L(m,math_(m,'MULTIPLY',lw.outputs['Fresnel'],.55),mx.inputs[0]);L(m,tr.outputs[0],mx.inputs[1]);L(m,gl.outputs[0],mx.inputs[2]);ad=N(m,'ShaderNodeAddShader');L(m,mx.outputs[0],ad.inputs[0]);L(m,em.outputs[0],ad.inputs[1]);L(m,ad.outputs[0],ou.inputs[0])
        n=256;V=[(ZX+RA*math.cos(2*math.pi*i/n),ZY+RA*math.sin(2*math.pi*i/n),z) for z in(0,400) for i in range(n)];me=bpy.data.meshes.new('zone');me.from_pydata(V,[],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]);me.materials.append(m);me.polygons.foreach_set('use_smooth',[True]*n);z_=ob('ZONE',me);z_.visible_shadow=False
        d=Drohne((0,0,0));d.w.rotation_mode='XYZ';props(d,A);ho=lambda x:1.25+1.75*ss(-.6,4.6,x)
        def flug(t,fr):x=t-t0;d.w.location=Vector((.30-.02*x,-2.0-.10*x,ho(x)))+hand(t*1.5,.008);d.w.rotation_euler=(.04+.02*math.sin(t*1.7),.03*math.sin(t*1.3),math.pi-.55+.05*x);kf(d.w,fr,'location','rotation_euler')
        A.append(flug);A.append(Kam(lambda t:(Vector((.10,.1,1.55+.45*ss(-.3,1,U(t))))+hand(t,.004),(-1.2,-10,mix(2.7,4.6,ss(-.2,1,U(t)))),34,4,(.28,-1.9,ho(t-t0)),0)))
    return s,A,JE
film6.szene=szene
if __name__=='__main__':
    if os.environ.get('ZIEL'):os.makedirs(os.environ['ZIEL'],exist_ok=True)
    if sys.argv[1]=='schnitt':schnitt();sys.exit()
    for k in('ABCDEF' if sys.argv[1]=='alle' else sys.argv[1].split(',')):rechne(k)
