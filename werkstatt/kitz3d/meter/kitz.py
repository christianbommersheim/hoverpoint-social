# Rehkitz, liegend, in Metern; Fell aus einzelnen Haaren -> kitz.blend
import bpy,math,random,bmesh,sys
import numpy as np
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
from mathutils import noise
bpy.ops.wm.read_factory_settings(use_empty=True)
D=bpy.data;S=bpy.context.scene;C=bpy.context;R=random.Random(3);rg=np.random.default_rng(4)
def mat(n,c,ro=.6,coat=0,sss=0):
  m=D.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];c=tuple(((int(c[k:k+2],16)/255+.055)/1.055)**2.4 for k in(1,3,5));p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=ro;p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.05
  if sss:p.inputs['Subsurface Weight'].default_value=sss;p.inputs['Subsurface Radius'].default_value=(.01,.004,.002);p.inputs['Subsurface Scale'].default_value=1
  return m
M=dict(haut=mat('k_haut','#6B4329',.8),nase=mat('k_nase','#171312',.5,.18),auge=mat('k_auge','#0A0605',.05,1),lid=mat('k_lid','#1A100B',.55),ohr=mat('k_ohr','#A88B78',.7,0,.3),huf=mat('k_huf','#1C1613',.45))
W=D.objects.new('KITZ',None);S.collection.objects.link(W)
def obj(n,me,m,p=W):
  o=D.objects.new(n,me);S.collection.objects.link(o);o.parent=p
  if m:me.materials.append(M[m])
  for q in me.polygons:q.use_smooth=True
  return o
def blob(n,teile,vox,glatt=8,m='haut'):
  bm=bmesh.new()
  for (c,r,e) in teile:
    t=bmesh.new();bmesh.ops.create_icosphere(t,subdivisions=4,radius=1);t.transform(Matrix.Translation(c)@Euler(e).to_matrix().to_4x4()@Matrix.Diagonal((*r,1)));me=D.meshes.new('q');t.to_mesh(me);t.free();bm.from_mesh(me)
  me=D.meshes.new(n);bm.to_mesh(me);bm.free();o=obj(n,me,m);C.view_layer.objects.active=o
  r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vox;bpy.ops.object.modifier_apply(modifier='r');s=o.modifiers.new('s','SMOOTH');s.iterations=glatt;s.factor=.6;bpy.ops.object.modifier_apply(modifier='s')
  for q in o.data.polygons:q.use_smooth=True
  return o
z0=(0,0,0)
def kapsel(a,b,r0,r1,n=9):a,b=Vector(a),Vector(b);return [(a.lerp(b,i/(n-1)),(r0+(r1-r0)*i/(n-1),)*3,z0) for i in range(n)]
HK=Vector((.142,-.066,.218));VOR=Vector((.40,-.88,-.16)).normalized();HO=(Vector((0,0,1))-VOR*VOR.z).normalized();SE=HO.cross(VOR)
KM=Matrix((VOR,SE,HO)).transposed();kw=lambda p:HK+KM@Vector(p);kr=KM.to_euler()
rumpf=[((-.112,.018,.083),(.088,.074,.079),(0,.1,0)),((-.035,.004,.080),(.105,.070,.073),z0),((.050,-.004,.084),(.076,.060,.070),z0),
 ((-.103,-.052,.058),(.070,.032,.052),(0,.25,.1)),((-.085,.074,.050),(.066,.028,.045),(0,.2,-.1)),((.066,-.045,.056),(.044,.026,.045),(0,-.4,0)),((.105,-.004,.075),(.040,.042,.045),z0)]
rumpf+=kapsel((-.155,-.070,.028),(-.030,-.094,.017),.019,.0105)+kapsel((-.030,-.094,.017),(.022,-.098,.013),.0105,.0085,6)
rumpf+=kapsel((.082,-.058,.034),(.146,-.070,.024),.018,.0125)+kapsel((.146,-.072,.022),(.062,-.101,.013),.0120,.0082)
rumpf+=kapsel((.080,-.004,.108),(.128,-.030,.172),.044,.030)+kapsel((.128,-.030,.172),tuple(kw((-.022,0,-.012))),.030,.027,6)
rumpf+=kapsel((-.190,.030,.085),(-.212,.022,.066),.014,.008,5)
RU=blob('rumpf',rumpf,.0036,10)
kopf=[((-.006,0,.003),(.040,.0320,.0325),z0),((.014,0,.010),(.032,.0265,.0245),(0,.25,0)),((-.026,0,-.006),(.028,.027,.028),z0)]
for i in range(12):
  u=i/11;kopf.append(((.022+.061*u,0,.0055-.0185*u-.004*math.sin(math.pi*u)),(.016,.0225*(1-u)**1.15+.0112*u+.001,.0235*(1-u)**1.1+.0118*u),(0,.28,0)))
kopf+=kapsel((.014,0,-.0135),(.074,0,-.0235),.0165,.0072,9)+[((.079,y*.0062,-.0165),(.0100,.0062,.0062),z0) for y in(-1,1)]
for y in(-1,1):kopf+=[((.012,y*.0165,-.010),(.022,.0145,.017),z0),((.024,y*.0215,.0155),(.0145,.0085,.0075),(0,.25,0)),((.0845,y*.0052,-.0095),(.0070,.0058,.0068),z0)]
KO=blob('kopf',[(kw(c),r,tuple((KM@Euler(e).to_matrix()).to_euler())) for c,r,e in kopf],.0019,7)
# Augen mit Lidern
def kugel(n,p,r,m,sc=(1,1,1),seg=40):
  bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=r);me=D.meshes.new(n);bm.transform(Matrix.Diagonal((*sc,1)));bm.to_mesh(me);bm.free();o=obj(n,me,m);o.location=kw(p);o.rotation_euler=kr;return o
AUG=[]
for y in(-1,1):
  p=Vector((.0265,y*.0222,.0035));kugel('auge',p,.0098,'auge',(1.06,.86,1));AUG.append(kw(p));n=(KM@Vector((.35,y,.12))).normalized()
  bm=bmesh.new();N=36;ra=.0096
  for i in range(N):
    a=6.2832*i/N
    for j in range(8):
      b=6.2832*j/8;q=Vector((math.cos(a)*(ra+.0008*math.cos(b))*1.13,math.sin(a)*(ra+.0008*math.cos(b))*.92,.0009*math.sin(b)));bm.verts.new(q)
  bm.verts.ensure_lookup_table()
  for i in range(N):
    for j in range(8):bm.faces.new([bm.verts[i*8+j],bm.verts[((i+1)%N)*8+j],bm.verts[((i+1)%N)*8+(j+1)%8],bm.verts[i*8+(j+1)%8]])
  me=D.meshes.new('lid');bm.to_mesh(me);bm.free();o=obj('lid',me,'lid');o.location=kw(p)+n*.0042;q=n.to_track_quat('Z','Y');o.rotation_euler=q.to_euler()
# Nase: feuchter Spiegel mit Nasenlöchern
NA=blob('nase',[(kw((.0895,0,-.0078)),(.0046,.0078,.0052),tuple(kr)),(kw((.0902,-.0044,-.0072)),(.0042,.0042,.0045),tuple(kr)),(kw((.0902,.0044,-.0072)),(.0042,.0042,.0045),tuple(kr)),(kw((.0892,0,-.0122)),(.0030,.0020,.0036),tuple(kr))],.0011,4,'nase')
M['loch']=mat('k_loch','#020202',.9)
for y in(-1,1):kugel('loch',(.0928,y*.0045,-.0075),.0017,'loch',(.6,1.25,.8),16)
# Ohren: gewölbtes Blatt
OHR=[]
def ohr(y):
  L=.088;B=.0215;vs=[];fs=[];n,mq=18,10;ax=(KM@Vector((-.40,y*.80,.72))).normalized();auf=(KM@Vector((.86,y*.36,.12)));auf=(auf-ax*auf.dot(ax)).normalized();q=ax.cross(auf);o0=kw((-.020,y*.0225,.0200))
  for i in range(n+1):
    u=i/n;w=B*(math.sin(math.pi*min(1,u*.80+.17))**.8)*(1 if u<.8 else max(.04,(1-((u-.8)/.2)**1.7)));tief=.017*(1-u*.72)
    for k in range(mq+1):
      a=(k/mq*2-1);vs.append(o0+ax*L*u+q*(w*math.sin(a*1.35)/.975)-auf*(tief*(math.cos(a*1.5)))+auf*.004*u*u*2)
  for i in range(n):
    for k in range(mq):j=i*(mq+1)+k;fs.append((j,j+1,j+mq+2,j+mq+1))
  me=D.meshes.new('ohr');me.from_pydata(vs,[],fs);o=obj('ohr',me,'ohr');m=o.modifiers.new('s','SOLIDIFY');m.thickness=.0016;m=o.modifiers.new('u','SUBSURF');m.levels=m.render_levels=1;OHR.append((o,ax,auf,o0,L))
ohr(-1);ohr(1)
for p in((.026,-.0985,.0095),(.056,-.1025,.0095)):
  o=kugel('huf',(0,0,0),.0095,'huf',(1.5,.9,.8),20);o.location=p;o.rotation_euler=(0,0,.05)
# ---------- Fell
fell=D.materials.new('k_fell');fell.use_nodes=True;t=fell.node_tree;t.nodes.clear();out=t.nodes.new('ShaderNodeOutputMaterial');hb=t.nodes.new('ShaderNodeBsdfHairPrincipled');hb.parametrization='COLOR';hb.inputs['Roughness'].default_value=.42;hb.inputs['Radial Roughness'].default_value=.55;hb.inputs['Random Roughness'].default_value=.2;at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='farbe';t.links.new(at.outputs['Color'],hb.inputs['Color']);t.links.new(hb.outputs[0],out.inputs[0])
lin=lambda h:np.array([((int(h[k:k+2],16)/255+.055)/1.055)**2.4 for k in(1,3,5)])
ROT,DUN,HEL,CRE,WEI,GRAU,NOI=map(lin,('#9A5327','#5E3016','#B87A45','#D9BE98','#F6EFE2','#7A6350','#2A1C15'))
KETTE=[kw((.09,0,-.01)),kw((-.02,0,.01)),Vector((.128,-.030,.172)),Vector((.080,-.004,.108)),Vector((.0,0,.12)),Vector((-.13,.02,.12)),Vector((-.21,.022,.066))]
def fluss(p):
  b=None
  for a,c in zip(KETTE,KETTE[1:]):
    d=c-a;u=max(0,min(1,(p-a).dot(d)/d.length_squared));q=(p-(a+d*u)).length
    if b is None or q<b[0]:b=(q,d.normalized())
  return b[1]
dg=C.evaluated_depsgraph_get();bv=BVHTree.FromObject(RU,dg);FL=[]
for w,st in((9,.0165),(-9,.0165),(30,.022),(-30,.022),(50,.024),(-50,.024),(69,.027),(-69,.027),(88,.032),(-88,.032)):
  x=-.185+R.random()*.01
  while x<.085:
    a=math.radians(w+R.gauss(0,3.2));d=Vector((0,-math.sin(a),math.cos(a)));h=bv.ray_cast(Vector((x,.008,.062))+d*.4,-d)[0]
    if h and h.z>.035:FL.append((h,R.uniform(.0050,.0080)*(.8 if abs(w)<20 else 1)))
    x+=st*R.uniform(.75,1.3)
from mathutils.kdtree import KDTree
kf=KDTree(len(FL));[kf.insert(h,i) for i,(h,r) in enumerate(FL)];kf.balance()
def farbe(p,n,teil):
  v=.5+.5*noise.noise(p*38);r=R.random()
  if teil=='kopf':
    l=KM.transposed()@(p-HK);x,y,z=l;c=ROT*(.85+.3*v)
    ob=max(0,min(1,(z+.002)/.022));c=c*(1-.45*ob*(x<.03))+DUN*.45*ob*(x<.03)
    un=max(0,min(1,(-z-.010-.12*max(0,x))/.010));c=c*(1-un)+CRE*un
    if x>.045:g=min(1,(x-.045)/.03);c=c*(1-.6*g)+GRAU*.6*g
    if x>.068 and z>-.018:g=min(1,(x-.068)/.010);c=c*(1-g)+NOI*g
    if x>.058 and z<-.0185:c=WEI*.95
    e=min((p-a).length for a in AUG)
    if e<.0135:c=NOI*1.4
    elif e<.021:
      g=1-(e-.0135)/.0075;c=c*(1-.55*g)+CRE*.55*g
  else:
    h=max(0,min(1,(p.z-.03)/.10));c=(HEL*(1-h)+ROT*h)*(.82+.36*v)
    if n.z>.8 and p.x<.09:c=c*.62+DUN*.38
    if p.z<.028:c=c*.4+HEL*.6
    q=(p-(KETTE[2]+KETTE[3])/2)
    if p.x>.085 and p.z>.085 and n.y<-.25:g=min(1,(-n.y-.25)*1.6)*min(1,max(0,(p.x-.078)/.03))*min(1,max(0,(p.z-.080)/.035));c=c*(1-.6*g)+CRE*.6*g
    co,i,di=kf.find(p)
    if di<FL[i][1]*(1+.10*(r-.5)) and p.x<.09:c=WEI*(.88+.12*v)
  return np.clip(c*(.86+.28*r),.002,.98)
def fell_auf(name,o,N,L0,L1,ra,teil,heben,ausl=None,seg=4):
  o.data.calc_loop_triangles();V=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',V);V=V.reshape(-1,3);T=np.array([tuple(q.vertices) for q in o.data.loop_triangles]);a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1);VN=np.empty(len(V)*3,np.float32);o.data.vertices.foreach_get('normal',VN);VN=VN.reshape(-1,3)
  ix=rg.choice(len(T),N,p=ar/ar.sum());u=rg.random((N,2));f=u.sum(1)>1;u[f]=1-u[f];w=np.stack([1-u.sum(1),u[:,0],u[:,1]],1);P=(V[T[ix]]*w[:,:,None]).sum(1);NO=(VN[T[ix]]*w[:,:,None]).sum(1);NO/=np.linalg.norm(NO,axis=1)[:,None]
  pts=[];col=[];rad=[];k=0
  for p,n in zip(P,NO):
    p=Vector(p);n=Vector(n)
    if ausl and ausl(p,n):continue
    d=fluss(p);d=(d+Vector((0,0,-.30)) if teil=='rumpf' else d);d=(d-n*d.dot(n));d=d.normalized() if d.length>1e-4 else n.orthogonal();q=Vector((R.gauss(0,.16),R.gauss(0,.16),R.gauss(0,.16)))+noise.noise_vector(p*70)*(.35 if teil=='rumpf' else .16);L=R.uniform(L0,L1);kl=ko_len(p) if teil=='kopf' else 1
    L*=kl;co_=farbe(p,n,teil);h=heben*R.uniform(.7,1.4)
    for j in range(seg):
      s=j/(seg-1);pts.append(p-n*(.0002 if teil=='kopf' else .0008)+(d+q)*L*s*(1-.05*s)+n*L*(h*s-h*.42*s*s));col.append((*(co_*(.62+.42*s)),1));rad.append(ra*(1-s*.86))
    k+=1
  hc=D.hair_curves.new(name);hc.add_curves([seg]*k);hc.points.foreach_set('position',np.array(pts,np.float32).ravel());hc.points.foreach_set('radius',np.array(rad,np.float32));a=hc.attributes.new('farbe','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.array(col,np.float32).ravel());hc.materials.append(fell);ob=D.objects.new(name,hc);S.collection.objects.link(ob);ob.parent=W;print(name,k,flush=True)
def ko_len(p):
  x,y,z=KM.transposed()@(p-HK);return max(.46,min(1,1-(x-.01)/.085)) if x>.01 else 1
def aus_kopf(p,n):
  x,y,z=KM.transposed()@(p-HK);return min((p-a).length for a in AUG)<.0106 or (p-kw((.0895,0,-.0080))).length<.0072
for o,te in((RU,'rumpf'),(KO,'kopf')):
  at_=o.data.attributes.new('haut','FLOAT_COLOR','POINT')
  for i,v in enumerate(o.data.vertices):at_.data[i].color=(*np.clip(farbe(v.co,v.normal,te)*.62,0,1),1)
t=M['haut'].node_tree;an=t.nodes.new('ShaderNodeAttribute');an.attribute_name='haut';t.links.new(an.outputs['Color'],t.nodes['Principled BSDF'].inputs['Base Color'])
# Maulspalte
for y in(-1,1):
  P=[]
  bk=BVHTree.FromObject(KO,C.evaluated_depsgraph_get())
  for i in range(14):
    u=i/13;c_=kw((.0885-.034*u,0,-.0180-.0010*u+.0030*u*u));h=bk.ray_cast(c_+SE*y*.05,-SE*y)
    if h[0]:P.append(h[0]+h[1]*.0003)
  cu=D.curves.new('maul','CURVE');cu.dimensions='3D';cu.bevel_depth=.00055;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);[setattr(sp.points[i],'co',(*q,1)) for i,q in enumerate(P)];o=D.objects.new('maul',cu);S.collection.objects.link(o);o.parent=W;cu.materials.append(M['lid'])
DI=float(__import__('os').environ.get('DI','1'))
fell_auf('fell_rumpf',RU,int(125000*DI),.0095,.0155,.000115,'rumpf',.42,lambda p,n:(p-kw((-.012,0,-.004))).length<.026)
fell_auf('fell_kopf',KO,int(95000*DI),.0045,.0074,.000085,'kopf',.40,aus_kopf)
# Ohren: außen braun kurz, innen helle lange Haare, dunkler Rand
pts=[];col=[];rad=[];k=0
for o,ax,auf,o0,L in OHR:
  me=o.data;F=list(me.polygons);wt=[f.area for f in F]
  for f in R.choices(F,wt,k=int(15000*DI)):
    V=[me.vertices[i].co for i in f.vertices];a,b=R.random(),R.random();p=(V[0]*(1-a)+V[1]*a)*(1-b)+(V[3]*(1-a)+V[2]*a)*b;n=f.normal*(1 if f.normal.dot(auf)>0 else -1);u=(p-o0).dot(ax)/L;inn=R.random()<.40
    if inn:l=R.uniform(.007,.017)*(1-.45*u);d=(ax*.8+auf*.35+Vector([R.gauss(0,.28) for _ in range(3)])).normalized();c=(WEI if R.random()<.75 else CRE)*R.uniform(.72,1);b0=p+n*.0010
    else:l=R.uniform(.0035,.006);d=(ax+Vector([R.gauss(0,.15) for _ in range(3)])).normalized()-n*.22;g=max(0,(u-.72)/.28);c=(ROT*(1-g)+NOI*g)*R.uniform(.8,1.15);b0=p-n*.0020
    for j in range(4):s=j/3;pts.append(b0+d*l*s+(n if inn else -n)*l*.10*s*s);col.append((*np.clip(c*(.7+.3*s),0,1),1));rad.append((.00010 if inn else .00009)*(1-.85*s))
    k+=1
# Wimpern
for y,a in zip((-1,1),AUG):
  for i in range(46):
    w=math.radians(R.uniform(18,162));p=a+KM@Vector((math.cos(w)*.0098,y*.0052,math.sin(w)*.0088));d=(KM@Vector((math.cos(w)*.45,y*.85,.42))).normalized();l=R.uniform(.005,.0085)
    for j in range(4):s=j/3;pts.append(p+d*l*s+Vector((0,0,.0016*s*s)));col.append((.006,.004,.003,1));rad.append(.00011*(1-.8*s))
    k+=1
hc=D.hair_curves.new('fell_ohr');hc.add_curves([4]*k);hc.points.foreach_set('position',np.array([tuple(p) for p in pts],np.float32).ravel());hc.points.foreach_set('radius',np.array(rad,np.float32));a=hc.attributes.new('farbe','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.array(col,np.float32).ravel());hc.materials.append(fell);o=D.objects.new('fell_ohr',hc);S.collection.objects.link(o);o.parent=W
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/mh/kitz.blend');print('FERTIG')
if '-v' in sys.argv:
  r=S.render;r.engine='CYCLES';S.cycles.samples=32;S.cycles.use_denoising=True;r.resolution_x=800;r.resolution_y=600
  S.world=D.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.40,.45,.5,1)
  l=D.lights.new('s','SUN');l.energy=4;l.angle=.05;o=D.objects.new('s',l);S.collection.objects.link(o);o.rotation_euler=(.9,-.2,.5)
  me=D.meshes.new('b');me.from_pydata([(-2,-2,0),(2,-2,0),(2,2,0),(-2,2,0)],[],[(0,1,2,3)]);b=D.objects.new('b',me);S.collection.objects.link(b);m=mat('b','#4A5A2C');me.materials.append(m)
  cd=D.cameras.new('c');cam=D.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cd.lens=70;cd.clip_start=.01
  for i,(p,z) in enumerate((((.15,-1.0,.32),(0,0,.13)),((.42,-.52,.30),tuple(HK)),((-.75,-.65,.5),(0,0,.1)),((.21,-.42,.24),tuple(HK)))):
    cam.location=p;cam.rotation_euler=(Vector(z)-Vector(p)).to_track_quat('-Z','Y').to_euler();r.filepath=f'/tmp/l/kz{i}.png';bpy.ops.render.render(write_still=True)
  from PIL import Image
  q=Image.new('RGB',(1600,1200));[q.paste(Image.open(f'/tmp/l/kz{i}.png').convert('RGB'),(i%2*800,i//2*600)) for i in range(4)];q.save('/tmp/l/kz.jpg',quality=92)
