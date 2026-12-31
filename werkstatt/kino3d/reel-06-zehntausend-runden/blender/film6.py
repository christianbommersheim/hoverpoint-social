# Reel 6 als Film: python3 film6.py A,B,C,D,E,F|alle|schnitt   Umgebung: W, SP, NUR=Bildnummern (1,2,3), GPU=1, ZIEL
import b6,look,shutil,subprocess,glob;from b6 import *
BT=60/116.2;CU=[b*BT for b in(0,8,20,30,40,50,58)];PLAN=dict(A=(0,99),B=(99,248),C=(248,372),D=(372,496),E=(496,620),F=(620,719))
cl=lambda x:min(1,max(0,x))
def ss(a,b,x):k=cl((x-a)/(b-a));return k*k*(3-2*k)
def mix(a,b,k):return a+(b-a)*k
def hand(t,a):return Vector((math.sin(t*.9)*a+math.sin(t*2.3+1)*a*.4,math.sin(t*.7+4)*a,math.sin(t*1.1+2)*a*.7))
def kf(o,fr,*w):
    for x in w:o.keyframe_insert(x,frame=fr)
class Kam:
    def __init__(s,f):s.f=f;s.q=None;s.c=bpy.context.scene.camera;s.c.rotation_mode='QUATERNION'
    def __call__(s,t,fr):
        p,z,lens,bl,fo,ro=s.f(t);p,z,fo=map(Vector,(p,z,fo));v=(z-p).normalized();r=v.cross(Vector((0,0,1))).normalized();u=r.cross(v);q=(Matrix((r,u,-v)).transposed()@Matrix.Rotation(ro,3,'Z')).to_quaternion()
        if s.q:q.make_compatible(s.q)
        s.q=q;c=s.c;c.location=p;c.rotation_quaternion=q;c.data.lens=lens;c.data.dof.aperture_fstop=bl;c.data.dof.focus_distance=(fo-p).dot(v);kf(c,fr,'location','rotation_quaternion');c.data.keyframe_insert('lens',frame=fr);c.data.dof.keyframe_insert('focus_distance',frame=fr)
class Wolke:
    # viele Teilchen als Punkt-Instanzen in Groessenklassen; f(p0,z,t)->Orte je Bild
    def __init__(s,n,r0,r1,box,f,seed=3,farbe=(.8,.72,.6),kl=10,pot=4,rund=0):
        g=np.random.default_rng(seed);s.f=f;s.t=[];m=mat('wolke',farbe,.9);t=nodes(m);out=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL');tr=N(m,'ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=(*farbe,1);ad=N(m,'ShaderNodeAddShader');L(m,pr(m).outputs[0],ad.inputs[0]);L(m,tr.outputs[0],ad.inputs[1]);L(m,ad.outputs[0],out.inputs[0])
        q=np.linspace(0,1,kl+1);an=np.diff(q)
        for i in range(kl):
            k=max(1,n//kl);r=r0+(r1-r0)*((i+.5)/kl)**pot;bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3 if rund else 1,radius=r);b=bpy.context.object
            for v in b.data.vertices:v.co*=g.uniform(.93,1.07) if rund else g.uniform(.6,1.25)
            if rund:b.data.polygons.foreach_set('use_smooth',[True]*len(b.data.polygons))
            b.data.materials.append(m);p=g.uniform([box[0],box[2],box[4]],[box[1],box[3],box[5]],(k,3));me=bpy.data.meshes.new('w');me.from_pydata([tuple(x) for x in p],[],[]);o=bpy.data.objects.new('w',me);bpy.context.collection.objects.link(o);b.parent=o;b.location=(0,0,0);o.instance_type='VERTS';o.show_instancer_for_render=False;s.t.append((o,p,g.random((k,4))))
    def setz(s,t):
        for o,p,z in s.t:o.data.vertices.foreach_set('co',np.asarray(s.f(p,z,t),'f4').ravel());o.data.update();o.update_tag()
def treib(a=.009):
    def f(p,z,t):
        q=p.copy();q[:,0]+=np.sin(t*.31+z[:,0]*40)*a;q[:,1]+=np.cos(t*.27+z[:,1]*31)*a;q[:,2]+=(np.sin(t*.23+z[:,2]*40)-.25*t*z[:,3])*a;return q
    return f
def lin_alle():
    for q in list(bpy.data.objects)+list(bpy.data.cameras)+list(bpy.data.lights)+list(bpy.data.worlds)+list(bpy.data.materials):
        for x in(q,getattr(q,'node_tree',None)):
            if x and getattr(x,'animation_data',None) and x.animation_data.action:lin(x)
def dreh(d,n,w,fr):o=d.p[n];o.rotation_euler=(0,0,w);kf(o,fr,'rotation_euler')
def szene(k):
    A=[];JE=[];a_,b_=PLAN[k];t0,t1=CU['ABCDEF'.index(k)],CU['ABCDEF'.index(k)+1];U=lambda t:(t-t0)/(t1-t0)     # A: je Bild mit Schluesselbild, JE: kurz vor dem Rechnen
    if k=='A':
        s=werkstatt(.05,200);d=Drohne((0,0,.3));d.nur(d.p['vorn_links']);h=d.h;wi=lambda t:1.80+(t-1.30)*1.30;A.append(lambda t,fr:dreh(d,'vorn_links',wi(t),fr))
        def kam(t):e=ss(0,1,U(t));return v3(h,.255-.02*e,.062-.006*e,.185-.02*e)+hand(t,.0004),v3(h,.02,.024,.128),55,16,v3(h,.055,.024,.135),-.30
        A.append(Kam(kam));licht(h+Vector((-.75,.80,.62)),h,6.5,.07,WARM,.55);licht(h+Vector((.1,-.6,.5)),h,.05,.4,KALT);dunst(h,(1.2,1.2,.9),.012);T_=treib()
        def f(p,z,t):
            q=T_(p,z,t);x,y=q[:,0]-h.x,q[:,1]-h.y;r=np.hypot(x,y);wo=np.arctan2(y,x);ph=np.mod(wi(t)-wo,np.pi);e=np.exp(-np.abs(q[:,2]-h.z-.012)*36)*np.clip((.115-r)/.02,0,1);g=.75*(1-np.exp(-(ph/.25)**2))*np.exp(-ph*1.1)*e*(.4+.6*z[:,0]);q[:,0]=h.x+r*np.cos(wo+g);q[:,1]=h.y+r*np.sin(wo+g);q[:,2]+=.012*g*np.sin(z[:,1]*9);return q
        JE.append(Wolke(16000,.00005,.00034,(h.x-.42,h.x+.18,h.y-.26,h.y+.16,h.z-.16,h.z+.18),f).setz)
    if k=='B':
        s=start('meadow_2',0,1,1.1);w=s.world;t=w.node_tree;bg=next(x for x in t.nodes if x.type=='BACKGROUND');v=bg.inputs[0].links[0].from_socket;fa=[]
        for n,sa,ti in(('autumn_meadow',1.2,(1.1,1,.85)),('horn-koppe_snow',.9,(.97,1,1.06))):
            e=N(w,'ShaderNodeTexEnvironment');e.image=bpy.data.images.load(f'{PH}{n}/{n}.hdr');co=N(w,'ShaderNodeTexCoord');L(w,co.outputs['Generated'],e.inputs[0]);hs=N(w,'ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=sa;L(w,e.outputs[0],hs.inputs['Color']);x=N(w,'ShaderNodeMix');x.data_type='RGBA';L(w,v,x.inputs[6]);L(w,mixf(w,1.0,hs.outputs[0],ti,'MULTIPLY'),x.inputs[7]);v=x.outputs[2];fa.append(x.inputs[0])
        L(w,v,bg.inputs[0]);q1=lambda t:ss(1.65,2.35,t-t0);q2=lambda t:ss(3.75,4.45,t-t0)
        def welt(t,fr):
            for i,g in zip(fa,(q1,q2)):i.default_value=g(t);i.keyframe_insert('default_value',frame=fr)
        A.append(welt);d=Drohne((0,0,1.5));h=d.h
        for i,n in enumerate(list(d.p)):A.append(lambda t,fr,i=i,n=n:dreh(d,n,(-1)**i*t*7.4+i,fr))
        def kam(t):e=ss(0,1,U(t));return v3(h,-.36+.05*e,.030+.012*e,.44-.02*e)+hand(t,.001),v3(h,.03,.036,-.05),49,4.5,v3(h,-.03,.02,.03),0
        A.append(Kam(kam));g=np.random.default_rng(5);LM=laub();OB=[]
        for i in range(60):o=bpy.data.objects.new('b',LM[i%2]);bpy.context.collection.objects.link(o);OB.append((o,g.random(8),g.uniform(.016,.034)))
        def blaetter(t,fr):
            an=q1(t)*(1-q2(t));x=t-t0-1.6
            for o,z,gr in OB:
                da=ss(z[7]*.55,z[7]*.55+.30,q1(t))*(1-ss(z[7]*.5,z[7]*.5+.35,q2(t)));y=.40-x*(.16+.12*z[3])+z[1]*.72-.18
                o.location=h+Vector((-.42+z[0]*.62+x*(.10+.10*z[4])+.02*math.sin(t*2+z[5]*9),-.15+z[2]*.85,y-.06*0));o.rotation_euler=(z[3]*6+t*2.4*(1+z[4]),z[4]*6+t*1.7,z[5]*6);o.scale=(gr*da+1e-6,)*3;kf(o,fr,'location','rotation_euler','scale')
        A.append(blaetter)
        def schnee(p,z,t):
            q=p.copy();x=t-t0-3.6;H=1.2;q[:,0]=h.x-.6+np.mod(p[:,0]-h.x+.6+.11*x*(.6+.8*z[:,0])+.012*np.sin(t*2+z[:,2]*9),1.2);q[:,2]=h.z-.6+np.mod(p[:,2]-h.z+.6-.19*x*(.6+.8*z[:,1]),H);weg=z[:,3]>ss(3.6,4.5,t-t0);q[weg]=(0,0,-80);return q
        JE.append(Wolke(9000,.0003,.0012,(h.x-.6,h.x+.6,h.y-.20,h.y+1.6,h.z-.6,h.z+.6),schnee,8,(.92,.95,1),pot=2,rund=1).setz)
        def samen(p,z,t):q=treib(.03)(p,z,t);q[:,0]+=.05*(t-t0);q[z[:,3]<q1(t)*1.01]=(0,0,-80);return q
        JE.append(Wolke(170,.0003,.0011,(h.x-.5,h.x+.35,h.y-.12,h.y+.7,h.z-.3,h.z+.35),samen,9,(1,.95,.8),rund=1).setz)
    if k in('C','E','F'):
        s=werkstatt({'C':.17,'E':.22,'F':.34}[k]);bank(2.0,1.7,-.42);d=Drohne((0,0,0),0,(0 if k=='F' else 1,1,1,1));h=d.h;werkzeug(('kasten',))
    if k=='C':
        for i,n in enumerate(d.p):d.p[n].rotation_euler=(0,0,.95 if i==0 or n=='vorn_links' else i)
        zi=v3(h,-.075,.02,.11);l=licht(zi+Vector((-.21,.21,.03)),zi,5.5,(.07,.30),(1,.92,.80),2.2);licht(h+Vector((-.8,.7,.6)),h,5.5,.25,WARM);licht(h+Vector((.4,-.5,.5)),h,.5,.4,KALT)
        def li(t,fr):
            e=ss(.04,.98,U(t));p=zi+Vector((mix(.62,.02,e),mix(.24,.33,e),.27));l.location=p;l.rotation_euler=(zi-p).to_track_quat('-Z','Y').to_euler();l.data.energy=mix(1.2,2.4,ss(0,.4,U(t)));kf(l,fr,'location','rotation_euler');l.data.keyframe_insert('energy',frame=fr)
        A.append(li)
        def kam(t):e=ss(0,1,U(t));return v3(h,-.185+.03*e,.155-.01*e,.240-.025*e)+hand(t,.0005),v3(h,-.076,.046,.096),51,11,v3(h,-.072+.008*e,.022,.100-.010*e),0
        A.append(Kam(kam));JE.append(Wolke(900,.00004,.00018,(h.x-.3,h.x+.3,h.y-.25,h.y+.3,.005,.25),treib(.005)).setz)
    if k=='E':
        P=d.p['vorn_links'];z0=P.location.z;ne=P.copy();bpy.context.collection.objects.link(ne);B0=next(m for m in bpy.data.materials if m.name.startswith('blatt_neu'))
        for c in P.children:
            q=c.copy();q.data=c.data.copy();bpy.context.collection.objects.link(q);q.parent=ne;q.matrix_parent_inverse=c.matrix_parent_inverse.copy()
            for i,m in enumerate(q.data.materials):
                if m and m.name.startswith('blatt_alt'):q.data.materials[i]=B0
        KL=2.50;an=lambda x:9*max(0,x-3.55)**2.2
        def tausch(t,fr):
            x=t-t0;ab=ss(.15,1.15,x);ein=0 if x<1.1 else cl((x-1.1)/1.35);P.location.z=z0+.62*ab*ab+(5 if ab>.995 else 0);P.rotation_euler=(0,0,-.6-3.4*ab)
            ne.location.z=(z0+.60*(1-ein**.55) if x<KL else z0-.004*math.exp(-(x-KL)*18))+(5 if x<1.05 else 0);ne.rotation_euler=(0,0,-.45+(3.2*(1-ss(1.1,KL,x))+.5 if x<KL else .5*(1-ss(KL,KL+.12,x)))+an(x));kf(P,fr,'location','rotation_euler');kf(ne,fr,'location','rotation_euler')
            for i,n in enumerate(('vorn_rechts','hinten_links','hinten_rechts')):dreh(d,n,(.5,2.2,1.1)[i]+(1 if i==2 else -1)*an(x),fr)
        A.append(tausch)
        def kam(t):e=ss(0,1,U(t));x=t-t0;st=-.0018*math.exp(-max(0,x-KL)*14) if x>KL else 0;return v3(h,-.40+.04*e,.135,.62-.05*e)+hand(t,.001)+Vector((0,0,st)),v3(h,.02,.070,0),50,7,h,0
        A.append(Kam(kam));licht(h+Vector((-.85,.75,.55)),h,20,.18,WARM,1.6);licht(h+Vector((.6,-.7,.6)),h,1.4,.5,KALT);JE.append(Wolke(3200,.00005,.00026,(h.x-.5,h.x+.6,h.y-.4,h.y+.6,.005,.5),treib()).setz);dunst((0,0,.45),(2.2,1.8,1.1),.012)
    if k=='F':
        d.w.rotation_mode='XYZ';hoe=lambda x:.31*ss(.35,t1-t0+.9,x)**1.4
        def flug(t,fr):x=t-t0;H=hoe(x);d.w.location=Vector((-.005,.03,-d.unten+H))+hand(t*1.6,.0028*cl(H*12));f=cl(H*12);d.w.rotation_euler=(.03*math.sin(t*1.7)*f,.02*math.sin(t*2.1)*f,math.pi+.42);kf(d.w,fr,'location','rotation_euler')
        A.append(flug)
        for i,n in enumerate(list(d.p)):A.append(lambda t,fr,i=i,n=n:dreh(d,n,i+1.13*fr*(-1)**i,fr))
        def kam(t):e=ss(0,1,U(t));H=hoe(t-t0);return Vector((-.05+.05*e,-1.00-.05*e,.105+.012*e))+hand(t,.0014),(0,0,mix(.095,.225,e)),40,3.2,(0,-.10,H+.04),0
        A.append(Kam(kam));licht((-.95,.85,.95),(0,0,.1),24,.22,WARM,1.2);licht((.8,-.7,.9),(0,0,.1),2.5,.6,KALT);dunst((0,0,.5),(2.4,1.8,1.2),.012)
        def raus(p,z,t):
            x=max(0,t-t0-.05);r=np.hypot(p[:,0],p[:,1])+.02;e=(1-np.exp(-x*(.9+1.7*z[:,2])))*(.12+.50*z[:,1]);q=p.copy();q[:,0]=p[:,0]/r*(r*.8+e);q[:,1]=p[:,1]/r*(r*.8+e)*.9;q[:,2]=.0012+(e**1.5)*z[:,0]**1.5*.62*(1-.25*cl(x/4))+.012*np.sin(x*3+z[:,3]*30)*e;return q
        JE.append(Wolke(16000,.00008,.00050,(-.30,.30,-.30,.30,0,.001),raus,4).setz);JE.append(Wolke(1500,.00005,.00026,(-.6,.6,-.5,.7,.05,.7),treib()).setz)
    if k=='D':
        s=werkstatt(.34);bank();Drohne((.23,.27,0),2.6);vorlage('metal_toolbox',(-.03,.16),.06);telefon(HI+'schirm/00.jpg',(-.018,.028),.26,-.10)
        a=Drohne((0,0,0));q=a.p['vorn_links'].children[0]
        for o in a.neu:
            if o!=q and o.type=='MESH':o.hide_render=True;o.hide_viewport=True
        a.w.location-=Vector((a.h.x,a.h.y,0));bpy.context.view_layer.update();z=min((q.matrix_world@Vector(c)).z for c in q.bound_box);a.w.location+=Vector((.045,-.082,-z));bpy.context.view_layer.update();c=a.p['vorn_links'].matrix_world.translation;a.w.location+=Vector((.050-c.x,-.085-c.y,0));a.p['vorn_links'].rotation_euler=(0,0,.30)
        vorlage('screwdrivers_02',(-.15,-.03),1.2);licht((-.75,.72,.62),(0,0,.08),42,.20,WARM,1.4);licht((.6,-.7,.7),(0,0,.08),2.2,.6,(.85,.92,1));dunst((0,.1,.5),(2.4,1.8,1.2),.010);JE.append(Wolke(1500,.00005,.00024,(-.3,.35,.08,.5,.005,.45),treib()).setz)
        no=next(x for x in bpy.data.materials['schirm'].node_tree.nodes if x.type=='TEX_IMAGE');bi=[bpy.data.images.load(f'{HI}schirm/{i:02d}.jpg') for i in range(48)]
        def schirm(t):no.image=bi[min(47,max(0,round(47*ss(.9,3.3,t-t0))))]
        JE.append(schirm)
        def kam(t):e=ss(0,.62,U(t));return Vector((mix(.10,.016,e),mix(-.56,-.345,e)+.012*U(t),mix(.20,.138,e)))+hand(t,.0009),(mix(.020,-.006,e),.02,mix(.082,.072,e)),52,6.3,(-.018,.022,.08),0
        A.append(Kam(kam))
    return s,A,JE
def laub():
    ms=[mat('laub',(.62,.22,.03),.6),mat('laub2',(.70,.42,.05),.6)];R=[]
    n=14;V=[];F=[]
    for i in range(n+1):
        t=i/n;b=.42*math.sin(math.pi*t)**.8*(1-.25*t)+(.05*math.sin(t*38) if 0<i<n else 0)
        for x in(-1,-.5,0,.5,1):V.append((x*b,t-.5,abs(x)*b*.45+.35*(t-.5)**2))
    for i in range(n):
        for j in range(4):F.append((i*5+j,i*5+j+1,i*5+j+6,i*5+j+5))
    for q in ms:t=nodes(q);tr=N(q,'ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=(.9,.40,.04,1);mx=N(q,'ShaderNodeMixShader');mx.inputs[0].default_value=.45;L(q,pr(q).outputs[0],mx.inputs[1]);L(q,tr.outputs[0],mx.inputs[2]);L(q,mx.outputs[0],next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL').inputs[0]);me=bpy.data.meshes.new('b');me.from_pydata(V,[],F);me.materials.append(q);me.polygons.foreach_set('use_smooth',[True]*len(F));R.append(me)
    return R
def rechne(k):
    a,b=PLAN[k];F=list(range(a,b));ZI=os.environ.get('ZIEL')
    if os.environ.get('NUR'):F=[i for i in map(int,os.environ['NUR'].replace(';',',').split(',')) if a<=i<b]
    if os.environ.get('SCHRITT'):F=F[::int(os.environ['SCHRITT'])]
    ti,tn=int(os.environ.get('CLOUD_RUN_TASK_INDEX',0)),int(os.environ.get('CLOUD_RUN_TASK_COUNT',1));F=F[len(F)*ti//tn:len(F)*(ti+1)//tn];da=lambda i:f'{ZI or AUS}/f{i:04d}.jpg'
    F=[i for i in F if os.environ.get('NEU') or not os.path.exists(da(i))]
    if not F:return
    T=time.time();s,A,JE=szene(k);s.cycles.use_animated_seed=False;mitte=.25/FPS
    for i in sorted({j for f in F for j in(f-1,f,f+1,f+2)}):
        for g in A:g(max(CU['ABCDEF'.index(k)],i/FPS),i)
    lin_alle();s.render.motion_blur_position='START';print(k,'Aufbau',round(time.time()-T,1),'s',flush=True)
    for n,i in enumerate(F):
        T=time.time();s.frame_set(i)
        for g in JE:g(i/FPS+mitte)
        s.cycles.seed=i;f=f'{AUS}/f{i:04d}.png';s.render.filepath=f;bpy.ops.render.render(write_still=True);look.ent(f,f[:-3]+'jpg',i,W)
        if ZI:shutil.copyfile(f[:-3]+'jpg',da(i))
        os.remove(f)
        if n%12==0 or len(F)<9:print('BILD',k,i,round(time.time()-T,1),'s',flush=True)
def schnitt():
    Z_=os.environ['ZIEL'];fe=[i for i in range(719) if not os.path.exists(f'{Z_}/f{i:04d}.jpg')];print('fehlende Bilder',len(fe),fe[:20],flush=True)
    if fe:raise SystemExit(1)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','24','-i',f'{Z_}/f%04d.jpg','-c:v','libx264','-preset','slow','-crf','12','-pix_fmt','yuv420p','/tmp/roh.mp4'],check=True);shutil.copyfile('/tmp/roh.mp4',Z_+'/rohfilm.mp4');print('Rohfilm',os.path.getsize('/tmp/roh.mp4')//1000000,'MB',flush=True)
if __name__=='__main__':
    if os.environ.get('ZIEL'):os.makedirs(os.environ['ZIEL'],exist_ok=True)
    if sys.argv[1]=='schnitt':schnitt();sys.exit()
    for k in('ABCDEF' if sys.argv[1]=='alle' else sys.argv[1].split(',')):rechne(k)
