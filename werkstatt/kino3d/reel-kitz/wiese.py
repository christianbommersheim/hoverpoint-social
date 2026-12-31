# Hohe Wiese aus gescannten Gräsern: nah einzeln gesetzt (mit Lager und Gasse), weiter weg in Kacheln
def asset(n):
  with bpy.data.libraries.load(f'/home/claude/ph/{n}/{n}.blend') as (a,b):b.objects=a.objects
  L=[o for o in b.objects if o and o.type=='MESH' and 'geo' not in o.name and ('LOD' not in o.name or 'LOD0' in o.name)]
  return {o.name:o for o in L}
g1,g2=asset('grass_medium_01'),asset('grass_medium_02');bl,wd,ce=asset('dandelion_01'),asset('weed_plant_02'),asset('celandine_01')
HOCH=[o for n,o in g1.items() if 'tall' in n]*2+[o for n,o in g2.items() if n[-2:] in('_c','_d','_e')]*2;MITT=[o for n,o in g1.items() if any(k in n for k in('mid','large'))]+[o for n,o in g2.items() if n[-2:] in('_a','_b')];KRAUT=list(bl.values())+list(wd.values())+list(ce.values())
def basis(o):return max(.05,o.dimensions.z)
# Farbe: frisches Maigras, je Halm leicht verschieden
for m in {m for o in HOCH+MITT for m in o.data.materials if m}:
  t=m.node_tree;p=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if not p or not p.inputs['Base Color'].is_linked:continue
  q=p.inputs['Base Color'].links[0].from_socket;h=t.nodes.new('ShaderNodeHueSaturation');oi=t.nodes.new('ShaderNodeObjectInfo');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=.75;mr.inputs['To Max'].default_value=1.25;t.links.new(oi.outputs['Random'],mr.inputs[0]);t.links.new(mr.outputs[0],h.inputs['Value']);mh=t.nodes.new('ShaderNodeMapRange');mh.inputs['To Min'].default_value=.515;mh.inputs['To Max'].default_value=.572;t.links.new(oi.outputs['Random'],mh.inputs[0]);t.links.new(mh.outputs[0],h.inputs['Hue']);h.inputs['Saturation'].default_value=1.05;t.links.new(q,h.inputs['Color']);t.links.new(h.outputs[0],p.inputs['Base Color'])
RW=random.Random(12)
def setze(q,x,y,hoehe_,ziel,kipp=.12):
  o=bpy.data.objects.new('w',q.data);ziel.objects.link(o);k=hoehe_/basis(q);br=min(k,1.25+.25*k);o.scale=(br,br,k);o.location=(x,y,-.012);o.rotation_euler=(RW.gauss(0,kipp),RW.gauss(0,kipp),RW.random()*6.283);return o
# Halme mit Rispen (eigene Geometrie), mischen Höhe und Trockenes hinein
def roh(n,V,Fa,zu,m):
  me=bpy.data.meshes.new(n);me.from_pydata(V.tolist(),[],Fa.tolist());me.materials.append(M[m]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));at=me.attributes.new('zufall','FLOAT','POINT');at.data.foreach_set('value',np.asarray(zu,np.float32));return bpy.data.objects.new(n,me)
exec(compile(teil('def fliese(','def lege('),'fliese','exec'))
SENKEN=dict(A=[(-.01,0,.30,.25,.0),(0,-.45,.42,.50,.16),(.06,-1.0,.40,.50,.35)],H=[(-.01,0,.30,.25,.0),(.12,-.55,.42,.45,.14),(-.35,1.0,.40,.85,.40)],K=[(0,0,.46,.40,.0),(-.16,-.80,.42,.60,.13),(-.30,-1.45,.40,.50,.2)],
 M=[(0,0,.44,.36,.0),(.03,-.60,.42,.60,.14)],Z=[(.05,0,.52,.46,.0),(.55,-.75,.52,.75,.16),(1.15,-1.65,.55,.9,.25),(1.75,-2.6,.6,.8,.3)],E=[(0,0,.26,.24,.0)],F=[(0,0,.26,.24,.0)],P=[(0,0,.26,.24,.0)],G=[],D=[])[EI]
def senke(x,y):
  h=1
  for a,b,rx,ry,k in SENKEN:
    d=math.sqrt(((x-a)/rx)**2+((y-b)/ry)**2)
    if d<1.18:h=min(h,k if d<1 else k+(1-k)*(d-1)/.18)
  return h
LEI=os.environ.get('LEICHT');NR=(5.5 if EI not in'DEZ' else 6.5) if not LEI else 2.2
wi=bpy.data.collections.new('NAH');S.collection.children.link(wi);n=0
for i in range(int(3.1416*NR*NR*150)):
  a=RW.random()*6.283;q=NR*math.sqrt(RW.random());x,y=math.cos(a)*q,math.sin(a)*q
  if EI=='G':x,y=x*.8,y+1.6
  s_k=senke(x,y);u=RW.random()
  if s_k<=.02:continue
  if s_k<.45 and u<.45:continue
  fl=.5+.5*NZ.noise(Vector((x*.7,y*.7,3)))
  if u<.60:setze(RW.choice(HOCH),x,y,RW.uniform(.34,.66)*(.75+.5*fl)*s_k,wi)
  elif u<.955:setze(RW.choice(MITT),x,y,RW.uniform(.16,.34)*(.75+.5*fl)*max(.35,s_k),wi)
  else:setze(RW.choice(KRAUT),x,y,RW.uniform(.10,.26)*max(.4,s_k),wi,.06)
  n+=1
if EI=='Z':   # niedriges Gras im Vordergrund, damit kein nackter Boden zu sehen ist
  for i in range(5200):
    x,y=RW.uniform(-1.2,2.9),RW.uniform(-3.4,.75);s_k=senke(x,y)
    if s_k<=.02 or s_k>=.9:continue
    setze(RW.choice(MITT if RW.random()<.93 else KRAUT),x,y,RW.uniform(.07,.19),wi,.2);n+=1
# Kacheln 2 x 2 m
KA=[]
for k in range(5):
  c=bpy.data.collections.new(f'KA{k}');KA.append(c)
  for i in range(300):
    x,y=RW.uniform(-1,1),RW.uniform(-1,1);u=RW.random()
    if u<.74:setze(RW.choice(HOCH),x,y,RW.uniform(.38,.72),c)
    elif u<.97:setze(RW.choice(MITT),x,y,RW.uniform(.2,.36),c)
    else:setze(RW.choice(KRAUT),x,y,RW.uniform(.16,.34),c)
# jede Kachel zu einem Netz zusammenfassen: wenige Instanzen, schneller Bildwechsel
KN=[]
for c in KA:
  C.children.link(c);bpy.context.view_layer.update();L_=list(c.objects);ms=[];V_=[];FA=[];MI=[];UV=[];of=0
  for o in L_:
    me=o.data;nv=len(me.vertices);v=np.empty(nv*3,np.float32);me.vertices.foreach_get('co',v);M4=np.array(o.matrix_world,np.float32);V_.append(v.reshape(-1,3)@M4[:3,:3].T+M4[:3,3]);me.calc_loop_triangles();lt=me.loop_triangles;t_=np.empty(len(lt)*3,np.int32);lt.foreach_get('vertices',t_);FA.append(t_.reshape(-1,3)+of);of+=nv
    tl=np.empty(len(lt)*3,np.int32);lt.foreach_get('loops',tl);u_=np.empty(len(me.loops)*2,np.float32);me.uv_layers.active.data.foreach_get('uv',u_);UV.append(u_.reshape(-1,2)[tl]);mi=np.empty(len(lt),np.int32);lt.foreach_get('material_index',mi)
    zu=[]
    for m in me.materials:
      if m not in ms:ms.append(m)
      zu.append(ms.index(m))
    MI.append(np.array(zu,np.int32)[np.clip(mi,0,len(zu)-1)])
  V_=np.concatenate(V_);FA=np.concatenate(FA);MI=np.concatenate(MI);UV=np.concatenate(UV);me=bpy.data.meshes.new('kachel');me.vertices.add(len(V_));me.vertices.foreach_set('co',V_.ravel());me.loops.add(FA.size);me.loops.foreach_set('vertex_index',FA.ravel());me.polygons.add(len(FA));me.polygons.foreach_set('loop_start',np.arange(0,FA.size,3,dtype=np.int32));me.update(calc_edges=True)
  for m in ms:me.materials.append(m)
  me.polygons.foreach_set('material_index',MI);me.polygons.foreach_set('use_smooth',np.ones(len(FA),bool));uvl=me.uv_layers.new(name='UVMap');uvl.data.foreach_set('uv',UV.ravel());me.update();KN.append(me);C.children.unlink(c)
  for o in L_:bpy.data.objects.remove(o)
REI=46;m_=0
for ix in range(-24,24):
  for iy in range(-6,24):
    x,y=ix*2+1,iy*2+1;d=math.hypot(x,y-(1.6 if EI=='G' else 0))
    if d<NR-1.1 or d>REI or LEI:continue
    e=bpy.data.objects.new('K',RW.choice(KN));e.location=(x,y,0);e.rotation_euler=(0,0,RW.randrange(4)*1.5708);e.scale=(1,1,RW.uniform(.9,1.1));C.objects.link(e);m_+=1
print('Wiese',n,'nah',m_,'Kacheln',flush=True)
# einzelne hohe Rispen
ri=[fliese(20+k,2,260,.60,.95,.0011,'g3',4,.3) for k in range(3)]
def frei_rispe(o):
  me=o.data.copy();nv=len(me.vertices);v=np.empty(nv*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);seg=next(l for l in(10,8) if nv%l==0);w=v.reshape(-1,seg,3);p=w[:,0]+np.array(o.location,np.float32)
  for i in range(len(w)):
    if senke(p[i,0],p[i,1])<.95:w[i]=(0,0,-3)
  me.vertices.foreach_set('co',v.ravel());o.data=me
for ix in range(-8,8):
  for iy in range(-4,16):
    x,y=ix*2+1,iy*2+1
    b=RW.choice(ri);b=b.data if hasattr(b,'data') else b
    o=bpy.data.objects.new('rispe',b);C.objects.link(o);o.location=(x,y,0)
    if math.hypot(x,y)<5:frei_rispe(o)
er=bpy.data.materials.new('erde');er.use_nodes=True;p=er.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.045,.048,.018,1);p.inputs['Roughness'].default_value=.95
me=bpy.data.meshes.new('boden');me.from_pydata([(-50,-14,-.012),(50,-14,-.012),(50,48,-.012),(-50,48,-.012)],[],[(0,1,2,3)]);me.materials.append(er);C.objects.link(bpy.data.objects.new('boden',me))
