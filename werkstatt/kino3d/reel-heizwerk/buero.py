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
welt(abend(),float(os.environ.get('WD','2.6')),1.)
HO=foto('holz','american_walnut_veneer',1.5,hell=.62,satt=1.1,rauh=.62,schmutz=.10,welt=False,box=False,nor=.6,dreh=math.pi/2)
platte('tisch',1.9,.86,.032,.012,HO,(0,0,-.032),bev=.0025)
UM=foto('unterlage','leather_white',.55,farbe='#1d2224',misch=1,rauh=1.05,schmutz=.05,welt=False,box=False);platte('unterlage',.78,.36,.0032,.012,UM,(0,-.20,0),bev=.001)
AL=mat('alu','#8d9296',.34,1.,korn=.05,ks=1400);SW=mat('schwarz','#0a0b0c',.42,korn=.12)
mo=leer('monitor',None,(-.03,.17,0),(0,0,math.radians(4)))
platte('fuss',.24,.19,.006,.012,AL,(0,.03,0),mo,.0012);platte('saeule',.052,.016,.30,.007,AL,(0,.10,.004),mo,.0012);g=leer('schirm',mo,(0,.06,.262),(math.radians(86),0,0))
platte('geh',.622,.362,.011,.007,SW,(0,0,-.011),g,.0012);platte('ruecken',.36,.22,.026,.03,SW,(0,0,-.036),g,.006)
bild('web',.608,.342,TX+('excel.png' if EI in'AB' else 'm_einsaetze.png'),g,(0,.003,.0004),em=1.0 if EI in'AB' else 2.4)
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
zettel(g,(.232,-.184,.0016),(0,0,math.radians(-3)))
# Tastatur und Maus
ta=leer('tast',None,(-.10,-.135,.0032),(math.radians(2.5),0,math.radians(2)));platte('tk',.365,.125,.0095,.010,AL,(0,0,.001),ta,.0018);KA=mat('kappe','#17191b',.46,spec=.4,korn=.10,ks=2600)
for r_,ro in enumerate([[1]*14,[1.5]+[1]*12+[1.5],[1.75]+[1]*11+[2.25],[2.25]+[1]*10+[2.75],[1.25,1.25,1.25,6,1.25,1.25,1.25,1.5]]):
  e=.350/sum(ro);x=-.175
  for k in ro:platte('k',k*e-.0030,.0190,.0046,.0026,KA,(x+k*e/2,.0465-r_*.0232,.0100),ta,.0012,3);x+=k*e
# Handy flach auf dem Tisch
ha=leer('handy',None,(.115,-.245,.0034),(0,0,math.radians(-14)));PW,PQ=.0700,.0700*844/390;TI=mat('titan','#4b5156',.28,1.,korn=.04,ks=1800);GL=mat('glas','#020203',.06,coat=1)
platte('hr',PW+.0042,PQ+.0042,.0080,.0124,TI,(0,0,0),ha,.0012);platte('hg',PW+.0026,PQ+.0026,.0004,.0116,GL,(0,0,.0080),ha,.0001)
from PIL import Image,ImageDraw
i_=Image.open(TX+'chat.png').convert('RGBA');m_=Image.new('L',(i_.width*2,i_.height*2));ImageDraw.Draw(m_).rounded_rectangle((0,0,i_.width*2-1,i_.height*2-1),int(i_.width*.28),fill=255);i_.putalpha(m_.resize(i_.size,Image.LANCZOS));i_.save('/tmp/chat_rund.png')
hs=bild('hs',PW,PQ,'/tmp/chat_rund.png',ha,(0,0,.00855),em=.72,rauh=.10);t=hs.data.materials[0].node_tree;t.links.new(next(n for n in t.nodes if n.type=='TEX_IMAGE').outputs[1],t.nodes['Principled BSDF'].inputs['Alpha'])
# Beiwerk
q=setz('desk_lamp_arm_01',None,(-.56,.24,0),math.radians(-150),null=False);setz('modified_thermos',None,(.42,.10,0),math.radians(200),null=False);setz('potted_plant_04',None,(-.44,.10,0),.4,null=False);setz('binder_notebook',['binder_notebook_closed'],(.40,-.18,0),math.radians(-12))
setz('stationery_supplies',['stationery_supplies_pen_blue'],(.255,-.225,.006),math.radians(62))
la_=licht('lampe',(-.30,.02,.52),(.02,-.20,0),.13,.13,3.6,'#ffb469');licht('dimm',(1.6,-.9,1.3),(0,0,.1),1.0,1.4,5,'#7fa6e8');licht('kante',(-1.2,1.2,1.0),(0,.1,.3),.6,.6,6,'#ffb070')
la_.visible_glossy=False;bpy.context.view_layer.update();p=lambda x,y,z=0:g.matrix_world@Vector((x,y,z));h_=lambda x,y,z=0:ha.matrix_world@Vector((x,y,z))
if EI=='B':kamera((.10,-.74,.36),(.015,.03,.235),29,p(.15,-.10),3.2);EXP=.45
elif EI=='A':kamera(h_(-.030,-.155,.215),h_(.002,.040),46,h_(0,.022),7.1,rolle=2);EXP=.35
else:kamera(p(.16,-.13,.60),p(-.105,.062),42,p(-.09,.03),2.8,rolle=-1);EXP=.2
