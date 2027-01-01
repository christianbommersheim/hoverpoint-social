# Reel 9 "Ueber Nacht" (Blender/Cycles). python3 n9.py A,B,C,D,E,F|alle|schnitt   Umgebung wie film6.py, HD=8k|1k Himmel, WALD=Zahl der Baeume
from springer import *
NA='/home/claude/nacht/'
def kopf(G,w,dr=0):
    # Kopf samt Kappe nach hinten neigen (Blick nach oben)
    for n in('Koerper','Kappe','Schirm','Haar','Brauen','Augel','Auger','Sphere','Kragen'):
        o=G.get(n)
        if not o or o.type!='MESH':continue
        o.data=o.data.copy();me=o.data;v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)+np.array(o.location,'f4');k=np.clip((v[:,2]-1.47)/.12,0,1);k=k*k*(3-2*k)*(1 if n!='Kragen' else .25);a=k*w;y,z=v[:,1]-.03,v[:,2]-1.50;v[:,1],v[:,2]=.03+y*np.cos(a)-z*np.sin(a),1.50+y*np.sin(a)+z*np.cos(a);b=k*dr;x,y=v[:,0].copy(),v[:,1]-.0;v[:,0],v[:,1]=x*np.cos(b)-y*np.sin(b),x*np.sin(b)+y*np.cos(b);me.vertices.foreach_set('co',(v-np.array(o.location,'f4')).ravel());me.update()
def mann(ort,dreh=0,nick=0,dr=0,funke=False):
    e,G=pilot(ort,dreh)
    if not funke:
        for o in G.values():
            p=o
            while p:
                if p.name=='Fernsteuerung' or p.name.startswith('griff'):o.hide_render=True
                p=p.parent
    for n in bpy.data.materials['p_hose'].node_tree.nodes:          # keine hellen Scheuerstellen
        if n.type=='VALTORGB':
            c=[list(x.color) for x in n.color_ramp.elements];mi=[sum(q[i] for q in c)/len(c) for i in range(4)]
            for x,q in zip(n.color_ramp.elements,c):x.color=[mi[i]+.18*(q[i]-mi[i]) for i in range(4)]
    if nick or dr:kopf(G,nick,dr)
    return e,G
PILOT=(-.98,-4.3,0)
def weit():
    # grosse Wiese fuer den Blick von oben: versetzt gestreute Flicken, damit kein Raster sichtbar wird
    for o in list(bpy.data.objects):
        if o.name.startswith('traeger'):
            V=o.data.vertices
            if max(abs(v.co.x) for v in V)>20:[bpy.data.objects.remove(c) for c in list(o.children)];bpy.data.objects.remove(o)
    pr(bpy.data.materials['erde']).inputs['Base Color'].default_value=(.050,.062,.018,1);g=R(17);k7.CA.clear();M=[k7.flicken(60+i,2.0,620,'LOD2',0,.5) for i in range(6)];P=[[] for _ in M];st=1.45
    for y in np.arange(-46,128,st):
        br=min(92,24+.42*(150-y)) if y>3 else 92
        for x in np.arange(-br,br,st):
            X_,Y_=x+g.uniform(-.55,.55),y+g.uniform(-.55,.55)
            if abs(X_)<14.4 and Y_<2.6 or Y_<-46.2:continue
            P[g.integers(6)].append((X_,Y_,-.015,g.uniform(.8,1.3),g.random()*6.3))
    for m,p in zip(M,P):streu(m,p)
    k7.wiese(0,.1,300,300.1,n=3);[bpy.data.objects.remove(o) for o in [o for o in bpy.data.objects if o.name.startswith('boden.')]]   # macht die Halme durchscheinend
def szene(k):
    A=[];JE=[];t0,t1=CU['ABCDEF'.index(k)],CU['ABCDEF'.index(k)+1];U=lambda t:(t-t0)/(t1-t0);X=lambda t:t-t0
    if k=='A':
        s,setz=welt(['abend'],-.25);TS=tal(setz);setz({'abend':1});PD=(.16,-3.75);anhoehe(setz,TS,frei=[(*PD,.24,.24)]);matte((*PD,.045));mann((-.72,-3.15,0),.58,-.06,funke=True);d=Drohne((0,0,0),0,led=3);d.w.rotation_mode='XYZ';props(d,A);un=-d.unten+.052
        def flug(t,fr):
            x=X(t);q=ss(-1.2,3.3,x);h=mix(1.62,0,q);d.w.location=Vector((PD[0]+.35*(1-q)**2,PD[1]-.5*(1-q)**2,un+h))+hand(t*1.6,.010*min(1,h*3));d.w.rotation_euler=(.05*(1-q)+.02*math.sin(t*1.7)*min(1,h*2),.025*math.sin(t*1.3)*min(1,h*2),math.pi-.5+.02*x);kf(d.w,fr,'location','rotation_euler')
        A.append(flug)
        def kam(t):q=ss(-.2,1.2,U(t));return Vector((.10-.08*q,.15-.30*q,1.42-.10*q))+hand(t,.004),(-.05,-10,1.55-.05*q),31,4.0,(-.2,-3.6,.8),0
        A.append(Kam(kam))
    if k=='B':
        s,setz=welt(['abend','daemmer','nacht','dawn'],.1);TS=tal(setz);anhoehe(setz,TS);weit();ku=Kuppel()
        def zeit(t,fr):
            x=X(t);a=1-ss(.0,1.15,x);b=ss(.0,1.0,x)*(1-ss(.9,2.1,x));n=ss(.9,2.1,x)*(1-ss(4.75,5.9,x));d=ss(4.7,6.0,x);g=dict(abend=a,daemmer=b,nacht=n,dawn=d);lo=ss(.0,1.15,x)
            setz(g,fr,[(-15-5*lo,6.5-7.5*lo,5.2*a*(1-.6*lo),(1,.60-.15*lo,.28-.12*lo)) if x<2.5 else (26,2+4*d,4.2*d,(1,.62,.38)),(50-50*ss(1,6,x),38,2.4*n,(.55,.72,1))],stern=-.13*x);h=mix(92,0,1-(1-cl((x-1.35)/2.55))**2.1) if x>1.35 else 92;la=max(0,x-3.9)
            ku.setz(h,(ss(1.3,2.0,x)*(1+.9*math.exp(-la*3.2)*(x>3.9)))*(1-ss(4.9,6.05,x)),fr)
        A.append(zeit)
        def kam(t):
            q=ss(0,.72,U(t))*.94+.06*U(t);return Vector((mix(.0,3,q),mix(.15,126,q**1.3),mix(1.35,31,q)))+hand(t,.004),(0,mix(-10,-40,q),mix(1.55,16,q)),mix(31,31,q),8,(0,mix(-6,-10,q),1),0
        A.append(Kam(kam))
    if k=='C':
        s,setz=welt(['morgen'],-.15);TS=tal(setz);setz({'morgen':1});anhoehe(setz,TS);e,G=mann((-.55,-4.6,0),.10)
        def kam(t):q=ss(-.15,1.15,U(t));return Vector((.02-.05*q,.15-.75*q,1.35+.05*q))+hand(t,.004),(-.05,-10,1.62+.10*q),31,4.0,(-.5,-4.5,1.2),0
        A.append(Kam(kam))
    if k=='D':
        s,setz=welt(['morgen'],-.3);TS=tal(setz);setz({'morgen':.62});anhoehe(setz,TS);ku=Kuppel();bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();bx=BANK[0]-.25;yl=BANK[1]+.16
        z0=max(s.ray_cast(dg,Vector((bx+a,yl+b,1.3)),Vector((0,0,-1)))[1].z for a in(-.03,0,.03) for b in(-.01,.02,.04));print('Sitz',round(z0,3),flush=True)
        ph=telefon(NA+'schirm/47.jpg',(bx,yl),.20,math.pi+.06);ph.location.z+=z0-.0005;pr(bpy.data.materials['schirm']).inputs['Emission Strength'].default_value=1.9;no=next(x for x in bpy.data.materials['schirm'].node_tree.nodes if x.type=='TEX_IMAGE')
        if os.path.exists(NA+'schirm/47.jpg'):bi=[bpy.data.images.load(f'{NA}schirm/{i:02d}.jpg') for i in range(48)];JE.append(lambda t:setattr(no,'image',bi[min(47,max(0,round(47*(X(t)-.25)/3.0)))]))
        vorlage('modified_thermos',(bx+.022,yl-.080,z0),float(os.environ.get('TH',.9)),.80)
        A.append(lambda t,fr:ku.setz(0,5.5*ss(1.75,2.7,X(t))*(1+.3*math.exp(-max(0,X(t)-2.5)*2)),fr,1200))
        licht((bx-.45,yl+.75,z0+.55),(bx,yl,z0+.07),1.6,.4,(1,.90,.78))
        def kam(t):e=ss(0,.62,U(t));return Vector((mix(bx+.09,bx+.010,e),mix(yl+.55,yl+.345,e)-.010*U(t),z0+mix(.20,.125,e)))+hand(t,.0009),(mix(bx-.01,bx-.002,e),yl,z0+mix(.105,.094,e)),44,15,(bx,yl,z0+.08),0
        A.append(Kam(kam))
    if k=='E':
        s,setz=welt(['morgen'],-.25);TS=tal(setz);setz({'morgen':1});anhoehe(setz,TS,nah=(-7,2,4));SP_=[Springer(f) for f in FB];mann((-.62,-3.6,0),-.05,-.42)
        ku=Kuppel();A.append(lambda t,fr:ku.setz(0,.55,fr,120));JU=[((-1.5,-47,36),.52),((-10,-60,46),1.55),((9,-74,57),2.06),((-3,-88,76),3.10),((-16,-84,50),3.62)]
        for i,(p,tz) in enumerate(JU):
            S=SP_[i];z=R(20+i).random(4)
            def fl(t,fr,S=S,p=p,tz=tz,z=z,i=i):
                x=X(t)-tz;fa=34;v=6.0;y=max(0,x);w=-fa*min(0,x)+0;fahrt=7.5*(y-1.2*(1-math.exp(-y/1.2)));ab=v*y+(fa-v)*.55*(1-math.exp(-y/.55));ri=(-.9 if i==0 else .5)+z[0]*.9-.16*y*(1 if i%2 else -1);dx=math.sin(ri)*fahrt;S.setz(Vector((p[0]+dx*.5,p[1]-math.cos(ri)*fahrt*.25,p[2]+w-ab*.62)),ri,x,fr,0,.16*ss(1.6,3,y)*(1 if i%2 else -1))
            A.append(fl)
        def kam(t):q=ss(-.1,1.1,U(t));return Vector((.28-.10*q,.55-.15*q,1.02+.04*q))+hand(t,.004),(.0,-10,mix(4.3,5.15,q)),29,6.3,(-.6,-4.2,1.5),0
        A.append(Kam(kam))
    if k=='F':
        s,setz=welt(['morgen'],-.2);TS=tal(setz);setz({'morgen':1});anhoehe(setz,TS);SP_=[Springer(f) for f in FB];mann((-.92,-4.7,0),.34,-.16);ku=Kuppel();A.append(lambda t,fr:ku.setz(0,.5,fr,120))
        JU=[((6.0,-31,7.2),.3,-.55,4.4),((-7.5,-58,20),-.55,-1.1,5.5),((20,-96,34),.75,-1.1,5.5),((-2.5,-112,40),-.3,-1.2,5.5),((-22,-112,33),.2,-1.1,5.5)]
        for i,(p,ri,vz,vh) in enumerate(JU):
            S=SP_[i]
            def fl(t,fr,S=S,p=p,ri=ri,vz=vz,vh=vh,i=i):
                x=X(t);z=p[2]+vz*x*(1.35 if i==0 else 1.6);S.setz(Vector((p[0]-vh*.30*x*(1 if p[0]>0 else -.5),p[1]-.5*x,z)),ri+math.pi/2*(-1 if p[0]>0 else 1)*.75+.05*math.sin(x*1.2+i),9+x,fr,0,.05*math.sin(x*1.5+i*2)+(.07 if i else 0))
            A.append(fl)
        def kam(t):q=ss(-.1,1.15,U(t));return Vector((.10-.05*q,.20+.25*q,1.30+.05*q))+hand(t,.003),(0,-10,2.25+.15*q),29,5.0,(-.9,-4.7,1.2),0
        A.append(Kam(kam))
    return s,A,JE
film6.szene=szene
if __name__=='__main__':
    if os.environ.get('ZIEL'):os.makedirs(os.environ['ZIEL'],exist_ok=True)
    if sys.argv[1]=='schnitt':schnitt();sys.exit()
    for k in('ABCDEF' if sys.argv[1]=='alle' else sys.argv[1].split(',')):rechne(k)
