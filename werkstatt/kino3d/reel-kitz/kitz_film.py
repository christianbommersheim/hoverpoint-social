# „Gleich kommt der Mäher“ in echten Maßen. EINST=A python3 kitz_m.py prev 1,2 | film
import os
s_=open('/home/claude/b3/signal_m.py').read()
def teil(a,b):i=s_.index(a);return s_[i:s_.index(b,i)]
kopf=s_[:s_.index('PLAN=dict(')];exec(compile(kopf,'kopf','exec'))
TD=4*1.96721;PLAN=dict(A=(0,TD),D=(TD,10.3),M=(12.8,17.2),E=(17.2,20.8),F=(20.8,24.5),G=(24.5,28.2),H=(28.2,31.3),K=(31.3,33.6),P=(33.6,35.3),Z=(35.3,944/24));TA,TE=PLAN[EI];F0,F1=round(fr(TA)),round(fr(TE))-1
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
if EI in'AHK':
  if EI=='K':mulde(0,0,.46,.40,.06);mulde(-.18,-.72,.50,.60,.13);mulde(-.34,-1.35,.42,.60,.22)
  mulde(-.015,.015,.215,.165,.03);mulde(-.015,.0,.25,.20,.16);mulde(-.01,-.02,.31,.28,.42);mulde(.00,-.36,.30,.36,.12);mulde(-.30,-.34,.36,.40,.15);mulde(.10,-.80,.40,.50,.18);mulde(.03,-.42,.22,.36,.14);mulde(.16,-.90,.24,.42,.30)
  if EI=='H':mulde(.32,.62,.40,.55,.30);mulde(-.25,-.75,.35,.40,.15)
if EI=='M':mulde(0,0,.42,.34,.05);mulde(0,-.55,.46,.62,.12)
if EI=='Z':mulde(.05,.0,.55,.50,.08);mulde(.50,-.75,.55,.75,.14);mulde(1.15,-1.65,.62,.95,.22);mulde(1.75,-2.6,.7,.9,.3)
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
if EI in'AHKZ':
  kz,KL=hole('/home/claude/mh/kitz2.blend','KITZ');kz.location=(0,0,.010) if EI!='Z' else (-.06,-.055,.010)
  OD=[o for o in KL if o.name.startswith('OHRD1') or o.name.startswith('OHRD0')]
  for f in range(F0-2,F1+4):
    t=(f-1)/FPS;kz.scale=(1,1,1+.016*math.sin(t*4.4));kz.keyframe_insert('scale',frame=f)
    for o in OD:
      nr=int(o.name[4]);tw=sum(math.exp(-((t-c)/.07)**2)-.6*math.exp(-((t-c-.16)/.08)**2) for c in((5.9,29.4,30.6,32.0) if nr==0 else (6.9,30.55)));o.rotation_mode='XYZ';o.rotation_euler=Matrix.Rotation(.30*tw+.03*math.sin(t*1.3+nr),3,Vector(o['ax'])).to_euler();o.keyframe_insert('rotation_euler',frame=f)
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
if EI in'EFGHPZ':
  an_,AL=hole('/home/claude/mh/anna_neu.blend','PILOT');an_.scale=(.95,)*3;an_.location={'H':(.36,1.05,0),'Z':(.80,.62,0)}.get(EI,(0,0,0));an_.rotation_euler=(0,0,{'E':math.pi-.62,'Z':math.pi+.70,'H':-.12}.get(EI,-.30));bpy.data.materials['p_screen'].node_tree.nodes['BILD'].image=bpy.data.images.load('/home/claude/b3/tex/scr_anna2.png')
  BILDER={n:bpy.data.images.load(f'/home/claude/b3/tex/{n}.png') for n in('scr_zwei','scr_gruen')};BILDER['scr_anna2']=bpy.data.materials['p_screen'].node_tree.nodes['BILD'].image
  [im.pack() for im in BILDER.values()]
  SCHIRM=(bpy.data.materials['p_screen'].node_tree.nodes['BILD'],lambda t:'scr_gruen' if EI=='P' and t>34.0 else 'scr_anna2' if t>22.9 else 'scr_zwei')
  if EI in'EFP':mulde(0,-.02,.22,.20,.4)
  for n_,pos_,gr,en,fa in(('an_gegen',(-1.35,-1.55,1.35),.9,(2 if EI in'EZH' else 5),(1,.80,.60)),('an_himmel',(.9,-1.5,2.3),1.4,(5 if EI in'EZH' else 6),(.84,.92,1))):
    l_=bpy.data.lights.new(n_,'AREA');l_.size=gr;l_.energy=en;l_.color=fa;o=bpy.data.objects.new(n_,l_);bpy.context.scene.collection.objects.link(o);o.location=pos_;o.rotation_euler=(Vector((0,-.1,1.42))-Vector(pos_)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.name=n_
  # Anna geht (G) bzw. atmet: Körper, Lichter und Kamera wandern gemeinsam
  def gang(t):
    if EI!='G':return Vector((0,0,.0025*math.sin(t*1.9)))
    q=(t-28.2)*.95;w=2*math.pi*1.75*t;return Vector((math.sin(-.30)*q,-math.cos(-.30)*q,0))+Vector((.016*math.sin(w/2),0,.014*math.sin(w)))
  LI=[o for o in bpy.data.objects if o.name in('an_gegen','an_himmel')] if EI=='G' else [];ruh=[(o,o.location.copy()) for o in[an_]+LI]
  for f in range(F0-2,F1+4):
    for o,l0 in ruh:o.location=l0+gang((f-1)/FPS);o.keyframe_insert('location',frame=f)
  [lin(o) for o,_ in ruh]
tr,TL=hole('/home/claude/mh/traktor.blend','TRAKTOR');tr.location=dict(A=(-10.2,33,0),E=(-15.5,33,0),Z=(-21.5,30,0),D=(5.2,44,0)).get(EI,(60,60,0));tr.rotation_euler=(0,0,-.42 if EI in'AZ' else .12)
exec(compile(teil('def weich(x)','HOV=Vector'),'w','exec'))
def pos(t):
  if EI=='Z':return Vector((-2.9+.10*math.sin(t*.8),6.2+.08*math.sin(t*.6),3.55+.05*math.sin(t*1.2)))
  return Vector((0,0,min(0,(t-9.9)*.42)))+Vector((.25+.10*math.sin(t*.8),1.9+.08*math.sin(t*.6),1.95+.05*math.sin(t*1.2)))
if EI in'DZ':
  vor=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath='/home/claude/hoverpoint-social/werkstatt/kino3d/drohne-modell/hoverpoint-drohne.glb');DL=[o for o in bpy.data.objects if o not in vor]
  dr=empty('DR');wz=[o for o in DL if o.parent is None];[setattr(o,'parent',dr) for o in wz];dr.scale=(.5,)*3
  PR=[o for o in DL if o.name.startswith('propeller') and o.type=='EMPTY']
  for f in range(F0-2,F1+4):
    t=(f-1)/FPS;dr.location=pos(t);dr.rotation_euler=(.05+.02*math.sin(t*2),.03*math.sin(t*1.6),math.radians(205)+.05*math.sin(t*.5));dr.keyframe_insert('location',frame=f);dr.keyframe_insert('rotation_euler',frame=f)
    for i,o in enumerate(PR):o.rotation_mode='XYZ';o.rotation_euler=(0,0,(1 if i%2 else -1)*(f*2.35+i));o.keyframe_insert('rotation_euler',frame=f)
  [lin(o) for o in[dr]+PR]
def kasten(n,l,sz,m,p,r_=(0,0,0),b=.002):
  bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=n;o.data.transform(Matrix.Diagonal((*sz,1)));mo=o.modifiers.new('b','BEVEL');mo.width=b;mo.segments=2;o.data.materials.append(m);o.parent=p;o.location=l;o.rotation_euler=r_;return o
if EI in'KZ':
  hz_=bpy.data.materials.new('holz');hz_.use_nodes=True;tn=hz_.node_tree;pb=tn.nodes['Principled BSDF'];tc=tn.nodes.new('ShaderNodeTexCoord');oi=tn.nodes.new('ShaderNodeObjectInfo');mp=tn.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(2.2,75,75);ad=tn.nodes.new('ShaderNodeVectorMath');cb=tn.nodes.new('ShaderNodeCombineXYZ');mu=tn.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=30;tn.links.new(oi.outputs['Random'],mu.inputs[0]);[tn.links.new(mu.outputs[0],cb.inputs[i_]) for i_ in range(3)];tn.links.new(tc.outputs['Object'],mp.inputs['Vector']);tn.links.new(mp.outputs[0],ad.inputs[0]);tn.links.new(cb.outputs[0],ad.inputs[1])
  no_=tn.nodes.new('ShaderNodeTexNoise');no_.inputs['Detail'].default_value=8;no_.inputs['Distortion'].default_value=.6;tn.links.new(ad.outputs[0],no_.inputs['Vector']);ra=tn.nodes.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].position=.32;ra.color_ramp.elements[0].color=(.13,.075,.036,1);ra.color_ramp.elements[1].position=.68;ra.color_ramp.elements[1].color=(.42,.27,.14,1);tn.links.new(no_.outputs[0],ra.inputs[0]);tn.links.new(ra.outputs[0],pb.inputs['Base Color']);bu=tn.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.0012;bu.inputs['Strength'].default_value=.7;tn.links.new(no_.outputs[0],bu.inputs['Height']);tn.links.new(bu.outputs[0],pb.inputs['Normal']);pb.inputs['Roughness'].default_value=.82
  M['nagel']=mat('nagel','#8A8C8C',.35);KI=empty('KISTE');BX,BY,BH=.66,.54,.40;RK=random.Random(8)
  for sx in(-1,1):
    for sy in(-1,1):kasten('po',(sx*(BX/2-.018),sy*(BY/2-.018),BH/2),(BH-.01,.034,.034),hz_,KI,(0,math.pi/2,0))
  for z in(.026,.178,.272,.370):
    h_=.046 if z<.03 else .062 if z<.38 else .044
    for sy in(-1,1):
      kasten('la',(RK.uniform(-.004,.004),sy*(BY/2+.006),z),(BX+.02,.013,h_),hz_,KI,(0,RK.gauss(0,.006),0))
      for sx in(-1,1):o=ball('na',.0032,(sx*(BX/2-.018),sy*(BY/2+.0132),z),'nagel',None,1);o.parent=KI
    for sx in(-1,1):
      o=kasten('la',(sx*(BX/2+.004),0,z),(BY-.02,.013,h_),hz_,KI,(0,0,math.pi/2))
  for k in range(6):kasten('la',(0,-BY/2+.045+k*(BY-.09)/5,BH+.004),(BX+.02,.066,.013),hz_,KI,(0,0,RK.gauss(0,.006)))
  for f in range(F0-2,F1+4):
    t=(f-1)/FPS
    if EI=='K':
      u=max(0,min(1,(t-31.30)/1.10));e=u*u*(3-2*u)*.6+.4*(1-(1-u)**2);ki=.10*(1-e)+.045*math.exp(-max(0,t-32.4)*14)*(u>=1)*math.cos((t-32.4)*30);KI.location=(0,0,.40*(1-e)+.012);KI.rotation_euler=(ki*.7,ki*.4,.10+.05*(1-e))
    else:KI.location=(0,0,.012);KI.rotation_euler=(0,0,.10)
    KI.keyframe_insert('location',frame=f);KI.keyframe_insert('rotation_euler',frame=f)
  lin(KI)
if EI=='M':
  alu=mat('koffer','#2A2E31',.55);ka_=mat('kante_m','#8D9396',.32);gu=mat('gum','#101214',.6)
  KO=empty('KOFFER');KO.location=(0,.05,.0);KO.rotation_euler=(0,0,.10)
  kasten('kb',(0,0,.155),(.56,.40,.24),alu,KO,b=.018);kasten('kn',(0,0,.205),(.566,.406,.012),ka_,KO,b=.003)
  for x in(-.16,.16):kasten('ks',(x,-.205,.205),(.055,.012,.07),ka_,KO,b=.004)
  kasten('kg',(0,-.215,.15),(.15,.018,.022),gu,KO,b=.007)
  TA_=empty('TABLET');TA_.location=(.0,-.02,.402);TA_.rotation_euler=(math.radians(62),0,.10)
  kasten('tb',(0,0,-.006),(.200,.262,.011),gu,TA_,b=.005);kasten('tr',(0,0,-.0068),(.2025,.2645,.007),ka_,TA_,b=.003);kasten('st',(0,.03,-.055),(.12,.006,.11),gu,TA_,(-.55,0,0),b=.002)
  bpy.ops.mesh.primitive_plane_add(size=1);sc=bpy.context.object;sc.name='glow_tab';sc.data.transform(Matrix.Diagonal((.1840,.1840*1760/1300,1,1)));sc.parent=TA_;sc.location=(0,0,.0004);ms=bpy.data.materials.new('sg_tab');ms.use_nodes=True;tn=ms.node_tree;pb=tn.nodes['Principled BSDF'];im=tn.nodes.new('ShaderNodeTexImage');im.interpolation='Cubic';pb.inputs['Base Color'].default_value=(.004,.004,.005,1);pb.inputs['Roughness'].default_value=.12;tn.links.new(im.outputs[0],pb.inputs['Emission Color']);pb.inputs['Emission Strength'].default_value=1.5;sc.data.materials.append(ms)
  BILDER={f'tab{k}':bpy.data.images.load(f'/home/claude/b3/tex/tab{k}.png') for k in range(3)};SCHIRM=(im,lambda t:'tab0' if t<13.45 else 'tab1' if t<15.06 else 'tab2')
d1=lambda *a:(lambda t:pos(t)+Vector(a));fe=lambda *a:(lambda t:Vector(a))
GA=lambda *a:(lambda t:Vector(a)+gang(t))
KAM=dict(A=[[0,fe(.10,-1.36,1.02),fe(-.30,.0,.80),42,4],[2.9,fe(.07,-1.24,.96),fe(-.24,.0,.70),42,4],[5.1,fe(-.06,-.86,.54),fe(-.012,-.02,.115),42,5.6],[TD,fe(-.10,-.66,.40),fe(.0,-.03,.095),44,5.6]],
 D=[[TD,fe(-.62,-.45,1.10),d1(.02,0,-.10),60,4],[10.3,fe(-.30,-.55,1.38),d1(.02,0,-.16),64,4]],
 M=[[12.8,fe(.10,-.92,.70),fe(.0,-.02,.455),44,2.8],[17.2,fe(.05,-.60,.60),fe(.0,-.02,.445),46,3.2]],
 E=[[17.2,fe(.70,-2.15,1.12),fe(.05,.0,1.34),48,2.2],[20.8,fe(.52,-1.42,1.46),fe(.085,.02,1.36),48,2.8]],
 F=[[20.8,fe(.27,.02,1.72),fe(-.09,-.300,1.150),38,2.8],[24.5,fe(.045,-.143,1.585),fe(-.094,-.303,1.150),42,2.8]],
 G=[[24.5,GA(.035,-.150,1.560),GA(-.090,-.312,1.165),48,2.4],[28.2,GA(.020,-.165,1.520),GA(-.090,-.314,1.172),56,2.8]],
 H=[[28.2,fe(-.30,-.95,.44),fe(.10,.05,.27),38,3.2],[31.3,fe(-.14,-.62,.34),fe(.03,-.02,.135),40,4]],
 K=[[31.3,fe(-.30,-1.60,.36),fe(-.005,-.09,.120),88,5.6],[33.6,fe(-.20,-1.42,.25),fe(.012,-.09,.092),92,5.6]],
 P=[[33.6,fe(.06,-.12,1.60),fe(-.092,-.303,1.155),42,2.8],[35.3,fe(.03,-.150,1.57),fe(-.092,-.305,1.160),44,2.8]],
 Z=[[35.3,fe(1.75,-2.35,1.28),fe(.16,.3,1.05),31,4],[40,fe(2.25,-3.10,1.62),fe(.10,.3,1.22),31,4]])[EI]
FOK=dict(A=lambda t:Vector((.030,-.105,.055)),D=lambda t:pos(t),M=lambda t:Vector((0,-.02,.41)),E=lambda t:Vector((.03,-.12,1.35)),F=lambda t:Vector((-.095,-.31,1.15)),G=lambda t:Vector((-.095,-.31,1.15))+gang(t),H=lambda t:Vector((.030,-.105,.055)),K=lambda t:Vector((.03,-.13,.06)),P=lambda t:Vector((-.095,-.31,1.15)),Z=lambda t:Vector((.4,.2,.9)))
kt=teil('def kam(t):','lin(cam)').replace(').get(EI,lambda t:pos(t))',')');kt=kt[:kt.index('FOK=dict(')]+'FOK=FOK[EI]\n'+kt[kt.index('CAMS={}'):];exec(compile(kt,'kam','exec'));lin(cam)
li=teil('# ---------- Licht','# ---------- Render').replace(".get(EI,.9)",".get('x',dict(A=3.3,H=3.3,K=2.6,D=1.2,M=2.6,E=2.0,F=2.0,G=2.0,P=2.0,Z=1.8).get(EI,1.3))").replace("'d_led')","'d_led','t_licht')");exec(compile(li,'li','exec'))
for o in TL:
  if o.name.startswith(('sw','dach_l')):
    pass
if 'SCHIRM' in globals():
  def wechsel(sz,*a):
    n_,fn=SCHIRM;b=BILDER[fn((sz.frame_current-1)/FPS)]
    if n_.image is not b:n_.image=b
  bpy.app.handlers.frame_change_pre.append(wechsel)
END=F1;i=q_.index('# ---------- Render');rq=q_[i:].replace("'outsk'","'outkm'")
if MODE=='film':sys.argv=[sys.argv[0],'film',str(F0),str(F1)]
if EI in'MFPZHA':
  W_=[round(t*24)+1 for t in(13.45,15.06,22.9,34.0)];BL=[f for f in range(F0,F1+1) if (f-F0)%2==0 or f==F1 or any(abs(f-w)<2 for w in W_) or (EI=='A' and f>66) or (EI=='H' and any(abs((f-1)/24-c)<.36 for c in(29.45,30.6)))]
  rq=rq.replace('for f in range(a,b+1):','for f in BL:');print('BILDER',EI,len(BL),flush=True)
exec(compile(rq,'render','exec'))
