# Lose Warnweste über der Jacke, eigener Schnitt, per Stoffsimulation -> anna2.blend
exec(open('/home/claude/mh/anna2_k.py').read().split("Hose=teil('Hose'")[0].replace('anna1.blend','anna15.blend').replace("Koerper=teil('Koerper',lambda i,c:kb(i));Haare=teil('HaareH',lambda i,c:'helper-hair' in W[i])","Koerper=D.objects['Koerper'];Haare=None").replace("Augen=[teil","Augen=[] and [teil").replace("k=Koerper.modifiers.new('k','COLLISION')","k=0"))
from mathutils.bvhtree import BVHTree
Jacke=D.objects['Jacke'];Hose=D.objects['Hose']
if 'Weste' in D.objects:D.objects.remove(D.objects['Weste'])
arme=[su(W[i],'upperarm','lowerarm','wrist','finger','metacarpal') for i in range(len(W))]
o=teil('Weste',lambda i,c:kb(i) and arme[i]<.50 and .78<c.z<1.60 and su(W[i],'neck03','head')<.3)
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(o.data);bm.free()
U=o.copy();U.data=o.data.copy();S.collection.objects.link(U);U.name='KJ';glatt(U,14);aufblasen(U,lambda c,v:.030);C.view_layer.objects.active=U
m=U.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.011;bpy.ops.object.modifier_apply(modifier='r');glatt(U,4)
glatt(o,45);aufblasen(o,lambda c,v:.050-.022*max(0,min(1,(c.z-1.30)/.12)));C.view_layer.objects.active=o
m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.0125;bpy.ops.object.modifier_apply(modifier='r');glatt(o,6)
# aus der Jacke herausschieben
C.view_layer.update();bj=BVHTree.FromObject(U,C.evaluated_depsgraph_get())
bm=bmesh.new();bm.from_mesh(o.data)
for _ in range(14):
  bm.normal_update()
  for v in bm.verts:
    h,n,_i,d=bj.find_nearest(v.co)
    if h and (v.co-h).dot(n)<.010:v.co=h+n*.0105
  bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
for _ in range(6):
  for v in bm.verts:
    if v.co.z>1.36:
      h,n,_i,d=bj.find_nearest(v.co);g=min(1,(v.co.z-1.36)/.07);v.co=v.co.lerp(h+n*.0085,g*.8)
  bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if v.co.z>1.34],factor=.4,use_axis_x=True,use_axis_y=True,use_axis_z=True)
# Schnittkanten: Saum, Armloch, V-Ausschnitt
def iso(bm,fn,weg=True,name=None):
  f={v:fn(v.co) for v in bm.verts};neu=[]
  for e in list(bm.edges):
    a,b=e.verts;fa,fb=f[a],f[b]
    if fa*fb<0:
      t=fa/(fa-fb);t=max(.06,min(.94,t));_,n=bmesh.utils.edge_split(e,a,t);f[n]=0;neu.append(n)
  bmesh.ops.connect_verts(bm,verts=neu)
  if weg:bmesh.ops.delete(bm,geom=[q for q in bm.faces if sum(f[v] for v in q.verts)<0],context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
  return f
schu=[(A.matrix_world@A.pose.bones['upperarm01.'+s].head).copy() for A in D.objects if A.type=='ARMATURE' for s in 'LR']
iso(bm,lambda c:c.z-(.865+.006*math.sin(c.x*9)))
def armloch(c):
  s=schu[0] if c.x>0 else schu[1];x=abs(c.x);g=.166+.030*max(0,min(1,(c.z-1.33)/.12))-.004   # oben breiter über die Schulter
  if c.z<1.20:return .5
  u=max(0,min(1,(c.z-1.20)/.05));return (g+(1-u)**2*.10)-x
iso(bm,armloch)
def hals(c):
  if c.y<-.02:z0=1.300;b=.012+.085*max(0,min(1,(c.z-z0)/.17))**.9;return abs(c.x)-b if c.z>z0 else 1
  return max(abs(c.x)-.084,(1.478-c.z))
iso(bm,hals)
rest=set(bm.verts);best=set()
while rest:
  a=[rest.pop()];st=set(a)
  while a:
    for e in a.pop().link_edges:
      for w_ in e.verts:
        if w_ in rest:rest.discard(w_);st.add(w_);a.append(w_)
  best=max(best,st,key=len)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in best],context='VERTS')
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0012)
for k_ in 'xyz':bm.verts.layers.float.new('r'+k_)
L=[bm.verts.layers.float['r'+k_] for k_ in 'xyz']
for v in bm.verts:
  for j in range(3):v[L[j]]=v.co[j]
# vorn offen: Reißverschluss nur unten geschlossen; Schnitt in der Mitte bleibt als Naht
bm.to_mesh(o.data);bm.free();print('WESTE',len(o.data.vertices),flush=True)
# Ärmel stoßen nicht an die Weste: Kollisionskörper ohne Unterarme
kj=U;kj.modifiers.new('k','COLLISION');kj.collision.thickness_outer=.003;kj.collision.cloth_friction=20;Jacke.modifiers.clear();Koerper.modifiers.clear()
def pinw(c,v):return 1 if c.z>1.435 else 0
stoff(o,pinw,44,shrink=-.018,biege=1.1,masse=.30,q=7,ab=.0045)
D.objects.remove(kj)
# Jacke unter der Weste entfernen, damit nichts durchsticht
C.view_layer.update();bw=BVHTree.FromObject(o,C.evaluated_depsgraph_get());bm=bmesh.new();bm.from_mesh(Jacke.data);bm.normal_update();weg=[]
for v in bm.verts:
  if arme[kd.find(v.co)[1]]>.30 or v.co.z>1.42:continue
  h,n,_i,d=bw.find_nearest(v.co)
  if d<.06 and (v.co.z<1.24 or abs(v.co.x)>.02) and all(bw.ray_cast(v.co-v.normal*.01+Vector((dx,0,dz)),v.normal,.09)[0] for dx in(-.028,0,.028) for dz in(-.028,0,.028)):weg.append(v)
print('Jacke weg',len(weg));bmesh.ops.delete(bm,geom=weg,context='VERTS');bm.to_mesh(Jacke.data);bm.free()
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/mh/anna2.blend')
def m(n,c,r=.8):
  q=D.materials.new(n);q.use_nodes=True;p=q.node_tree.nodes['Principled BSDF'];p.inputs[0].default_value=(*c,1);p.inputs['Roughness'].default_value=r;return q
for ob,q in((Koerper,m('haut',(.62,.38,.27),.5)),(Jacke,m('j',(.10,.14,.07))),(Hose,m('h',(.05,.055,.08))),(o,m('w',(.9,.2,.03)))):
  ob.data.materials.clear();ob.data.materials.append(q)
  for p in ob.data.polygons:p.use_smooth=True;p.material_index=0
H.hide_render=True
D.objects['HaareH'].hide_render=True
exec(open('/home/claude/mh/pilot.py').read().split('# Ansicht\n')[1].split("if __name__")[0])
bild('/tmp/l/pi',[((.62,-2.15,1.42),(0,-.05,1.2)),((-1.6,-1.6,1.4),(0,0,1.15)),((1.6,1.6,1.6),(0,0,1.15)),((.0,-2.4,1.3),(0,0,1.15))])
from PIL import Image
c=Image.new('RGB',(1920,720));[c.paste(Image.open(f'/tmp/l/pi{i}.png').convert('RGB'),(i*480,0)) for i in range(4)];c.save('/tmp/l/pi.jpg')
