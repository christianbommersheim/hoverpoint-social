# Kleinstadt im Abendlicht als Bild hinter der offenen Tuer (eigenes Modell, Beispielort): W=1200 SP=128 python3 stadt.py -> stadt.jpg
import sys,os;sys.path.insert(0,'/home/claude/runden')
import b6,cv2;from b6 import *
H2=int(W*1.5);g=np.random.default_rng(11)
s=start('grasslands_sunset',66,.62,1.15,(1.10,.97,.86));s.render.resolution_y=H2;s.render.use_motion_blur=False;s.view_settings.exposure=-.3;s.camera.data.clip_end=9000
hoe=lambda x,y:16*np.sin(x/260+1)*np.cos(y/310)+.000052*np.maximum(0,-y-520)**2*(.55+.45*np.sin(x/420+2))+5*np.sin(x/90)*np.sin(y/80+1)
def netz(n,V,F,m,mi=None):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(map(float,v)) for v in V],[],F)
    for q in(m if isinstance(m,list) else [m]):me.materials.append(q)
    if mi is not None:me.polygons.foreach_set('material_index',mi)
    o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);return o
X,Y=np.meshgrid(np.linspace(-1100,1100,160),np.linspace(40,-2600,190));Z=hoe(X,Y);n=160;b=mat('boden',(.035,.045,.018),1);ge=N(b,'ShaderNodeNewGeometry');di=N(b,'ShaderNodeVectorMath');di.operation='DISTANCE';L(b,ge.outputs['Position'],di.inputs[0]);di.inputs[1].default_value=(-22,-330,0);no=N(b,'ShaderNodeTexNoise');no.inputs['Scale'].default_value=.035;no.inputs['Detail'].default_value=3;L(b,ge.outputs['Position'],no.inputs['Vector']);L(b,mixf(b,rng(b,math_(b,'ADD',di.outputs['Value'],math_(b,'MULTIPLY',no.outputs[0],340)),330,345,1,0),mixf(b,rng(b,no.outputs[0],.45,.55,0,1),(.022,.032,.010),(.05,.05,.018)),(.075,.066,.058)),pr(b).inputs['Base Color']);o=netz('land',np.c_[X.ravel(),Y.ravel(),Z.ravel()],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(189) for i in range(n-1)],b);o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
WA=[mat('w%d'%i,c,.9) for i,c in enumerate(((.55,.47,.36),(.62,.56,.47),(.50,.37,.24),(.42,.40,.37),(.58,.44,.30)))];DA=[mat('d%d'%i,c,.75) for i,c in enumerate(((.16,.055,.032),(.11,.045,.030),(.055,.050,.050)))]
LI=[]
for i,(c,e) in enumerate((((1,.62,.25),7),((1,.50,.16),5),((1,.74,.42),9))):m=mat('l%d'%i,(0,0,0),.4);pr(m).inputs['Emission Color'].default_value=(*c,1);pr(m).inputs['Emission Strength'].default_value=e*1.5;LI.append(m)
DU=mat('dunkel',(.02,.024,.03),.12);RA=mat('rahmen_w',(.6,.57,.52),.7);M=WA+DA+LI+[DU,RA];V=[];F=[];MI=[]
def q(p,m):k=len(V);V.extend(p);F.append(tuple(range(k,k+len(p))));MI.append(m)
def haus(x,y,a,w,l,e,st,an=.34):
    z=float(hoe(x,y))-1.2;c,si=math.cos(a),math.sin(a);P=lambda u,v,h:(x+u*c-v*si,y+u*si+v*c,z+h);wa=int(g.integers(5));da=5+int(g.choice(3,p=[.5,.35,.15]));f=e+w/2*st;u=w/2;v=l/2
    q([P(-u,-v,0),P(u,-v,0),P(u,-v,e),P(0,-v,f),P(-u,-v,e)],wa);q([P(u,v,0),P(-u,v,0),P(-u,v,e),P(0,v,f),P(u,v,e)],wa);q([P(u,-v,0),P(u,v,0),P(u,v,e),P(u,-v,e)],wa);q([P(-u,v,0),P(-u,-v,0),P(-u,-v,e),P(-u,v,e)],wa)
    o,t=.45,.35;h=lambda r:f+t-(r)*st
    for r in(1,-1):
        R=u+o;q([P(0,-v-o,h(0)),P(r*R,-v-o,h(R)),P(r*R,v+o,h(R)),P(0,v+o,h(0))],da);q([P(0,-v-o,h(0)-t),P(r*R,-v-o,h(R)-t),P(r*R,-v-o,h(R)),P(0,-v-o,h(0))],M.index(RA));q([P(0,v+o,h(0)-t),P(r*R,v+o,h(R)-t),P(r*R,v+o,h(R)),P(0,v+o,h(0))],M.index(RA))
    kx,kv=g.choice([-1,1])*w*.16,g.uniform(-.3,.3)*l;k=.45
    for du,dv in(((-k,k),(-k,-k)),((k,k),(-k,k)),((k,-k),(k,k)),((-k,-k),(k,-k))):q([P(kx+du[0],kv+dv[0],e),P(kx+du[1],kv+dv[1],e),P(kx+du[1],kv+dv[1],f+1.1),P(kx+du[0],kv+dv[0],f+1.1)],6)
    def fen(pt,lit):
        # pt(a,h,tief): Punkt auf der Wand
        for gr,t_,m in((.16,.03,M.index(RA)),(0,.06,lit)):q([pt(-.55-gr,-.75-gr,t_),pt(.55+gr,-.75-gr,t_),pt(.55+gr,.75+gr,t_),pt(-.55-gr,.75+gr,t_)],m)
    L_=lambda:8+int(g.integers(3)) if g.random()<an else 11
    for hz in np.arange(2.9,e-.6,2.9):
        for uu in np.arange(-u+1.6,u-1.2,2.4):
            for r in(1,-1):fen(lambda a,h,t,uu=uu,r=r:P(uu+a,r*(v+t),hz+h),L_())
        for vv in np.arange(-v+1.8,v-1.4,2.7):
            for r in(1,-1):fen(lambda a,h,t,vv=vv,r=r:P(r*(u+t),vv+a,hz+h),L_())
    if f-e>3.6:
        for r in(1,-1):fen(lambda a,h,t,r=r:P(a,r*(v+t),e+1.3+h),L_())
ORT=[];KI=(-22,-330)
def frei(x,y,r):return all((x-a)**2+(y-b)**2>(r+c)**2 for a,b,c in ORT)
ORT.append((*KI,26))
for ring in range(2200):
    r=g.random()**.62*300;a=g.random()*6.283;x,y=KI[0]+r*math.cos(a)*.95,KI[1]+r*math.sin(a)*1.05
    if y>-95:continue
    w,l=g.uniform(7.5,10.5),g.uniform(10,15.5);rr=l*.56
    if abs(math.sin((a+r/190)*3.5))*r<7 or abs((r%62)-31)<3.0 or not frei(x,y,rr):continue
    ORT.append((x,y,rr));haus(x,y,a+r/190*.4+g.choice([0,math.pi/2])+g.normal()*.06,w,l,g.choice([5.9,6.3,8.9]) if r<170 else g.choice([3.6,5.9]),g.uniform(.95,1.3))
print('Haeuser',len(ORT),flush=True)
# Kirche
kx,ky=KI;haus(kx,ky,.35,13,30,11,1.35,0);kz=float(hoe(kx,ky));c,si=math.cos(.35),math.sin(.35);tx,ty=kx-si*18,ky+c*18
for a0 in range(4):
    a,bb=.35+math.pi/4+a0*math.pi/2,.35+math.pi/4+(a0+1)*math.pi/2;r=5.2;A_,B_=(tx+r*math.cos(a),ty+r*math.sin(a)),(tx+r*math.cos(bb),ty+r*math.sin(bb));q([(*A_,kz-2),(*B_,kz-2),(*B_,kz+29),(*A_,kz+29)],1)
    mx,my=(A_[0]+B_[0])/2,(A_[1]+B_[1])/2;nx,ny=(mx-tx)/3.68,(my-ty)/3.68;dx,dy=(B_[0]-A_[0])/7.35,(B_[1]-A_[1])/7.35
    for hz,hw,hh,li_ in((24,.9,2.1,9),(13,.5,1.2,11)):q([(mx+nx*.06+dx*i*hw,my+ny*.06+dy*i*hw,kz+hz+j*hh) for i,j in((-1,-1),(1,-1),(1,1),(0,1.5),(-1,1))],li_)
n8=[(tx+4.6*math.cos(.35+i*math.pi/4),ty+4.6*math.sin(.35+i*math.pi/4),kz+30) for i in range(8)];n4=[(tx+5.6*math.cos(.35+math.pi/4+i*math.pi/2),ty+5.6*math.sin(.35+math.pi/4+i*math.pi/2),kz+28.9) for i in range(4)];q(n4,7)
for i in range(8):q([n8[i],n8[(i+1)%8],(tx,ty,kz+58)],7)
netz('stadt',V,F,M,MI)
# Strassenlaternen
LA=mat('laterne',(0,0,0));pr(LA).inputs['Emission Color'].default_value=(1,.55,.18,1);pr(LA).inputs['Emission Strength'].default_value=60;pu=[]
for k in range(900):
    r=g.random()**.6*290;a=g.random()*6.283
    if abs(math.sin((a+r/190)*3.5))*r<9 or abs((r%62)-31)<3.5:
        x,y=KI[0]+r*math.cos(a)*.95,KI[1]+r*math.sin(a)*1.05
        if frei(x,y,.5) and y<-80:pu.append((x,y,float(hoe(x,y))+4.6))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.24);ic=bpy.context.object;ic.data.materials.append(LA)
for i,p in enumerate(pu[:230]):
    o=bpy.data.objects.new('la',ic.data);o.location=p;bpy.context.collection.objects.link(o)
    if i<110:l=bpy.data.lights.new('l','POINT');l.energy=420;l.color=(1,.55,.20);l.shadow_soft_size=.3;o=bpy.data.objects.new('l',l);o.location=(p[0],p[1],p[2]-.2);bpy.context.collection.objects.link(o)
# Baeume
LB=mat('laub',(.030,.045,.014),1);BS=[]
for i in range(5):
    V2=[];F2=[]
    for j in range(300):
        a,z=g.random()*6.283,g.uniform(-1,1);r=g.random()**.33;p=np.array([math.cos(a)*math.sqrt(1-z*z)*.8,math.sin(a)*math.sqrt(1-z*z)*.8,z])*r+(0,0,1.15);e=g.normal(size=(3,3))*.11;k=len(V2);V2+=[p+e[0],p+e[1],p+e[2]];F2.append((k,k+1,k+2))
    BS.append(netz('b',V2,F2,LB));BS[-1].location=(0,0,-500)
nb=0
for k in range(5200):
    x,y=g.uniform(-520,520),g.uniform(-1500,-60);r=math.hypot(x-KI[0],y-KI[1]);di=.5+.5*math.sin(x/47+3)*math.sin(y/61)
    if (r<300 and (not frei(x,y,2.5) or g.random()>.35)) or (r>=300 and di<.72):continue
    o=bpy.data.objects.new('b',BS[g.integers(5)].data);e=g.uniform(3.2,6.5);o.scale=(e,e,e*g.uniform(.9,1.3));o.location=(x,y,float(hoe(x,y)));o.rotation_euler=(0,0,g.random()*6);bpy.context.collection.objects.link(o);nb+=1
print('Baeume',nb,flush=True)
l=bpy.data.lights.new('so','SUN');l.energy=2.2;l.color=(1,.58,.28);l.angle=.03;o=bpy.data.objects.new('so',l);bpy.context.collection.objects.link(o);az=math.radians(-104);o.rotation_euler=(-Vector((math.cos(az)*.99,math.sin(az)*.99,.10))).to_track_quat('-Z','Y').to_euler()
dunst((0,-900,60),(2400,1900,190),.00045,(1,.86,.72));bpy.data.materials['dunst'].node_tree.nodes['Volume Scatter'].inputs['Anisotropy'].default_value=.6
kamera((20,0,float(hoe(20,0))+72),(-16,-330,40),40,16,(0,-300,20));s.camera.data.dof.use_dof=False
s.render.filepath='/tmp/stadt.png';bpy.ops.render.render(write_still=True);i=cv2.imread('/tmp/stadt.png');cv2.imwrite(os.path.dirname(os.path.abspath(__file__))+'/stadt.jpg',i,[cv2.IMWRITE_JPEG_QUALITY,94]);print('fertig',i.shape)
