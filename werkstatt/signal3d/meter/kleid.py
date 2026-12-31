# Kleidung: Jacke und Hose aus der Körperform, Falten per Stoffsimulation
import bpy,math,random,bmesh,sys,time
from mathutils import Vector,Matrix,noise
bpy.ops.wm.open_mainfile(filepath='/home/claude/mh/pilot1.blend')
C=bpy.context;S=C.scene;D=bpy.data;H=D.objects['Human'] if 'Human' in D.objects else [o for o in D.objects if o.type=='MESH'][0]
for o in list(D.objects):
  if o.type in('CAMERA','LIGHT'):D.objects.remove(o)
gn={g.index:g.name for g in H.vertex_groups}
W=[]
for v in H.data.vertices:
  d={}
  for g in v.groups:d[gn[g.group]]=g.weight
  W.append(d)
def su(d,*p):return sum(w for k,w in d.items() if k.startswith(p))
for m in H.modifiers:
  if m.type=='MASK':m.show_viewport=False
C.view_layer.update();dg=C.evaluated_depsgraph_get();me=D.meshes.new_from_object(H.evaluated_get(dg),preserve_all_data_layers=False,depsgraph=dg);me.transform(H.matrix_world)
assert len(me.vertices)==len(H.data.vertices)
def teil(name,ok,faces_ok=None):
  bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();kill=[v for v in bm.verts if not ok(v.index,v.co)];bmesh.ops.delete(bm,geom=kill,context='VERTS');n=D.meshes.new(name);bm.to_mesh(n);bm.free();o=D.objects.new(name,n);S.collection.objects.link(o);return o
kb=lambda i:'body' in W[i]
Koerper=teil('Koerper',lambda i,c:kb(i));Haare=teil('HaareH',lambda i,c:'helper-hair' in W[i])
Augen=[teil('Auge'+s,lambda i,c,s=s:f'helper-{s}-eye' in W[i]) for s in 'lr']
arm=('clavicle','shoulder01','upperarm','lowerarm');rumpf=('spine','breast','pelvis','neck01')
def jacke_ok(i,c):
  d=W[i]
  if not kb(i) or su(d,'wrist','finger','metacarpal')>.35 or su(d,'neck02','neck03','head')>.45:return False
  if su(d,'neck01')>.75:return False
  return su(d,*arm)>.3 or (su(d,*rumpf,'upperleg')>.5 and c.z>.845)
def hose_ok(i,c):
  d=W[i];return kb(i) and c.z<1.02 and c.z>.075 and su(d,'pelvis','upperleg','lowerleg','spine05','spine04','foot')>.5 and su(d,*arm,'wrist','finger','metacarpal')<.1
def glatt(o,it,f=.5):
  bm=bmesh.new();bm.from_mesh(o.data)
  for _ in range(it):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=f,use_axis_x=True,use_axis_y=True,use_axis_z=True)
  bm.to_mesh(o.data);bm.free()
def aufblasen(o,fn):
  bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update();P=[(v,v.normal*fn(v.co,v)) for v in bm.verts]
  for v,d in P:v.co+=d
  bm.to_mesh(o.data);bm.free()
def sub(o,n=1):
  m=o.modifiers.new('s','SUBSURF');m.levels=n;m.render_levels=n;C.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='s')
def stoff(o,pin,frames,shrink=0,masse=.35,biege=.6):
  g=o.vertex_groups.new(name='pin')
  for v in o.data.vertices:
    w=pin(v.co,v)
    if w>0:g.add([v.index],w,'REPLACE')
  m=o.modifiers.new('stoff','CLOTH');s=m.settings;s.quality=7;s.mass=masse;s.tension_stiffness=18;s.compression_stiffness=9;s.shear_stiffness=6;s.bending_stiffness=biege;s.tension_damping=8;s.compression_damping=8;s.vertex_group_mass='pin';s.pin_stiffness=1;s.shrink_min=shrink;s.air_damping=2
  k=m.collision_settings;k.use_collision=True;k.distance_min=.004;k.collision_quality=4;k.use_self_collision=True;k.self_distance_min=.004;m.point_cache.frame_start=1;m.point_cache.frame_end=frames
  t=time.time()
  for f in range(1,frames+1):S.frame_set(f)
  C.view_layer.update();dg=C.evaluated_depsgraph_get();n=D.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=n;S.frame_set(1);print('STOFF',o.name,len(n.vertices),'%.0f s'%(time.time()-t),flush=True)
k=Koerper.modifiers.new('k','COLLISION');Koerper.collision.thickness_outer=.006;Koerper.collision.cloth_friction=12
from mathutils.kdtree import KDTree
kd=KDTree(len(me.vertices))
for v in me.vertices:
  if kb(v.index):kd.insert(v.co,v.index)
kd.balance()
def huelle(name,ok,d0,voxel,it,extra=None):
  o=teil(name,lambda i,c:kb(i));glatt(o,it);aufblasen(o,lambda c,v:d0);C.view_layer.objects.active=o
  m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=voxel;bpy.ops.object.modifier_apply(modifier='r')
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not ok(kd.find(v.co)[1],v.co)],context='VERTS')
  # nur das größte Stück behalten
  rest=set(bm.verts);best=set()
  while rest:
    a=[rest.pop()];st=set(a)
    while a:
      for e in a.pop().link_edges:
        for w in e.verts:
          if w in rest:rest.discard(w);st.add(w);a.append(w)
    best=max(best,st,key=len)
  bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in best],context='VERTS')
  for _ in range(6):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
  bm.to_mesh(o.data);bm.free();glatt(o,2);return o
def hose2(i,c):
  d=W[i];return .055<c.z<1.02 and su(d,*arm,'wrist','finger','metacarpal')<.1
def flicken(o,zentren):
  bm=bmesh.new();bm.from_mesh(o.data)
  for z,r in zentren:
    f=[f for f in bm.faces if (f.calc_center_median()-z).length<r]
    if f:
      n=bmesh.ops.dissolve_faces(bm,faces=f,use_verts=True)['region']
      for _ in range(2):n=bmesh.ops.poke(bm,faces=[q for q in n if len(q.verts)>4])['faces'] or n
  bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True);bm.to_mesh(o.data);bm.free()
def dicht(o,test):
  bm=bmesh.new();bm.from_mesh(o.data);L=sorted((sum(e.calc_length() for e in v.link_edges)/len(v.link_edges),tuple(v.co)) for v in bm.verts if test(v.co));bm.free();L=L[:8];return sum((Vector(c) for _,c in L),Vector())/len(L)
def saum(o,n=25):
  bm=bmesh.new();bm.from_mesh(o.data)
  for _ in range(n):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
  bm.to_mesh(o.data);bm.free()
Hose=teil('Hose',lambda i,c:hose_ok(i,c) or (kb(i) and .045<c.z<=.075 and su(W[i],'lowerleg','foot')>.5));glatt(Hose,5);saum(Hose,6);aufblasen(Hose,lambda c,v:.012+.013*max(0,min(1,(.75-c.z)/.4)));sub(Hose)
stoff(Hose,lambda c,v:1 if c.z>.985 else (.8 if c.z<.07 else 0),32,shrink=-.045,biege=.5);sub(Hose)
Hose.modifiers.new('k','COLLISION');Hose.collision.thickness_outer=.004
Jacke=teil('Jacke',jacke_ok);P=[(dicht(Jacke,lambda c,s=s:.04<c.x*s<.16 and 1.12<c.z<1.38 and c.y<-.05),.052) for s in(1,-1)]+[(dicht(Jacke,lambda c:abs(c.x)<.03 and .95<c.z<1.12 and c.y<-.05),.035)];print('Stellen',P)
flicken(Jacke,P);glatt(Jacke,16);saum(Jacke);aufblasen(Jacke,lambda c,v:.024);sub(Jacke)
hand=[A.matrix_world@A.pose.bones['wrist.'+s].head for A in D.objects if A.type=='ARMATURE' for s in 'LR']
bm=bmesh.new();bm.from_mesh(Jacke.data);rand={v.index for v in bm.verts if v.is_boundary};bm.free()
def pinj(c,v):
  if min((c-h).length for h in hand)<.055:return 1
  if c.z>1.475:return 1
  if v.index in rand and c.z<.95:return 1
  return 0
stoff(Jacke,pinj,34,shrink=-.05,biege=.6);sub(Jacke)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/mh/pilot2.blend')
if '-v' in sys.argv:
  def m(n,c,r=.8):
    q=D.materials.new(n);q.use_nodes=True;p=q.node_tree.nodes['Principled BSDF'];p.inputs[0].default_value=(*c,1);p.inputs['Roughness'].default_value=r;return q
  for o,q in((Koerper,m('haut',(.62,.38,.27),.5)),(Jacke,m('j',(.02,.20,.26))),(Hose,m('h',(.05,.055,.06)))):
    o.data.materials.clear();o.data.materials.append(q)
    for p in o.data.polygons:p.use_smooth=True;p.material_index=0
  H.hide_render=True;Haare.hide_render=True
  exec(open('/home/claude/mh/pilot.py').read().split('# Ansicht\n')[1].split("if __name__")[0])
  bild('/tmp/l/pi',[((0,-3.6,1.2),(0,0,.95)),((2.6,-2.3,1.3),(0,0,.95)),((-1.3,2.6,1.6),(0,0,1.05)),((.75,-1.35,1.55),(0,-.15,1.2))])
