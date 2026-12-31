# „Gleich kommt der Mäher“ in echten Maßen. EINST=A python3 kitz_m.py prev 1,2 | film
import os
s_=open('/home/claude/b3/signal_m.py').read()
def teil(a,b):i=s_.index(a);return s_[i:s_.index(b,i)]
kopf=s_[:s_.index('PLAN=dict(')];exec(compile(kopf,'kopf','exec'))
PLAN=dict(A=(0,4),D=(8.3,12.8),E=(17.6,21),F=(21,24.4));TA,TE=PLAN[EI];F0,F1=round(fr(TA)),round(fr(TE))-1
exec(compile(teil('# Grasfarben','# ---------- Gelände'),'farben','exec'))
for n,c in(('g1','#4F6A2A'),('g2','#6F7E30'),('g3','#A8935A')):M[n]=leafmat(n,c,.55)
ge=teil('# ---------- Gelände','# See: spiegelnd');ge=ge.replace("return math.hypot((x-SEE[0])","return False and math.hypot((x-SEE[0])");exec(compile(ge,'ge','exec'))
exec(compile(teil('# ---------- Fichten','nah_w=EI in'),'fi','exec'));FI=[fichte(k,fein=0) for k in range(4)]
exec(compile(teil('def baum(','WX=28'),'baum','exec'))
i=0;pts=[]
while len(pts)<260 and i<20000:
  i+=1;x=R.uniform(-150,170);y=86+R.random()*60+10*math.sin(x*.03)
  if any((x-a)**2+(y-b)**2<5**2 for a,b in pts) or -118<x-(y-86)*-.66<-24:continue
  pts.append((x,y));baum(x,y,20+R.random()*13)
exec(compile(teil('# Büsche und Laubbäume','for i in range(95):'),'laub','exec'))
for i in range(46):
  x=R.uniform(-140,160)
  if -105<x<-30:continue
  busch(x,80+10*math.sin(x*.03)+R.uniform(-4,3),R.uniform(1.0,3.6),0,R.random()<.45)
for i in range(60):
  a=R.random()*6.28;q=R.uniform(170,420);x,y=math.cos(a)*q,math.sin(a)*q
  if y>60:continue
  busch(x,y,R.uniform(3,5),hoehe(x,y)-.3,1)
exec(compile(teil('# ferne Wälder','# ---------- Gras als Fliesen'),'fern','exec'))
exec(compile(teil('# ---------- Gras als Fliesen','PIL=Vector'),'gras','exec'))
KZ=Vector((0,0,0))
hoch=[[fliese(k,2,5200,.32,.70,.0034,'g1',4) for k in range(3)],[fliese(10+k,2,3400,.12,.42,.0030,'g2',3) for k in range(3)],[fliese(20+k,2,520,.58,.92,.0013,'g3',4,.3) for k in range(2)]]
weit=[[fliese(30+k,6,5600,.40,.78,.009,'g1',2) for k in range(2)],[fliese(35+k,6,2600,.45,.85,.0075,'g2',2) for k in range(2)],[fliese(39,6,1500,.6,.98,.005,'g3',2)]]
NAHR=9 if EI=='A' else 11
print('nah',lege(hoch,2,lambda x,y:math.hypot(x,y)<NAHR,-12,12,-12,14),'weit',lege(weit,6,lambda x,y:math.hypot(x,y)>NAHR-2.6,-108,114,-24,84),flush=True)
# Mulde: rund um das Kitz kein stehendes Gras, davor Blick frei
def mulde(cx,cy,rx,ry,tief=0):
  bpy.context.view_layer.update()
  for o in[o for o in C.objects if o.name.split('.')[0]=='g' and max(abs(o.location.x-cx),abs(o.location.y-cy))<1+max(rx,ry)]:
    seg=[l for l in(8,10) if len(o.data.vertices)%l==0];vb=None
    for l in(10,8):
      if len(o.data.polygons)/(len(o.data.vertices)/l)==l/2-1:vb=l
    if not vb:continue
    me=o.data.copy();n8=len(me.vertices);v=np.empty(n8*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,vb,3);M4=np.array(o.matrix_world,np.float32);w=v[:,0]@M4[:3,:3].T+M4[:3,3];k=((w[:,0]-cx)/rx)**2+((w[:,1]-cy)/ry)**2<1;v[k]=(0,0,-3) if not tief else v[k]*np.array((1,1,tief),np.float32);me.vertices.foreach_set('co',v.ravel());o.data=me
mulde(-.015,.015,.215,.165,.03);mulde(-.015,.0,.25,.20,.16);mulde(-.01,-.02,.31,.28,.42);mulde(.00,-.36,.30,.36,.12);mulde(-.30,-.34,.36,.40,.15);mulde(.10,-.80,.40,.50,.18);mulde(.16,-.90,.24,.42,.30)
# Blumen
M['gelb']=leafmat('gelb','#E8BE22',.3);M['bl_w']=mat('bl_w','#EDEDE4',.7);M['bl_v']=leafmat('bl_v','#8E6AA8',.3)
for i in range(520):
  a=R.random()*6.28;q=.55+R.random()**.7*11;x,y=math.cos(a)*q,math.sin(a)*q
  if -.5<x<.95 and -1.7<y<.35:continue
  h=round(R.uniform(.42,.74),2);cyl('bs',.0013,h,(x,y,0),'g1',seg=5);k=i%3;m={0:'gelb',1:'bl_w',2:'bl_v'}[k]
  for e in range(6 if k<2 else 9):
    b=e*(1.047 if k<2 else .698);o=ball('bl',.0062 if k<2 else .0045,(x+math.cos(b)*(.0085 if k<2 else .006),y+math.sin(b)*(.0085 if k<2 else .006),h+(.004 if k<2 else .012*(e%3))),m,None,1);o.scale=(1.2,.9,.45) if k<2 else (1,1,1)
  if k==1:ball('bm',.0055,(x,y,h+.002),'gelb',None,1)
exec(compile(teil('def hole(p,wurzel):','def szenen_pilot') if s_.index('def hole(')<s_.index('def szenen_pilot') and 'def rampe' not in teil('def hole(p,wurzel):','def szenen_pilot') else teil('def hole(p,wurzel):','def rampe('),'hole','exec'))
if EI in'A':
  kz,KL=hole('/home/claude/mh/kitz2.blend','KITZ');kz.location=(0,0,.010)
  # Lager aus niedergedrücktem Gras, dazu wenige Halme über dem Rand
  for mi,(mn,anz) in enumerate((('g1',1500),('g2',1100),('g3',520))):
    vs=[];fs=[]
    for _ in range(anz):
      a=R.random()*6.283;q=R.uniform(.02,.62)**.8;x0,y0=math.cos(a)*q*.62,math.sin(a)*q*.62-.10;ri=a+1.57+R.gauss(0,.55);l=R.uniform(.10,.30);b=R.uniform(.0011,.0030);h0=R.uniform(.002,.022);bo=R.uniform(.004,.028) if R.random()<.86 else R.uniform(.03,.075);kr_=R.gauss(0,.7);x,y=x0,y0;k0=len(vs);TE=11
      for j in range(TE):
        u=j/(TE-1);w=b*(1-u*.9);nx,ny=-math.sin(ri),math.cos(ri);z=h0+bo*math.sin(math.pi*u);tw=R.gauss(0,.2)
        vs+=[(x-nx*w,y-ny*w,z-w*tw),(x+nx*w,y+ny*w,z+w*tw)];x+=math.cos(ri)*l/(TE-1);y+=math.sin(ri)*l/(TE-1);ri+=kr_/(TE-1)
        if j:fs.append((k0+2*j-2,k0+2*j-1,k0+2*j+1,k0+2*j))
      if any(-.075<p[0]<.17 and -.23<p[1]<-.03 and p[2]>.020 for p in vs[k0:]) or any((p[0]/.20)**2+((p[1]-.03)/.12)**2<1 and p[2]>.03 for p in vs[k0:]):del vs[k0:];del fs[-(TE-1):]
    me=bpy.data.meshes.new('lager');me.from_pydata(vs,[],fs);me.materials.append(M[mn]);o=bpy.data.objects.new('lager',me);bpy.context.scene.collection.objects.link(o)
  # Sonnenfleck durch die Halme und Himmelsaufhellung von der Kameraseite
  for n_,pos_,gr,en,fa in(('kz_sonne',(-.75,-.75,.95),.16,30,(1,.80,.55)),('kz_himmel',(.35,-1.0,1.35),1.1,10,(.86,.93,1))):
    l_=bpy.data.lights.new(n_,'AREA');l_.size=gr;l_.energy=en;l_.color=fa;o=bpy.data.objects.new(n_,l_);bpy.context.scene.collection.objects.link(o);o.location=pos_;o.rotation_euler=(Vector((.0,-.05,.05))-Vector(pos_)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
if EI in'EF':
  an_,AL=hole('/home/claude/mh/anna_neu.blend','PILOT');an_.scale=(.95,)*3;an_.location=(0,0,0);an_.rotation_euler=(0,0,(math.pi-.62) if EI=='E' else -.30);bpy.data.materials['p_screen'].node_tree.nodes['BILD'].image=bpy.data.images.load('/home/claude/b3/tex/scr_anna.png')
  mulde(0,-.02,.22,.20,.4)
  for n_,pos_,gr,en,fa in(('an_gegen',(-1.35,-1.55,1.35),.9,(2 if EI=='E' else 5),(1,.80,.60)),('an_himmel',(.9,-1.5,2.3),1.4,(5 if EI=='E' else 6),(.84,.92,1))):
    l_=bpy.data.lights.new(n_,'AREA');l_.size=gr;l_.energy=en;l_.color=fa;o=bpy.data.objects.new(n_,l_);bpy.context.scene.collection.objects.link(o);o.location=pos_;o.rotation_euler=(Vector((0,-.1,1.42))-Vector(pos_)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
tr,TL=hole('/home/claude/mh/traktor.blend','TRAKTOR');tr.location=(-10.2,33,0) if EI=='A' else (-15.5,33,0) if EI=='E' else (5.2,44,0);tr.rotation_euler=(0,0,-.42 if EI=='A' else .12)
exec(compile(teil('def weich(x)','HOV=Vector'),'w','exec'))
def pos(t):return Vector((.25+.10*math.sin(t*.8),1.9+.08*math.sin(t*.6),1.95+.05*math.sin(t*1.2)))
if EI=='D':
  vor=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath='/home/claude/hoverpoint-social/werkstatt/kino3d/drohne-modell/hoverpoint-drohne.glb');DL=[o for o in bpy.data.objects if o not in vor]
  dr=empty('DR');wz=[o for o in DL if o.parent is None];[setattr(o,'parent',dr) for o in wz];dr.scale=(.5,)*3
  PR=[o for o in DL if o.name.startswith('propeller') and o.type=='EMPTY']
  for f in range(F0-2,F1+4):
    t=(f-1)/FPS;dr.location=pos(t);dr.rotation_euler=(.05+.02*math.sin(t*2),.03*math.sin(t*1.6),math.radians(205)+.05*math.sin(t*.5));dr.keyframe_insert('location',frame=f);dr.keyframe_insert('rotation_euler',frame=f)
    for i,o in enumerate(PR):o.rotation_mode='XYZ';o.rotation_euler=(0,0,(1 if i%2 else -1)*(f*2.35+i));o.keyframe_insert('rotation_euler',frame=f)
  [lin(o) for o in[dr]+PR]
d1=lambda *a:(lambda t:pos(t)+Vector(a));fe=lambda *a:(lambda t:Vector(a))
KAM=dict(A=[[0,fe(-.09,-.80,.50),fe(-.012,-.02,.095),42,5.6],[4,fe(.14,-1.12,.86),fe(-.06,.0,.40),42,4]],
 E=[[17.6,fe(.70,-2.15,1.12),fe(.05,.0,1.34),48,2.2],[21,fe(.52,-1.42,1.46),fe(.085,.02,1.36),48,2.8]],
 F=[[21,fe(.27,.02,1.72),fe(-.09,-.300,1.150),38,2.8],[24.4,fe(.045,-.143,1.585),fe(-.094,-.303,1.150),40,2.8]],
 D=[[8.3,fe(-.55,-.45,1.42),d1(.02,0,-.12),38,4],[12.8,fe(.10,-.50,1.50),d1(.02,0,-.10),38,4]])[EI]
FOK={'A':lambda t:Vector((.030,-.105,.055)),'D':lambda t:pos(t),'E':lambda t:Vector((.03,-.12,1.35)),'F':lambda t:Vector((-.095,-.31,1.15))}
kt=teil('def kam(t):','lin(cam)').replace(').get(EI,lambda t:pos(t))',')');kt=kt[:kt.index('FOK=dict(')]+'FOK=FOK[EI]\n'+kt[kt.index('CAMS={}'):];exec(compile(kt,'kam','exec'));lin(cam)
li=teil('# ---------- Licht','# ---------- Render').replace(".get(EI,.9)",".get('x',dict(A=3.3,D=1.2,E=2.0,F=2.0).get(EI,1.3))").replace("'d_led')","'d_led','t_licht')");exec(compile(li,'li','exec'))
for o in TL:
  if o.name.startswith(('sw','dach_l')):
    pass
END=F1;i=q_.index('# ---------- Render');rq=q_[i:].replace("'outsk'","'outkm'")
if MODE=='film':sys.argv=[sys.argv[0],'film',str(F0),str(F1)]
exec(compile(rq,'render','exec'))
