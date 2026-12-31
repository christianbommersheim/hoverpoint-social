# Kopf in Filmqualität: Fotohaut, Augen, Wimpern, Brauen (MakeHuman-Vorlagen, CC0), Flaum
import bpy,math,gzip,json,struct,random
import numpy as np
from mathutils import Vector,Matrix
Z='/home/claude/mh/cc0/';D=bpy.data
MA=json.load(open('/home/claude/mh/cc0/manifest.json'))
def glb(f):
  b=gzip.open(f).read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bi=b[28+n:];p=j['meshes'][0]['primitives'][0]
  def acc(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1',5122:'<i2',5120:'i1'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];off=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride');sz=np.dtype(dt).itemsize*k
    if st and st!=sz:q=np.stack([np.frombuffer(bi,dt,k,off+i_*st) for i_ in range(a['count'])])
    else:q=np.frombuffer(bi,dt,a['count']*k,off).reshape(-1,k)
    q=q.astype(np.float64)
    if a.get('normalized'):q/=np.iinfo(np.dtype(dt)).max
    return q
  return {k:acc(i) for k,i in p['attributes'].items()},acc(p['indices']).astype(int).reshape(-1,3)
def lage(R0,P,idx):  # Drehung des Kopfes von Ruhe zu Haltung
  a=R0[idx];b=P[idx];A_=a-a.mean(0);B_=b-b.mean(0);U,_,Vt=np.linalg.svd(A_.T@B_);d=np.sign(np.linalg.det(Vt.T@U.T));return Vt.T@np.diag([1,1,d])@U.T
def proxy(name,datei,pid,R0,P,Q):
  a,f=glb(Z+datei+'.glb.gz');m=[p for p in MA['proxies'] if p['id']==pid][0];re=a['_REFS'].astype(int);w=a['_REFW'];o=a['_OFFS']
  mh=np.stack([R0[:,0],R0[:,2],-R0[:,1]],1);sc=np.array([abs(mh[i][k]-mh[j][k])/d for k,(i,j,d) in enumerate(m['scale'])]);o=o*sc
  o=np.stack([o[:,0],-o[:,2],o[:,1]],1);v=(P[re]*w[:,:,None]).sum(1)+o@Q.T
  me=D.meshes.new(name);me.from_pydata([tuple(q) for q in v],[],[tuple(int(x) for x in q) for q in f]);uv=me.uv_layers.new(name='UVMap');t=a['TEXCOORD_0'];li=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',li);u=t[li].copy();u[:,1]=1-u[:,1];uv.data.foreach_set('uv',u.astype(np.float32).ravel())
  ob=D.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));return ob,v,t
def nt(n):
  m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;return m,t,t.nodes['Principled BSDF']
def tex(t,f,farbe=True):
  n=t.nodes.new('ShaderNodeTexImage');n.image=D.images.load(f,check_existing=True);n.image.colorspace_settings.name='sRGB' if farbe else 'Non-Color';n.interpolation='Cubic';return n
def hautmat(kopfz=1.5):
  m,t,p=nt('p_haut2');L=t.links.new;N=t.nodes.new;a=tex(t,Z+'haut_j.png');b=tex(t,Z+'haut_m.png');mi=N('ShaderNodeMix');mi.data_type='RGBA';mi.inputs['Factor'].default_value=.42;L(a.outputs[0],mi.inputs[6]);L(b.outputs[0],mi.inputs[7])
  hs=N('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=1.06;hs.inputs['Value'].default_value=.80;L(mi.outputs[2],hs.inputs['Color'])
  tc=N('ShaderNodeTexCoord')
  def no(s,d=4,typ='ShaderNodeTexNoise'):
    n=N(typ);n.inputs['Scale'].default_value=s
    if typ=='ShaderNodeTexNoise':n.inputs['Detail'].default_value=d
    L(tc.outputs['Object'],n.inputs['Vector']);return n
  # Durchblutung und Sommersprossen
  fl=no(55,5);r=N('ShaderNodeMapRange');r.inputs['From Min'].default_value=.35;r.inputs['From Max'].default_value=.70;r.inputs['To Max'].default_value=.16;L(fl.outputs[0],r.inputs[0]);m1=N('ShaderNodeMix');m1.data_type='RGBA';L(r.outputs[0],m1.inputs['Factor']);L(hs.outputs[0],m1.inputs[6]);m1.inputs[7].default_value=(.60,.20,.13,1)
  so=no(520,2);r=N('ShaderNodeMapRange');r.inputs['From Min'].default_value=.66;r.inputs['From Max'].default_value=.74;r.inputs['To Max'].default_value=.34;L(so.outputs[0],r.inputs[0]);m2=N('ShaderNodeMix');m2.data_type='RGBA';L(r.outputs[0],m2.inputs['Factor']);L(m1.outputs[2],m2.inputs[6]);m2.inputs[7].default_value=(.25,.10,.045,1);L(m2.outputs[2],p.inputs['Base Color'])
  bw=N('ShaderNodeRGBToBW');L(mi.outputs[2],bw.inputs[0])
  po=no(1150,typ='ShaderNodeTexVoronoi');fi=no(2600,3);gr=no(330,4)
  def bump(h,di,st,vor=None):
    b=N('ShaderNodeBump');b.inputs['Distance'].default_value=di;b.inputs['Strength'].default_value=st;L(h,b.inputs['Height'])
    if vor:L(vor,b.inputs['Normal'])
    return b.outputs[0]
  b1=bump(bw.outputs[0],.0022,.55);b2=bump(po.outputs['Distance'],.00022,.55,b1);b3=bump(fi.outputs[0],.00012,.5,b2);b4=bump(gr.outputs[0],.0005,.35,b3);L(b4,p.inputs['Normal'])
  ro=N('ShaderNodeMapRange');ro.inputs['From Min'].default_value=.3;ro.inputs['From Max'].default_value=.7;ro.inputs['To Min'].default_value=.38;ro.inputs['To Max'].default_value=.58;L(gr.outputs[0],ro.inputs[0]);L(ro.outputs[0],p.inputs['Roughness'])
  p.inputs['Subsurface Weight'].default_value=.75;p.inputs['Subsurface Radius'].default_value=(1,.36,.18);p.inputs['Subsurface Scale'].default_value=.0032;p.inputs['Specular IOR Level'].default_value=.42;p.inputs['Coat Weight'].default_value=.06;p.inputs['Coat Roughness'].default_value=.35;return m
def karte(n,datei,farbe,ro=.5,al=1.0,hell=.35):
  m,t,p=nt(n);L=t.links.new;i=tex(t,Z+datei);bw=t.nodes.new('ShaderNodeRGBToBW');L(i.outputs[0],bw.inputs[0]);mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=hell;mr.inputs['To Max'].default_value=1;L(bw.outputs[0],mr.inputs[0]);v=t.nodes.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=farbe;L(mr.outputs[0],v.inputs['Scale']);L(v.outputs[0],p.inputs['Base Color']);mu=t.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=al;L(i.outputs[1],mu.inputs[0]);L(mu.outputs[0],p.inputs['Alpha']);p.inputs['Roughness'].default_value=ro;return m
def haarmat(n,melanin=.62,rot=.55,ro=.32):
  m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');h=t.nodes.new('ShaderNodeBsdfHairPrincipled');h.parametrization='MELANIN';h.inputs['Melanin'].default_value=melanin;h.inputs['Melanin Redness'].default_value=rot;h.inputs['Roughness'].default_value=ro;h.inputs['Radial Roughness'].default_value=.42;h.inputs['Random Color'].default_value=.35;h.inputs['Random Roughness'].default_value=.25;i=t.nodes.new('ShaderNodeHairInfo');t.links.new(i.outputs['Random'],h.inputs['Random']);t.links.new(h.outputs[0],o.inputs[0]);return m
def haare(n,K_,r0,r1,mt):  # K_: Liste von Punktlisten
  hc=D.hair_curves.new(n);hc.add_curves([len(k) for k in K_]);pt=np.array([tuple(q) for k in K_ for q in k],np.float32);hc.points.foreach_set('position',pt.ravel());ra=np.array([r0+(r1-r0)*(i/(len(k)-1))**2 for k in K_ for i in range(len(k))],np.float32);hc.points.foreach_set('radius',ra);hc.materials.append(mt);o=D.objects.new(n,hc);bpy.context.scene.collection.objects.link(o);return o
def gesicht(K,R0,P,blick=(0,0),kopfidx=None):
  """K: Körpernetz, R0/P: alle 19158 Punkte in Ruhe/Haltung, blick: (runter, links) in Grad"""
  idx=np.where(R0[:13380,2]>R0[:13380,2].max()-.16)[0];Q=lage(R0,P,idx);q=Matrix(Q.tolist())
  K.data.materials.clear();K.data.materials.append(hautmat())
  for f in K.data.polygons:f.material_index=0;f.use_smooth=True
  au,v,t=proxy('Augen','eyes-high-poly','high-poly',R0,P,Q);m,tr,p=nt('p_auge2');i=tex(tr,Z+'auge.png');hs=tr.nodes.new('ShaderNodeHueSaturation');hs.inputs['Value'].default_value=.80;hs.inputs['Saturation'].default_value=.85;tr.links.new(i.outputs[0],hs.inputs['Color']);tr.links.new(hs.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.10
  # durchsichtige Hornhaut mit Glanz
  gl=tr.nodes.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.02;tp=tr.nodes.new('ShaderNodeBsdfTransparent');fr=tr.nodes.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.38;ho=tr.nodes.new('ShaderNodeMixShader');tr.links.new(fr.outputs[0],ho.inputs[0]);tr.links.new(tp.outputs[0],ho.inputs[1]);tr.links.new(gl.outputs[0],ho.inputs[2]);mx=tr.nodes.new('ShaderNodeMixShader');tr.links.new(i.outputs[1],mx.inputs[0]);tr.links.new(ho.outputs[0],mx.inputs[1]);tr.links.new(p.outputs[0],mx.inputs[2]);tr.links.new(mx.outputs[0],tr.nodes['Material Output'].inputs[0]);au.data.materials.append(m)
  AU=[]
  for s in(1,-1):
    lx=(v-P[idx].mean(0))@Q;g=np.where(lx[:,0]*s>0)[0];c=(v[g].min(0)+v[g].max(0))/2;ra=np.linalg.norm(v[g]-c,axis=1).max();c=Vector(c);ax=q@Vector((1,0,0));hz=q@Vector((0,0,1));M=Matrix.Rotation(math.radians(blick[0]),3,ax)@Matrix.Rotation(math.radians(blick[1]),3,hz)
    for i_ in g:au.data.vertices[i_].co=c+M@(Vector(v[i_])-c)
    AU.append((c,ra))
  wi,_,_=proxy('Wimpern','eyelashes-eyelashes01','eyelashes01',R0,P,Q);wi.data.materials.append(karte('p_wimper','wimper.png',(.018,.010,.007),.4,1,1))
  br,_,_=proxy('Brauen','eyebrows-eyebrow010','eyebrow010',R0,P,Q);br.data.materials.append(karte('p_braue','braue10.png',(.11,.062,.034),.6,.88,.25))
  # Flaum auf Wangen, Kiefer, Stirn: im Gegenlicht sichtbar
  R=random.Random(5);zm=R0[:13380,2].max();K.data.calc_loop_triangles();ge=[];ku=[];su=0
  for f in K.data.polygons:
    l=q.transposed()@(f.center-Vector(P[idx].mean(0)))
    if f.center.z>P[idx][:,2].min()-.05 and l.y<.045 and (l.z<.05) and l.z>-.13:ge.append(f);su+=f.area;ku.append(su)
  from bisect import bisect
  FL=[]
  for _ in range(9000):
    f=ge[min(len(ge)-1,bisect(ku,R.random()*su))];V=[K.data.vertices[i].co for i in f.vertices];a,b=R.random(),R.random();c=(V[0]*(1-a)+V[1]*a)*(1-b)+((V[3] if len(V)>3 else V[0])*(1-a)+V[2]*a)*b
    if min((c-A[0]).length for A in AU)<.017:continue
    d=(f.normal*.55+q@Vector((R.gauss(0,.35),.35,-.8+R.gauss(0,.3)))).normalized();L=R.uniform(.0012,.0030);FL.append([c,c+d*L*.5+f.normal*L*.1,c+d*L])
  haare('Flaum',FL,.000014,.000005,haarmat('p_flaum',.10,.4,.4))
  return AU,q
