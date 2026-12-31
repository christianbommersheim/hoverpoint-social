# Uhr-Reel als Film: python3 film.py EINSTELLUNG|alle   Umgebung: W Breite, SP Strahlen, SCHRITT jedes n-te Bild, AUS Zielordner, TEIL=i/n fuer mehrere Karten
import os,sys,math,shutil,time,look;import szene as Z;from szene import *
FPS=24;AUS=os.environ.get('AUS','/tmp/film');SCH=int(os.environ.get('SCHRITT',1));os.makedirs(AUS,exist_ok=True)
PLAN=[('S1',0,3),('S2',3,7.5),('S3',7.5,12),('S4',12,17),('S4b',17,21.5),('S5',21.5,36),('S6',36,46),('S7',46,53),('S8',53,57),('S9',57,62),('S10',62,70),('S11',70,74),('S12',74,84)]
def w(a,b,t):
    u=min(1,max(0,(t-a)/(b-a)));return u*u*u*(u*(u*6-15)+10)
def mix(a,b,u):return Vector(a)*(1-u)+Vector(b)*u
def lin_(id_):
    ad=id_.animation_data
    if ad and ad.action:
        for l in ad.action.layers:
            for st in l.strips:
                for b in st.channelbags:
                    for c in b.fcurves:
                        for p in c.keyframe_points:p.interpolation='LINEAR'
class Kam:
    # Kamera als Funktion von t: Ort, Ziel, Brennweite, Blende, Oben, Fokus; mit leichtem Handzittern
    def __init__(s,f,zit=1):s.f=f;s.z=zit;s.c=bpy.context.scene.camera;s.c.rotation_mode='QUATERNION';s.old=None
    def __call__(s,t,fr):
        p,z,l,b,o,fo=s.f(t);p,z,o,fo=map(Vector,(p,z,o,fo));d=(z-p).length;h=.0022*d*s.z;z=z+Vector((h*(math.sin(t*1.7)+.5*math.sin(t*3.9+1)),h*math.sin(t*1.3+2),h*(.8*math.sin(t*2.1)+.35*math.sin(t*4.7))))
        v=(z-p).normalized();r=v.cross(o).normalized();u=r.cross(v);q=Matrix((r,u,-v)).transposed().to_quaternion()
        if s.old:q.make_compatible(s.old)
        s.old=q;c=s.c;c.location=p;c.rotation_quaternion=q;c.data.lens=l;c.data.dof.aperture_fstop=b;c.data.dof.focus_distance=max(.03,(fo-p).dot(v))
        for x in('location','rotation_quaternion'):c.keyframe_insert(x,frame=fr)
        c.data.keyframe_insert('lens',frame=fr);c.data.dof.keyframe_insert('focus_distance',frame=fr);c.data.dof.keyframe_insert('aperture_fstop',frame=fr)
def setz(o,p,r,fr):o.location=p;o.rotation_euler=r;o.keyframe_insert('location',frame=fr);o.keyframe_insert('rotation_euler',frame=fr)
OBEN=(0,0,1)
class Schirm:
    # mehrere Bildschirme nacheinander: [(ab, Datei, Helligkeit)]
    def __init__(s,L_):
        m=bpy.data.materials['u_bild'];s.L=L_;s.p=pr(m);v=None;s.mx=[]
        s.n0=m.node_tree.nodes['BILD'];s.n0.image=bpy.data.images.load(L_[0][1]);v=s.n0.outputs[0]
        for a,b,h in L_[1:]:
            i=N(m,'ShaderNodeTexImage');i.image=bpy.data.images.load(b);i.interpolation='Cubic';x=N(m,'ShaderNodeMix');x.data_type='RGBA';L(m,v,x.inputs[6]);L(m,i.outputs[0],x.inputs[7]);v=x.outputs[2];s.mx.append((a,x.inputs[0]))
        L(m,v,s.p.inputs['Emission Color'])
    def __call__(s,t,fr):
        for a,i in s.mx:i.default_value=min(1,max(0,(t-a)/.18));i.keyframe_insert('default_value',frame=fr)
        h=s.L[0][2]
        for (a,_,g),(_,_,v) in zip(s.L[1:],s.L):
            if t>=a:h=v+(g-v)*min(1,(t-a)/.25)
        e=s.p.inputs['Emission Strength'];e.default_value=h;e.keyframe_insert('default_value',frame=fr)
def mann(kopf=False):
    G=pilot('/home/claude/uhr/live.png');stoff();fernbild()
    if not kopf:ohnekopf(G)
    U=uhr('schirm/flug.png');x,y,n,c=anlegen(U,G);bpy.context.view_layer.update();z=U.matrix_world.translation+n*.008;return G,U,x,y,n,z
def fernbild():
    # laufendes Kamerabild (breites Panorama wandert), darueber feste Anzeigen
    m=bpy.data.materials['p_screen'];i=m.node_tree.nodes['BILD'];z=[(l.to_socket) for l in i.outputs[0].links];c=N(m,'ShaderNodeTexCoord');mp=N(m,'ShaderNodeMapping');mp.name='LAUF';mp.inputs['Scale'].default_value=(.5,1,1);L(m,c.outputs['UV'],mp.inputs[0]);L(m,mp.outputs[0],i.inputs['Vector']);o=N(m,'ShaderNodeTexImage');o.image=bpy.data.images.load('/home/claude/uhr/osd.png');L(m,c.outputs['UV'],o.inputs['Vector']);x=N(m,'ShaderNodeMix');x.data_type='RGBA';L(m,o.outputs[1],x.inputs[0]);L(m,i.outputs[0],x.inputs[6]);L(m,o.outputs[0],x.inputs[7])
    for q in z:L(m,x.outputs[2],q)
def leben(G,t,fr,kopf=0):
    mp=bpy.data.materials['p_screen'].node_tree.nodes['LAUF'].inputs['Location'];mp.default_value=(.10+.011*(t-12)+.006*math.sin(t*.8),.004*math.sin(t*1.1),0);mp.keyframe_insert('default_value',frame=fr)
    for o in G.values():
        sk=getattr(o.data,'shape_keys',None) if o.data else None
        if not sk:continue
        for b in sk.key_blocks:
            if b.name=='kopf':b.value=min(1,max(0,kopf+.012*math.sin(t*1.7)));b.keyframe_insert('value',frame=fr)
            elif b.name.startswith('daumen'):
                k=b.name[-1]=='R';b.slider_min=-1;b.value=.28*math.sin(t*1.5+k*2)+.12*math.sin(t*3.7+k);b.keyframe_insert('value',frame=fr)
def drehprop(neu,fr,t,an=lambda t:1):
    for o in neu:
        if o.name.startswith('propeller'):
            o.rotation_mode='XYZ'
            if 'r0' not in o:o['r0']=o.rotation_euler[2]
            o.rotation_euler[2]=o['r0']+an(t)*1.13*fr*(1 if('vorn_l' in o.name or 'hinten_r' in o.name) else -1);o.keyframe_insert('rotation_euler',frame=fr)
def rotor(rt,tr,fr):
    rt.rotation_euler[2]=.95*fr;tr.rotation_euler[0]=2.1*fr;rt.keyframe_insert('rotation_euler',frame=fr);tr.keyframe_insert('rotation_euler',frame=fr)
def baue(k):
    s,so=start(sp=Z.SP,B=Z.W_,H=Z.HH);bpy.context.scene.render.use_motion_blur=True
    f=[]
    if k in('S1','S2'):
        D,L_=drohne();f.append(lambda t,fr:drehprop(L_,fr,t))
        if k=='S1':
            def pos(t):u=t-.12;return Vector((.34-.22*u+.06*u*u,-.30-1.25*u-.42*u*u,1.86+.10*u+.03*u*u))
            f.append(lambda t,fr:setz(D,pos(t),(-.24+.05*t,-.10*math.sin(t*1.4),math.pi+.09),fr));f.append(Kam(lambda t:((0,0,1.74),(0,-3,2.0+.05*t),30,4,OBEN,tuple(pos(max(t,.25))))))
        else:
            P=lambda t:Vector((.02*math.sin(t*.9),-1.05+.02*math.sin(t*.7),2.02+.015*math.sin(t*1.3)))
            f.append(lambda t,fr:setz(D,P(t),(-.03+.02*math.sin(t*1.1),.04*math.sin(t*.8),.72-.07*(t-3)),fr));f.append(Kam(lambda t:((.16-.05*(t-3),.16,1.88+.01*(t-3)),(-.01,-1.05,2.08),58,2.8,OBEN,(.03,-.95,2.0))))
    if k in('S3','S8','S10'):
        G,U,x,y,n,z=mann(True)
        if k=='S3':
            D,L_=drohne();f.append(lambda t,fr:drehprop(L_,fr,t));f.append(lambda t,fr:setz(D,(-.95+.09*(t-7.5),-7-.7*(t-7.5),2.75+.10*(t-7.5)),(-.10,.04,math.pi-.2),fr));f.append(lambda t,fr:leben(G,t,fr,.15));f.append(Kam(lambda t:((.44-.02*(t-7.5),1.45-.07*(t-7.5),1.60),(.02,-.4,1.60),44,2.8,OBEN,(0,0,1.5))))
        if k=='S8':f.append(lambda t,fr:leben(G,t,fr,.05+.5*w(53.6,54.8,t)));f.append(Kam(lambda t:((-.50+.03*(t-53),1.05-.05*(t-53),1.56),(.04,-.6,1.70),50,2.8,OBEN,(0,0,1.55))))
        if k=='S10':
            H,rt,tr=heli();f.append(lambda t,fr:rotor(rt,tr,fr));Q=lambda t:Vector((11.5-3.9*(t-62),-44+2.4*(t-62),17.5+.45*(t-62)))
            f.append(lambda t,fr:setz(H,Q(t),(-.12,.16+.02*math.sin(t),1.18-.04*(t-62)),fr));f.append(lambda t,fr:leben(G,t,fr,.5));f.append(Kam(lambda t:(lambda q,b:((.52,1.35,1.18+b*.004),mix((.0,-1.2,1.86),(.52+(q.x-.52)*.05,1.35+(q.y-1.35)*.05,1.18+(q.z-1.18)*.05),.22),34,3.5,OBEN,(0,0,1.5)))(Q(t),math.sin(t*31)*w(65,67.5,t)*(1-w(68.5,70,t))),1.6))
    if k=='S9':
        H,rt,tr=heli();f.append(lambda t,fr:rotor(rt,tr,fr));f.append(lambda t,fr:setz(H,(-5+1.0*(t-57),-128+13*(t-57),9+2.2*(t-57)),(-.13,.05*math.sin(t*.9),.12),fr));f.append(Kam(lambda t:((0,0,1.7),(-5+1.0*(t-57),-128+13*(t-57),8+1.5*(t-57)),92,5.6,OBEN,(0,-120,14)),.6))
    if k in('S4','S4b','S5','S6','S12'):
        G,U,x,y,n,z=mann();haare(G,U);f.append(lambda t,fr:leben(G,t,fr));M0=U.matrix_world.copy()
        c0=lambda t:(Vector((.02,-.215,1.63)),Vector((.088,-.335,1.10)),38,4,Vector((0,-1,0)),Vector((.05,-.36,1.13)))
        dp,dz=z+n*.25-y*.13-x*.01,z+x*.014-y*.002;ep,ez=z+n*.140-y*.052+x*.010,z+x*.003-y*.001
        if k=='S4':f.append(Schirm([(0,'schirm/flug.png',.10)]));f.append(Kam(lambda t:(lambda a,u:(a[0]+Vector((.012*u,-.01*u,-.10*u)),a[1]+Vector((.012*u,0,0)),38,4,a[4],a[5]))(c0(t),w(12,24,t))))
        if k=='S4b':f.append(Schirm([(0,'schirm/flug.png',.10)]));f.append(Kam(lambda t:(z+n*(.165-.004*(t-17))-x*(.135-.010*(t-17))+y*.012,z+x*.13+n*.012,34,2.8,(n*.55+Vector((0,0,.6))).normalized(),z+x*.10)))
        if k=='S5':
            f.append(Schirm([(0,'schirm/flug.png',.10),(26.0,'schirm/meldung.png',2.4)]))
            def beben(t,fr):
                an=1 if 26<=t<26.6 or 26.8<=t<27.4 else 0;U.matrix_world=Matrix.Translation(x*(.00045*an*math.sin(fr*2.4))+y*(.00025*an*math.sin(fr*3.1)))@M0;U.keyframe_insert('location',frame=fr)
            f.append(beben)
            def kam(t):
                a=c0(t);u=w(26.9,29.3,t);g=.055*(t-29.3)/6.7 if t>29.3 else 0;bogen=n*.05*math.sin(math.pi*u)
                p=mix(a[0]+Vector((.012,-.01,-.10)),dp,u)+bogen;p=p+(z-p)*max(0,g)*3.2;o=(a[4]*(1-u)+(y+x*.10)*u).normalized();return p,mix(a[1]+Vector((.012,0,0)),dz,u),38+(62-38)*u,4,o,mix(a[5],z,w(26.9,28.3,t))
            f.append(Kam(kam))
        if k=='S6':f.append(Schirm([(0,'schirm/verkehr_2900.png',2.4),(38.5,'schirm/verkehr_2300.png',2.4),(41,'schirm/verkehr_1700.png',2.4),(43.5,'schirm/verkehr_1100.png',2.4)]));f.append(Kam(lambda t:(ep+(ep-z)*(.12-.018*(t-36))+x*(.010-.002*(t-36)),ez,52,5.6,y,z),.7))
        if k=='S12':f.append(Schirm([(0,'schirm/gelandet.png',2.0)]));f.append(Kam(lambda t:(dp+(dp-z)*(-.12+.030*(t-74))-y*.006*(t-74),dz+y*.004,58,3.5,y+x*.08,z)))
    if k in('S7','S11'):
        wiese((-1.7,1.7,-6.2,.1),6200,frei=lambda x,y:math.hypot(x,y+1.55)<.47 or math.hypot(x-.12,y+.2)<.42,gr=(.55,.95));dreh('p1',[(0,.012),(.39,.012),(.40,.006),(.40,.0)],mat('pad',(.75,.13,.02),.7),None,96).location=(0,-1.55,0);dreh('p2',[(.30,.0125),(.33,.0125)],mat('padw',(.75,.75,.72),.7),None,96).location=(0,-1.55,0)
        D,L_=drohne();BZ=.0307
        for o in L_:
            if o.name=='netz_gimbal':o.location.z+=.0068/D.scale[0]
        if k=='S7':
            def hoch(t):u=min(1,max(0,(t-46)/5.0));return BZ+1.75*(1-u)**1.9
            an=lambda t:1
            f.append(lambda t,fr:setz(D,(.02*math.sin(t*2)*(hoch(t)-BZ),-1.55,hoch(t)),(.03*math.sin(t*2.3)*min(1,hoch(t)-BZ),.03*math.sin(t*1.9)*min(1,hoch(t)-BZ),.55),fr));f.append(lambda t,fr:drehprop(L_,fr,t))
            f.append(Kam(lambda t:((.12,-.28,.27),(0,-1.55,.40+(hoch(t)-BZ)*.62),40-3*(t-46)/7,3.5,OBEN,(0,-1.45,max(.1,hoch(t))))))
        else:
            setz(D,(0,-1.55,BZ),(0,0,.55),1);H,rt,tr=heli();f.append(lambda t,fr:rotor(rt,tr,fr));f.append(lambda t,fr:setz(H,(4-3.4*(t-70),-62-9*(t-70),19+1.0*(t-70)),(-.12,-.06,math.pi-.35),fr));f.append(Kam(lambda t:((.12+.015*(t-70),-.28,.27),(0,-1.55,.38),40,3.5,OBEN,(0,-1.45,.1))))
    return f
def rechne(k):
    _,a,b=next(p for p in PLAN if p[0]==k);F=[i for i in range(round(a*FPS),round(b*FPS)) if i%SCH==0]
    ti,tn=(int(os.environ['CLOUD_RUN_TASK_INDEX']),int(os.environ['CLOUD_RUN_TASK_COUNT'])) if 'CLOUD_RUN_TASK_INDEX' in os.environ else map(int,os.environ.get('TEIL','0/1').split('/'));F=F[len(F)*ti//tn:len(F)*(ti+1)//tn];ZI=os.environ.get('ZIEL');F=[i for i in F if not os.path.exists(f'{ZI}/f{i:04d}.jpg' if ZI else f'{AUS}/f{i:04d}.png')]
    if not F:return
    t0=time.time()
    fs=baue(k);S=bpy.context.scene
    for i in range(F[0]-1,F[-1]+2):
        for g in fs:g(i/FPS,i)
    for q in list(bpy.data.objects)+list(bpy.data.cameras)+list(bpy.data.materials)+list(bpy.data.node_groups)+list(bpy.data.shape_keys):
        lin_(q)
        if getattr(q,'node_tree',None):lin_(q.node_tree)
    S.render.use_persistent_data=True
    for i in F:
        S.frame_set(i);S.cycles.seed=i;S.render.filepath=f'{AUS}/tmp.png';bpy.ops.render.render(write_still=True);os.replace(f'{AUS}/tmp.png',f'{AUS}/f{i:04d}.png')
        if ZI:look.ent(f'{AUS}/f{i:04d}.png',f'{AUS}/f{i:04d}.jpg',i);shutil.copyfile(f'{AUS}/f{i:04d}.jpg',f'{ZI}/f{i:04d}.jpg');os.remove(f'{AUS}/f{i:04d}.png')
    print(k,len(F),'Bilder',round((time.time()-t0)/len(F),1),'s je Bild',flush=True)
def schnitt():
    # fertige Bilder aus ZIEL zu einem hochwertigen Rohfilm
    import subprocess,glob
    Z_=os.environ['ZIEL'];n=round(PLAN[-1][2]*FPS);fe=[i for i in range(n) if not os.path.exists(f'{Z_}/f{i:04d}.jpg')];print('fehlende Bilder',len(fe),fe[:20],flush=True)
    if fe:raise SystemExit(1)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',f'{Z_}/f%04d.jpg','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','/tmp/roh.mp4'],check=True);shutil.copyfile('/tmp/roh.mp4',Z_+'/rohfilm.mp4');print('Rohfilm',os.path.getsize('/tmp/roh.mp4')//1000000,'MB',flush=True)
if __name__=='__main__':
    if os.environ.get('ZIEL'):os.makedirs(os.environ['ZIEL'],exist_ok=True)
    if sys.argv[1]=='schnitt':schnitt();sys.exit()
    for k in([p[0] for p in PLAN] if sys.argv[1]=='alle' else sys.argv[1].split(',')):rechne(k)
