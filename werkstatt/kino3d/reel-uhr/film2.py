# Uhr-Reel Fassung 2: python3 film2.py alle|K,L,...  (Umgebung wie film.py). Nur die neuen Einstellungen, der Rest kommt aus Fassung 1 (fertig2.sh).
import film as F1;from film import *;import json
import szene2 as S2;from szene2 import lage,BL,jackenstoff,armweg,ohnearme;from arm import *
PLAN=[('K',10.5,14.5),('L',14.5,19),('V',19,25),('A',25,31),('T',31,37.5),('H',41.5,51.5),('W',55.5,60),('E',62.5,67.5),('Q',67.5,72),('Z',72,78.5)]
F1.PLAN=PLAN
GR_=(-1,.10,.06),(.05,.52,.85)          # Blick nach unten auf den Arm
SI=(-1,.05,.10),(.02,.94,.34)           # Arm vor dem Horizont
def arm_an(M,P,bild,hell=2.2):
    a,U=S2.links(bild,M,P,hell);return a,U
def atmen(a,M,f,weg=None):
    # Arm lebt: kleine Bewegungen; weg(t) -> zusaetzliche Matrix im Uhrrahmen
    def g(t,fr):
        m=Matrix.Translation(Vector((.0007*math.sin(t*1.3),.0009*math.sin(t*1.7+1),.0006*math.sin(t*2.3))))@Matrix.Rotation(.009*math.sin(t*1.1+.5),4,'X')@Matrix.Rotation(.006*math.sin(t*1.6),4,'Y')
        a.lage(M@(weg(t) if weg else Matrix())@m,fr)
    f.append(g)
def finger(a,ziel,t0,f):
    # Zeigefinger kommt von rechts unten, tippt bei t0, geht wieder
    r=S2.tippt(a,ziel);ruhe=r.w.matrix_world.copy();r0=a.w.matrix_world.inverted()@Matrix.LocRotScale(ruhe.translation,ruhe.to_quaternion() if ruhe.determinant()>0 else r.w.rotation_quaternion,None)
    def g(t,fr):
        an=w(t0-1.35,t0-.35,t)*(1-w(t0+.45,t0+1.35,t));tip=w(t0-.22,t0,t)*(1-w(t0+.10,t0+.34,t))
        o=Vector((.055,-.190,.050))*(1-an)+Vector((.002,-.004,.012))*(1-tip)*an
        r.lage(a.w.matrix_basis.copy()@Matrix.Translation(o)@r0,fr)
        r.pose({'ze2':6+7*tip+2*math.sin(t*2),'ze3':4+5*tip},fr)
    f.append(g);return r
def boden2(y0=-7.5):
    # dichte Wiese mit Landeplatz und Drohne
    wiese((-2.6,2.6,y0,-.5),9500,frei=lambda x,y:math.hypot(x-.05,y+1.75)<.47,gr=(.55,.95));e=bpy.data.objects['boden'];e.data.vertices[0].co=(-3,y0-.1,-.01);e.data.vertices[1].co=(3,y0-.1,-.01)
    for n,p,c in(('p1',[(0,.012),(.39,.012),(.40,.006),(.40,.0)],(.75,.13,.02)),('p2',[(.30,.0125),(.33,.0125)],(.75,.75,.72))):dreh(n,p,mat('pad'+n,c,.7),None,96).location=(.05,-1.75,0)
    D,L_=drohne();D.location=(.05,-1.75,.0307);D.rotation_euler=(0,0,.5)
    for o in L_:
        if o.name=='netz_gimbal':o.location.z+=.0068/D.scale[0]
def baue(k):
    s,so=start(sp=Z.SP,B=Z.W_,H=Z.HH,ex=-.35);bpy.context.scene.render.use_motion_blur=True;f=[]
    if k in'KL':
        G=pilot('/home/claude/uhr/live.png');ohnekopf(G);stoff();fernbild();ohnearme(G);g=json.load(open('/home/claude/uhr/griff.json'));M=Matrix(g['M']);a,U=arm_an(M,g['w'],'schirm/n_flug9.png',1.8);armweg(G)
        r=Arm('RECHTS',True);r.pose(g['w']);MR=Matrix.Diagonal((-1,1,1,1))@M@Matrix.Diagonal((1,-1,1,1));r.lage(MR);haare2(r,900,5);aermel(r,bpy.data.materials['jst'],seed=7);p=BL(M)
        def daumen(t,fr):
            leben(G,t,fr)
            for A_,q in((a,0),(r,1.7)):
                b=g['w']['da1'];A_.pose({'da1':(b[0]+2.2*math.sin(t*1.5+q)+1.1*math.sin(t*3.7+q),b[1],b[2]+2.0*math.sin(t*1.9+q*2))},fr)
        f.append(daumen)
        if k=='K':f.append(Schirm([(0,'schirm/n_flug9.png',1.2)]));f.append(Kam(lambda t:((.06-.006*(t-10.5),-.12,1.60-.016*(t-10.5)),(.105-.004*(t-10.5),-.305,1.10),36,4,(0,-1,0),(.06,-.35,1.13))))
        else:
            f.append(Schirm([(0,'schirm/n_flug9.png',1.5),(16.0,'schirm/n_flug9.png',2.2)]));l0=U.location.copy()
            def beben(t,fr):an=1 if 16<=t<16.6 or 16.8<=t<17.4 else 0;U.location=l0+Vector((.00045*math.sin(fr*2.4),.00025*math.sin(fr*3.1),0))*an;U.keyframe_insert('location',frame=fr)
            f.append(beben);f.append(Kam(lambda t:(p(-.120+.012*w(14.5,19,t),.035,.185-.030*w(14.5,19,t)),p(.050-.016*w(15.5,18.6,t),-.004,-.002),38,4,OBEN,p(0,0,.008))))
    if k=='V':
        M=lage((.02,-.36,1.27),*GR_);a,U=arm_an(M,LOCKER,'schirm/n_flug9.png');p=BL(M);f.append(Schirm([(0,'schirm/n_flug9.png',2.2)]));oben=M.to_3x3()@Vector((.06,1,0))
        def weg(t):u=1-w(19.25,20.35,t);return Matrix.Translation(Vector((-.05*u,-.20*u,-.10*u)))@Matrix.Rotation(-.95*u,4,'X')@Matrix.Rotation(.25*u,4,'Z')
        atmen(a,M,f,weg)
        def kam(t):
            u=w(19.05,20.25,t);e=p(-.012,-.075,.27);e=e+(p(.0,-.01,.0)-e)*(.20*w(20.4,25,t));return e+Vector((0,.02,.03))*(1-u),mix((.05,-3.2,1.34),p(.006,-.002,0),u),66-30*(1-u),4,(Vector(OBEN)*(1-u)+oben*u).normalized(),mix((0,-4,1),p(0,0,.008),w(19.3,20.2,t))
        f.append(Kam(kam))
    if k in'AT':
        M=lage((.02,-.36,1.27),*GR_);S_={'A':[(0,'schirm/n_start.png',2.2),(28.72,'schirm/n_wetter.png',2.2)],'T':[(0,'schirm/n_check3.png',2.2),(33.02,'schirm/n_check4.png',2.2),(34.9,'schirm/n_flug0.png',2.2)]}[k];a,U=arm_an(M,LOCKER if k=='A' else FAUST,S_[0][1]);p=BL(M);f.append(Schirm(S_));atmen(a,M,f)
        finger(a,(.0066,-.0068) if k=='A' else (.0096,-.0028),28.7 if k=='A' else 33.0,f);o=M.to_3x3()@Vector((.05 if k=='T' else -.03,1,0))
        if k=='A':f.append(Kam(lambda t:(p(.012-.004*(t-25),-.085,.285-.012*(t-25)),p(.006,-.006,0),66,4.5,o,p(0,0,.009))))
        else:f.append(Kam(lambda t:(p(-.030+.004*(t-31),-.070,.265-.010*(t-31)),p(.007-.0005*(t-31),-.012+.0012*(t-31),.004),64,5,o,p(0,0,.010))))
    if k=='H':
        M=lage((.01,-.46,1.50),*SI);a,U=arm_an(M,FAUST,'schirm/n_flug9.png');p=BL(M);f.append(Schirm([(0,'schirm/n_flug9.png',2.2),(45.0,'schirm/meldung.png',2.4),(47.6,'schirm/verkehr_2300.png',2.3),(48.8,'schirm/verkehr_1700.png',2.3),(49.8,'schirm/verkehr_1100.png',2.3),(50.8,'schirm/verkehr_600.png',2.3)]))
        def weg(t):u=1-w(41.0,42.3,t);an=1 if 45<=t<45.6 or 45.8<=t<46.4 else 0;return Matrix.Translation(Vector((-.02*u,-.07*u,0))+Vector((.0004*math.sin(t*57),.0003*math.sin(t*74),0))*an)
        atmen(a,M,f,weg)
        D,L_=drohne();f.append(lambda t,fr:drehprop(L_,fr,t));f.append(lambda t,fr:setz(D,(.42-.05*(t-41.5),-5.2+.06*math.sin(t),2.62+.03*math.sin(t*1.3)-2.6*w(46.4,49.4,t)),(-.03,.03*math.sin(t),2.6),fr))
        H,rt,tr=heli(.4);f.append(lambda t,fr:rotor(rt,tr,fr));HP=lambda t:(lambda d:Vector((-1.5+3.5*(51.5-t),-d,1.5+.205*d)))(82+32*(51.5-t))
        f.append(lambda t,fr:setz(H,HP(t),(-.12,.05*math.sin(t*.9),.16),fr))
        def kam(t):
            u=w(49.5,50.35,t);e=Vector((.0,-.165-.005*(t-41.5),1.540));z=mix((.008,-.46,1.508),(.004,-.46,1.545),w(49.2,50.5,t));v=(z-e).normalized();d0=(p(0,0,.008)-e).dot(v);return e,z,56,5.6,OBEN,e+v*(1/((1-u)/d0+u/95))
        f.append(Kam(kam,.7))
    if k=='W':
        M=lage((.01,-.46,1.50),(-1,-.03,.05),(.10,.90,.42));a,U=arm_an(M,LOCKER,'schirm/n_licht.png');p=BL(M);f.append(Schirm([(0,'schirm/n_licht.png',2.2)]));atmen(a,M,f)
        f.append(Kam(lambda t:(p(-.045+.012*(t-55.5),-.020,.235-.006*(t-55.5)),p(.005,.020,0),56,4.5,OBEN,p(0,0,.008))))
    if k=='E':
        boden2();M=lage((.0,-.42,1.27),(-1,.06,.04),(.03,.70,.72));a,U=arm_an(M,LOCKER,'schirm/n_ende.png');p=BL(M);f.append(Schirm([(0,'schirm/n_ende.png',2.2),(64.52,'schirm/n_gespeichert.png',2.2)]));atmen(a,M,f);finger(a,(.0085,-.0036),64.5,f)
        f.append(Kam(lambda t:((.01,-.19-.010*(t-62.5),1.455-.006*(t-62.5)),(.006,-.440,1.272),58,4,OBEN,p(0,0,.008))))
    if k=='Q':
        M=lage((.01,-.46,1.50),*SI);a,U=arm_an(M,FAUST,'schirm/n_nachweis.png',1.5);p=BL(M);f.append(Schirm([(0,'schirm/n_nachweis.png',1.5)]))
        def weg(t):u=1-w(67.3,68.7,t);return Matrix.Translation(Vector((-.03*u,-.05*u,-.09*u)))@Matrix.Rotation(-.5*u,4,'X')
        atmen(a,M,f,weg);f.append(Kam(lambda t:(p(.0,-.01,.262-.006*(t-67.5)),p(.004,.004,0),58,4.5,OBEN,p(0,0,.008))))
    if k=='Z':
        M=lage((.02,-.36,1.27),*GR_);a,U=arm_an(M,LOCKER,'schirm/n_schluss.png');p=BL(M);f.append(Schirm([(0,'schirm/n_schluss.png',2.2)]));atmen(a,M,f);o=M.to_3x3()@Vector((.04,1,0))
        f.append(Kam(lambda t:(p(.022-.005*(t-72),-.070,.205+.016*(t-72)),p(.006,.002,0),58,4,o,p(0,0,.008))))
    return f
F1.baue=baue
if __name__=='__main__':
    if os.environ.get('ZIEL'):os.makedirs(os.environ['ZIEL'],exist_ok=True)
    if sys.argv[1]=='schnitt':
        # je Einstellung ein Rohstueck
        import subprocess
        Z_=os.environ['ZIEL'];schlecht=0
        for k,a,b in PLAN:
            i,n=round(a*FPS),round(b*FPS)-round(a*FPS);fe=[x for x in range(i,i+n) if not os.path.exists(f'{Z_}/f{x:04d}.jpg')];print(k,n,'fehlend',len(fe),flush=True);schlecht+=len(fe)
            if not fe:subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','24','-start_number',str(i),'-i',f'{Z_}/f%04d.jpg','-frames:v',str(n),'-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',f'/tmp/r_{k}.mp4'],check=True);shutil.copyfile(f'/tmp/r_{k}.mp4',f'{Z_}/r_{k}.mp4')
        sys.exit(schlecht>0)
    if sys.argv[1]=='probe':
        # einzelne Zeiten: probe t1,t2
        for t in map(float,sys.argv[2].split(',')):
            k=next(p[0] for p in PLAN if p[1]<=t<p[2]);fs=baue(k);i=round(t*FPS)
            for q in(i-1,i,i+1):
                for g in fs:g(q/FPS,q)
            S=bpy.context.scene;S.frame_set(i);S.render.filepath=f'/tmp/t.png';bpy.ops.render.render(write_still=True);look.ent('/tmp/t.png',f'/tmp/t_{t:05.1f}.jpg',i,540)
        sys.exit()
    # zusammenhaengend auf die Karten verteilen, damit jede nur ein bis zwei Szenen laedt
    ks=[p for p in PLAN if sys.argv[1]=='alle' or p[0] in sys.argv[1].split(',')];al=[(k,i) for k,a,b in ks for i in range(round(a*FPS),round(b*FPS))];ti,tn=int(os.environ.pop('CLOUD_RUN_TASK_INDEX',0)),int(os.environ.pop('CLOUD_RUN_TASK_COUNT',1));al=al[len(al)*ti//tn:len(al)*(ti+1)//tn]
    for k,_,_ in ks:
        q=[i for n,i in al if n==k]
        if q:F1.PLAN=[(k,q[0]/FPS,(q[-1]+1)/FPS)];print('Aufgabe',ti,k,q[0],q[-1],flush=True);F1.rechne(k)
