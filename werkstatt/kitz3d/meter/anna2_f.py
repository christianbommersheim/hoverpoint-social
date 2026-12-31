# Anna fertigstellen (Fassung 2) -> anna_neu.blend
import re
q_=open('/home/claude/mh/anna_f.py').read()
def ab(a,b=None):
  i=q_.index(a);return q_[i:q_.index(b,i)] if b else q_[i:]
exec(ab('import bpy',"schnitt(J,Vector((0,0,.895))"))
exec(open('/home/claude/mh/kopf.py').read())
import numpy as np
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
WE=D.objects['Weste'];Z_=np.load('/home/claude/mh/anna_pts.npz');P0,R0=Z_['P'],Z_['R']
for o in(J,HO,K,WE):o.modifiers.clear()
# ---------- verzogene Stelle vorn unten glätten
bm=bmesh.new();bm.from_mesh(WE.data);G_=[v for v in bm.verts if v.co.y<.03 and v.co.x<.06 and .87<v.co.z<1.08]
for _ in range(45):bmesh.ops.smooth_vert(bm,verts=[v for v in G_ if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
for _ in range(12):
  for v in G_:
    if v.is_boundary:
      nb=[e.other_vert(v) for e in v.link_edges if e.is_boundary]
      if len(nb)==2:v.co=v.co*.5+(nb[0].co+nb[1].co)*.25
for _ in range(14):
  n_={}
  for v in bm.verts:
    if v.is_boundary:
      nb=[e.other_vert(v) for e in v.link_edges if e.is_boundary]
      if len(nb)==2:n_[v]=v.co*.4+(nb[0].co+nb[1].co)*.3
  for v,c in n_.items():v.co=c
bm.to_mesh(WE.data);bm.free()
# ---------- Jacke
bm=bmesh.new();bm.from_mesh(J.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<1.13 and abs(v.co.x)<.215 and not any((lambda a,b,c:(c-(a+(b-a)*max(0,min(1,(c-a).dot(b-a)/(b-a).length_squared)))).length)(ell[s],hz[s],v.co)<.085 for s in 'LR')],context='VERTS');bm.to_mesh(J.data);bm.free()
schnitt(J,Vector((0,-.02,1.496)),Vector((0,-.35,1)),lambda x:abs(mitte(x).x)<.105)
for s in 'LR':
  d=(hz[s]-ell[s]).normalized();schnitt(J,hz[s]-d*.012,d,lambda x,s=s:(mitte(x)-hz[s]).length<.14 and (mitte(x)-hz[s]-d*(mitte(x)-hz[s]).dot(d)).length<.062)
schnitt(HO,Vector((0,0,.062)),Vector((0,0,-1)))
setm(J,'jacke');setm(HO,'hose')
for o in(J,HO,WE):mod(o,'SUBSURF',levels=1,render_levels=1)
mod(J,'SOLIDIFY',thickness=.002,offset=-1);mod(HO,'SOLIDIFY',thickness=.003,offset=-1);mod(K,'SUBSURF',levels=1,render_levels=2)
exec(ab('def ring(o,test)',"band('Saum'"))
band('Kragen',J,lambda c:c.z>1.42 and abs(c.x)<.14,Vector((0,-.28,1)),.056,.003,'jacke',0,-.026)
for s in 'LR':band('Bund'+s,J,lambda c,s=s:(c-hz[s]).length<.12,(hz[s]-ell[s]),.030,.003,'jd',1,-.004)
for x in(1,-1):band(f'Beinb{x}',HO,lambda c,x=x:c.z<.085 and c.x*x>0,Vector((0,0,-1)),.018,.003,'hose',0,0)
C.view_layer.update();bv=BVHTree.FromObject(J,C.evaluated_depsgraph_get())
def vorn(x,z,y0=-1,ry=1):return bv.ray_cast(Vector((x,y0,z)),Vector((0,ry,0)))[0]
exec(ab('def streifen(','streifen(\'Leiste\''))
streifen('Leiste',(-.013,-.010,0,.010,.013),1.285,1.470,'jacke',.0028);streifen('Zip',(-.0030,-.0018,.0018,.0030),1.285,1.470,'zip',.0040,160)
# Stoffe: Gewebe, Abrieb, feine Knitter
def stoffmat(n,c,c2,ro=.8,web=900,kn=.9,trans=0,sheen=.25):
  m,t,p=nt(n);L=t.links.new;N=t.nodes.new;tc=N('ShaderNodeTexCoord')
  def no(s,d=5,dist=0):
    q=N('ShaderNodeTexNoise');q.inputs['Scale'].default_value=s;q.inputs['Detail'].default_value=d;q.inputs['Distortion'].default_value=dist;L(tc.outputs['Object'],q.inputs['Vector']);return q.outputs[0]
  g=no(7,8);f=no(260,3);r=N('ShaderNodeMapRange');r.inputs['From Min'].default_value=.36;r.inputs['From Max'].default_value=.68;L(g,r.inputs[0]);mi=N('ShaderNodeMix');mi.data_type='RGBA';L(r.outputs[0],mi.inputs['Factor']);mi.inputs[6].default_value=(*c,1);mi.inputs[7].default_value=(*c2,1)
  m2=N('ShaderNodeMix');m2.data_type='RGBA';m2.blend_type='MULTIPLY';m2.inputs['Factor'].default_value=.35;L(mi.outputs[2],m2.inputs[6]);L(f,m2.inputs[7]);L(m2.outputs[2],p.inputs['Base Color'])
  w=[]
  for ax in('X','Z'):
    q=N('ShaderNodeTexWave');q.bands_direction=ax;q.inputs['Scale'].default_value=web/6.283*2;q.inputs['Distortion'].default_value=.6;q.inputs['Detail'].default_value=1;L(tc.outputs['Object'],q.inputs['Vector']);w.append(q.outputs['Fac'])
  mx=N('ShaderNodeMath');mx.operation='MAXIMUM';L(w[0],mx.inputs[0]);L(w[1],mx.inputs[1])
  b0=N('ShaderNodeBump');b0.inputs['Distance'].default_value=.0035*kn;b0.inputs['Strength'].default_value=.45;L(no(38,4,1.6),b0.inputs['Height']);b1=N('ShaderNodeBump');b1.inputs['Distance'].default_value=.00022;b1.inputs['Strength'].default_value=.6;L(mx.outputs[0],b1.inputs['Height']);L(b0.outputs[0],b1.inputs['Normal']);L(b1.outputs[0],p.inputs['Normal'])
  p.inputs['Roughness'].default_value=ro;p.inputs['Sheen Weight'].default_value=sheen;p.inputs['Sheen Roughness'].default_value=.4
  if trans:
    tl=N('ShaderNodeBsdfTranslucent');L(m2.outputs[2],tl.inputs[0]);ms=N('ShaderNodeMixShader');ms.inputs[0].default_value=trans;L(p.outputs[0],ms.inputs[1]);L(tl.outputs[0],ms.inputs[2]);L(ms.outputs[0],t.nodes['Material Output'].inputs[0])
  return m
def tausch(alt,neu_):
  for o in D.objects:
    if o.type in('MESH','CURVE'):
      for i,m in enumerate(o.data.materials):
        if m is alt:o.data.materials[i]=neu_
for k,m in dict(jacke=stoffmat('s_jacke',(.062,.074,.036),(.085,.098,.052),.82,700),jd=stoffmat('s_jd',(.036,.044,.022),(.046,.055,.030),.85,500),hose=stoffmat('s_hose',(.040,.037,.029),(.075,.069,.054),.92,900,2.4),weste=stoffmat('s_weste',(.70,.095,.010),(.92,.165,.018),.66,1000,1.1,.16,.1),kappe=stoffmat('s_kappe',(.026,.028,.027),(.060,.062,.058),.95,1100,.7),kante=stoffmat('s_kante',(.62,.085,.008),(.68,.10,.01),.75,500,.1)).items():
  if k in Mt:tausch(Mt[k],m)
  Mt[k]=m
m,t,p=nt('s_reflex');Mt['reflex']=m;p.inputs['Base Color'].default_value=(.40,.415,.41,1);p.inputs['Metallic'].default_value=.08;p.inputs['Roughness'].default_value=.50
tc=t.nodes.new('ShaderNodeTexCoord');vo=t.nodes.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=420;vo.feature='DISTANCE_TO_EDGE';t.links.new(tc.outputs['Object'],vo.inputs['Vector']);b=t.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=.0003;b.inputs['Strength'].default_value=.5;t.links.new(vo.outputs[0],b.inputs['Height']);n_=t.nodes.new('ShaderNodeTexNoise');n_.inputs['Scale'].default_value=45;n_.inputs['Distortion'].default_value=1.5;t.links.new(tc.outputs['Object'],n_.inputs['Vector']);b2=t.nodes.new('ShaderNodeBump');b2.inputs['Distance'].default_value=.004;b2.inputs['Strength'].default_value=.34;t.links.new(n_.outputs[0],b2.inputs['Height']);t.links.new(b2.outputs[0],b.inputs['Normal']);t.links.new(b.outputs[0],p.inputs['Normal'])
# ---------- Weste: Streifen als eigener, aufgenähter Stoff
setm(WE,'weste');at=[WE.data.attributes['r'+k] for k in 'xyz'];RU_=[Vector((at[0].data[i].value,at[1].data[i].value,at[2].data[i].value)) for i in range(len(WE.data.vertices))]
def ausschnitt(n,fns,hoch,m):
  bm=bmesh.new();bm.from_mesh(WE.data);bm.normal_update();bm.verts.ensure_lookup_table();ru={v:RU_[v.index] for v in bm.verts}
  for fn in fns:
    f={v:fn(ru[v]) for v in bm.verts};nw=[]
    for e in list(bm.edges):
      a,b=e.verts
      if f[a]*f[b]<0:
        tt=f[a]/(f[a]-f[b]);ra,rb=ru[a],ru[b];_,v=bmesh.utils.edge_split(e,a,tt);ru[v]=ra.lerp(rb,tt);f[v]=0;nw.append(v)
    bmesh.ops.connect_verts(bm,verts=nw);bmesh.ops.delete(bm,geom=[q for q in bm.faces if sum(f[v] for v in q.verts)<0],context='FACES')
  bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.normal_update()
  for v in bm.verts:v.co+=v.normal*hoch
  me=D.meshes.new(n);bm.to_mesh(me);bm.free();o=D.objects.new(n,me);S.collection.objects.link(o);setm(o,m);mod(o,'SUBSURF',levels=1,render_levels=1);mod(o,'SOLIDIFY',thickness=.0012,offset=1);return o
qu=lambda z0:[lambda r,z0=z0:.025-abs(r.z-z0)]
ausschnitt('Reflex1',qu(.965),.0012,'reflex');ausschnitt('Reflex2',qu(1.115),.0012,'reflex')
for x in(1,-1):ausschnitt('ReflexS',[lambda r,x=x:.025-abs(r.x*x-(.112-.0*r.z)),lambda r:r.z-1.139],.0014,'reflex')
# Einfassband an allen Rändern
bm=bmesh.new();bm.from_mesh(WE.data);rk=[e for e in bm.edges if e.is_boundary];nx={}
for e in rk:
  a,b=e.verts;nx.setdefault(a,[]).append(b);nx.setdefault(b,[]).append(a)
off=set(nx);LO=[]
while off:
  s0=off.pop();l=[s0];c=s0
  while True:
    n=[x for x in nx[c] if x in off]
    if not n:break
    c=n[0];off.discard(c);l.append(c)
  if len(l)>12:LO.append([v.co.copy() for v in l])
bm.free();print('RAENDER',[len(l) for l in LO])
for l in LO:
  for _ in range(3):l=[(l[i-1]+l[i]*2+l[(i+1)%len(l)])/4 for i in range(len(l))]
  cu=D.curves.new('Kante','CURVE');cu.dimensions='3D';cu.bevel_depth=.0032;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(len(l)-1);sp.use_cyclic_u=True;[setattr(sp.points[i],'co',(*q,1)) for i,q in enumerate(l)];o=D.objects.new('Kante',cu);S.collection.objects.link(o);cu.materials.append(Mt['kante'])
C.view_layer.update();bw=BVHTree.FromObject(WE,C.evaluated_depsgraph_get());bv_alt=bv;bv=bw
zo=max(v.co.z for v in WE.data.vertices if abs(v.co.x)<.012 and v.co.y<0)-.004;zu=min(v.co.z for v in WE.data.vertices if abs(v.co.x)<.012 and v.co.y<0)+.003
print('ZIP',zu,zo)
streifen('WLeiste',(-.016,-.013,0,.013,.016),zu,zo,'kante',.0030);streifen('WZip',(-.0036,-.002,.002,.0036),zu,zo,'zip',.0048,260)
# ---------- Schuhe
exec(ab('# ---------- Schuhe','# ---------- Kopf:'))
# ---------- Kopf
AU,QK=gesicht(K,R0,P0,(16,0))
hv=[Vector(p) for p in P0[:13380] if p[2]>1.55];top=max(hv,key=lambda c:c.z)
idx=np.where(R0[:13380,2]>R0[:13380,2].max()-.16)[0];KM_=Vector((P0[idx].min(0)+P0[idx].max(0))/2);lk=lambda c:QK.transposed()@(c-KM_);wk=lambda l:KM_+QK@l
lo=np.array([lk(Vector(P0[i]))[:] for i in idx]);print('KOPF lokal',lo.min(0),lo.max(0),'Augen',[tuple(round(x,3) for x in lk(a)) for a,_ in AU])
ez=lk(AU[0][0]).z;yv=lo[:,1].min();yh=lo[:,1].max();zt=lo[:,2].max()
C.view_layer.update();bh=BVHTree.FromObject(K,C.evaluated_depsgraph_get())
# Kappe: sechs Stoffbahnen, vorn steif und hoch, hinten locker
zr=lambda a:ez+.050-.042*(.5+.5*math.sin(a))   # Rand: vorn hoch über den Brauen, hinten tief; a=-90° vorn
mi_=Vector((0,.012,ez+.030));NA_,NE=120,26;vs=[];uvk=[]
def hut(a,e):
  # e 0 Rand … 1 Knopf
  d=Vector((math.cos(a),math.sin(a),0));z=zr(a);r0=None
  o_=Vector((0,mi_.y,z));h=bh.ray_cast(wk(o_+d*.3),QK@-d);r0=(lk(h[0])-o_).length if h[0] else .09
  H_=zt-z+.005;v=max(0,-math.sin(a));p=2.5+.5*v;t=math.pi/2*e
  rr=(r0+.0045+.004*math.sin(math.pi*min(1,e*1.6)))*max(0,math.cos(t))**(2/p);zz=H_*max(0,math.sin(t))**(2/(p-.35))
  kn=.0016*noise.noise(Vector((math.cos(a)*3,math.sin(a)*3,e*5)))*(1-v*.7);na=-.0011*math.exp(-((((math.degrees(a)+90)%60+30)%60-30)/2.2)**2)*(1 if e>.12 else 0)
  return o_+d*(rr+kn+na)+Vector((0,0,zz+kn))
for j in range(NE+1):
  for i in range(NA_):vs.append(wk(hut(2*math.pi*i/NA_-math.pi/2,min(.995,(j/NE)))))
fs=[(j*NA_+i,j*NA_+(i+1)%NA_,(j+1)*NA_+(i+1)%NA_,(j+1)*NA_+i) for j in range(NE) for i in range(NA_)]
ka=neu('Kappe',vs,fs,'kappe');mod(ka,'SOLIDIFY',thickness=.0018,offset=1);mod(ka,'SUBSURF',levels=1,render_levels=1)
def naht(P,r=.0005,m='jd',n='Naht'):
  cu=D.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;sp=cu.splines.new('POLY');sp.points.add(len(P)-1);[setattr(sp.points[i],'co',(*q,1)) for i,q in enumerate(P)];o=D.objects.new(n,cu);S.collection.objects.link(o);cu.materials.append(Mt[m]);return o
Mt['faden']=mat('s_faden','#5A5C58',.8)
def aussen(a,e,h):p=hut(a,e);q=(p-mi_).normalized();return wk(p+q*h)
for g in range(6):
  a0=math.radians(-90+60*g)
  for da in(-3.0,3.0):
    P=[aussen(a0+math.radians(da)/max(.25,math.cos(math.pi/2*e)),e,.0021) for e in [k/90*.93 for k in range(91)]]
    for k in range(0,88,2):naht(P[k:k+2],.00035,'faden')
  a1=a0+math.radians(30);p=aussen(a1,.62,.0020);nn=(p-wk(mi_)).normalized();bpy.ops.mesh.primitive_torus_add(major_radius=.0032,minor_radius=.0009,major_segments=20,minor_segments=6,location=p,rotation=nn.to_track_quat('Z','Y').to_euler());setm(C.object,'faden').name='Oese'
bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,radius=.0068,location=wk(hut(0,.995)+Vector((0,0,.0025))));o=setm(C.object,'kappe');o.scale=(1,1,.5);o.name='Knopf'
# Schirm: 7 cm, gebogen
SW=math.radians(66);NS,NT=44,14;vs=[]
def schirm(u,t):
  a=-math.pi/2+u*SW;r=hut(a,0);l=.0015+.0685*max(0,1-abs(u)**2.2)**.75;q=Vector((r.x*(1+.05*t),r.y-l*t,r.z+.001-(.020*t*(1-.35*u*u)+.012*abs(u)**1.7*min(1,t*1.5))*min(1,max(0,1-abs(u))*3.2)));return q
for j in range(NT+1):
  for i in range(NS+1):vs.append(wk(schirm(i/NS*2-1,j/NT)))
fs=[(j*(NS+1)+i,j*(NS+1)+i+1,(j+1)*(NS+1)+i+1,(j+1)*(NS+1)+i) for j in range(NT) for i in range(NS)]
o=neu('Schirm',vs,fs,'kappe');mod(o,'SOLIDIFY',thickness=.0036,offset=0);mod(o,'SUBSURF',levels=1,render_levels=1);up=QK@Vector((0,0,.0021))
for t_ in(.16,.30,.44,.58,.72,.86,.96):
  P=[wk(schirm(-.94+1.88*k/110,t_))+up for k in range(111)]
  for k in range(0,109,2):naht(P[k:k+2],.00032,'faden')
# ---------- Haare: einzelne Strähnen unter der Kappe zum Zopf
HM=haarmat('p_haar2',.46,.55,.34);ZO=Vector((0,yh-.004,ez-.004));STR=[];R=random.Random(11);zohr=ez-.010
fl=[]
for f in K.data.polygons:
  c=lk(f.center)
  if c.z<ez-.085 or f.center.z<1.45:continue
  seite=abs(c.x);v=c.y
  an=(v>.012 and c.z>ez-.012+max(0,.040-v)*.9) or (v>.045 and c.z>ez-.062) or (-.050<v<=.012 and c.z>ez+.006+(.012-v)*.30 and seite>.042)
  if an and not(seite>.066 and -.045<c.z-ez<.022 and -.012<v<.036):fl.append(f)
ku=[];su=0
for f in fl:su+=f.area;ku.append(su)
print('HAARFLAECHE',len(fl),su)
from bisect import bisect
def zufall():
  f=fl[min(len(fl)-1,bisect(ku,R.random()*su))];V=[K.data.vertices[i].co for i in f.vertices];a,b=R.random(),R.random();return (V[0]*(1-a)+V[1]*a)*(1-b)+((V[3] if len(V)>3 else V[0])*(1-a)+V[2]*a)*b
def an_haut(q,ab_):
  h,n,_i,d=bh.find_nearest(q)
  return h+n*ab_ if h and ((q-h).dot(n)<ab_ or d<.03) else q
for _ in range(30000):
  c=zufall();l0=lk(c);zi=ZO+Vector((R.gauss(0,.006),0,R.gauss(0,.006)));P=[];ab_=R.uniform(.0008,.0060);wx=R.gauss(0,.0035);n=14
  for j in range(n):
    u=j/(n-1);q=l0.lerp(zi,u)+Vector((l0.x*.35*math.sin(math.pi*u),0,(-.010 if l0.z<ez+.01 else .004)*math.sin(math.pi*u)+wx*math.sin(math.pi*u)));w=wk(q);w=an_haut(w,ab_*min(1,.2+u*5)*(1+.6*u))
    lq=lk(w);
    if lq.z>zr(math.atan2(lq.y-mi_.y,lq.x))-.002:w=an_haut(w,.0009)
    P.append(w)
  P[-1]=wk(zi);STR.append(P)
BU=[(R.gauss(0,1),R.gauss(0,1),R.uniform(.72,1.12),R.random()*6.28,R.uniform(.5,1.4)) for _ in range(46)]
for _ in range(17000):  # Zopf aus Büscheln, die nach unten auseinanderlaufen
  b=BU[int(R.random()*46)];a=R.random()*6.283;q=math.sqrt(R.random());L=.27*b[2]*R.uniform(.80,1.03);sx,sz=math.cos(a)*q,math.sin(a)*q;wild=R.gauss(0,1)*(3.2 if R.random()<.06 else 1);P=[];z0=wk(ZO)
  for j in range(16):
    u=j/15;au_=u**1.5;ei=.0070*(1-.55*u);bx=b[0]*(.0045+.0135*au_);by=b[1]*(.0035+.0100*au_);we=.0055*math.sin(u*7*b[4]+b[3])*u
    P.append(z0+Vector((bx+sx*ei+we+wild*.0035*au_+.010*u*u,.006+.040*math.sin(min(1,u*2.4)*math.pi/2)-.022*u*u+by+sz*ei+.6*we,.008*math.sin(min(1,u*3.2)*math.pi)-L*max(0,u-.05)**1.08+wild*.002*u)))
  STR.append(P)
haare('Haar',STR,.000048,.000022,HM)
LS=[]
for _ in range(420):  # lose Härchen am Ansatz und Zopf
  c=zufall();l0=lk(c)
  if l0.z>ez+.03 and R.random()<.8:continue
  n=bh.find_nearest(c)[1];d=(n*.7+Vector((R.gauss(0,.35),R.uniform(-.2,.6),R.gauss(-.2,.35)))).normalized();L=R.uniform(.015,.045);LS.append([c+d*L*u+Vector((0,.2*L*u*u,-.75*L*u*u)) for u in(0,.2,.4,.6,.8,1)])
for x in(1,-1):  # Schläfensträhnen vor dem Ohr
  for b_ in range(4):
    s0=Vector((x*(.068-.002*b_),-.024+.008*b_,ez+.024));ph=R.random()*6;Lb=R.uniform(.045,.095)*(1 if x>0 else .7)
    for _ in range(26):
      o_=Vector((R.gauss(0,.0014),R.gauss(0,.0034),R.gauss(0,.002)));lf=R.uniform(.7,1.05)*Lb;P=[];fz=R.gauss(0,1)
      for j in range(12):
        u=j/11;g=Vector((x*(.007*math.sin(u*2.6)+.0015*fz*u),(.010*math.sin(u*3.2+ph)+.003*fz*u*u)+.010*u,0));w=wk(s0+o_*(1+.8*u)+g)+Vector((0,0,-lf*u));P.append(an_haut(w,.0016+.004*u) if u>0 else w)
      LS.append(P)
haare('LoseHaare',LS,.000042,.000016,HM)
bpy.ops.mesh.primitive_torus_add(major_radius=.0105,minor_radius=.0042,location=wk(ZO+Vector((0,.008,0))),rotation=(math.radians(80),0,0));setm(C.object,'gurt').name='Haargummi'
# Arbeitshandschuhe: Strick mit beschichteter Handfläche (Kitze fasst man nie mit bloßen Händen an)
gm,gt,gp_=nt('s_handschuh');tc=gt.nodes.new('ShaderNodeTexCoord');wv=gt.nodes.new('ShaderNodeTexWave');wv.inputs['Scale'].default_value=210;wv.inputs['Distortion'].default_value=1.2;gt.links.new(tc.outputs['Object'],wv.inputs['Vector']);gb=gt.nodes.new('ShaderNodeBump');gb.inputs['Distance'].default_value=.0006;gb.inputs['Strength'].default_value=.8;gt.links.new(wv.outputs['Fac'],gb.inputs['Height']);gt.links.new(gb.outputs[0],gp_.inputs['Normal']);gf=gt.nodes.new('ShaderNodeTexNoise');gf.inputs['Scale'].default_value=34;gf.inputs['Detail'].default_value=8;gt.links.new(tc.outputs['Object'],gf.inputs['Vector']);gr_=gt.nodes.new('ShaderNodeValToRGB');gr_.color_ramp.elements[0].position=.38;gr_.color_ramp.elements[0].color=(.12,.095,.055,1);gr_.color_ramp.elements[1].position=.60;gr_.color_ramp.elements[1].color=(.36,.33,.26,1);gt.links.new(gf.outputs[0],gr_.inputs[0]);gt.links.new(gr_.outputs[0],gp_.inputs['Base Color']);gp_.inputs['Roughness'].default_value=.95;gp_.inputs['Sheen Weight'].default_value=.4
K.data.materials.append(gm);gi=len(K.data.materials)-1;gv=set()
for p_ in K.data.polygons:
  for s in 'LR':
    d=(hz[s]-ell[s]).normalized();q=p_.center-hz[s]
    if q.length<.24 and q.dot(d)>-.045 and p_.center.y<-.12:p_.material_index=gi;gv|=set(p_.vertices)
bm=bmesh.new();bm.from_mesh(K.data);bm.verts.ensure_lookup_table();bm.normal_update()
G__=[bm.verts[i] for i in gv]
for v in G__:v.co+=v.normal*(.0021+.0011*noise.noise(v.co*85))
bm.to_mesh(K.data);bm.free()
# Aufdruck auf dem Rücken
C.view_layer.update();bw2=BVHTree.FromObject(WE,C.evaluated_depsgraph_get())
for tx,z0,gr__ in(('KITZ',1.330,.046),('RETTUNG',1.293,.0295)):
  cu=D.curves.new('Druck','FONT');cu.body=tx;cu.size=gr__;cu.align_x='CENTER';cu.offset=.0007;ob_=D.objects.new('Druck',cu);S.collection.objects.link(ob_);C.view_layer.update();me=D.meshes.new_from_object(ob_.evaluated_get(C.evaluated_depsgraph_get()));D.objects.remove(ob_)
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=bm.faces)
  for _ in range(5):bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.006],cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
  for v in bm.verts:
    h=bw2.ray_cast(Vector((-v.co.x,1,z0+v.co.y)),Vector((0,-1,0)))[0];v.co=(h+Vector((0,.0016,0))) if h else Vector((-v.co.x,.12,z0+v.co.y))
  bm.to_mesh(me);bm.free();o=D.objects.new('Druck',me);S.collection.objects.link(o);setm(o,'gurt')
# Haut unter der Kleidung verstecken
K.data.materials.append(Mt['jacke']);nk_=len(K.data.materials)-1
for p_ in K.data.polygons:
  c=p_.center
  if (c.z<1.50 and min((c-hz[s]).length for s in 'LR')>.13 and abs(c.x)>.10 and c.y>-.17) or (c.z<1.40 and abs(c.x)<.16 and c.y>-.16):p_.material_index=nk_
bm=bmesh.new();bm.from_mesh(K.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==nk_],context='FACES');bm.to_mesh(K.data);bm.free()
Mt['zip'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.45;Mt['zip'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.17,.17,1)
exec(ab('# ---------- Rucksack','# ---------- Weste:'))
exec(ab('# ---------- Fernsteuerung mit Bildschirm','# alles unter ein Leerobjekt'))
for n in('Human','HaareH'):
  if n in D.objects:D.objects.remove(D.objects[n])
for o in list(D.objects):
  if o.type in('ARMATURE','LIGHT','CAMERA') or o.name.startswith(('ziel','pol','Auge') ) and o.name!='Augen':D.objects.remove(o)
W=D.objects.new('PILOT',None);S.collection.objects.link(W)
for o in D.objects:
  if o.parent is None and o is not W:o.parent=W
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath='/home/claude/mh/anna_neu.blend');print('FERTIG',len(D.objects))
