# Rehkitz, geduckt und eingerollt (Haltung und Farben nach Fotos echter Rehkitze), in Metern; Fell aus einzelnen Haaren -> kitz2.blend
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
M=dict(haut=mat('k_haut','#6B4329',.8),nase=mat('k_nase','#171312',.5,.18),auge=mat('k_auge','#0A0605',.05,1),lid=mat('k_lid','#1A100B',.55),ohr=mat('k_ohr','#4A3527',.8,0,.05),huf=mat('k_huf','#1C1613',.45))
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
HK=Vector((.052,-.083,.046));VOR=Vector((-1,.07,-.12)).normalized();HO=(Vector((-.10,-.30,1))-VOR*Vector((-.10,-.30,1)).dot(VOR)).normalized();SE=HO.cross(VOR)
KM=Matrix((VOR,SE,HO)).transposed();kw=lambda p:HK+KM@Vector(p);kr=KM.to_euler()
RG=[((-.160,.028,.058),.058),((-.115,.066,.064),.060),((-.050,.088,.068),.059),((.020,.090,.070),.061),((.080,.064,.071),.063),((.122,.022,.066),.059),((.134,-.024,.057),.047),((.112,-.062,.050),.037),((.075,-.080,.047),.031)]
rumpf=[]
for (a,ra),(b,rb) in zip(RG,RG[1:]):
  for k in range(4):
    u=k/4;c=Vector(a).lerp(Vector(b),u);q=ra+(rb-ra)*u;rumpf.append((tuple(c),(q,q,q*.98),z0))
rumpf+=[((-.118,-.002,.047),(.066,.046,.046),(0,.1,.35)),((-.165,-.004,.040),(.040,.036,.038),z0),((.105,-.012,.046),(.044,.040,.044),z0),((-.040,.030,.040),(.110,.050,.038),z0)]
rumpf+=kapsel((-.185,-.022,.020),(-.085,-.056,.013),.017,.0095)+kapsel((-.085,-.056,.013),(-.040,-.052,.011),.0095,.0075,6)+kapsel((.120,-.052,.018),(.040,-.040,.012),.014,.009)
rumpf+=[((-.015,-.004,.026),(.085,.050,.027),z0),((-.070,-.030,.022),(.050,.028,.022),z0),((-.112,-.012,.056),(.052,.046,.044),(0,.15,.4))]
rumpf+=[((-.210,.018,.050),(.013,.012,.016),z0)]
RU=blob('rumpf',rumpf,.0036,10)
kopf=[((-.006,0,.002),(.040,.0300,.0300),z0),((.014,0,.007),(.032,.0255,.0235),(0,.25,0)),((.034,0,.0045),(.026,.0150,.0160),(0,.30,0)),((.050,0,-.0015),(.022,.0118,.0130),(0,.30,0)),((-.026,0,-.006),(.028,.027,.028),z0)]
for i in range(12):
  u=i/11;kopf.append(((.020+.050*u,0,.0060-.0175*u-.0045*math.sin(math.pi*u)),(.016,.0225*(1-u)**1.15+.0112*u+.001,.0235*(1-u)**1.1+.0118*u),(0,.28,0)))
kopf+=kapsel((.012,0,-.0135),(.064,0,-.0225),.0165,.0072,9)+[((.068,y*.0062,-.0160),(.0100,.0062,.0062),z0) for y in(-1,1)]
for y in(-1,1):kopf+=[((.012,y*.0165,-.010),(.022,.0145,.017),z0),((.022,y*.0190,.0125),(.0150,.0075,.0062),(0,.25,0)),((.0725,y*.0052,-.0095),(.0070,.0058,.0068),z0)]
KO=blob('kopf',[(kw(c),r,tuple((KM@Euler(e).to_matrix()).to_euler())) for c,r,e in kopf],.0019,7)
# Augen mit Lidern
def kugel(n,p,r,m,sc=(1,1,1),seg=40):
  bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=r);me=D.meshes.new(n);bm.transform(Matrix.Diagonal((*sc,1)));bm.to_mesh(me);bm.free();o=obj(n,me,m);o.location=kw(p);o.rotation_euler=kr;return o
AUG=[]
for y in(-1,1):
  p=Vector((.0235,y*.0190,.0025));kugel('auge',p,.0098,'auge',(1.05,.84,.95));AUG.append(kw(p)+(KM@Vector((.10,y,.05)))*.0060);n=(KM@Vector((.30,y,.10))).normalized()
  bk=BVHTree.FromObject(KO,C.evaluated_depsgraph_get());m0=kw(p);t1=(KM@Vector((1,0,-.10)));t1=(t1-n*t1.dot(n)).normalized();t2=n.cross(t1)*y;t2=t2 if t2.dot(HO)>0 else -t2
  K=[];N=48
  for i in range(N):
    a=6.2832*i/N;ca,sa=math.cos(a),math.sin(a);q=m0+t1*(ca*.0088)+t2*((abs(sa)**.9)*(1 if sa>0 else -1)*(.0058 if sa>0 else .0050))
    h=bk.ray_cast(q+n*.04,-n)[0];hk=(h-m0).dot(n) if h else -1
    d2=(q-m0);he=.0092*math.sqrt(max(0,1-(d2.length/.0101)**2));K.append(q-n*(q-m0).dot(n)+n*max(hk,he))
  cu=D.curves.new('lid','CURVE');cu.dimensions='3D';cu.bevel_depth=.0011;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(N-1);sp.use_cyclic_u=True;[setattr(sp.points[i],'co',(*(sum((K[(i+k)%N] for k in range(-2,3)),Vector())/5),1)) for i in range(N)];o=D.objects.new('lid',cu);S.collection.objects.link(o);o.parent=W;cu.materials.append(M['lid'])
# Nase: feuchter Spiegel mit Nasenlöchern
NA=blob('nase',[(kw((.0775,0,-.0078)),(.0046,.0078,.0052),tuple(kr)),(kw((.0782,-.0044,-.0072)),(.0042,.0042,.0045),tuple(kr)),(kw((.0782,.0044,-.0072)),(.0042,.0042,.0045),tuple(kr)),(kw((.0772,0,-.0122)),(.0030,.0020,.0036),tuple(kr))],.0011,4,'nase')
M['loch']=mat('k_loch','#020202',.9)
for y in(-1,1):kugel('loch',(.0808,y*.0045,-.0075),.0017,'loch',(.6,1.25,.8),16)
# Ohren: gewölbtes Blatt
OHR=[]
def ohr(y):
  L=.060;B=.0158;vs=[];fs=[];n,mq=18,10;nah=(SE*y).y<0;ax=(KM@(Vector((-.88,y*.52,.20)) if nah else Vector((-.42,y*.18,.89)))).normalized();auf=(KM@(Vector((.18,y*.92,.42)) if nah else Vector((.55,y*.80,.10))));auf=(auf-ax*auf.dot(ax)).normalized();q=ax.cross(auf);o0=kw((-.021,y*.0205,.0175))
  for i in range(n+1):
    u=i/n;w=B*(math.sin(math.pi*min(1,u*.80+.17))**.8)*(1 if u<.8 else max(.04,(1-((u-.8)/.2)**1.7)));tief=.0135*(1-u*.72)
    for k in range(mq+1):
      a=(k/mq*2-1);vs.append(o0+ax*L*u+q*(w*math.sin(a*1.35)/.975)-auf*(tief*(math.cos(a*1.5)))+auf*.004*u*u*2)
  for i in range(n):
    for k in range(mq):j=i*(mq+1)+k;fs.append((j,j+1,j+mq+2,j+mq+1))
  me=D.meshes.new('ohr');me.from_pydata(vs,[],fs);o=obj('ohr',me,'ohr');m=o.modifiers.new('s','SOLIDIFY');m.thickness=.0016;m=o.modifiers.new('u','SUBSURF');m.levels=m.render_levels=1;OHR.append((o,ax,auf,o0,L))
ohr(-1);ohr(1)
o=kugel('huf',(0,0,0),.0085,'huf',(1.5,.9,.8),20);o.location=(-.034,-.0515,.0095);o.rotation_euler=(0,0,.1)
# ---------- Fell
fell=D.materials.new('k_fell');fell.use_nodes=True;t=fell.node_tree;t.nodes.clear();out=t.nodes.new('ShaderNodeOutputMaterial');hb=t.nodes.new('ShaderNodeBsdfHairPrincipled');hb.parametrization='COLOR';hb.inputs['Roughness'].default_value=.50;hb.inputs['Radial Roughness'].default_value=.55;hb.inputs['Random Roughness'].default_value=.2;at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='farbe';t.links.new(at.outputs['Color'],hb.inputs['Color']);t.links.new(hb.outputs[0],out.inputs[0])
lin=lambda h:np.array([((int(h[k:k+2],16)/255+.055)/1.055)**2.4 for k in(1,3,5)])
ROT,DUN,HEL,CRE,WEI,GRAU,NOI=map(lin,('#5E3620','#33201A','#8C6A48','#C9AE8A','#E6D9C2','#7C664C','#1E1613'))
KETTE=[kw((.085,0,-.01)),kw((-.02,0,.01))]+[Vector(p) for p,_ in reversed(RG[:-1])]+[Vector((-.215,.012,.045))]
def fluss(p):
  b=None
  for a,c in zip(KETTE,KETTE[1:]):
    d=c-a;u=max(0,min(1,(p-a).dot(d)/d.length_squared));q=(p-(a+d*u)).length
    if b is None or q<b[0]:b=(q,d.normalized())
  return b[1]
dg=C.evaluated_depsgraph_get();bv=BVHTree.FromObject(RU,dg);FL=[]
# Fleckenreihen entlang der Wirbelsäule, unregelmäßig und teils verschmolzen
SP=[Vector(p) for p,_ in RG[:-1]];lg=[0]
for a,b in zip(SP,SP[1:]):lg.append(lg[-1]+(b-a).length)
def auf_s(d):
  for i in range(len(SP)-1):
    if d<=lg[i+1]:u=(d-lg[i])/(lg[i+1]-lg[i]);return SP[i].lerp(SP[i+1],u),(SP[i+1]-SP[i]).normalized()
  return SP[-1],(SP[-1]-SP[-2]).normalized()
for w,st,p_ in((9,.0180,.92),(-12,.0190,.9),(35,.026,.8),(-37,.025,.85),(60,.029,.75),(-61,.027,.8),(-84,.033,.6)):
  d=.005+R.random()*.01
  while d<lg[-1]*.86:
    if R.random()<p_:
      m_,t_=auf_s(d);q=t_.cross(Vector((0,0,1))).normalized();a=math.radians(w+R.gauss(0,5));ri=q*math.sin(a)+Vector((0,0,1))*math.cos(a);h=bv.ray_cast(m_+ri*.3,-ri)[0]
      if h and h.z>.022:FL.append((h,R.uniform(.0034,.0072),t_))
    d+=st*R.uniform(.6,1.5)
from mathutils.kdtree import KDTree
kf=KDTree(len(FL));[kf.insert(h,i) for i,(h,r,_) in enumerate(FL)];kf.balance()
def farbe(p,n,teil):
  # liefert (Grundfarbe, wie stark gebändert)
  v=.5+.5*noise.noise(p*30);v2=.5+.5*noise.noise(p*85+Vector((5,0,0)));r=R.random();bd=1
  if teil=='kopf':
    l=KM.transposed()@(p-HK);x,y,z=l;c=(HEL*.40+GRAU*.35+ROT*.25)*(.52+.42*v)
    ob=max(0,min(1,(z-.004)/.018));c=c*(1-.55*ob)+DUN*.55*ob*(.8+.5*v2)
    wa=max(0,min(1,(x-.030)/.012))*max(0,min(1,(.004-z)/.008));c=c*(1-.35*wa)+CRE*.30*wa
    if x<.012 and z>.012:c=c*.72+ROT*.28
    un=max(0,min(1,(-z-.014-.06*max(0,x))/.012));c=c*(1-.55*un)+CRE*.55*un
    if x>.050:g=min(1,(x-.050)/.018);c=c*(1-.75*g)+NOI*1.5*.75*g
    if x>.056 and z<-.0175:c=CRE*1.05;bd=.3
    e=min((p-a).length for a in AUG)
    if e<.0108:c=NOI*1.5;bd=.2
    elif e<.0165:g=1-(e-.0108)/.0057;c=c*(1-.35*g)+CRE*.35*g
  else:
    h=max(0,min(1,(p.z-.035)/.075));c=((HEL*.45+ROT*.35)*(1-h)+(ROT*.55+DUN*.45)*h)*(.55+.45*v)
    vo=max(0,min(1,(p.x-.045)/.05))*max(0,min(1,(.075-p.y)/.06));c=c*(1-.60*vo)+(HEL*.42+GRAU*.15+ROT*.10)*(.75+.4*v)*.60*vo   # Schulter und Hals graubraun
    if p.x<-.192:g=min(1,(-.192-p.x)/.018)*(1 if p.z>.030 else .4);c=c*(1-.7*g)+CRE*.7*g
    co,i,di=kf.find(p);h_,rr_,t_=FL[i];dv=p-h_;la=dv.dot(t_);qu=(dv-t_*la).length;m=math.sqrt((la/1.35)**2+qu**2)+.0030*noise.noise(p*260)+.0012*noise.noise(p*700)
    if m<rr_*1.25:
      g=1 if m<rr_*.72 else 1-(m-rr_*.72)/(rr_*.53)
      if r<g*.93:c=(WEI if R.random()<.55 else CRE)*(.78+.25*v2);bd=.22
  return np.clip(c*math.exp(R.gauss(0,.34 if bd>.5 else .10)),.002,.95),bd
def fell_auf(name,o,N,L0,L1,ra,teil,heben,ausl=None,seg=6):
  o.data.calc_loop_triangles();V=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',V);V=V.reshape(-1,3);T=np.array([tuple(q.vertices) for q in o.data.loop_triangles]);a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1);VN=np.empty(len(V)*3,np.float32);o.data.vertices.foreach_get('normal',VN);VN=VN.reshape(-1,3)
  ix=rg.choice(len(T),N,p=ar/ar.sum());u=rg.random((N,2));f=u.sum(1)>1;u[f]=1-u[f];w=np.stack([1-u.sum(1),u[:,0],u[:,1]],1);P=(V[T[ix]]*w[:,:,None]).sum(1);NO=(VN[T[ix]]*w[:,:,None]).sum(1);NO/=np.linalg.norm(NO,axis=1)[:,None]
  kl_n=max(200,N//13);kt=KDTree(kl_n);[kt.insert(P[i],i) for i in range(kl_n)];kt.balance()
  pts=[];col=[];rad=[];k=0
  for p,n in zip(P,NO):
    p=Vector(p);n=Vector(n)
    if ausl and ausl(p,n):continue
    d=fluss(p);d=(d+Vector((0,0,-.30)) if teil=='rumpf' else d);d=(d-n*d.dot(n));d=d.normalized() if d.length>1e-4 else n.orthogonal();q=Vector((R.gauss(0,.24),R.gauss(0,.24),R.gauss(0,.24)))+noise.noise_vector(p*70)*(.45 if teil=='rumpf' else .22)+noise.noise_vector(p*22)*.25;L=R.uniform(L0,L1);kl=ko_len(p) if teil=='kopf' else 1
    L*=kl;co_,bd=farbe(p,n,teil);cz_=Vector(P[kt.find(p)[1]]);zu=(cz_-p)*(.55 if teil=='rumpf' else .35);tp=R.random();h=heben*R.uniform(.7,1.4)
    for j in range(seg):
      s=j/(seg-1);pts.append(p-n*(.0002 if teil=='kopf' else .0008)+(d+q)*L*s*(1-.05*s)+n*L*(h*s-h*.42*s*s)+zu*s*s);fb=co_*(.42+.75*s) if s<.75 or bd<.5 else co_*(.55 if tp<.50 else (1.25 if tp<.78 else 2.5));fb=fb*bd+co_*(.72+.3*s)*(1-bd);col.append((*np.clip(fb,0,1),1));rad.append(ra*(1-s*.86))
    k+=1
  hc=D.hair_curves.new(name);hc.add_curves([seg]*k);hc.points.foreach_set('position',np.array(pts,np.float32).ravel());hc.points.foreach_set('radius',np.array(rad,np.float32));a=hc.attributes.new('farbe','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.array(col,np.float32).ravel());hc.materials.append(fell);ob=D.objects.new(name,hc);S.collection.objects.link(ob);ob.parent=W;print(name,k,flush=True)
def ko_len(p):
  x,y,z=KM.transposed()@(p-HK);return max(.50,min(1,1-(x-.01)/.080)) if x>.01 else 1
def aus_kopf(p,n):
  x,y,z=KM.transposed()@(p-HK);return min((p-a).length for a in AUG)<.0086 or (p-kw((.0775,0,-.0080))).length<.0072
for o,te in((RU,'rumpf'),(KO,'kopf')):
  at_=o.data.attributes.new('haut','FLOAT_COLOR','POINT')
  for i,v in enumerate(o.data.vertices):at_.data[i].color=(*np.clip(farbe(v.co,v.normal,te)[0]*.16,0,1),1)
t=M['haut'].node_tree;an=t.nodes.new('ShaderNodeAttribute');an.attribute_name='haut';t.links.new(an.outputs['Color'],t.nodes['Principled BSDF'].inputs['Base Color'])
# Maulspalte
for y in(-1,1):
  P=[]
  bk=BVHTree.FromObject(KO,C.evaluated_depsgraph_get())
  for i in range(14):
    u=i/13;c_=kw((.0765-.030*u,0,-.0175-.0010*u+.0030*u*u));h=bk.ray_cast(c_+SE*y*.05,-SE*y)
    if h[0]:P.append(h[0]+h[1]*.0003)
  cu=D.curves.new('maul','CURVE');cu.dimensions='3D';cu.bevel_depth=.00055;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);[setattr(sp.points[i],'co',(*q,1)) for i,q in enumerate(P)];o=D.objects.new('maul',cu);S.collection.objects.link(o);o.parent=W;cu.materials.append(M['lid'])
DI=float(__import__('os').environ.get('DI','1'))
fell_auf('fell_rumpf',RU,int(210000*DI),.0085,.0145,.000085,'rumpf',.50,lambda p,n:(p-kw((-.012,0,-.004))).length<.026)
fell_auf('fell_kopf',KO,int(125000*DI),.0036,.0062,.000066,'kopf',.46,aus_kopf)
# Ohren: außen braun kurz, innen helle lange Haare, dunkler Rand
pts=[];col=[];rad=[];k=0;GR=[0]
for o,ax,auf,o0,L in OHR:
  me=o.data;F=list(me.polygons);wt=[f.area for f in F]
  for f in R.choices(F,wt,k=int(34000*DI)):
    V=[me.vertices[i].co for i in f.vertices];a,b=R.random(),R.random();p=(V[0]*(1-a)+V[1]*a)*(1-b)+(V[3]*(1-a)+V[2]*a)*b;n=f.normal*(1 if f.normal.dot(auf)>0 else -1);u=(p-o0).dot(ax)/L;inn=R.random()<.34
    if inn:l=R.uniform(.007,.017)*(1-.45*u);d=(ax*.8+auf*.35+Vector([R.gauss(0,.28) for _ in range(3)])).normalized();mi_=abs((p-o0-ax*L*u).dot(ax.cross(auf)));c=(WEI if R.random()<.5 else CRE)*R.uniform(.62,.95)*(.30+.70*min(1,mi_/.0075));b0=p+n*.0010
    else:l=R.uniform(.0035,.006);d=(ax+Vector([R.gauss(0,.15) for _ in range(3)])).normalized()-n*.22;g=max(0,(u-.72)/.28);c=((GRAU*.75+HEL*.35)*(1-g)+NOI*g)*(.55 if R.random()<.7 else 1.7)*R.uniform(.7,1.2);b0=p-n*.0024
    for j in range(4):s=j/3;pts.append(b0+d*l*s+(n if inn else -n)*l*.10*s*s);col.append((*np.clip(c*(.7+.3*s),0,1),1));rad.append((.00010 if inn else .00009)*(1-.85*s))
    k+=1
  GR.append(k)
# Wimpern
for y,a in zip((-1,1),AUG):
  for i in range(46):
    w=math.radians(R.uniform(18,162));p=a+KM@Vector((math.cos(w)*.0088,y*.0016,math.sin(w)*.0058));d=(KM@Vector((math.cos(w)*.45,y*.85,.42))).normalized();l=R.uniform(.005,.0085)
    for j in range(4):s=j/3;pts.append(p+d*l*s+Vector((0,0,.0016*s*s)));col.append((.006,.004,.003,1));rad.append(.00011*(1-.8*s))
    k+=1
GR.append(k)
for g,(k0,k1) in enumerate(zip(GR,GR[1:])):
  hc=D.hair_curves.new(f'fell_ohr{g}');hc.add_curves([4]*(k1-k0));sl=slice(k0*4,k1*4);hc.points.foreach_set('position',np.array([tuple(p) for p in pts[sl]],np.float32).ravel());hc.points.foreach_set('radius',np.array(rad[sl],np.float32));a=hc.attributes.new('farbe','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.array(col[sl],np.float32).ravel());hc.materials.append(fell);o=D.objects.new(f'fell_ohr{g}',hc);S.collection.objects.link(o);o.parent=W
  if g<2:
    oo,ax,auf,o0,L=OHR[g];e=D.objects.new(f'OHRD{g}',None);S.collection.objects.link(e);e.parent=W;e.location=o0;e['ax']=tuple(ax.cross(auf))
    for x in(oo,o):x.parent=e;x.location=x.location-o0
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/mh/kitz2.blend');print('FERTIG')
if '-v' in sys.argv:
  r=S.render;r.engine='CYCLES';S.cycles.samples=32;S.cycles.use_denoising=True;r.resolution_x=800;r.resolution_y=600
  S.world=D.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.40,.45,.5,1)
  l=D.lights.new('s','SUN');l.energy=4;l.angle=.05;o=D.objects.new('s',l);S.collection.objects.link(o);o.rotation_euler=(.9,-.2,.5)
  me=D.meshes.new('b');me.from_pydata([(-2,-2,0),(2,-2,0),(2,2,0),(-2,2,0)],[],[(0,1,2,3)]);b=D.objects.new('b',me);S.collection.objects.link(b);m=mat('b','#4A5A2C');me.materials.append(m)
  cd=D.cameras.new('c');cam=D.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cd.lens=70;cd.clip_start=.01
  for i,(p,z) in enumerate((((.0,-.80,.52),(-.01,0,.05)),((-.02,-.42,.24),(.03,-.06,.045)),((-.55,-.45,.45),(0,0,.05)),((.12,-.75,.80),(0,0,.04)))):
    cam.location=p;cam.rotation_euler=(Vector(z)-Vector(p)).to_track_quat('-Z','Y').to_euler();r.filepath=f'/tmp/l/kz{i}.png';bpy.ops.render.render(write_still=True)
  from PIL import Image
  q=Image.new('RGB',(1600,1200));[q.paste(Image.open(f'/tmp/l/kz{i}.png').convert('RGB'),(i%2*800,i//2*600)) for i in range(4)];q.save('/tmp/l/kz.jpg',quality=92)
