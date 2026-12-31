# Realistische Faltdrohne ohne Markenvorbild, in Metern (Diagonale rund 37 cm). Vorn = -Y.
import bpy,math,random,bmesh,sys
from mathutils import Vector,Matrix,noise
bpy.ops.wm.read_factory_settings(use_empty=True)
D=bpy.data;S=bpy.context.scene
src=open('/home/claude/mh/fertig.py').read()
i=src.index('def mat(');j=src.index('Mt=dict(');exec(src[i:j])
i=src.index('def smooth(');j=src.index('def schnitt(');exec(src[i:j])
Mt=dict(
 schale=mat('d_schale','#7E878C',.46,sc=60,am=.05,bump=.10,bs=3500,coat=.12),
 dunkel=mat('d_dunkel','#2A2F33',.5,sc=60,am=.10,bump=.14,bs=3000),
 schwarz=mat('d_schwarz','#0A0B0C',.55),
 glas=mat('d_glas','#05070B',.04,coat=1),
 alu=mat('d_alu','#B9BEC1',.26,me=1,sc=90,am=.05),
 kupfer=mat('d_kupfer','#A8623A',.35,me=1),
 blatt=mat('d_blatt','#2E3337',.42,sc=30,am=.08,bump=.05,bs=900),
 spitze=mat('d_spitze','#D9882E',.45),
 gummi=mat('d_gummi','#17191B',.85,bump=.2,bs=2500),
 etikett=mat('d_etikett','#D8DAD6',.6),
 led_g=mat('d_led_g','#4DFF8A',.3,em=14),led_r=mat('d_led_r','#FF4A3A',.3,em=14))
TEILE=[]
def reg(o,p=None):TEILE.append(o);return o
def se(t,n):c,s=math.cos(t),math.sin(t);return math.copysign(abs(c)**(2/n),c),math.copysign(abs(s)**(2/n),s)
def loft(n,Q,m,N=40,su=1,cap=True):
  # Q: (Mitte, rechts, hoch, a, b_oben, b_unten, Exponent)
  vs=[];fs=[]
  for c,r,h,a,bo,bu,e in Q:
    c,r,h=Vector(c),Vector(r).normalized(),Vector(h).normalized()
    for k in range(N):
      x,y=se(2*math.pi*k/N,e);vs.append(c+r*x*a+h*y*(bo if y>0 else bu))
  for i in range(len(Q)-1):
    for k in range(N):q=(k+1)%N;fs.append((i*N+k,i*N+q,(i+1)*N+q,(i+1)*N+k))
  if cap:fs+= [tuple(reversed(range(N))),tuple((len(Q)-1)*N+k for k in range(N))]
  o=neu(n,vs,fs,m);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
  if su:mod(o,'SUBSURF',levels=su,render_levels=su)
  return reg(o)
def rbox(n,l,sz,m,b,rot=(0,0,0),seg=4):
  bpy.ops.mesh.primitive_cube_add(size=1,location=l,rotation=rot);o=bpy.context.object;o.name=n;o.scale=sz;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  mod(o,'BEVEL',width=b,segments=seg);setm(o,m);return reg(o)
def zyl(n,l,r,h,m,rot=(0,0,0),b=.0006,seg=48,r2=None):
  bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=r if r2 is None else r2,depth=h,location=l,rotation=rot);o=bpy.context.object;o.name=n
  if b:mod(o,'BEVEL',width=b,segments=3,limit_method='ANGLE')
  setm(o,m);return reg(o)
def kugel(n,l,r,m,sc=(1,1,1)):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,radius=r,location=l);o=bpy.context.object;o.name=n;o.scale=sc;setm(o,m);return reg(o)
X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
# ---- Rumpf: Querschnitte entlang y (halbe Breite, oben, unten, Rundung)
R=[(-.101,.021,.010,.007,2.3),(-.097,.030,.017,.011,2.6),(-.086,.0375,.0245,.0165,3),(-.066,.042,.030,.023,3.3),(-.035,.0435,.0335,.027,3.5),(0,.0435,.035,.029,3.6),(.035,.0425,.035,.029,3.6),(.066,.041,.034,.0275,3.5),(.088,.038,.031,.025,3.2),(.101,.031,.024,.019,2.8),(.106,.020,.015,.012,2.4)]
Z0=.0
def quer(y):
  for a,b in zip(R,R[1:]):
    if a[0]<=y<=b[0]:
      f=(y-a[0])/(b[0]-a[0]);return [a[k]+(b[k]-a[k])*f for k in range(1,5)]
def ring_an(y,plus):
  a,o,u,e=quer(y);return((0,y,Z0),X,Z,a+plus,o+plus,u+plus,e)
loft('rumpf',[((0,y,Z0),X,Z,a,o,u,e) for y,a,o,u,e in R],'schale',su=2)
def fuge(y,b=.0009,m='schwarz',plus=.00035):loft('fuge',[ring_an(y-b/2,plus-.002),ring_an(y-b/2,plus),ring_an(y+b/2,plus),ring_an(y+b/2,plus-.002)],m,su=0,cap=False,N=64)
fuge(-.060);fuge(.030);fuge(.0305+.0005)
# Unterschale dunkel, seitlich abgesetzt
def halb(n,y0,y1,t0,t1,plus,m,ny=24,nt=24,d=.0025):
  vs=[];fs=[]
  for i in range(ny+1):
    y=y0+(y1-y0)*i/ny;a,o,u,e=quer(y)
    for k in range(nt+1):
      x,z=se(t0+(t1-t0)*k/nt,e);vs.append(Vector((x*(a+plus),y,Z0+z*((o if z>0 else u)+plus))))
  for i in range(ny):
    for k in range(nt):q=i*(nt+1)+k;fs.append((q,q+1,q+nt+2,q+nt+1))
  o=neu(n,vs,fs,m);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
  if (o.data.polygons[len(fs)//2].normal.dot(o.data.polygons[len(fs)//2].center))<0:o.data.flip_normals()
  mod(o,'SOLIDIFY',thickness=d,offset=-1);mod(o,'BEVEL',width=.0006,segments=2,limit_method='ANGLE');return reg(o)
P=math.pi
halb('wanne',-.078,.092,P*1.03,P*1.97,.0011,'dunkel')
halb('akku',.032,.103,P*.03,P*.97,.0016,'dunkel')          # Akku hinten oben
halb('deckel',-.052,.024,P*.27,P*.73,.0009,'schale')      # Deckel mit Fuge
for x in(-1,1):halb('griff',.052,.082,P*(.5-x*.485),P*(.5-x*.42),.0024,'schwarz',8,6,.002)   # Akku-Rasten
for k in range(4):kugel('ladung',(-.0075+k*.005,.058,quer(.058)[1]+.0014),.0009,'led_g' if k<3 else 'schwarz')
zyl('taste',(0,.070,quer(.070)[1]+.0012),.0045,.0016,'schwarz')
# Lüftungsschlitze seitlich
for x in(-1,1):
  for k in range(7):
    y=-.018+k*.0065;a=quer(y)[0];rbox('luft',(x*(a-.0003),y,.0165),(.0022,.0034,.0105),'schwarz',.0009,(.35,0,0),2)
# Rückseite: Anschlussklappe, zwei Sensoren
for x in(-1,1):zyl('sens_h',(x*.016,.1035,.0035),.0052,.004,'glas',(-P/2,0,0));
rbox('heck',(0,.1030,.003),(.050,.004,.016),'schwarz',.0035,seg=5)
for x in(-1,1):zyl('sens_hg',(x*.016,.1053,.003),.0046,.0012,'glas',(-P/2,0,0))
# Nase: dunkle Maske mit zwei Sensoraugen
loft('maske',[((0,-.0890,.0125),X,Z,.0325,.0085,.0075,3.4),((0,-.0975,.0115),X,Z,.0300,.0080,.0070,3.4),((0,-.1008,.0110),X,Z,.0265,.0062,.0055,3.2)],'schwarz',su=1)
for x in(-1,1):
  zyl('auge_r',(x*.0185,-.1012,.0112),.0058,.0024,'dunkel',(P/2,0,0));zyl('auge',(x*.0185,-.1022,.0112),.0047,.0014,'glas',(P/2,0,0))
# Unterseite
rbox('sensorplatte',(0,.030,-.0287),(.040,.050,.004),'schwarz',.0018)
for y in(.016,.044):zyl('sens_u',(0,y,-.0309),.005,.0014,'glas')
zyl('licht_u',(.0,.030,-.0309),.0035,.0012,'etikett')
rbox('etikett',(0,-.030,-.0283),(.034,.018,.0006),'etikett',.0002)
# ---- Arme
MOT={}
for x in(-1,1):
  for nm,wu,sp,dz in(('v',(x*.040,-.052,.012),(x*.140,-.118,.016),0),('h',(x*.040,.050,-.006),(x*.132,.112,-.002),0)):
    a,b=Vector(wu),Vector(sp);d=(b-a);dn=d.normalized();re=dn.cross(Z).normalized();ho=re.cross(dn).normalized()
    zyl('gelenk',a+dn*.004+Z*.0,.0125,.0255,'dunkel',b=.002);zyl('gelenkkappe',a+dn*.004+Z*.0133,.0085,.0016,'alu')
    zyl('gelenkschr',a+dn*.004+Z*.0144,.003,.0008,'schwarz',seg=6)
    L=d.length;Q=[]
    for f,w,h in((.06,.0100,.0088),(.16,.0092,.0084),(.35,.0078,.0076),(.6,.0070,.0070),(.82,.0072,.0070),(.93,.0085,.0072)):Q.append((a+d*f,re,ho,w,h,h*.95,2.9))
    loft('arm',Q,'schale',su=2,N=28)
    for f in(.20,.80):
      w=.0091 if f<.5 else .0074;h=.0086 if f<.5 else .0073;loft('armfuge',[(a+d*(f-.003),re,ho,w,h,h*.95,2.9),(a+d*(f+.003),re,ho,w,h,h*.95,2.9)],'schwarz',su=0,cap=False,N=48)
    loft('kabel',[(a+d*f-ho*.0068,re,ho,.0022,.0012,.0012,2.4) for f in(.25,.5,.78)],'schwarz',su=1,N=16)
    # Motor
    zyl('mfuss',b+Z*.001,.0142,.0150,'schale',b=.0025);zyl('mring',b+Z*.0092,.0136,.0018,'schwarz')
    zyl('stator',b+Z*.0125,.0108,.0060,'schwarz')
    for k in range(12):
      t=2*P*k/12;zyl('wick',b+Vector((.0108*math.cos(t),.0108*math.sin(t),.0128)),.0017,.0046,'kupfer',b=0,seg=10)
    zyl('glocke',b+Z*.0205,.0140,.0098,'dunkel',b=.0014)
    for k in range(9):
      t=2*P*k/9;rbox('kuehl',b+Vector((.0140*math.cos(t),.0140*math.sin(t),.0205)),(.0008,.0032,.0066),'schwarz',.0003,(0,0,t),2)
    zyl('mkante',b+Z*.0249,.0128,.0012,'alu')
    MOT[(nm,x)]=b+Z*.0285
    if nm=='v':
      loft('fuss',[(b+Vector((0,0,-.004)),X,Y,.0075,.0075,.0075,2.4),(b+Vector((x*.002,-.001,-.024)),X,Y,.0050,.0058,.0058,2.4),(b+Vector((x*.004,-.002,-.056)),X,Y,.0040,.0046,.0046,2.4)],'schale',su=2,N=20)
      loft('sohle',[(b+Vector((x*.004,-.002,-.055)),X,Y,.0046,.0052,.0052,2.4),(b+Vector((x*.0043,-.002,-.061)),X,Y,.0040,.0046,.0046,2.4)],'gummi',su=2,N=20)
    else:
      loft('fuss',[(b+Vector((0,0,-.003)),X,Y,.0090,.0090,.0090,2.4),(b+Vector((0,0,-.030)),X,Y,.0050,.0060,.0060,2.4),(b+Vector((0,0,-.039)),X,Y,.0042,.0050,.0050,2.4)],'schale',su=2,N=20)
      loft('sohle',[(b+Vector((0,0,-.038)),X,Y,.0046,.0054,.0054,2.4),(b+Vector((0,0,-.043)),X,Y,.0040,.0046,.0046,2.4)],'gummi',su=2,N=20)
    # Positionslicht außen am Motorfuß
    u=Vector((dn.x,dn.y,0)).normalized();kugel('led',b+u*.0136+Z*.000,.0032,'led_r' if nm=='v' else 'led_g',(1,1,.7))
# ---- Kamera an drei Achsen
C=Vector((0,-.092,-.0245))
rbox('gplatte',(0,-.074,-.0195),(.040,.030,.008),'schwarz',.003)
for x in(-1,1):
  for y in(-.084,-.066):kugel('daempfer',(x*.0165,y,-.0245),.0034,'gummi',(1,1,.8))
rbox('gplatte2',(0,-.074,-.0285),(.036,.024,.0025),'dunkel',.001)
zyl('gier',(0,-.071,-.034),.0095,.0100,'dunkel',b=.0015);zyl('gierk',(0,-.071,-.0393),.0070,.0010,'alu')
rbox('buegel1',(.013,-.069,-.0375),(.034,.0085,.0070),'dunkel',.0025);rbox('buegel2',(.0275,-.080,-.0400),(.0075,.030,.0120),'dunkel',.0028)
KAM=D.objects.new('KAMERA',None);S.collection.objects.link(KAM);KAM.location=(0,-.090,-.0400);bpy.context.view_layer.update()
kt=len(TEILE)
zyl('neig',(.0215,-.090,-.0400),.0092,.0068,'dunkel',(0,P/2,0),b=.0014)
rbox('kgeh',(0,-.0890,-.0400),(.0345,.0300,.0285),'dunkel',.0055,seg=6)
zyl('tubus',(-.0035,-.1062,-.0400),.0118,.0070,'schwarz',(P/2,0,0),b=.0008);zyl('tring',(-.0035,-.1100,-.0400),.0113,.0014,'alu',(P/2,0,0),b=.0004)
zyl('tief',(-.0035,-.1104,-.0400),.0098,.0012,'schwarz',(P/2,0,0),b=0)
kugel('linse',(-.0035,-.1062,-.0400),.0092,'glas',(1,.58,1))
zyl('linse2r',(.0110,-.1042,-.0345),.0040,.0020,'schwarz',(P/2,0,0));kugel('linse2',(.0110,-.1046,-.0345),.0030,'glas',(1,.5,1))
for o in TEILE[kt:]:
  w=o.matrix_world.copy();o.parent=KAM;o.matrix_parent_inverse=Matrix.Translation(-KAM.location)
# ---- Propeller: echte Blätter (Stand) und Drehscheibe (Flug)
RP=.108
m=D.materials.new('d_scheibe');m.use_nodes=True;t=m.node_tree;L=t.links.new
for n in list(t.nodes):t.nodes.remove(n)
out=t.nodes.new('ShaderNodeOutputMaterial');mx=t.nodes.new('ShaderNodeMixShader');tr=t.nodes.new('ShaderNodeBsdfTransparent');pb=t.nodes.new('ShaderNodeBsdfPrincipled');pb.inputs['Base Color'].default_value=(.045,.05,.055,1);pb.inputs['Roughness'].default_value=.4
at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='a';L(at.outputs['Fac'],mx.inputs[0]);L(tr.outputs[0],mx.inputs[1]);L(pb.outputs[0],mx.inputs[2]);L(mx.outputs[0],out.inputs[0]);m.cycles.emission_sampling='NONE';Mt['scheibe']=m
def tiefe(f):return (.010+.030*math.sin(min(1,f*1.9+.12)*P/2))*(1-.62*f**1.6)*(1 if f<.94 else math.sqrt(max(.02,1-((f-.94)/.06)**2)))*.72
def blatt(n,ri,m='blatt'):
  vs=[];fs=[];nr=46;nk=14
  prof=[(k/(nk/2)) for k in range(nk//2+1)]
  for i in range(nr+1):
    f=i/nr;r=.009+(RP-.009)*f;c=tiefe(f);tw=math.radians(26*(1-f)**1.2+7);sw=-.010*math.sin(f*P*.9)+.012*f**3;zt=.006*f*f
    for k in range(nk):
      if k<=nk//2:x=k/(nk/2);up=1
      else:x=2-k/(nk/2);up=-1
      dk=.11*c*(2.6*math.sqrt(max(x,0))-1.1*x-1.5*x*x)*.55*(1.0-.35*f)+.0002;wo=.05*c*math.sin(P*x)
      px=(x-.35)*c;pz=wo+up*dk
      vs.append(((px*math.cos(tw)+pz*math.sin(tw)+sw)*ri,r,-px*math.sin(tw)+pz*math.cos(tw)+zt))
  for i in range(nr):
    for k in range(nk):q=(k+1)%nk;fs.append((i*nk+k,i*nk+q,(i+1)*nk+q,(i+1)*nk+k))
  fs+=[tuple(range(nk)),tuple(nr*nk+k for k in range(nk))]
  o=neu(n,vs,fs,m);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
  o.data.materials.append(Mt['spitze'])
  for p in o.data.polygons:
    if p.center.y>RP*.90:p.material_index=1
  return o
for (nm,x),b in MOT.items():
  ri=x*(1 if nm=='v' else -1)
  e=D.objects.new(f'PROP_{nm}{"r" if x>0 else "l"}',None);S.collection.objects.link(e);e.location=b;e['ri']=ri
  for k in range(2):
    o=blatt('blatt',ri);o.parent=e;o.rotation_euler=(0,0,P*k)
  for o,(l,r,h,mm) in zip(range(3),(((0,0,-.0005),.0095,.0045,'blatt'),((0,0,.0028),.0070,.0030,'dunkel'),((0,0,.0046),.0030,.0010,'alu'))):
    c=zyl('nabe',l,r,h,mm,b=.0009);c.parent=e
  # Scheibe: Deckung = Blattfläche / Umfang, mit zwei weichen Schleiern
  vs=[];fs=[];al=[];nr=26;na=96
  for i in range(nr+1):
    f=i/nr;r=.011+(RP-.011)*f
    for k in range(na):
      th=2*P*k/na;vs.append((r*math.cos(th),r*math.sin(th),.006*f*f+.001));g=2*tiefe(min(f,.97))/(2*P*r)
      s=max(0,math.cos(th*1-ri*.5*f))**6+max(0,-math.cos(th-ri*.5*f))**6
      al.append(min(.55,(g*.55+s*.20*(1-.45*f)))*(1 if i<nr-1 else .5))
  for i in range(nr):
    for k in range(na):q=(k+1)%na;fs.append((i*na+k,i*na+q,(i+1)*na+q,(i+1)*na+k))
  o=neu('scheibe',vs,fs,'scheibe');a=o.data.attributes.new('a','FLOAT','POINT');a.data.foreach_set('value',al);o.parent=e;o.visible_shadow=False
W=D.objects.new('DROHNE',None);S.collection.objects.link(W)
for o in list(S.objects):
  if o.parent is None and o is not W:o.parent=W
def zustand(flug):
  for o in D.objects:
    n=o.name.split('.')[0]
    if n=='scheibe':o.hide_render=not flug
    if n=='blatt':o.hide_render=flug
zustand(True)
for m in D.materials:
  if m.name.startswith('d_led'):m.cycles.emission_sampling='FRONT'
  else:m.cycles.emission_sampling='NONE'
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/mh/drohne.blend');print('FERTIG',sum(len(o.data.polygons) for o in D.objects if o.type=='MESH'))
if '-v' in sys.argv:
  r=S.render;r.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;r.resolution_x=800;r.resolution_y=560
  S.world=D.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.42,.47,.52,1)
  l=D.lights.new('s','SUN');l.energy=3.5;l.angle=.03;o=D.objects.new('s',l);S.collection.objects.link(o);o.rotation_euler=(.9,.3,.6)
  cd=D.cameras.new('c');cam=D.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cd.lens=70;cd.clip_start=.01
  for i,(l_,z,fl) in enumerate([((.42,-.72,.22),(0,0,0),1),((-.25,-.55,-.18),(0,-.01,-.005),1),((.5,.62,.42),(0,0,0),0),((.09,-.33,-.01),(0,-.06,-.01),0)]):
    zustand(fl);cam.location=l_;cam.rotation_euler=(Vector(z)-Vector(l_)).to_track_quat('-Z','Y').to_euler();r.filepath=f'/tmp/l/dr{i}.png';bpy.ops.render.render(write_still=True)
