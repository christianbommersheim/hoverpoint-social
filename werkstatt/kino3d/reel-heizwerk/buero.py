# Buero am Abend: B = Zettel, Chat und Tabelle, C = Hoverpoint Business auf demselben Monitor
import cv2
EI=os.environ['EINST']
def abend():
  z=PH+'poly_haven_studio/abend.hdr'
  if not os.path.exists(z):
    i=cv2.imread(PH+'poly_haven_studio/poly_haven_studio.hdr',-1).astype(np.float32);h,w=i.shape[:2];l=i.mean(2,keepdims=True);y=np.arange(h)[:,None,None]/h
    decke=np.clip((.30-y)/.02,0,1)*np.clip((l-3)/3,0,1);fenster=np.clip((l-.55)/.6,0,1)*np.clip((y-.36)/.02,0,1)*np.clip((.63-y)/.02,0,1)
    grau=l*np.array([1.9,1.05,.55],np.float32);raum=i*.10*np.array([.62,.82,1.15],np.float32);dusk=np.minimum(l,2.5)*.085*np.array([2.1,1.15,.62],np.float32)
    o=raum*(1-fenster)+dusk*fenster;o=o*(1-decke)+i*.5*np.array([.45,.75,1.1],np.float32)*decke;cv2.imwrite(z,o.astype(np.float32))
  return z
welt(abend(),2.35 if EI=='S' else 2.6)
HO=foto('holz','american_walnut_veneer',1.5,hell=.62,satt=1.1,rauh=.62,schmutz=.10,welt=False,box=False,nor=.6,dreh=math.pi/2)
platte('tisch',1.9,.86,.032,.012,HO,(0,0,-.032),bev=.0025)
UM=foto('unterlage','leather_white',.55,farbe='#1d2224',misch=1,rauh=1.05,schmutz=.05,welt=False,box=False);platte('unterlage',.78,.36,.0032,.012,UM,(0,-.20,0),bev=.001)
AL=mat('alu','#8d9296',.34,1.,korn=.05,ks=1400);SW=mat('schwarz','#0a0b0c',.42,korn=.12)
MS=EI!='S'
if MS:
  mo=leer('monitor',None,(-.03,.17,0),(0,0,math.radians(4)))
  platte('fuss',.24,.19,.006,.012,AL,(0,.03,0),mo,.0012);platte('saeule',.052,.016,.30,.007,AL,(0,.10,.004),mo,.0012);g=leer('schirm',mo,(0,.06,.262),(math.radians(86),0,0))
  platte('geh',.622,.362,.011,.007,SW,(0,0,-.011),g,.0012);platte('ruecken',.36,.22,.026,.03,SW,(0,0,-.036),g,.006)
  bild('web',.608,.342,TX+('excel.png' if EI in'AB' else 'm_piloten.png' if EI=='P' else 'm_einsaetze.png'),g,(0,.003,.0004),em=1.0 if EI in'AB' else 2.4)
# Klebezettel am unteren Rand, leicht aufgerollt
def zettel(par,loc,rot,k=.076,datei='note.png',biege=.010):
  n=16;v=[];f=[];uv=[]
  for j in range(n+1):
    for i in range(n+1):
      s,t=i/n,j/n;v.append(((s-.5)*k,(t-.5)*k,.0006+biege*(1-t)**2.2*(1+.35*(s-.5))+.0006*math.sin(s*5)));uv.append((s,t))
  for j in range(n):
    for i in range(n):a=j*(n+1)+i;f.append((a,a+1,a+n+2,a+n+1))
  me=D.meshes.new('zettel');me.from_pydata(v,[],f);u=me.uv_layers.new()
  for p in me.polygons:
    p.use_smooth=True
    for li in p.loop_indices:u.data[li].uv=uv[me.loops[li].vertex_index]
  x=D.materials.new('zettel');x.use_nodes=True;t=x.node_tree;b=t.nodes['Principled BSDF'];q=t.nodes.new('ShaderNodeTexImage');q.image=D.images.load(TX+datei);t.links.new(q.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.86;no=t.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1400;tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],no.inputs['Vector']);bu=t.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.0001;bu.inputs['Strength'].default_value=.3;t.links.new(no.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal']);me.materials.append(x);o=link(D.objects.new('zettel',me),par);o.location=loc;o.rotation_euler=rot;return o
if MS:
  zettel(g,(.232,-.184,.0016),(0,0,math.radians(-3)))
  # Tastatur und Maus
  ta=leer('tast',None,(-.10,-.135,.0032),(math.radians(2.5),0,math.radians(2)));platte('tk',.365,.125,.0095,.010,AL,(0,0,.001),ta,.0018);KA=mat('kappe','#17191b',.46,spec=.4,korn=.10,ks=2600)
  for r_,ro in enumerate([[1]*14,[1.5]+[1]*12+[1.5],[1.75]+[1]*11+[2.25],[2.25]+[1]*10+[2.75],[1.25,1.25,1.25,6,1.25,1.25,1.25,1.5]]):
    e=.350/sum(ro);x=-.175
    for k in ro:platte('k',k*e-.0030,.0190,.0046,.0026,KA,(x+k*e/2,.0465-r_*.0232,.0100),ta,.0012,3);x+=k*e
# Handy flach auf dem Tisch
ha,HT,HB=handy(None,(.115,-.245,.0075) if MS else (.02,-.215,.0075),(0,0,math.radians(-14 if MS else 9)),'chat5.png' if MS else 'push0.png',.72 if MS else 1.1,v=844/390 if MS else 2714/1234)
def zeiger(par,lage):
  "Mauszeiger, lage(t) = Ort auf dem Bildschirm"
  me=D.meshes.new('z');v=[(0,0,0),(0,-.0165,0),(.0038,-.0130,0),(.0064,-.0188,0),(.0088,-.0177,0),(.0062,-.0121,0),(.0114,-.0121,0)];v=[(a*.72,b*.72,0) for a,b,_ in v];me.from_pydata(v,[],[(0,1,2,5,6),(2,3,4,5)]);me.materials.append(mat('zw','#ffffff',.5,em=2.2));o=link(D.objects.new('z',me),par);r_=.0010;q=D.meshes.new('zr');c=Vector((.0029,-.0079,0));q.from_pydata([tuple(c+(Vector(p)-c)*1.16+Vector((0,0,-.00012))) for p in v],[],[(0,1,2,5,6),(2,3,4,5)]);q.materials.append(mat('zs','#050608',.5));p=link(D.objects.new('zr',q),o)
  for f in range(round(T0*FPS)-1,round(T1*FPS)+3):x,y=lage((f-1)/FPS);schluessel(o,f,location=(x,y,.0009))
# Beiwerk
if MS:
  setz('desk_lamp_arm_01',None,(-.56,.24,0),math.radians(-150),null=False);setz('modified_thermos',None,(.42,.10,0),math.radians(200),null=False);setz('potted_plant_04',None,(-.44,.10,0),.4,null=False);setz('binder_notebook',['binder_notebook_closed'],(.40,-.18,0),math.radians(-12))
  setz('stationery_supplies',['stationery_supplies_pen_blue'],(.255,-.225,.006),math.radians(62))
else:   # Janas Tisch: ihre Drohne, Thermoskanne, Notizbuch
  setz('modified_thermos',None,(-.17,.16,0),math.radians(160),null=False);setz('binder_notebook',['binder_notebook_closed'],(-.20,-.10,0),math.radians(24));setz('potted_plant_04',None,(.48,.30,0),2.,null=False)
  vor=set(D.objects);bpy.ops.import_scene.gltf(filepath=REPO+'werkstatt/kino3d/drohne-modell/hoverpoint-drohne.glb');N_=[o for o in D.objects if o not in vor];w=leer('DR',None,(0,0,0),(0,0,math.radians(196)))
  for o in N_:
    if o.parent is None:o.parent=w
  w.scale=(.38,)*3
  for o in N_:   # ausgeschaltet: keine Lichter
    for m in(o.data.materials if o.type=='MESH' else []):
      if m and m.node_tree:
        for n in m.node_tree.nodes:
          if n.type=='BSDF_PRINCIPLED':[m.node_tree.links.remove(l) for l in list(n.inputs['Emission Strength'].links)];n.inputs['Emission Strength'].default_value=0
  bpy.context.view_layer.update();w.location=(.13,.075,-min((o.matrix_world@Vector(c)).z for o in N_ if o.type=='MESH' for c in o.bound_box)+.0004)
la_=licht('lampe',(-.30,.02,.52) if MS else (-.42,-.10,.60),(.02,-.20,0),.13,.13,3.6,'#ffb469');licht('dimm',(1.6,-.9,1.3),(0,0,.1),1.0,1.4,5,'#7fa6e8');licht('kante',(-1.2,1.2,1.0),(0,.1,.3),.6,.6,6,'#ffb070')
la_.visible_glossy=False;bpy.context.view_layer.update();p=lambda x,y,z=0:g.matrix_world@Vector((x,y,z));h_=lambda x,y,z=0:ha.matrix_world@Vector((x,y,z))
def wechsel(L):   # Bildschirm zu festen Zeiten tauschen
  I=[(t,D.images.load(TX+n)) for t,n in L]
  def k(t):HT.image=[i for a,i in I if t>=a-1e-4][-1]
  TICK.append(k)
if EI=='B':
  fahrt(T0,T1,((.085,-.79,.375),(.010,.03,.238),29,p(.02,.0),4.),((.125,-.655,.335),(.050,.03,.226),31,p(.20,-.14),2.8));EXP=.45
elif EI=='A':
  wechsel([(-9,'chat1.png'),(4.45,'chat2.png'),(5.25,'chat3.png'),(6.05,'chat4.png'),(6.75,'chat5.png')]);fahrt(T0,T1,(h_(-.036,-.150,.235),h_(.000,.044),46,h_(0,.030),7.1),(h_(-.018,-.138,.205),h_(.000,.040),47,h_(0,.024),7.1),1.2);EXP=.35
elif EI=='K':
  zeiger(g,lambda t:(lambda u:(.16-.26*u,-.09+.13*u+.03*math.sin(u*3)))(weich((t-9.4)/2.6)));fahrt(T0,T1,((.035,-.82,.375),(-.015,.05,.232),28,p(0,0),4.),((-.055,-.60,.325),(-.055,.05,.240),29,p(-.08,.02),3.5),.8);EXP=.35
elif EI=='C':
  zeiger(g,lambda t:(lambda u:(.045-.115*u,-.085+.095*u))(weich((t-14.6)/1.6)));fahrt(T0,T1,(p(.17,-.13,.60),p(-.105,.062),42,p(-.09,.03),2.8),(p(.09,-.11,.50),p(-.095,.060),44,p(-.09,.035),2.8),.8);EXP=.2
elif EI=='P':
  zeiger(g,lambda t:(lambda u:(.07-.125*u,-.09+.082*u))(weich((t-20.9)/1.5)));fahrt(T0,T1,(p(-.34,-.12,.50),p(-.055,.070),42,p(-.10,.035),2.8),(p(-.26,-.09,.44),p(-.075,.062),43,p(-.105,.035),2.8),.8);EXP=.2
elif EI=='S':
  wechsel([(-9,'push0.png')]+[(24.72+i/24,f'push{i}.png') for i in range(1,9)])
  TICK.append(lambda t:HB.inputs['Emission Strength'].__setattr__('default_value',1.6*weich((t-24.60)/.14)))
  # das Handy brummt kurz
  for f in range(round(T0*FPS)-1,round(T1*FPS)+3):t=(f-1)/FPS;a=math.exp(-((t-24.95)/.14)**2);schluessel(ha,f,rotation_euler=(0,0,math.radians(9)+a*.012*math.sin(t*140)))
  fahrt(T0,T1,((-.050,-.545,.300),(.040,-.075,.048),40,h_(0,.03),4.5),((-.030,-.475,.272),(.036,-.098,.036),41,h_(0,.03),4.5),1.);EXP=.75
