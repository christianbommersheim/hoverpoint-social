# Pilot fertigstellen: Säume, Kragen, Kapuze, Reißverschluss, Schuhe, Kappe, Haare, Augen, Rucksack, Fernsteuerung, Materialien -> pilot.blend
import bpy,math,random,bmesh,sys
from mathutils import Vector,Matrix,noise,Euler
bpy.ops.wm.open_mainfile(filepath='/home/claude/mh/pilot2.blend')
C=bpy.context;S=C.scene;D=bpy.data;K=D.objects['Koerper'];J=D.objects['Jacke'];HO=D.objects['Hose'];A=[o for o in D.objects if o.type=='ARMATURE'][0];R=random.Random(3)
RC=Vector((0,-.36,1.12));hz={s:(A.matrix_world@A.pose.bones['wrist.'+s].head).copy() for s in 'LR'};ell={s:(A.matrix_world@A.pose.bones['lowerarm02.'+s].head).copy() for s in 'LR'}
# ---------- Material
def mat(n,c,ro=.6,me=0,coat=0,sc=0,am=.2,bump=0,bs=200,sss=0,em=0):
  m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];l=t.links.new;c=tuple(((int(c[k:k+2],16)/255+.055)/1.055)**2.4 for k in(1,3,5));p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=ro;p.inputs['Metallic'].default_value=me;p.inputs['Coat Weight'].default_value=coat
  tc=t.nodes.new('ShaderNodeTexCoord')
  if sc:
    n_=t.nodes.new('ShaderNodeTexNoise');n_.inputs['Scale'].default_value=sc;n_.inputs['Detail'].default_value=7;l(tc.outputs['Object'],n_.inputs['Vector']);r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.7;r.color_ramp.elements[0].color=(*[x*(1-am) for x in c],1);r.color_ramp.elements[1].color=(*[min(1,x*(1+am)) for x in c],1);l(n_.outputs[0],r.inputs[0]);l(r.outputs[0],p.inputs['Base Color'])
    q=t.nodes.new('ShaderNodeMapRange');q.inputs['To Min'].default_value=max(.02,ro-.1);q.inputs['To Max'].default_value=min(1,ro+.1);l(n_.outputs[0],q.inputs[0]);l(q.outputs[0],p.inputs['Roughness'])
  if bump:
    v=t.nodes.new('ShaderNodeTexNoise');v.inputs['Scale'].default_value=bs;v.inputs['Detail'].default_value=4;l(tc.outputs['Object'],v.inputs['Vector']);b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.0012;l(v.outputs[0],b.inputs['Height']);l(b.outputs[0],p.inputs['Normal'])
  if sss:p.inputs['Subsurface Weight'].default_value=sss;p.inputs['Subsurface Radius'].default_value=(.012,.004,.002);p.inputs['Subsurface Scale'].default_value=1
  if em:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=em
  return m
Mt=dict(haut=mat('p_haut','#C08B6C',.48,sc=38,am=.10,bump=.25,bs=900,sss=.22),jacke=mat('p_jacke','#1B6E80',.72,sc=4,am=.14,bump=.35,bs=1500),jd=mat('p_jd','#10404B',.75,sc=6,am=.12,bump=.35,bs=1500),hose=mat('p_hose','#3A3B38',.85,sc=9,am=.18,bump=.5,bs=1100),schuh=mat('p_schuh','#3B2F27',.6,sc=22,am=.25,bump=.4,bs=300),sohle=mat('p_sohle','#1A1817',.8,sc=30,am=.2,bump=.4,bs=120),kappe=mat('p_kappe','#23282B',.85,sc=9,am=.12,bump=.4,bs=1300),haar=mat('p_haar','#33231A',.5,sc=300,am=.4),ruck=mat('p_ruck','#2B3136',.8,sc=7,am=.15,bump=.45,bs=1000),gurt=mat('p_gurt','#16191B',.75,bump=.4,bs=900),zip2=mat('p_zip2','#4A5257',.8),zip=mat('p_zip','#8E9698',.35,me=.9),fb=mat('p_fb','#23272A',.42,sc=40,am=.12,bump=.12,bs=2200),fbd=mat('p_fbd','#0B0C0D',.3,sc=30,am=.2),metall=mat('p_metall','#A8ADB0',.28,me=1))
def smooth(o):
  for p in o.data.polygons:p.use_smooth=True
def setm(o,m):o.data.materials.clear();o.data.materials.append(Mt[m]);[setattr(p,'material_index',0) for p in o.data.polygons];smooth(o);return o
def neu(n,vs,fs,m):me=D.meshes.new(n);me.from_pydata(vs,[],fs);o=D.objects.new(n,me);S.collection.objects.link(o);return setm(o,m)
def mod(o,typ,**k):
  m=o.modifiers.new(typ,typ)
  for a,b in k.items():setattr(m,a,b)
  return m
def schnitt(o,p,n,nur=None):
  bm=bmesh.new();bm.from_mesh(o.data);g=[x for x in list(bm.verts)+list(bm.edges)+list(bm.faces) if nur is None or nur(x)]
  bmesh.ops.bisect_plane(bm,geom=g,plane_co=p,plane_no=n,clear_outer=True);bm.to_mesh(o.data);bm.free()
mitte=lambda x:x.co if isinstance(x,bmesh.types.BMVert) else sum((v.co for v in x.verts),Vector())/len(x.verts)
schnitt(J,Vector((0,0,.895)),Vector((0,0,-1)));schnitt(J,Vector((0,-.02,1.482)),Vector((0,-.35,1)),lambda x:abs(mitte(x).x)<.13)
for s in 'LR':
  d=(hz[s]-ell[s]).normalized();schnitt(J,hz[s]-d*.012,d,lambda x,s=s:(mitte(x)-hz[s]).length<.14)
schnitt(HO,Vector((0,0,.062)),Vector((0,0,-1)))
bm=bmesh.new();bm.from_mesh(J.data)
for _ in range(26):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if v.co.y<-.04 and abs(v.co.x)<.16 and 1.17<v.co.z<1.40 and not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.to_mesh(J.data);bm.free()
for o,m in((J,'jacke'),(HO,'hose'),(K,'haut')):setm(o,m)
mod(J,'SOLIDIFY',thickness=.003,offset=-1);mod(HO,'SOLIDIFY',thickness=.003,offset=-1);mod(K,'SUBSURF',levels=1,render_levels=2)
def ring(o,test):
  bm=bmesh.new();bm.from_mesh(o.data);e=[tuple(v.co) for v in bm.verts if v.is_boundary and test(v.co)];bm.free();c=sum((Vector(x) for x in e),Vector())/len(e);return c,[Vector(x) for x in e]
def band(n,o,test,achse,h,dicke,m,rillen=0,aus=0):
  # Bündchen: folgt dem Rand, sortiert um die Achse
  c,P=ring(o,test);a=achse.normalized();u=a.orthogonal().normalized();w=a.cross(u);N=96;rad=[0]*N;cnt=[0]*N;hh=[0]*N
  for p in P:
    q=p-c;k=int((math.atan2(q.dot(w),q.dot(u))%(2*math.pi))/(2*math.pi)*N)%N;rad[k]+=math.hypot(q.dot(u),q.dot(w));hh[k]+=q.dot(a);cnt[k]+=1
  g=[k for k in range(N) if cnt[k]]
  def iv(v,k):
    i=k
    while not cnt[i%N]:i-=1
    j=k
    while not cnt[j%N]:j+=1
    x=v[i%N]/cnt[i%N];y=v[j%N]/cnt[j%N];return x if i==j else x+(y-x)*(k-i)/(j-i)
  ra=[iv(rad,k) for k in range(N)];ho=[iv(hh,k) for k in range(N)]
  for _ in range(8):ra=[(ra[k-1]+2*ra[k]+ra[(k+1)%N])/4 for k in range(N)];ho=[(ho[k-1]+2*ho[k]+ho[(k+1)%N])/4 for k in range(N)]
  vs=[];fs=[];L=7
  for j in range(L+1):
    f=j/L
    for k in range(N):t=k/N*2*math.pi;rr=ra[k]+(.011*(1-f)**2 if n=='Kragen' else 0)+aus*f+dicke*math.sin(math.pi*f)+(.0012*(k%2) if rillen else 0);vs.append(c+(u*math.cos(t)+w*math.sin(t))*rr+a*(ho[k]-(.022 if n=='Kragen' else .006)+h*f))
  for j in range(L):
    for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
  o=neu(n,vs,fs,m);mod(o,'SOLIDIFY',thickness=.004,offset=0);mod(o,'SUBSURF',levels=1,render_levels=1);return o
band('Saum',J,lambda c:c.z<.93,Vector((0,0,-1)),.045,.006,'jd',1,-.008)
band('Kragen',J,lambda c:c.z>1.42 and abs(c.x)<.14,Vector((0,-.28,1)),.072,.004,'jacke',0,-.034)
for s in 'LR':band('Bund'+s,J,lambda c,s=s:(c-hz[s]).length<.12,(hz[s]-ell[s]),.028,.003,'jd',1,-.004)
for x in(1,-1):band(f'Beinb{x}',HO,lambda c,x=x:c.z<.085 and c.x*x>0,Vector((0,0,-1)),.018,.003,'hose',0,0)
# Kapuze liegt im Nacken
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=28,location=(0,.105,1.455));o=C.object;o.name='Kapuze'
for v in o.data.vertices:
  c=v.co;f=1-.35*max(0,-c.y);c.x*=.135*(1-.25*max(0,-c.z));c.y*=.062;c.z*=.070*(1-.3*abs(c.x/.135));c.z+=-.9*c.x*c.x+.010*noise.noise(Vector((c.x*30,c.y*20,c.z*40)));c.y+=-.9*abs(c.x)**1.5
setm(o,'jacke');mod(o,'SUBSURF',levels=1,render_levels=1)
# Reißverschluss: folgt der Jacke vorn in der Mitte
from mathutils.bvhtree import BVHTree
C.view_layer.update();dg=C.evaluated_depsgraph_get();bv=BVHTree.FromObject(J,dg)
def vorn(x,z,y0=-1,ry=1):
  h=bv.ray_cast(Vector((x,y0,z)),Vector((0,ry,0)));return h[0]
def streifen(n,xs,z0,z1,m,ab=.002,N=60):
  vs=[];fs=[];mm=len(xs)
  for j in range(N+1):
    z=z0+(z1-z0)*j/N
    for x in xs:p=vorn(x,z) or Vector((x,-.12,z));vs.append(p+Vector((0,-ab*(1 if x in xs[1:-1] else .2),0)))
  for j in range(N):
    for k in range(mm-1):fs.append((j*mm+k,j*mm+k+1,(j+1)*mm+k+1,(j+1)*mm+k))
  return neu(n,vs,fs,m)
streifen('Leiste',(-.014,-.011,0,.011,.014),.875,1.475,'jd',.0025);streifen('Zip',(-.0035,-.002,.002,.0035),.875,1.475,'zip',.0045,240)
KR=D.objects['Kragen'];C.view_layer.update();bkr=BVHTree.FromObject(KR,C.evaluated_depsgraph_get())
t=Mt['jacke'].node_tree;p=t.nodes['Principled BSDF'];tc_=[n for n in t.nodes if n.type=='TEX_COORD'][0];sx=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(tc_.outputs['Object'],sx.inputs[0])
def ma(op,a,b=None,c=None):
  n=t.nodes.new('ShaderNodeMath');n.operation=op
  for i_,v in enumerate((a,b,c)):
    if v is None:continue
    if isinstance(v,(int,float)):n.inputs[i_].default_value=v
    else:t.links.new(v,n.inputs[i_])
  return n.outputs[0]
ho_=ma('ADD',sx.outputs[2],ma('MULTIPLY',ma('ABSOLUTE',sx.outputs[0]),-.30));gr=1.335
pas=ma('GREATER_THAN',ho_,gr);li_=ma('MAXIMUM',ma('LESS_THAN',ma('ABSOLUTE',ma('SUBTRACT',ho_,gr)),.0011),ma('MULTIPLY',ma('LESS_THAN',ma('ABSOLUTE',ma('SUBTRACT',ho_,gr+.007)),.0006),.6))
vo=p.inputs['Base Color'].links[0].from_socket
for f_,c_ in((pas,(.0075,.055,.075,1)),(li_,(.003,.015,.02,1))):
  mi=t.nodes.new('ShaderNodeMix');mi.data_type='RGBA';t.links.new(f_,mi.inputs['Factor']);t.links.new(vo,mi.inputs[6]);mi.inputs[7].default_value=c_;vo=mi.outputs[2]
t.links.new(vo,p.inputs['Base Color'])
ob=[v.co.copy() for v in list(KR.data.vertices)[-96:]]
cu=D.curves.new('kk','CURVE');cu.dimensions='3D';cu.bevel_depth=.0034;sp=cu.splines.new('POLY');sp.points.add(95);sp.use_cyclic_u=True;[setattr(sp.points[i],'co',(*q,1)) for i,q in enumerate(ob)];o=D.objects.new('KragenKante',cu);S.collection.objects.link(o);cu.materials.append(Mt['jd'])
def leiste(n,P0,P1,br,m,ab,bv_=None,N=50):
  # Streifen entlang einer Linie auf der Jacke (Strahl von vorn)
  vs=[];fs=[];d=(P1-P0).normalized();q=Vector((d.z,0,-d.x))
  for j in range(N+1):
    for w in(-br,-br*.5,br*.5,br):
      c=P0+(P1-P0)*j/N+q*w;h=(bv_ or bv).ray_cast(Vector((c.x,-1,c.z)),Vector((0,1,0)))[0];vs.append((h if h else Vector((c.x,-.15,c.z)))+Vector((0,-ab*(1 if abs(w)<br else .15),0)))
  for j in range(N):
    for k in range(3):fs.append((4*j+k,4*j+k+1,4*j+k+5,4*j+k+4))
  return neu(n,vs,fs,m)
for x in(1,-1):
  a_,b_=Vector((x*.145,0,1.075)),Vector((x*.095,0,.935));leiste('TaL',a_,b_,.0085,'jd',.0035);leiste('TaZ',a_,b_,.0022,'zip',.0055);leiste('TaG',b_,b_+Vector((x*-.002,0,-.020)),.0022,'gurt',.0065,N=6)
leiste('BrL',Vector((.052,0,1.300)),Vector((.088,0,1.300)),.0075,'jd',.0035,N=20);leiste('BrZ',Vector((.050,0,1.300)),Vector((.090,0,1.300)),.0020,'zip',.0052,N=20)
zt=max(q.z for q in ob if q.y<-.05 and abs(q.x)<.012) if any(q.y<-.05 and abs(q.x)<.012 for q in ob) else 1.50
leiste('KrL',Vector((0,0,1.455)),Vector((0,0,zt-.003)),.013,'jd',.003,bkr,20);leiste('KrZ',Vector((0,0,1.450)),Vector((0,0,zt-.004)),.0032,'zip',.0055,bkr,20)
# ---------- Schuhe
for x in(1,-1):
  bm=bmesh.new();bm.from_mesh(K.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>.115 or v.co.x*x<0],context='VERTS');bm.normal_update()
  for v in bm.verts:v.co+=v.normal*.011
  bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0);me=D.meshes.new('Schuh');bm.to_mesh(me);bm.free();o=D.objects.new('Schuh',me);S.collection.objects.link(o);C.view_layer.objects.active=o;mod(o,'REMESH',mode='VOXEL',voxel_size=.0065);bpy.ops.object.modifier_apply(modifier='REMESH')
  bm=bmesh.new();bm.from_mesh(o.data)
  for _ in range(14):bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
  bm.normal_update()
  for v in bm.verts:
    v.co+=v.normal*.006
    if v.co.z<.026:n_=Vector((v.normal.x,v.normal.y,0));v.co+=n_*.006;v.co.z=min(v.co.z,.024) if v.co.z>.008 else -.004
  bm.to_mesh(o.data);bm.free();setm(o,'schuh');o.data.materials.append(Mt['sohle'])
  for p in o.data.polygons:p.material_index=1 if p.center.z<.0235 else 0
  mod(o,'SUBSURF',levels=1,render_levels=1)
  # Schnürung
  bs=BVHTree.FromObject(o,C.evaluated_depsgraph_get());cx=sum(v.co.x for v in o.data.vertices)/len(o.data.vertices);ym=min(v.co.y for v in o.data.vertices)
  for k in range(6):
    y=ym+.095+k*.016;pts=[]
    for q in(-.022,-.011,0,.011,.022):
      h=bs.ray_cast(Vector((cx+q,y+(.010 if q*(1 if k%2 else -1)>0 else 0),.4)),Vector((0,0,-1)))[0]
      if h:pts.append(h+Vector((0,0,.0015)))
    if len(pts)>2:
      cu=D.curves.new('sn','CURVE');cu.dimensions='3D';cu.bevel_depth=.0019;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1);[setattr(sp.points[i],'co',(*p,1)) for i,p in enumerate(pts)];c_=D.objects.new('sn',cu);S.collection.objects.link(c_);cu.materials.append(Mt['gurt'])
# ---------- Kopf: Kappe, Haare, Augen
hd=A.pose.bones['head'];kopf=(A.matrix_world@hd.head);Q=(A.matrix_world@hd.matrix).to_3x3()
hv=[v.co.copy() for v in K.data.vertices if v.co.z>1.6];top=max(hv,key=lambda c:c.z);cz=Vector((0,sum(c.y for c in hv)/len(hv),sum(c.z for c in hv)/len(hv)))
nk=Vector((0,.20,-1)).normalized()  # Kappenebene: vorn höher
pk=Vector((0,-.10,top.z-.098))
bm=bmesh.new();bm.from_mesh(K.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<1.62],context='VERTS');bm.normal_update()
for v in bm.verts:v.co+=v.normal*.009
bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=1,use_grid_fill=True);bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=pk,plane_no=nk,clear_outer=True)
for _ in range(10):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
for v in bm.verts:
  h_=-(v.co-pk).dot(nk)
  if h_>0:v.co+=nk*(h_*.045*min(1,h_/.05));v.co.y-=.006*max(0,1-abs(h_-.05)/.05)*(1 if v.co.y<pk.y else 0)
me=D.meshes.new('Kappe');bm.to_mesh(me);bm.free();ka=D.objects.new('Kappe',me);S.collection.objects.link(ka);setm(ka,'kappe');mod(ka,'SOLIDIFY',thickness=.003,offset=1);mod(ka,'SUBSURF',levels=1,render_levels=1)
rnd=[v.co.copy() for v in me.vertices if abs((v.co-pk).dot(nk))<.002];vs=[];fs=[];N=28;fro=sorted([c for c in rnd if c.y<cz.y-.02],key=lambda c:c.x)
def rand_bei(x):
  a=min(fro,key=lambda c:abs(c.x-x)+ (0 if c.y<cz.y-.03 else 1));return a
xm=max(c.x for c in fro)*.90;B=[rand_bei((k/N*2-1)*xm).copy() for k in range(N+1)]
for k in range(N//2+1):y=(B[k].y+B[N-k].y)/2;z=(B[k].z+B[N-k].z)/2;B[k].y=B[N-k].y=y;B[k].z=B[N-k].z=z
for _ in range(40):
  C_=[b.copy() for b in B]
  for k in range(1,N):B[k]=(C_[k-1]+C_[k]*2+C_[k+1])/4
yv=B[N//2].y-.066
for j in range(9):
  f=j/8
  for k in range(N+1):
    q=k/N*2-1;x=q*xm;b=B[k];ye=min(b.y,yv+(B[0].y-yv)*(1-max(0,1-q*q)**.62));vs.append(Vector((x*(1+.03*f),b.y+.005+(ye-b.y-.005)*f,b.z+.004-.010*f*max(0,1-q*q)**.62-.034*f*q*q*max(0,1-q*q)**.35)))
for j in range(8):
  for k in range(N):fs.append((j*(N+1)+k,j*(N+1)+k+1,(j+1)*(N+1)+k+1,(j+1)*(N+1)+k))
o=neu('Schirm',vs,fs,'kappe');mod(o,'SOLIDIFY',thickness=.004,offset=0);mod(o,'SUBSURF',levels=1,render_levels=1)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.007,location=top+Vector((0,.012,.004)));setm(C.object,'kappe').scale=(1,1,.5)
C.view_layer.update();bk_=BVHTree.FromObject(ka,C.evaluated_depsgraph_get());kn=C.object;mi_=Vector((0,cz.y,pk.z+.02))
sp_=max((v.co for v in ka.data.vertices),key=lambda c:c.z).copy();kn.location=sp_+Vector((0,0,.0035))
def naht(P,r=.0009,m='gurt'):
  cu=D.curves.new('naht','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=1;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
  for i,p in enumerate(P):sp.points[i].co=(*p,1)
  o=D.objects.new('KN',cu);S.collection.objects.link(o);cu.materials.append(Mt[m]);return o
for g_ in(0,60,120,180,240,300):
  for ab_ in(-2.2,0,2.2):
    P=[]
    for k in range(26):
      e_=math.radians(88-88*k/25);a_=math.radians(g_-90+ (ab_ if e_<1.3 else 0));d_=Vector((math.cos(a_)*math.cos(e_),math.sin(a_)*math.cos(e_),math.sin(e_)));h=bk_.ray_cast(mi_+d_*.3,-d_)
      if h[0] and (h[0]-pk).dot(nk)<-.002:P.append(h[0]+d_*(.0002 if ab_ else .0006))
    if len(P)>3:naht(P,.0011 if ab_==0 else .0005,'gurt' if ab_==0 else 'zip2')
  a_=math.radians(g_-60);e_=math.radians(48);d_=Vector((math.cos(a_)*math.cos(e_),math.sin(a_)*math.cos(e_),math.sin(e_)));h=bk_.ray_cast(mi_+d_*.3,-d_)
  if h[0]:bpy.ops.mesh.primitive_torus_add(major_radius=.0036,minor_radius=.0010,major_segments=20,minor_segments=8,location=h[0]+d_*.0004,rotation=d_.to_track_quat('Z','Y').to_euler());setm(C.object,'gurt').name='KN'
vs=[];fs=[];ohr=max(c.x for c in hv);fl=[p for p in K.data.polygons if p.center.z>1.575];ge=[]
for p in fl:
  c=p.center;unter=(c-pk).dot(nk)
  if -.03<unter<.085 and c.y>cz.y-.012 and abs(c.x)<ohr-.012 and not(c.y<cz.y+.060 and unter>.020):ge.append((p,p.area))
from bisect import bisect
ku=[];t_=0
for p,a in ge:t_+=a;ku.append(t_)
for i in range(15000):
  p=ge[min(len(ge)-1,bisect(ku,R.random()*t_))][0];V=[K.data.vertices[q].co for q in p.vertices];a,b=R.random(),R.random()
  if a+b>1:a,b=1-a,1-b
  t0=R.choice([0,1]) if len(V)>3 else 0;c=V[0]+(V[1+t0]-V[0])*a+(V[2+t0]-V[0])*b;d=(p.normal*.45+Vector((R.gauss(0,.18),.12+R.gauss(0,.12),-1))).normalized();L=R.uniform(.010,.024);w=p.normal.cross(d).normalized()*.00028;k=len(vs);m_=c+d*L*.5+p.normal*.0022;e=c+d*L+p.normal*.0006;vs+=[c-w,c+w,m_+w,m_-w,e];fs+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
neu('Haar',vs,fs,'haar')
for s in 'lr':
  o=D.objects['Auge'+s];smooth(o);P=[v.co for v in o.data.vertices];c=sum(P,Vector())/len(P);f=(Q@Vector((0,0,1)));f=min(P,key=lambda q:q.y)
  m=D.materials.new('p_auge');m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.06;tc=t.nodes.new('ShaderNodeTexCoord');v=t.nodes.new('ShaderNodeVectorMath');v.operation='DISTANCE';v.inputs[1].default_value=f;t.links.new(tc.outputs['Object'],v.inputs[0]);r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.interpolation='LINEAR';E=r.color_ramp.elements;E[0].position=.12;E[0].color=(.004,.004,.004,1);E[1].position=.36;E[1].color=(.62,.58,.54,1)
  for a_,c_ in((.15,(.10,.055,.025,1)),(.29,(.06,.03,.014,1))):E.new(a_).color=c_
  mu=t.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=20;t.links.new(v.outputs['Value'],mu.inputs[0]);t.links.new(mu.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],p.inputs['Base Color']);o.data.materials.clear();o.data.materials.append(m)
# ---------- Haut: Röte, Bartschatten, Lippen, Brauen
kv=K.data.vertices;ez=sum(v.co.z for s_ in 'lr' for v in D.objects['Auge'+s_].data.vertices)/sum(len(D.objects['Auge'+s_].data.vertices) for s_ in 'lr');gz=[v.co for v in kv if ez-.06<v.co.z<ez-.022];nas=min(gz,key=lambda c:c.y);print('NASE',nas,'cz',cz)
at=K.data.attributes.new('ton','FLOAT_COLOR','POINT');K.data.update()
G=lambda c,p,rx,ry,rz:math.exp(-((c.x-p[0])/rx)**2-((c.y-p[1])/ry)**2-((c.z-p[2])/rz)**2)
nx,ny,nz=0,nas.y,nas.z
for i,v in enumerate(kv):
  c=v.co;a=0;b=0;l=0
  if c.z>1.55 and c.y<cz.y+.09:
    ax=Vector((abs(c.x),c.y,c.z))
    a=.9*G(ax,(.040,ny+.035,nz-.004),.020,.05,.018)+.8*G(ax,(0,ny,nz),.014,.02,.012)+.9*max(0,1-abs(abs(c.x)-ohr)/.012)*(1 if abs(c.z-nz)<.05 else 0)
    if c.z<nz-.006:
      g=min(1,(nz-.006-c.z)/.012);b=g*(1 if c.y<cz.y+.03 else max(0,1-(c.y-cz.y-.03)/.02));b*=1-.75*G(ax,(.043,ny+.045,nz-.018),.016,.04,.018)
      if c.z<nz-.105:b*=max(0,1-(nz-.105-c.z)/.02)
    l=G(ax,(0,ny+.018,nz-.034),.021,.025,.0085)
  elif c.z<1.3:a=.35+.25*noise.noise(c*60)
  at.data[i].color=(min(1,a),min(1,b),min(1,l),1)
t=Mt['haut'].node_tree;p=t.nodes['Principled BSDF'];vo=p.inputs['Base Color'].links[0].from_socket;al=t.nodes.new('ShaderNodeAttribute');al.attribute_name='ton';se=t.nodes.new('ShaderNodeSeparateColor');t.links.new(al.outputs['Color'],se.inputs[0])
fn=t.nodes.new('ShaderNodeTexNoise');fn.inputs['Scale'].default_value=1500;t.links.new([n for n in t.nodes if n.type=='TEX_COORD'][0].outputs['Object'],fn.inputs['Vector']);fr=t.nodes.new('ShaderNodeMapRange');fr.inputs['From Min'].default_value=.42;fr.inputs['From Max'].default_value=.62;t.links.new(fn.outputs[0],fr.inputs[0])
for ka_,c_,f_ in((0,(.50,.17,.115,1),.42),(1,(.115,.085,.07,1),.52),(2,(.42,.13,.11,1),.60)):
  mi=t.nodes.new('ShaderNodeMix');mi.data_type='RGBA';mu=t.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=f_;t.links.new(se.outputs[ka_],mu.inputs[0]);q=mu.outputs[0]
  if ka_==1:
    m2=t.nodes.new('ShaderNodeMath');m2.operation='MULTIPLY';m3=t.nodes.new('ShaderNodeMapRange');m3.inputs['To Min'].default_value=.55;t.links.new(fr.outputs[0],m3.inputs[0]);t.links.new(q,m2.inputs[0]);t.links.new(m3.outputs[0],m2.inputs[1]);q=m2.outputs[0]
  t.links.new(q,mi.inputs['Factor']);t.links.new(vo,mi.inputs[6]);mi.inputs[7].default_value=c_;vo=mi.outputs[2]
t.links.new(vo,p.inputs['Base Color'])
bk=BVHTree.FromObject(K,C.evaluated_depsgraph_get());ez=sum(v.co.z for s_ in 'lr' for v in D.objects['Auge'+s_].data.vertices)/sum(len(D.objects['Auge'+s_].data.vertices) for s_ in 'lr')
vs=[];fs=[]
for x in(1,-1):
  for _ in range(520):
    q=R.random();px=x*(.013+.040*q);pz=ez+.0125+.0065*math.sin(q*2.3)-.004*q+R.gauss(0,.0021)*(1-.6*q);h=bk.ray_cast(Vector((px,-.5,pz)),Vector((0,1,0)))
    if not h[0]:continue
    d=(Vector((x*(.35+.8*q),0,.75-1.1*q))-h[1]*0).normalized();d=(d-h[1]*d.dot(h[1])+h[1]*.22).normalized();w=h[1].cross(d).normalized()*.00022;L=R.uniform(.004,.0075);k=len(vs);vs+=[h[0]-w,h[0]+w,h[0]+d*L];fs.append((k,k+1,k+2))
print('BRAUEN',len(fs),ez,vs[:2]);neu('Brauen',vs,fs,'haar')
# ---------- Rucksack
def kissen(n,c,sz,m,rund=.35,beule=.012):
  bpy.ops.mesh.primitive_cube_add(size=1,location=c);o=C.object;o.name=n;bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=14,use_grid_fill=True)
  for v in bm.verts:
    q=v.co*2;l=max(abs(q.x),abs(q.y),abs(q.z));e=(abs(q.x)**5+abs(q.y)**5+abs(q.z)**5)**.2;q*=l/e;w=noise.noise(Vector((q.x*2.1+sz[0]*50,q.y*2,q.z*2.6)))*beule+noise.noise(q*5+Vector((3,0,0)))*beule*.35;v.co=Vector((q.x*sz[0]/2,q.y*sz[1]/2,q.z*sz[2]/2))+q.normalized()*w
  bm.to_mesh(o.data);bm.free();o.scale=(1,1,1);setm(o,m);mod(o,'SUBSURF',levels=1,render_levels=1);return o
kissen('Ruck',(0,.215,1.225),(.295,.165,.455),'ruck');kissen('Tasche',(0,.312,1.135),(.235,.060,.225),'ruck',beule=.008)
def kurve(n,P,r,m,flach=None):
  cu=D.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=10;sp=cu.splines.new('NURBS');sp.points.add(len(P)-1);sp.use_endpoint_u=True;sp.order_u=4
  for i,p in enumerate(P):sp.points[i].co=(*p,1)
  if flach:cu.extrude=flach;cu.bevel_depth=r;cu.bevel_resolution=2
  else:cu.bevel_depth=r;cu.bevel_resolution=4
  o=D.objects.new(n,cu);S.collection.objects.link(o);cu.materials.append(Mt[m]);return o
for z,y in((1.175,.345),(1.26,.300)):kurve('rz',[(-.10,y-.006,z),(-.05,y,z+.003),(.05,y,z+.003),(.10,y-.006,z)],.0028,'zip')
kurve('griff',[(-.035,.20,1.445),(-.03,.20,1.485),(.03,.20,1.485),(.035,.20,1.445)],.005,'gurt')
for x in(1,-1):
  P=[Vector((x*.078,.205,1.435))];NN=[Vector((0,0,1))]
  def trag(h):
    if h[0]:P.append(h[0]+h[1]*.006);NN.append(h[1])
  P.append(Vector((x*.095,.165,1.475)));NN.append(Vector((0,.5,1)))
  for a_ in((.112,.10),(.124,.055),(.128,.01),(.126,-.035),(.120,-.07)):
    for q in range(12):
      h=bv.ray_cast(Vector((x*(a_[0]+q*.004),a_[1],1.8)),Vector((0,0,-1)))
      if h[0] and h[0].z>1.38:trag(h if h[1].z>0 else (h[0],-h[1]));break
  for z,g in((1.36,40),(1.29,38),(1.22,41),(1.165,48),(1.125,62),(1.10,82),(1.085,104),(1.075,122)):
    d_=Vector((x*math.sin(math.radians(g)),-math.cos(math.radians(g)),0));h=bv.ray_cast(Vector((0,.0,z)),d_);n1=h[1]
    if h[0]:trag((h[0],n1 if n1.dot(d_)>0 else -n1))
  P.append(Vector((x*.135,.150,1.06)));NN.append(Vector((x,0,0)))
  print('GURT',[tuple(round(q,3) for q in p) for p in P])
  vs=[];fs=[]
  # flacher Gurt aus Punkten + Normalen
  import itertools
  Z=[]
  for i in range(len(P)-1):
    for q in range(6):
      a,b,c_,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)];u=q/6;Z.append(.5*((2*b)+(c_-a)*u+(2*a-5*b+4*c_-d)*u*u+(3*b-a-3*c_+d)*u**3))
  for i,p in enumerate(Z):
    t=(Z[min(len(Z)-1,i+1)]-Z[max(0,i-1)]).normalized();fi=min(len(P)-1.001,i/6);k0=int(fi);n_=NN[k0].lerp(NN[k0+1],fi-k0).normalized();w=t.cross(n_).normalized()*(.012+.014*max(0,min(1,(len(Z)*.68-i)/8)));h=n_*.005;vs+=[p-w,p-w*.8+h,p+w*.8+h,p+w]
  for i in range(len(Z)-1):
    for k in range(3):fs.append((4*i+k,4*i+k+1,4*i+k+5,4*i+k+4))
  o=neu('Gurt',vs,fs,'gurt');mod(o,'SOLIDIFY',thickness=.003,offset=1);mod(o,'SUBSURF',levels=1,render_levels=1)
# ---------- Fernsteuerung mit Bildschirm
fb=D.objects.new('Fernsteuerung',None);S.collection.objects.link(fb);fb.location=RC;fb.rotation_euler=(.50,0,math.pi)
def an(o,l=None,r=None):
  o.parent=fb
  if l is not None:o.location=l
  if r is not None:o.rotation_euler=r
  return o
def rbox(n,l,sz,m,b,r=(0,0,0),seg=4):
  bpy.ops.mesh.primitive_cube_add(size=1);o=C.object;o.name=n;o.data.transform(Matrix.Diagonal((*sz,1)));mod(o,'BEVEL',width=b,segments=seg,limit_method='NONE');setm(o,m);an(o,l,r);return o
def zyl(n,l,r,h,m,rot=(0,0,0),b=.0008,seg=40):
  bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=seg);o=C.object;o.name=n;mod(o,'BEVEL',width=b,segments=2);setm(o,m);an(o,l,rot);return o
rbox('fk',(0,0,0),(.186,.112,.026),'fb',.0125);rbox('fgl',(-.071,-.030,-.017),(.036,.058,.026),'fb',.012);rbox('fgr',(.071,-.030,-.017),(.036,.058,.026),'fb',.012)
rbox('fr',(0,.004,.0135),(.127,.080,.003),'fbd',.0014)
bpy.ops.mesh.primitive_plane_add(size=1);sc=C.object;sc.name='Bildschirm';sc.data.transform(Matrix.Diagonal((.120,.0675,1,1)));an(sc,(0,.004,.0153))
for x in(1,-1):
  zyl('kn',(x*.0765,.012,.0140),.0125,.003,'fbd');zyl('ks',(x*.0765,.012,.021),.0022,.016,'metall');zyl('kk',(x*.0765,.012,.029),.0068,.005,'fb',b=.0016)
  for k in range(16):pass
  zyl('rad',(x*.074,.057,.004),.010,.009,'fbd',(0,math.pi/2,0));rbox('ant',(x*.045,.073,.004),(.058,.030,.007),'fb',.003,(-.35,0,0))
  zyl('kt',(x*.0765,-.018,.0137),.0045,.002,'fbd');zyl('kt',(x*.0765,-.034,.0137),.0035,.002,'metall')
for k in range(4):bpy.ops.mesh.primitive_uv_sphere_add(radius=.0011,segments=10,ring_count=6);o=C.object;setm(o,'zip');an(o,(-.012+k*.008,-.045,.0132))
m=D.materials.new('p_screen');m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.004,.004,.005,1);p.inputs['Roughness'].default_value=.08;p.inputs['Emission Strength'].default_value=1.6;im=t.nodes.new('ShaderNodeTexImage');im.name='BILD';t.links.new(im.outputs[0],p.inputs['Emission Color']);sc.data.materials.append(m)
# alles unter ein Leerobjekt, Hilfen entfernen
KP=Vector((0,-.045,1.60));WI=math.radians(-27);RK=Matrix.Rotation(WI,3,'X');stufe=lambda z:(lambda u:u*u*(3-2*u))(max(0,min(1,(z-1.525)/.095)))
def dreh_k(c,w):return c+((KP+RK@(c-KP))-c)*w
fbm=lambda:Matrix.Translation(RC)@(Matrix.Rotation(math.pi,4,'Z')@Matrix.Rotation(.50,4,'X'))
nv=(fbm().to_3x3()@Vector((0,0,1))).normalized();DA={}
for v in K.data.vertices:
  h_=-(v.co-pk).dot(nk)
  if h_>.004 and v.co.z>1.62:v.co+=(mi_-v.co)*min(.10,h_*1.6)
for o in [K]+[o for o in D.objects if o.name.split('.')[0] in('Kappe','Schirm','Augel','Auger')]:
  at_=o.data.attributes.new('ruhe','FLOAT_VECTOR','POINT')
  for i,v in enumerate(o.data.vertices):at_.data[i].vector=v.co
for m_ in D.materials:
  if m_.node_tree and m_.name.split('.')[0] in('p_haut','p_kappe','p_auge'):
    t_=m_.node_tree;an=t_.nodes.new('ShaderNodeAttribute');an.attribute_name='ruhe'
    for l_ in list(t_.links):
      if l_.from_node.type=='TEX_COORD':z_=l_.to_socket;t_.links.remove(l_);t_.links.new(an.outputs['Vector'],z_)
K.shape_key_add(name='Basis',from_mix=False);sk=K.shape_key_add(name='kopf',from_mix=False)
for i,v in enumerate(K.data.vertices):
  w=stufe(v.co.z+.9*max(0,-v.co.y-.07)) if abs(v.co.x)<.13 else 0
  if w:sk.data[i].co=dreh_k(v.co,w)
for s_,x in(('L',1),('R',-1)):
  bk=[A.matrix_world@A.pose.bones[f'finger1-{j}.{s_}'].head for j in(2,3)]+[A.matrix_world@A.pose.bones[f'finger1-3.{s_}'].tail];p0=A.matrix_world@A.pose.bones[f'finger1-2.{s_}'].head;RD=Matrix.Rotation(math.radians(9),3,nv);sd=K.shape_key_add(name='daumen'+s_,from_mix=False);sd.slider_min=-1
  for i,v in enumerate(K.data.vertices):
    w=0
    if (v.co-p0).length<.09:
      for j,(a_,b_) in enumerate(zip(bk,bk[1:])):
        d_=b_-a_;u_=(v.co-a_).dot(d_)/d_.length_squared;q=a_+d_*max(0,min(1.35 if j else 1,u_));dd=(v.co-q).length
        if dd<.0165:w=max(w,1 if j else max(0,min(1,.35+(v.co-a_).dot(d_)/d_.length/.018)))
    if w>0:sd.data[i].co=v.co+(RD@(v.co-p0)-(v.co-p0))*min(1,w)
  kn_=fbm()@Vector((-x*.0765,.012,.032));DA[s_]=fbm().to_3x3().inverted()@(RD@(kn_-p0)-(kn_-p0))
print('DAUMENWEG',{k:tuple(round(q*1000,1) for q in v) for k,v in DA.items()})
for o in list(D.objects):
  n=o.name.split('.')[0]
  if n in('Kappe','Schirm','Haar','Brauen','Augel','Auger') or (n in('Sphere','KN') and o.parent is None and o.type=='MESH'):
    M_=o.matrix_basis.copy();Mi=M_.inverted();o.shape_key_add(name='Basis',from_mix=False);k_=o.shape_key_add(name='kopf',from_mix=False)
    for i,v in enumerate(o.data.vertices):c=M_@v.co;k_.data[i].co=Mi@dreh_k(c,1)
  elif n in('KN','naht') and o.type=='CURVE':
    o.shape_key_add(name='Basis',from_mix=False);k_=o.shape_key_add(name='kopf',from_mix=False)
    for i,q in enumerate(o.data.splines[0].points):k_.data[i].co=dreh_k(Vector(q.co[:3]),1)
for s_,x in(('L',1),('R',-1)):
  e_=D.objects.new('KNUEPPEL_'+s_,None);S.collection.objects.link(e_);e_.parent=fb;e_.location=(-x*.0765,.012,.0145);ax=Vector((0,0,1)).cross(DA[s_]).normalized();e_['ax']=tuple(ax);e_['wi']=min(.35,DA[s_].length/.018)
  for o in D.objects:
    if o.name.split('.')[0] in('ks','kk') and o.parent==fb and o.location.x*(-x)>0:l=o.location-e_.location;o.parent=e_;o.location=l
for n in('Human','HaareH'):
  if n in D.objects:D.objects.remove(D.objects[n])
for o in list(D.objects):
  if o.type in('ARMATURE','LIGHT','CAMERA') or o.name.startswith(('ziel','pol')):D.objects.remove(o)
for o in D.objects:
  for mm in list(o.modifiers):
    if mm.type=='COLLISION':o.modifiers.remove(mm)
W=D.objects.new('PILOT',None);S.collection.objects.link(W)
for o in D.objects:
  if o.parent is None and o is not W:o.parent=W
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/mh/pilot.blend');print('FERTIG',len(D.objects))
if '-v' in sys.argv:
  from PIL import Image,ImageDraw
  i=Image.new('RGB',(960,540),(12,14,16));ImageDraw.Draw(i).rectangle((280,215,680,325),fill=(210,38,38));i.save('/tmp/l/scr.png');im.image=D.images.load('/tmp/l/scr.png')
  exec(open('/home/claude/mh/pilot.py').read().split('# Ansicht\n')[1].split("if __name__")[0])
  bild('/tmp/l/pi',[((.9,-3.2,1.5),(0,0,.92)),((-1.9,2.1,1.6),(0,0,.95)),((-.75,.75,1.75),(0,-.06,1.35)),((.42,-.78,1.52),(0,-.06,1.52))])
