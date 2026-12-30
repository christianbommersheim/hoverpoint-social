# „Wer fliegt morgen?“ als eine Kamerafahrt – Blender/Cycles. python3 scene.py prev 0,40,120 | python3 scene.py render A E
import bpy,math,random,sys,os,time
from mathutils import Vector
sys.argv=[a for a in sys.argv];MODE=sys.argv[1]
FPS=30;BAR=1.9721;T0=2*BAR            # Einsatz nach zwei Takten
fr=lambda t:t*FPS+1
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;C=bpy.context.collection;R=random.Random(4)
bar=lambda n:T0+n*BAR
HK=os.environ.get('HK')=='1';VOR=2*1.96721 if HK else 0  # langer Einstieg: Szenenzeit beginnt vor 0
# ---------- Materialien
def mat(n,col,rough=.5,metal=0,emit=0,coat=0,trans=0):
  m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];i=b.inputs
  c=tuple(((int(col[k:k+2],16)/255+.055)/1.055)**2.4 for k in(1,3,5))+(1,)
  i['Base Color'].default_value=c;i['Roughness'].default_value=rough;i['Metallic'].default_value=metal;i['Coat Weight'].default_value=coat
  if emit:i['Emission Color'].default_value=c;i['Emission Strength'].default_value=emit
  if trans:i['Alpha'].default_value=1-trans
  return m
M=dict(floor=mat('floor','#061C22',.3,.0,coat=.3),slab=mat('slab','#0B2A32',.35,coat=.4),grass=mat('grass','#3E5A38',.95),yard=mat('yard','#8D9594',.8),road=mat('road','#3A4448',.75),
 wall=mat('wall','#E7E3DA',.65),wall2=mat('wall2','#C9CFCE',.6),roof=mat('roof','#3F5057',.45,.3),glass=mat('glass','#0E3A44',.08,.2,coat=1),steel=mat('steel','#AEB8BB',.28,.9),
 red=mat('red','#D9533A',.5),teal=mat('teal','#12A5B8',.4),amber=mat('amber','#F2A900',.45),dark=mat('dark','#14181B',.35,.2,coat=.5),leaf=mat('leaf','#3F6B3C',.9),leaf2=mat('leaf2','#58793A',.9),leaf3=mat('leaf3','#6B6B30',.9),trunk=mat('trunk','#5A4232',.9),pv=mat('pv','#0A1E3C',.12,.3,coat=1),
 glowT=mat('glowT','#1CC3D8',.5,emit=9),glowA=mat('glowA','#FFB52E',.5,emit=7),glowW=mat('glowW','#FFE2AE',.5,emit=5),glowR=mat('glowR','#FF3B30',.5,emit=14),rot=mat('rot','#20262A',.4,trans=.78),scanm=mat('scanm','#12B4C8',.35,emit=.75,trans=.12),win=mat('win','#FFD79A',.4,emit=1.6))
def tex(n,strength=1.0):
  im=bpy.data.images.load(os.path.abspath(f'tex/{n}.png'));m=bpy.data.materials.new('T'+n);m.use_nodes=True;t=m.node_tree;t.nodes.clear()
  o=t.nodes.new('ShaderNodeOutputMaterial');x=t.nodes.new('ShaderNodeTexImage');x.image=im;x.interpolation='Cubic';x.extension='EXTEND';e=t.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=strength;g=t.nodes.new('ShaderNodeBsdfTransparent');k=t.nodes.new('ShaderNodeMixShader')
  L=t.links.new;L(x.outputs[0],e.inputs[0]);L(x.outputs[1],k.inputs[0]);L(g.outputs[0],k.inputs[1]);L(e.outputs[0],k.inputs[2]);L(k.outputs[0],o.inputs[0]);return m,im.size
# ---------- Bausteine
def link(o,p=None):
  C.objects.link(o)
  if p:o.parent=p
  return o
def empty(n,loc=(0,0,0),p=None,rot=(0,0,0)):
  o=bpy.data.objects.new(n,None);o.location=loc;o.rotation_euler=rot;return link(o,p)
ME={}
def box(n,sx,sy,sz,loc,m,p=None,bev=.02,rot=0): # Ursprung unten Mitte
  k=('b',round(sx,3),round(sy,3),round(sz,3),m,bev)
  if k not in ME:
    import bmesh
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts);bmesh.ops.translate(bm,vec=(0,0,sz/2),verts=bm.verts)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,sx/3,sy/3,sz/3),segments=2,affect='EDGES',profile=.6)
    me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();me.materials.append(M[m]);ME[k]=me
  o=bpy.data.objects.new(n,ME[k]);o.location=loc;o.rotation_euler=(0,0,rot);return link(o,p)
def cyl(n,r,h,loc,m,p=None,r2=None,seg=40,smooth=True):
  k=('c',r,h,m,r2,seg)
  if k not in ME:
    import bmesh
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h);bmesh.ops.translate(bm,vec=(0,0,h/2),verts=bm.verts)
    me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();me.materials.append(M[m])
    for q in me.polygons:q.use_smooth=len(q.vertices)==4 and smooth
    ME[k]=me
  o=bpy.data.objects.new(n,ME[k]);o.location=loc;return link(o,p)
def ball(n,r,loc,m,p=None,sub=2):
  k=('s',r,m,sub)
  if k not in ME:
    import bmesh
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r);me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();me.materials.append(M[m]);[setattr(q,'use_smooth',True) for q in me.polygons];ME[k]=me
  o=bpy.data.objects.new(n,ME[k]);o.location=loc;return link(o,p)
def plane(t,w,loc,p=None,rot=(0,0,0),h=None,strength=1.18): # steht senkrecht, Blick nach -y; w = Breite
  m,sz=tex(t,strength);h=h or w*sz[1]/sz[0]
  me=bpy.data.meshes.new(t);me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]);uv=me.uv_layers.new();[setattr(uv.data[i],'uv',c) for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)])];me.materials.append(m)
  o=bpy.data.objects.new(t,me);o.location=loc;o.rotation_euler=rot;o['h']=h;o.visible_shadow=False;return link(o,p)
# ---------- Animation (Schlüssel mit fertigen Kurven)
def eout(x):return 1-(1-x)**4
def eio(x):return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2
def back(x):c=1.45;return 1+(c+1)*(x-1)**3+c*(x-1)**2
def key(o,path,t,v):
  setattr(o,path,v);o.keyframe_insert(path,frame=fr(t))
def lin(o):
  ad=o.animation_data
  if not ad or not ad.action:return
  for l in ad.action.layers:
    for s in l.strips:
      for cb in s.channelbags:
        for f in cb.fcurves:
          for k in f.keyframe_points:k.interpolation='LINEAR'
def anim(o,path,t0,d,a,b,ease=eout,n=10):
  for i in range(n+1):
    x=i/n;e=ease(x);key(o,path,t0+d*x,tuple(p+(q-p)*e for p,q in zip(a,b)))
def rise(o,t,d=.55):
  s=tuple(o.scale);anim(o,'scale',t,d,(s[0]*.6,s[1]*.6,.0001),s,back);lin(o)
  for q in [o]+list(o.children_recursive):vis(q,t)
def vis(o,a=None,b=None):
  if a is not None:
    o.hide_render=True;o.keyframe_insert('hide_render',frame=0);o.hide_render=False;o.keyframe_insert('hide_render',frame=round(fr(a)))
  if b is not None:
    if a is None:o.hide_render=False;o.keyframe_insert('hide_render',frame=0)
    o.hide_render=True;o.keyframe_insert('hide_render',frame=round(fr(b)))
def fly(o,t,frm,d=.6,ease=eout):
  l=tuple(o.location);anim(o,'location',t,d,tuple(a+b for a,b in zip(l,frm)),l,ease);lin(o);vis(o,t)
# ---------- Boden und Sockel
def struktur(m,sc=14,am=.35,ro=.12,bump=0):
  t=m.node_tree;p=t.nodes['Principled BSDF'];c=tuple(p.inputs['Base Color'].default_value);rr=p.inputs['Roughness'].default_value
  co=t.nodes.new('ShaderNodeTexCoord');no=t.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=sc;no.inputs['Detail'].default_value=6;t.links.new(co.outputs['Object'],no.inputs['Vector'])
  ra=t.nodes.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].position=.3;ra.color_ramp.elements[1].position=.7;ra.color_ramp.elements[0].color=tuple(v*(1-am) for v in c[:3])+(1,);ra.color_ramp.elements[1].color=tuple(min(1,v*(1+am)) for v in c[:3])+(1,)
  t.links.new(no.outputs[0],ra.inputs[0]);t.links.new(ra.outputs[0],p.inputs['Base Color'])
  mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=max(0,rr-ro);mr.inputs['To Max'].default_value=min(1,rr+ro);t.links.new(no.outputs[0],mr.inputs[0]);t.links.new(mr.outputs[0],p.inputs['Roughness'])
  if bump:b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.02;t.links.new(no.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],p.inputs['Normal'])
  return m
def leafmat(n,c,tr=.45,am=.3):
  m=struktur(mat(n,c,.62),3,am,.1);t=m.node_tree;o=t.nodes['Material Output'];p=t.nodes['Principled BSDF'];q=t.nodes.new('ShaderNodeBsdfTranslucent');oi=t.nodes.new('ShaderNodeObjectInfo');hs=t.nodes.new('ShaderNodeHueSaturation');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=.475;mr.inputs['To Max'].default_value=.515
  src=p.inputs['Base Color'].links[0].from_socket;at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='rnd';ad=t.nodes.new('ShaderNodeMath');ad.operation='ADD';t.links.new(oi.outputs['Random'],ad.inputs[0]);t.links.new(at.outputs['Fac'],ad.inputs[1]);fr_=t.nodes.new('ShaderNodeMath');fr_.operation='FRACT';t.links.new(ad.outputs[0],fr_.inputs[0]);t.links.new(fr_.outputs[0],mr.inputs[0]);t.links.new(mr.outputs[0],hs.inputs['Hue']);v2=t.nodes.new('ShaderNodeMapRange');v2.inputs['To Min'].default_value=.7;v2.inputs['To Max'].default_value=1.25;t.links.new(fr_.outputs[0],v2.inputs[0]);t.links.new(v2.outputs[0],hs.inputs['Value']);t.links.new(src,hs.inputs['Color']);t.links.new(hs.outputs[0],p.inputs['Base Color'])
  ga=t.nodes.new('ShaderNodeGamma');ga.inputs[1].default_value=.72;t.links.new(hs.outputs[0],ga.inputs[0]);t.links.new(ga.outputs[0],q.inputs[0]);k=t.nodes.new('ShaderNodeMixShader');k.inputs[0].default_value=tr
  t.links.new(p.outputs[0],k.inputs[1]);t.links.new(q.outputs[0],k.inputs[2]);t.links.new(k.outputs[0],o.inputs[0]);return m
M['g1']=leafmat('g1','#5B7032',.5);M['g2']=leafmat('g2','#78863C',.5);M['g3']=leafmat('g3','#A6975A',.5)
M['n1']=leafmat('n1','#22402A',.22);M['n2']=leafmat('n2','#2B4A2A',.22);M['n3']=leafmat('n3','#38512A',.25)
M['leaf']=leafmat('leaf','#4A6428',.4);M['leaf2']=leafmat('leaf2','#66702C',.4);M['leaf3']=leafmat('leaf3','#7C7030',.4)
M['trunk']=struktur(mat('trunk','#4A3526',.9),22,.4,.05,.5);M['erde']=struktur(mat('erde','#4C5230',.95),2.2,.45,.04,.4)
M['wall']=struktur(mat('wall','#CFC7B4',.75),5,.16,.12,.25);M['wall2']=struktur(mat('wall2','#B9B1A0',.7),6,.18,.12,.25);M['roof']=struktur(mat('roof','#3C4548',.6),8,.25,.15,.2);M['yard']=struktur(mat('yard','#6B6C66',.85),7,.25,.1,.3);M['road']=struktur(mat('road','#3A3D3E',.8),12,.3,.15,.3)
M['steel']=struktur(mat('steel','#9AA3A6',.32,metal=1),9,.2,.14);M['teal']=struktur(mat('teal','#0E8FA3',.35,coat=.4),9,.15,.1);M['red']=struktur(mat('red','#B23327',.5),9,.2,.1);M['glass']=mat('glass','#0B1A20',.06,coat=1);M['amber']=mat('amber','#E0982A',.3,coat=.6)
M['win']=mat('win','#FFC477',.4,emit=2.2)
D=empty('Diorama')
from mathutils import noise as NZ
def hoehe(x,y):
  d=math.hypot(x,y*.9);u=min(1,max(0,(d-4.6)/9))*(min(1,max(0,abs(x-1.35)-.5)/2.5) if y<2 else 1);u=u*u*(3-2*u);h=NZ.fractal(Vector((x*.045+3,y*.045+7,0)),1,2,4)
  return u*(1.1*h+.5)*(.35 if y<0 else 1)+0 if y<0 else _berg(x,y,u,h)
def _berg(x,y,u,h):
  berg=max(0,(y-9)/26);return u*(1.1*h+.5+2.6*berg*(.55+.6*NZ.noise(Vector((x*.05+1.7,4,0))))) 
def boden():
  n=190;vs=[];fs=[]
  for j in range(n+1):
    for i in range(n+1):
      a=(i/n*2-1);b=j/n;x=math.copysign(abs(a)**1.7,a)*46;y=-34+86*b**1.45;vs.append((x,y,hoehe(x,y)))
  for j in range(n):
    for i in range(n):k=j*(n+1)+i;fs.append((k,k+1,k+n+2,k+n+1))
  me=bpy.data.meshes.new('boden');me.from_pydata(vs,[],fs);me.materials.append(M['erde']);[setattr(p,'use_smooth',True) for p in me.polygons];link(bpy.data.objects.new('boden',me),None)
boden()
_v=lambda *a:[vis(o,T0-.25) for o in a]
box('yard',4.3,3.1,.03,(-.1,.2,.012),'yard',D);box('road',.62,16,.034,(1.35,-8.25,.012),'road',D);box('road2',4.9,.5,.034,(-.1,-1.62,.013),'road',D)
for i in range(46):box('ml',.03,.2,.004,(1.35,-15.6+i*.34,.047),'wall',D,bev=0)
B=[]
def b_(*a,**k):o=box(*a,**k);B.append(o);return o
def c_(*a,**k):o=cyl(*a,**k);B.append(o);return o
# Kesselhaus (hoch), Maschinenhalle (Dach wird inspiziert), Büro
b_('halle',2.5,1.5,.82,(-.35,-.15,.03),'wall',D)
for i in range(11):b_('pil',.05,.05,.84,(-.35-1.2+i*.24,-.915,.03),'wall2',D,bev=.008)
b_('band',2.36,.03,.2,(-.35,-.905,.42),'glass',D,bev=.005)
b_('dach',2.62,1.62,.06,(-.35,-.15,.85),'roof',D)
for i in range(6):b_('ober',.2,1.15,.07,(-.35-1.02+i*.41,-.15,.91),'glass',D,bev=.02)
b_('att',2.62,.05,.06,(-.35,-.94,.9),'wall2',D,bev=.01);b_('att',2.62,.05,.06,(-.35,.64,.9),'wall2',D,bev=.01)
b_('tor',.42,.04,.5,(.45,-.92,.03),'teal',D);b_('tor',.42,.04,.5,(-1.1,-.92,.03),'teal',D)
b_('kessel',1.25,1.15,1.95,(.05,1.18,.03),'wall2',D);b_('kesselb',1.29,1.19,.1,(.05,1.18,1.62),'teal',D);b_('kdach',1.33,1.23,.06,(.05,1.18,1.98),'roof',D)
for i in range(5):
  for j in range(3):b_('wk',.15,.03,.24,(-.4+i*.225,.605,.98+j*.0+.0+j*.0+(j*.3-.0) if j<2 else 1.02),'win' if (i*7+j*3)%4 else 'glass',D,bev=.004)
b_('silo_b',.9,.9,.05,(-1.5,1.35,.03),'yard',D)
for x,y in((-1.72,1.2),(-1.22,1.45)):c_('silo',.24,1.15,(x,y,.05),'steel',D);c_('silok',.24,.12,(x,y,1.2),'steel',D,r2=.05)
for x,h in((1.05,2.55),(1.42,2.2)):
  c_('kamin',.13,h,(x,1.2,.03),'wall',D,r2=.095)
  for z in(.78,.9):c_('kr',.125,.13,(x,1.2,h*z),'red',D,r2=.12)
  c_('kl',.02,.05,(x,1.2,h+.03),'glowR',D)
b_('buero',.8,.95,.62,(1.75,-.1,.03),'wall',D);b_('bueroD',.86,1.01,.05,(1.75,-.1,.65),'roof',D)
for i in range(3):
  for j in range(2):b_('wb',.17,.02,.16,(1.5+i*.25,-.585,.14+j*.27),'win' if (i+j)%2 else 'glass',D,bev=.004)
for i in range(3):
  for j in range(2):
    o=b_('pv',.21,.3,.02,(1.53+i*.23,-.28+j*.38,.73),'pv',D,bev=.004);o.rotation_euler=(.25,0,0)
for x in(-.5,-.2,.1,.4):c_('rohr',.045,.0+1.0,(x*.0+.75,.62+x*.0,.05),'steel',D,seg=16) if x==-.5 else None
# Fahrzeuge
def car(x,y,rot,col,L=.42,H=.13):
  g=empty('car',(x,y,.05),D,(0,0,rot));box('k',L,.18,H,(0,0,.03),col,g,bev=.03);box('kab',L*.42,.165,H*.8,(L*.08,0,H+.02),'dark',g,bev=.03)
  for a in(-1,1):
    for b in(-1,1):o=cyl('r',.038,.03,(a*L*.3,b*.085,.035),'dark',g,seg=16);o.rotation_euler=(math.pi/2,0,0)
  B.append(g);return g
car(1.0,-1.1,0,'teal',.5,.17);car(.5,-1.62,math.pi,'wall');car(-1.75,-1.1,.0,'amber');car(-1.75,-.75,.0,'wall')
# Bäume, Zaun, Lampen
def leafmesh(k,m):
  import bmesh
  rr=random.Random(k*7+1);bm=bmesh.new()
  for i in range(1500):
    d=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1))).normalized();q=(.62+.45*rr.random()**.6)*(1+.32*NZ.noise(d*1.9+Vector((k*9,0,0))));p=d*q
    n=(d+Vector((rr.uniform(-.8,.8),rr.uniform(-.8,.8),rr.uniform(-.3,.9)))).normalized();u=n.orthogonal().normalized();a=rr.random()*6.28;w=n.cross(u);e1=(u*math.cos(a)+w*math.sin(a));e2=n.cross(e1);l=rr.uniform(.09,.17)
    v=[bm.verts.new(p+e1*l),bm.verts.new(p+e2*l*.5),bm.verts.new(p-e1*l),bm.verts.new(p-e2*l*.5)];bm.faces.new(v)
  me=bpy.data.meshes.new('lm');bm.to_mesh(me);bm.free();me.materials.append(M[m]);return me
LM=[leafmesh(k,['leaf','leaf2','leaf3'][k%3]) for k in range(9)]
def tree(x,y,s):
  g=empty('tree',(x,y,.02),D);g.scale=(s,s,s);cyl('st',.022,.3,(0,0,0),'trunk',g,seg=8);kind=R.randrange(3);tall=R.random()<.3
  for i in range(3 if tall else 5):
    o=bpy.data.objects.new('l',LM[kind+3*R.randrange(3)]);a=i*2.4+x*9;q=.10*(i>0)*(not tall);e=(.12 if tall else .125)*(1-.13*i)*(1.15 if i==0 else 1);o.scale=(e,e,e*1.05);o.location=(math.cos(a)*q,math.sin(a)*q,.3+(.13 if tall else .05)*i);o.rotation_euler=(R.random()*6,R.random()*6,0);link(o,g)
  B.append(g)
def con(k,fein=1):
  import bmesh
  rr=random.Random(40+k);bm=bmesh.new();n=int((210 if fein else 70));mi=['n1','n2','n1','n3'][k%4]
  for i in range(n):
    f=(i+rr.random())/n;z=.10+.88*f;L=(.215*(1-f)**.8+.018)*rr.uniform(.72,1.12);a=i*2.39996+rr.uniform(-.3,.3);ca,sa=math.cos(a),math.sin(a);dr=.32+.35*(1-f);w=L*.30
    def P(u,q,o=0):
      zz=z-dr*L*u*u+.10*L*u+o-abs(q)*.22;return (ca*L*u-sa*q,sa*L*u+ca*q,zz)
    seg=6 if fein else 3
    for s_ in(-1,1):
      for j in range(seg):
        u0=j/seg;u1=min(1,u0+.30);ww=w*(1-u0*.75)*rr.uniform(.75,1.2);v=[bm.verts.new(P(u0,0)),bm.verts.new(P(min(1,u0+1/seg),0)),bm.verts.new(P(u1,s_*ww,-.006))];bm.faces.new(v)
  me=bpy.data.meshes.new('con');bm.to_mesh(me);bm.free();me.materials.append(M[mi]);return me
CF=[con(20+k,0) for k in range(4)]
for i in range(5200):
  y=5+34*R.random()**1.3;x=R.uniform(-1,1)*(6+y*.75)
  if NZ.noise(Vector((x*.16+5,y*.16,2)))<-.02 or math.hypot(x,y)<5.2:continue
  o=bpy.data.objects.new('nf',CF[R.randrange(4)]);h=.75+.5*R.random();o.scale=(h*1.15,h*1.15,h);o.location=(x,y,hoehe(x,y)-.03);o.visible_shadow=False;o.rotation_euler=(0,0,R.random()*6.28);link(o,None)
def kurz(k):
  import bmesh
  rr=random.Random(300+k);bm=bmesh.new()
  for i in range(30):
    a=rr.random()*6.283;q=.10*math.sqrt(rr.random());x,y=math.cos(a)*q,math.sin(a)*q;h=.03+.05*rr.random();b=rr.random()*6.283;le=.01+.03*rr.random();w=.0018;dx,dy=math.cos(b),math.sin(b);bm.faces.new([bm.verts.new((x-dy*w,y+dx*w,0)),bm.verts.new((x+dy*w,y-dx*w,0)),bm.verts.new((x+dx*le,y+dy*le,h))])
  me=bpy.data.meshes.new('kurz');bm.to_mesh(me);bm.free();me.materials.append(M[['g1','g2','g1'][k]]);return me
KU=[kurz(k) for k in range(3)]
for i in range(19000):
  y=-13+20*R.random();x=R.uniform(-1,1)*(5.2+max(0,y+4)*.35)
  if -2.3<x<2.1 and -1.95<y<1.8 or (1.0<x<1.7 and y<0):continue
  o=bpy.data.objects.new('kg',KU[R.randrange(3)]);s_=.7+R.random()*.8;o.scale=(1.15,1.15,s_);o.location=(x,y,hoehe(x,y));o.rotation_euler=(0,0,R.random()*6.28);link(o,None)
# ---------- Gras und fernen Wald zu wenigen Netzen zusammenfassen (sonst 27 s Einlesen je Bild)
import numpy as np
def buendeln(pre,groesse):
  bpy.context.view_layer.update();gr={}
  for o in [o for o in C.objects if o.name.split('.')[0]==pre]:gr.setdefault((o.data.name,round(o.location.x/groesse),round(o.location.y/groesse)),[]).append(o)
  cache={};nn=0
  for (dn,_,_),L in gr.items():
    if dn not in cache:
      m=bpy.data.meshes[dn];v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);li=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',li);ls=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('loop_start',ls);cache[dn]=(v.reshape(-1,3),li,ls,m.materials[0])
    v,li,ls,ma=cache[dn];k=len(L);V=np.empty((k,len(v),3),np.float32);rn=np.random.default_rng(len(gr)+nn).random(k).astype(np.float32)
    for i,o in enumerate(L):M4=np.array(o.matrix_world,np.float32);V[i]=v@M4[:3,:3].T+M4[:3,3]
    me=bpy.data.meshes.new('b');me.vertices.add(k*len(v));me.vertices.foreach_set('co',V.ravel());me.loops.add(k*len(li));me.loops.foreach_set('vertex_index',(li[None]+np.arange(k,dtype=np.int32)[:,None]*len(v)).ravel());me.polygons.add(k*len(ls));me.polygons.foreach_set('loop_start',(ls[None]+np.arange(k,dtype=np.int32)[:,None]*len(li)).ravel())
    a=me.attributes.new('rnd','FLOAT','POINT');a.data.foreach_set('value',np.repeat(rn,len(v)));me.materials.append(ma);me.update(calc_edges=False);vs_=L[0].visible_shadow
    o=bpy.data.objects.new('bund',me);o.visible_shadow=vs_;link(o,None);nn+=1
  bpy.data.batch_remove([o for L in gr.values() for o in L]);print(pre,'->',nn,'Netze',flush=True)
buendeln('kg',2.4);buendeln('nf',9)
n=0
while n<62:
  a=R.random()*6.283;q=2.45+R.random()*.82;x,y=math.cos(a)*q,math.sin(a)*q
  if abs(x-1.35)<.5 and y<0 or (abs(x)<2.35 and abs(y+1.62)<.4) or (y<-1.9 and R.random()<.5):continue
  tree(x,y,.62+R.random()*.75);n+=1
for i in range(26):
  x=R.choice((-1,1))*R.uniform(.75,4.5)+1.35;y=R.uniform(-12.5,-4)
  if abs(x-1.35)>.7 and not(-1.2<x<3.2 and y>-9):tree(x,y,.8+R.random()*.8)
for x in(-2.0,-1.0,0,.95):
  g=empty('la',(x,-1.3,.03),D);cyl('m',.012,.52,(0,0,0),'steel',g,seg=10);box('k',.1,.05,.02,(0,-.04,.52),'glowW',g,bev=.004);B.append(g)
_v(*[o for o in D.children if o.name.split('.')[0] in('yard','road','road2','ml')])
# Aufbau auf dem Einsatz: von innen nach außen
for o in B:
  d=math.hypot(o.location.x+.3,o.location.y);rise(o,T0+.05+d*.23+(.1 if 'kamin' in o.name or o.name[0]=='k' else 0)+R.random()*.07+max(0,o.location.z-.1)*.2,.5)
D.location=(0,0,-1.6);anim(D,'location',T0-.25,.85,(0,0,-1.6),(0,0,0),eout);lin(D)
# ---------- Drohnen
M['mot']=mat('mot','#1B1F22',.35,metal=.6);M['lens']=mat('lens','#05080C',.04,coat=1);M['schale']=mat('schale','#DfE4E4',.32,coat=.5);M['teal2']=mat('teal2','#10AEC4',.35,coat=.4)
rt=bpy.data.materials.new('rotk');rt.use_nodes=True;_t=rt.node_tree;_o=_t.nodes['Material Output'];_a=_t.nodes.new('ShaderNodeBsdfTransparent');_b=_t.nodes.new('ShaderNodeBsdfDiffuse');_b.inputs[0].default_value=(.10,.10,.10,1);_m=_t.nodes.new('ShaderNodeMixShader');_m.inputs[0].default_value=.34;_t.links.new(_a.outputs[0],_m.inputs[1]);_t.links.new(_b.outputs[0],_m.inputs[2]);_t.links.new(_m.outputs[0],_o.inputs[0]);M['rotk']=rt
def drone(s=1,m=None):
  g=empty('dr');box('body',.15,.27,.062,(0,.005,-.022),'schale',g,bev=.03);box('top',.105,.17,.03,(0,.03,.028),'schale',g,bev=.014);box('naht',.154,.274,.005,(0,.005,.006),'mot',g,bev=.002);box('str',.03,.12,.004,(0,.04,.057),'teal2',g,bev=.002)
  box('nase',.10,.03,.036,(0,-.122,-.008),'mot',g,bev=.012)
  for x in(-.03,.03):ball('sen',.0115,(x,-.136,.012),'lens',g,3)
  box('gim',.05,.035,.012,(0,-.10,-.036),'mot',g,bev=.005);box('gim2',.008,.03,.045,(.034,-.112,-.072),'steel',g,bev=.003);box('kam',.05,.05,.044,(0,-.115,-.078),'mot',g,bev=.012)
  for q,l,mm in((.0185,.018,'steel'),(.015,.0215,'lens')):o=cyl('obj',q,l,(0,-.138,-.056),mm,g,seg=28);o.rotation_euler=(math.pi/2,0,0)
  for a in(-1,1):
    for c in(-1,1):
      v=Vector((a*.215,c*.2,.03));box('arm',.03,.235,.02,(a*.13,c*.12,-.002),'schale',g,bev=.009,rot=math.atan2(-a*.2,c*.2));cyl('mot',.025,.05,(v.x,v.y,-.004),'mot',g,seg=24);cyl('mk',.018,.012,(v.x,v.y,.046),'steel',g,seg=20);cyl('rotor',.135,.003,(v.x,v.y,.058),'rotk',g,seg=48).visible_shadow=False
      box('fuss',.012,.016,.05,(v.x,v.y,-.05),'mot',g,bev=.004);ball('led',.010,(v.x*1.02,v.y*1.02+(-.02 if c<0 else .02),-.012),'glowT' if c<0 else 'glowR',g,2)
  g.scale=(s,s,s);return g
def path(o,pts,bank=True,step=.1):
  # Catmull-Rom durch [t,x,y,z]
  def P(t):
    if t<=pts[0][0]:return Vector(pts[0][1:])
    for i in range(len(pts)-1):
      if t<=pts[i+1][0]:
        a,b=pts[i],pts[i+1];z=pts[max(0,i-1)];c=pts[min(len(pts)-1,i+2)];h=b[0]-a[0];u=(t-a[0])/h
        m0=(Vector(b[1:])-Vector(z[1:]))/max(b[0]-z[0],1e-3)*h;m1=(Vector(c[1:])-Vector(a[1:]))/max(c[0]-a[0],1e-3)*h
        return Vector(a[1:])*(2*u**3-3*u*u+1)+m0*(u**3-2*u*u+u)+Vector(b[1:])*(-2*u**3+3*u*u)+m1*(u**3-u*u)
    return Vector(pts[-1][1:])
  t=pts[0][0]
  while t<=pts[-1][0]+.001:
    p=P(t);v=(P(t+.05)-P(t-.05))/.1;p.z+=.012*math.sin(t*3.1);key(o,'location',t,p)
    if bank:key(o,'rotation_euler',t,(-max(-.35,min(.35,v.y*.16)),max(-.35,min(.35,v.x*.16)),0))
    t+=step
  lin(o);return P
# Hauptdrohne: schießt auf dem Einsatz an der Kamera vorbei, wartet am Startplatz, fliegt nach der Zusage das Dach ab
h1=drone(1.55,'wall2')
RX=[-1.35,-.95,-.55,-.15,.25,.62]
pts=[[T0-.25,1.3,-20.5,5.2],[T0+.12,.75,-16.6,4.55],[T0+.45,.3,-13.6,4.0],[T0+1.0,-.25,-8.2,3.2],[T0+1.7,-.6,-2.4,2.4],[T0+2.5,-.55,-.8,1.85],[bar(3.2),-.5,-.6,1.75],[bar(5.3),-.5,-.7,1.75],[bar(5.65),RX[0],-.8,1.72]]
tt=bar(5.65)
for i,x in enumerate(RX):
  y0,y1=(-.8,.52) if i%2==0 else (.52,-.8)
  if i:tt+=.2;pts.append([tt,x,y0,1.72])
  tt+=.42;pts.append([tt,x,y1,1.72])
pts+=[[tt+.7,.9,-1.1,1.9],[bar(8)+.6,.7,-1.25,2.0]]
path(h1,pts);[vis(q,T0-.3) for q in h1.children]
h2=drone(.8);path(h2,[[T0-.3,2,-8,1.5],[T0+.6,2.2,-3,2.2],[T0+1.6,1.9,.2,2.7],[T0+4,1.0,2.0,3.5],[T0+7,-1.2,1.6,3.3],[T0+10,-2.1,.2,2.6],[bar(8)+.6,-1.7,-1.4,2.4]]);[vis(q,T0-.3) for q in h2.children]
# Scanstreifen auf dem Dach
tt=bar(5.65)
for i,x in enumerate(RX):
  if i:tt+=.2
  o=box('scan',.34,1.44,.006,(x,-.15,.985),'scanm',D,bev=0);o.location.y=-.87 if i%2==0 else .57
  # wächst mit der Drohne
  me=o.data.copy();o.data=me
  for v in me.vertices:v.co.y+=.72*(1 if i%2==0 else -1)
  anim(o,'scale',tt,.42,(1,.001,1),(1,1,1),lambda x:x,6);lin(o);vis(o,tt);tt+=.42
# ---------- Bildschirme
PW=3.3;z=PW/560
def card(par,t,r,H,dz=.05,s=1.22):
  o=plane(t,r[2]*z,((r[0]+r[2]/2-280)*z,-dz,(H/2-r[1]-r[3]/2)*z),par,strength=s);return o
c1=empty('Cockpit',(-1.5,2.75,2.95),None,(-.06,0,.2));H1=678;b1=plane('base1',PW,(0,0,0),c1)
c2=empty('Piloten',(2.45,2.35,3.0),None,(-.06,0,-.38));H2=755;b2=plane('base2',PW,(0,0,0),c2)
q=T0+.75
for o,d in((b1,0),(b2,.35)):fly(o,q+d,(0,3.0,-1.2),.7)
seq=[('c_head',(2,2,556,56)),('c_tabs',(2,60,556,57)),('c_hello',(12,128,300,40)),('c_t1',(17,176,259,74)),('c_t2',(284,176,259,74)),('c_t3',(17,258,259,74)),('c_t4',(284,258,259,74)),('c_att',(17,348,526,179)),('c_last',(17,543,526,91))]
K={}
for i,(t,r) in enumerate(seq):K[t]=card(c1,t,r,H1);fly(K[t],q+.45+i*.1,((-1)**i*.7,-2.6,.35),.6)
seq=[('p_head',(2,2,556,56)),('p_tabs',(2,60,556,57)),('p_title',(12,124,540,44)),('p_jana',(17,172,526,154)),('p_tom',(17,338,526,206)),('p_mira',(17,555,526,154))]
for i,(t,r) in enumerate(seq):K[t]=card(c2,t,r,H2);fly(K[t],q+1.0+i*.1,((-1)**i*.7,-2.6,.35),.6)
def frame(par,r,H,m,w=.018,dz=.09):
  g=empty('fr',((r[0]+r[2]/2-280)*z,-dz,(H/2-r[1]-r[3]/2)*z),par);a,b=r[2]*z/2,r[3]*z/2
  for x,y,sx,sz in((0,b,2*a+w,w),(0,-b-w,2*a+w,w)):box('f',sx,w,sz,(x,0,y),m,g,bev=.006)
  for x in(-a,a):box('f',w,w,2*b,(x,0,-b),m,g,bev=.006)
  return g
def pulse(g,t,e):
  anim(g,'scale',t,.4,(1.5,1,1.9),(1,1,1),back);lin(g)
  for o in g.children:vis(o,t,e)
# Lücke hebt sich ab, danach Jana
anim(K['c_att'],'location',bar(2)-.1,.6,tuple(K['c_att'].location),tuple(Vector(K['c_att'].location)+Vector((0,-.38,0))),eout);lin(K['c_att'])
f1=frame(c1,(24,384,512,36),H1,'glowA',dz=.46);pulse(f1,bar(2)+.35,bar(6.0))
anim(K['p_jana'],'location',bar(4)-.35,.6,tuple(K['p_jana'].location),tuple(Vector(K['p_jana'].location)+Vector((0,-.38,0))),eout);lin(K['p_jana'])
f2=frame(c2,(17,172,526,154),H2,'glowT',dz=.44);pulse(f2,bar(4)+.05,99)
K['c_att'].hide_render=True;K['c_att'].keyframe_insert('hide_render',frame=round(fr(bar(6))));a2=card(c1,'c_att2',(17,348,526,143),H1);fly(a2,bar(6),(0,-.8,0),.5)
# Handy
ph=empty('Handy',(1.25,-2.75,1.5),None,(-.1,0,-.16));PWid=1.02;PH=PWid*1774/828
box('geh',PWid+.07,.085,PH+.07,(0,.055,-PH/2-.035),'dark',ph,bev=.1)
s1=plane('s_cockpit',PWid,(0,-.0,0),ph);s3=plane('s_phone3',PWid,(0,-.001,0),ph);s1.hide_render=True;s1.keyframe_insert('hide_render',frame=round(fr(bar(5)+.55)));vis(s3,bar(5)+.55)
pu=plane('push',PWid*1.22,(0,-.16,PH*.27),ph,strength=1.15);anim(pu,'scale',bar(4)+1.15,.4,(.2,1,.2),(1,1,1),back);lin(pu);vis(pu,bar(4)+1.15,bar(5)+.55)
[vis(q,bar(3.2)) for q in ph.children if q not in(s3,pu,s1)];s1.hide_render=True;s1.keyframe_insert('hide_render',frame=0);s1.hide_render=False;s1.keyframe_insert('hide_render',frame=round(fr(bar(3.2))))
base=Vector(ph.location);anim(ph,'location',bar(3.2),1.0,tuple(base+Vector((2.2,-1.5,-3))),tuple(base),eout);lin(ph)
# Signal von Jana zum Handy
cu=bpy.data.curves.new('sig','CURVE');cu.dimensions='3D';cu.bevel_depth=.022;cu.bevel_resolution=3;cu.resolution_u=48;sp=cu.splines.new('BEZIER');sp.bezier_points.add(1)
a,b=sp.bezier_points;a.co=(1.6,1.75,3.0);a.handle_left=a.co;a.handle_right=(.2,-1.2,3.9);b.co=(1.25,-2.8,2.1);b.handle_left=(1.0,-2.8,3.4);b.handle_right=b.co
cu.materials.append(M['glowT']);so=link(bpy.data.objects.new('sig',cu))
for t,s,e in((0,0,0),(bar(4)+.45,0,0),(bar(4)+.85,.15,.75),(bar(4)+1.15,.7,1),(bar(4)+1.35,1,1)):
  cu.bevel_factor_start=s;cu.keyframe_insert('bevel_factor_start',frame=fr(t));cu.bevel_factor_end=e;cu.keyframe_insert('bevel_factor_end',frame=fr(t))
vis(so,bar(4)+.45,bar(4)+1.36)
# ---------- Chaos (vor dem Einsatz), schwebt und wird weggeblasen
CH=[('xl',2.1,(-.15,-12.0,4.35),(-.12,.08,.22)),('b1',1.75,(-.55,-13.0,5.55),(0,-.1,.18)),('b2',1.75,(.75,-12.5,5.05),(.05,.06,-.3)),('note',.95,(1.0,-13.3,3.85),(-.2,-.12,-.35)),('b3',2.05,(-.35,-13.5,3.3),(.12,.05,.2)),('b4',1.7,(.55,-12.7,2.75),(.05,-.08,-.22))]
for i,(t,w,l,ro) in enumerate(CH):
  o=plane(t,w,l,None,ro);o.visible_shadow=True;l=Vector(l);out=Vector((l.x*7+(-1)**i*4,-6+i,(l.z-4.2)*6+R.random()*2))
  st=(-9 if i<2 else [0,0,-2.7,-1.5,-.2,1.0][i]) if HK else (-.6 if i<3 else [0,0,0,.55,1.1,1.75][i])
  for k in range(-45 if HK else 0,int((T0-.12)*10)+1):
    t_=k/10;u=min(1,max(0,(t_-st)/.5));e=back(u)
    pull=max(0,(t_-(T0-1.0)))**2*.25  # zieht sich vor dem Einsatz zusammen
    key(o,'location',t_,l*(1-0)+Vector((math.sin(t_*1.1+i)*.05-l.x*pull,(1-e)*-4+0,math.sin(t_*1.4+i*2)*.06-(l.z-4.2)*pull)));key(o,'rotation_euler',t_,(ro[0]+math.sin(t_+i)*.05,ro[1]+math.sin(t_*.8+i)*.05,ro[2]+math.sin(t_*.9+i*2)*.08+(1-e)*1.2))
  p=Vector(o.location);r=Vector(o.rotation_euler)
  for k in range(1,9):key(o,'location',T0-.1+k*.07,p+out*(k/8)**1.3);key(o,'rotation_euler',T0-.1+k*.07,(r.x+k*.5*(-1)**i,r.y+k*.35,r.z+k*.4))
  lin(o);vis(o,st if st>0 else None,T0+.46)
  if HK and i>=2:
    o.animation_data_clear if False else None;o.hide_render=True;o.keyframe_insert('hide_render',frame=-400);o.hide_render=False;o.keyframe_insert('hide_render',frame=round(fr(st)));o.hide_render=False;o.keyframe_insert('hide_render',frame=0)
# Funken/Staub
for i in range(60):
  o=ball('st',.004+R.random()*.006,(0,0,0),'glowW' if i%3 else 'glowT',None,1);p=Vector((R.uniform(-5,5),R.uniform(-15,3),R.uniform(.2,6)))
  for t in((-5,0,10,20) if HK else (0,10,20)):key(o,'location',t,p+Vector((math.sin(i+t)*.3,t*.04,t*.05)))
# ---------- Licht
W=bpy.data.worlds.new('W');S.world=W;W.use_nodes=True;wt=W.node_tree;bg=wt.nodes['Background'];tc=wt.nodes.new('ShaderNodeTexCoord');sx=wt.nodes.new('ShaderNodeSeparateXYZ');cr_=wt.nodes.new('ShaderNodeValToRGB')
q=cr_.color_ramp;q.elements[0].position=.0;q.elements[0].color=(.98,.50,.33,1);q.elements[1].position=.75;q.elements[1].color=(.05,.12,.24,1)
for a_,c_ in((.06,(.78,.42,.34,1)),(.16,(.40,.32,.37,1)),(.34,(.15,.21,.32,1))):q.elements.new(a_).color=c_
SD=Vector((-.95,.62,.33)).normalized()
wt.links.new(tc.outputs['Generated'],sx.inputs[0]);wt.links.new(sx.outputs[2],cr_.inputs[0])
dp=wt.nodes.new('ShaderNodeVectorMath');dp.operation='DOT_PRODUCT';dp.inputs[1].default_value=Vector((-.95,.75,.20)).normalized();wt.links.new(tc.outputs['Generated'],dp.inputs[0])
def pw(e,k,c):
  mx=wt.nodes.new('ShaderNodeMath');mx.operation='MAXIMUM';mx.inputs[1].default_value=0;wt.links.new(dp.outputs['Value'],mx.inputs[0]);p=wt.nodes.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=e;wt.links.new(mx.outputs[0],p.inputs[0]);v=wt.nodes.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=tuple(x*k for x in c);wt.links.new(p.outputs[0],v.inputs['Scale']);return v
acc=cr_.outputs[0]
for e,k,c in((3000,26,(1,.72,.42)),(90,1.5,(1,.55,.25)),(9,.55,(1,.45,.2))):
  v=pw(e,k,c);ad=wt.nodes.new('ShaderNodeVectorMath');ad.operation='ADD';wt.links.new(acc,ad.inputs[0]);wt.links.new(v.outputs[0],ad.inputs[1]);acc=ad.outputs[0]
wt.links.new(acc,bg.inputs[0]);bg.inputs[1].default_value=1.0
sl=bpy.data.lights.new('sonne','SUN');sl.energy=11;sl.angle=math.radians(1.6);sl.color=(1,.60,.30);so=link(bpy.data.objects.new('sonne',sl));so.rotation_euler=(-SD).to_track_quat('-Z','Y').to_euler()
def area(n,loc,size,power,col,target=(0,0,.5)):
  l=bpy.data.lights.new(n,'AREA');l.energy=power;l.size=size;l.color=col;o=link(bpy.data.objects.new(n,l));o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=False;return o
area('kante',(6.5,5,4),2.5,420,(.50,.74,1));area('vorn',(3,-10,6),6,1500,(1,.88,.76));area('chaos',(-5,-17,7),2.5,420,(1,.80,.60),(0,-13,4))
# ---------- Kamera: eine Fahrt
cd=bpy.data.cameras.new('cam');cam=link(bpy.data.objects.new('cam',cd));S.camera=cam;cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.dof.use_dof=True
# t, Ort, Ziel, Brennweite, Blende
KF=[[0,(-.55,-20.4,4.7),(.1,-13,4.55),40,2.4],[bar(-.6),(.25,-19.3,4.25),(.1,-13,4.45),40,2.4],[bar(0),(.1,-18.0,4.3),(.05,-12.5,4.3),36,2.8],
 [bar(.55),(1.6,-10.2,3.1),(0,-.3,1.3),34,5],[bar(1.25),(2.6,-7.9,3.0),(-.25,.4,1.75),36,6],
 [bar(1.95),(-.2,-4.3,3.6),(-1.42,2.7,3.15),32,5],[bar(2.5),(-.6,-2.75,3.05),(-1.45,2.7,2.98),31,4],[bar(3.0),(-.42,-2.95,3.1),(-1.42,2.7,3.02),31,4],
 [bar(3.55),(-.1,-3.4,3.8),(1.9,2.3,3.5),33,4.5],[bar(4.0),(.35,-2.95,3.9),(2.42,2.3,3.62),34,4.5],[bar(4.35),(.55,-3.1,3.75),(2.4,2.2,3.45),34,4.5],
 [bar(4.8),(.72,-6.2,2.45),(1.22,-2.75,1.85),38,3.2],[bar(5.65),(.5,-6.45,2.2),(1.2,-2.75,1.8),38,3.6],
 [bar(6.15),(-1.5,-4.1,2.75),(-.55,-.2,1.5),36,3.5],[bar(6.6),(-1.95,-4.5,3.0),(-.2,-.15,1.6),36,4],[bar(7.05),(-2.9,-7.6,4.1),(0,-.1,1.85),36,6],
 [bar(7.5),(-2.0,-11.6,4.5),(.3,0,2.1),37,9],[bar(8)+.7,(-.9,-12.1,4.4),(.35,0,2.1),37,9]]
if HK:KF=[[-4.2,(-1.0,-21.6,5.0),(-.1,-13,4.7),40,2.4],[-1.2,(-.75,-20.9,4.85),(.05,-13,4.6),40,2.4]]+KF
def cr(i,t):
  P=KF;n=len(P);k=0
  while k<n-2 and t>P[k+1][0]:k+=1
  a,b=P[k],P[k+1];z,c=P[max(0,k-1)],P[min(n-1,k+2)];h=b[0]-a[0];u=min(1,max(0,(t-a[0])/h));g=lambda p:(p[i] if isinstance(p[i],tuple) else (p[i],))
  o=[]
  for A,B_,Z,C_ in zip(g(a),g(b),g(z),g(c)):
    m0=(B_-Z)/max(b[0]-z[0],1e-3)*h*.9;m1=(C_-A)/max(c[0]-a[0],1e-3)*h*.9
    o.append(A*(2*u**3-3*u*u+1)+m0*(u**3-2*u*u+u)+B_*(-2*u**3+3*u*u)+m1*(u**3-u*u))
  return o
END=round(fr(bar(8)))
for f in range(-125 if HK else 1,END+20,1):
  t=(f-1)/FPS;p=Vector(cr(1,t));g=Vector(cr(2,t));sh=.05*math.exp(-max(0,t-T0)*5) if t>=T0 else 0
  p+=Vector((math.sin(t*1.3)*.02+sh*math.sin(t*70),0,math.sin(t*1.7)*.02+sh*math.cos(t*61)))
  cam.location=p;d=g-p;cam.rotation_mode='QUATERNION';qn=d.to_track_quat('-Z','Y')
  if f>(-125 if HK else 1):qn.make_compatible(cam.rotation_quaternion)
  cam.rotation_quaternion=qn;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
  cd.lens=cr(3,t)[0];cd.keyframe_insert('lens',frame=f);cd.dof.focus_distance=d.length;cd.dof.keyframe_insert('focus_distance',frame=f);cd.dof.aperture_fstop=max(1.4,cr(4,t)[0]*.5);cd.dof.keyframe_insert('aperture_fstop',frame=f)
lin(cam);cd.shift_y=.075
def dunst(m,k=.017):
  t=m.node_tree;m.cycles.emission_sampling='NONE'
  o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL']
  if not o or not o[0].inputs[0].links:return
  o=o[0];src=o.inputs[0].links[0].from_socket;cd_=t.nodes.new('ShaderNodeCameraData');ge=t.nodes.new('ShaderNodeNewGeometry');lp=t.nodes.new('ShaderNodeLightPath')
  def ma(op,a,b=None):
    n=t.nodes.new('ShaderNodeMath');n.operation=op
    for q_,v in enumerate((a,b)):
      if v is None:continue
      if isinstance(v,(int,float)):n.inputs[q_].default_value=v
      else:t.links.new(v,n.inputs[q_])
    return n.outputs[0]
  d=ma('MAXIMUM',ma('SUBTRACT',cd_.outputs['View Distance'],4.6),0);sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(ge.outputs['Position'],sp.inputs[0]);hf=ma('EXPONENT',ma('MULTIPLY',sp.outputs[2],-.30));f=ma('SUBTRACT',1,ma('EXPONENT',ma('MULTIPLY',ma('MULTIPLY',d,-k),hf)));f=ma('MULTIPLY',ma('MINIMUM',f,.97),lp.outputs['Is Camera Ray'])
  dt=t.nodes.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';t.links.new(ge.outputs['Incoming'],dt.inputs[0]);dt.inputs[1].default_value=-SD;g_=ma('POWER',ma('MAXIMUM',dt.outputs['Value'],0),5)
  mi=t.nodes.new('ShaderNodeMix');mi.data_type='RGBA';t.links.new(g_,mi.inputs[0]);mi.inputs[6].default_value=(.38,.30,.32,1);mi.inputs[7].default_value=(1.05,.55,.32,1)
  em=t.nodes.new('ShaderNodeEmission');t.links.new(mi.outputs[2],em.inputs[0]);mx=t.nodes.new('ShaderNodeMixShader');t.links.new(f,mx.inputs[0]);t.links.new(src,mx.inputs[1]);t.links.new(em.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0])
for m in bpy.data.materials:
  if m.node_tree and not any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes) and not m.name.startswith(('glow','rotk','scan')):dunst(m,.014)
# ---------- Render
r=S.render;r.engine='CYCLES';r.fps=FPS;r.resolution_x=1080;r.resolution_y=1920;S.frame_start=1;S.frame_end=END
S.view_settings.view_transform='Khronos PBR Neutral';S.view_settings.look='None'
cy=S.cycles;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.use_adaptive_sampling=True;cy.adaptive_threshold=.05;cy.max_bounces=int(os.environ.get('MB','3'));cy.diffuse_bounces=1;cy.glossy_bounces=2;cy.transparent_max_bounces=8;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=4
cy.denoising_quality=os.environ.get('Q','HIGH');cy.denoising_prefilter=os.environ.get('PF','ACCURATE');r.use_persistent_data=True;r.use_motion_blur=True;r.motion_blur_shutter=.45;r.image_settings.file_format='JPEG';r.image_settings.quality=95
if MODE=='prev':
  r.resolution_percentage=int(os.environ.get('P','37'));cy.samples=int(os.environ.get('N','10'))
  for t in sys.argv[2].split(','):
    S.frame_set(round(fr(float(t))));r.filepath=f'/tmp/l/b_{t}.jpg';a=time.time();bpy.ops.render.render(write_still=True);print('t',t,'s %.1f'%(time.time()-a),flush=True)
else:
  cy.samples=int(os.environ.get('N','10'))
  B0=1.96721;r.image_settings.media_type='IMAGE';r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16';r.image_settings.exr_codec='DWAA'
  # Lesefenster: Szenenzeit [von, bis], zusätzliche Takte, Kamerafahrt nach vorn, Rampe
  WI=dict(a=(6.1,7.3,1,.35,.5),b=(8.55,9.75,2,.2,.5),c=(11.3,12.2,1,.12,.5),d=(13.45,14.2,1,.25,.35),e=(14.5,14.95,1,.25,.35),f=(15.9,17.2,1,-.25,.5),g=(17.9,19.5,1,.5,.5))
  def plan(n):
    if n=='hook':return [((-VOR+i/30),1,0) for i in range(round((VOR+T0)*30))]
    ta,tb,ad,amp,ra=WI[n];fa,fb=round(ta*30),round(tb*30);d=(fb-fa)/30;N_=(fb-fa)+round(ad*B0*30);D_=N_/30;lo=1-(D_-d)/(D_-ra);sm=lambda x:x*x*(3-2*x)
    sl=lambda u:1-(1-lo)*sm(min(1,max(0,u/ra)))*sm(min(1,max(0,(D_-u)/ra)))
    o=[];t=fa/30;K_=20
    for i in range(N_):
      o.append((t,max(.05,sl(i/30)),amp*math.sin(math.pi*i/N_)**2))
      for k in range(K_):t+=sl((i+(k+.5)/K_)/30)/30/K_
    print(n,N_,'Bilder, Ende',t,'soll',fb/30,'langsam',round(lo,2),flush=True);return o
  L=list(plan('hook'));f=119
  for n in 'abcdefg':
    fa,fb=round(WI[n][0]*30),round(WI[n][1]*30)
    while f<=fa:L.append(((f-1)/30,1,0));f+=1
    L+=plan(n);f=fb+1
  while f<=590:L.append(((f-1)/30,1,0));f+=1
  print('Filmbilder bei 30/s',len(L),flush=True);od='outwk';os.makedirs(od,exist_ok=True)
  pv=sys.argv[2]=='film' and None or [float(x) for x in sys.argv[2].split(',')]
  r.resolution_percentage=int(os.environ.get('P','67'));t0=time.time();n=0
  for j in ([round(x*24) for x in pv] if pv else range(944)):
    p=f'/tmp/l/k_{j/24:g}.exr' if pv else f'{od}/f{j+1:04d}.exr'
    if os.path.exists(p) and not pv:continue
    q=min(len(L)-1.001,j/24*30);a=int(q);u=q-a;A,B_=L[a],L[a+1];t=A[0]+(B_[0]-A[0])*u if B_[0]>A[0]-.02 else A[0]
    sl_=A[1];am=A[2]+(B_[2]-A[2])*u;ff=t*30+1;S.frame_set(math.floor(ff),subframe=ff-math.floor(ff));r.motion_blur_shutter=.56*sl_
    cam.delta_location=(cam.matrix_world.to_quaternion()@Vector((0,0,-1)))*am
    r.filepath=os.path.abspath(od+'/tmp.exr');bpy.ops.render.render(write_still=True);os.replace(od+'/tmp.exr',p);n+=1;print('BILD',j+1,'%.1f s'%((time.time()-t0)/n),flush=True)
