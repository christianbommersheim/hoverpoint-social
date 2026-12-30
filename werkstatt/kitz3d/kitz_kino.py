# „Gleich kommt der Mäher“ – Kitzrettung als eine Kamerafahrt. python3 kitz.py prev 1,9,14 | python3 kitz.py render 1 1180
import bpy,math,random,sys,os,time
from mathutils import Vector
sys.argv=[a for a in sys.argv];MODE=sys.argv[1]
FPS=24;BAR=1.96721;T0=4*BAR            # Einsatz nach zwei Takten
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
M['g1']=leafmat('g1','#56702F',.5);M['g2']=leafmat('g2','#74863A',.5);M['g3']=leafmat('g3','#A6975A',.5)
M['n1']=leafmat('n1','#22402A',.22);M['n2']=leafmat('n2','#2B4A2A',.22);M['n3']=leafmat('n3','#38512A',.25)
M['leaf']=leafmat('leaf','#4A6428',.4);M['leaf2']=leafmat('leaf2','#66702C',.4)
M['trunk']=struktur(mat('trunk','#4A3526',.9),22,.4,.05,.5);M['erde']=struktur(mat('erde','#46492A',.95),2.2,.45,.04,.4)
M['fur']=struktur(mat('fur','#94582C',.8),70,.22,.06,.16);M['fur2']=struktur(mat('fur2','#B98552',.85),70,.18,.05,.15);M['spot']=mat('spot','#F3E6CF',.8);M['nose']=mat('nose','#17110E',.25,coat=.6);M['ear']=mat('ear','#C79A7C',.85)
M['vest']=struktur(mat('vest','#FF7A12',.7),40,.1,.05,.15);M['skin']=mat('skin','#E2A67E',.7);M['jean']=struktur(mat('jean','#22364A',.92),60,.2,.04);M['wood']=struktur(mat('wood','#A97F4C',.55),16,.35,.15,.4);M['tr']=struktur(mat('tr','#A32A1E',.28,coat=.5),7,.18,.1);M['lamp']=mat('lamp','#FFE9BE',.4,emit=26);M['earth']=mat('earth','#5B5238',.95)
# ---------- Boden, Sockel
D=empty('Diorama')
from mathutils import noise as NZ
def hoehe(x,y):
  d=math.hypot(x,y*.9);u=min(1,max(0,(d-4.6)/9));u=u*u*(3-2*u);h=NZ.fractal(Vector((x*.045+3,y*.045+7,0)),1,2,4)
  berg=max(0,(y-9)/26);return u*(1.1*h+.5+2.6*berg*(.55+.6*NZ.noise(Vector((x*.05+1.7,4,0))))) 
def boden():
  n=190;vs=[];fs=[]
  for j in range(n+1):
    for i in range(n+1):
      a=(i/n*2-1);b=j/n;x=math.copysign(abs(a)**1.7,a)*46;y=-14+66*b**1.8;vs.append((x,y,hoehe(x,y)))
  for j in range(n):
    for i in range(n):k=j*(n+1)+i;fs.append((k,k+1,k+n+2,k+n+1))
  me=bpy.data.meshes.new('boden');me.from_pydata(vs,[],fs);me.materials.append(M['erde']);[setattr(p,'use_smooth',True) for p in me.polygons];link(bpy.data.objects.new('boden',me),None)
boden()
U=lambda u,v:Vector((-2.8+5.6*u,1.87-3.73*v,0))
F1=U(.62,.36);F2=U(.38,.70);MP=U(.045,.90)
box('erdeW',5.6,3.73,.02,(0,0,.004),'erde',D,bev=0)
# ---------- Gras: verformte Büschel, tausendfach verlinkt
def tuft(k):
  import bmesh
  rr=random.Random(100+k);bm=bmesh.new()
  for i in range(46):
    a=rr.random()*6.283;q=.075*math.sqrt(rr.random());x,y=math.cos(a)*q,math.sin(a)*q;h=(.11+.13*rr.random());b=rr.random()*6.283;le=.02+.075*rr.random();w=.0028+.0022*rr.random();dx,dy=math.cos(b),math.sin(b);pr=None
    for j in range(5):
      f=j/4;px,py,pz=x+dx*le*f*f,y+dy*le*f*f,h*(f-.12*f*f);ww=w*(1-f*.92);v=(bm.verts.new((px-dy*ww,py+dx*ww,pz)),bm.verts.new((px+dy*ww,py-dx*ww,pz)))
      if pr:bm.faces.new((pr[0],pr[1],v[1],v[0]))
      pr=v
  me=bpy.data.meshes.new('tuft');bm.to_mesh(me);bm.free();me.materials.append(M[['g1','g2','g1','g3','g1','g2'][k]]);return me
TU=[tuft(k) for k in range(6)]
G=R.sample(range(10**6),1);n=0
nx,ny=84,56
for i in range(nx):
  for j in range(ny):
    p=Vector((-2.78+5.56*(i+R.random())/nx,-1.85+3.7*(j+R.random())/ny,.02));near=min((p-F1).length,(p-F2).length);vk=Vector((-.52,-.854,0));dd=p-F1;al=dd.dot(vk);qu=(dd-vk*al).length;flach=0<al<1.3 and qu<.09+al*.13
    if near<.13 or R.random()<.06:continue
    o=bpy.data.objects.new('t',TU[R.randrange(6)]);z=(.75+R.random()*.55)*(.55 if near<.24 else .6 if flach else 1);o.scale=(1,1,z);o.location=p;o.rotation_euler=(0,0,R.random()*6.28);link(o,D);n+=1
print('Gras',n,flush=True)
# Blumen
for i in range(130):
  p=U(R.random(),R.random());
  if min((p-F1).length,(p-F2).length)<.2:continue
  h=.17+R.random()*.08;cyl('bs',.0022,h,(p.x,p.y,.02),'g1',D,seg=5);ball('bl',.012+R.random()*.007,(p.x,p.y,.02+h),['spot','amber','glowW'][i%2],D,1)
# ---------- Rand: Bäume, Hof, Hochsitz
def leafmesh(k,m):
  import bmesh
  rr=random.Random(k*7+1);bm=bmesh.new()
  for i in range(1500):
    d=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1))).normalized();q=(.62+.45*rr.random()**.6)*(1+.32*NZ.noise(d*1.9+Vector((k*9,0,0))));p=d*q
    n=(d+Vector((rr.uniform(-.8,.8),rr.uniform(-.8,.8),rr.uniform(-.3,.9)))).normalized();u=n.orthogonal().normalized();a=rr.random()*6.28;w=n.cross(u);e1=(u*math.cos(a)+w*math.sin(a));e2=n.cross(e1);l=rr.uniform(.09,.17)
    v=[bm.verts.new(p+e1*l),bm.verts.new(p+e2*l*.5),bm.verts.new(p-e1*l),bm.verts.new(p-e2*l*.5)];bm.faces.new(v)
  me=bpy.data.meshes.new('lm');bm.to_mesh(me);bm.free();me.materials.append(M[m]);return me
LM=[leafmesh(k,['leaf','leaf2','leaf'][k%3]) for k in range(9)]
def tree(x,y,s):
  g=empty('tree',(x,y,.02),D);g.scale=(s,s,s);cyl('st',.022,.34,(0,0,0),'trunk',g,seg=8);k0=R.randrange(3)
  for i in range(5):
    o=bpy.data.objects.new('l',LM[k0+3*R.randrange(3)]);a=i*2.4+x*9;q=.1*(i>0);e=.125*(1-.12*i)*(1.15 if i==0 else 1);o.scale=(e,e,e);o.location=(math.cos(a)*q,math.sin(a)*q,.34+.05*i);o.rotation_euler=(R.random()*6,R.random()*6,0);link(o,g)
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
  o=bpy.data.objects.new('nf',CF[R.randrange(4)]);h=.75+.5*R.random();o.scale=(h*1.15,h*1.15,h);o.location=(x,y,hoehe(x,y)-.03);o.visible_shadow=False;o.rotation_euler=(0,0,R.random()*6.28);link(o,D)
def kurz(k):
  import bmesh
  rr=random.Random(300+k);bm=bmesh.new()
  for i in range(30):
    a=rr.random()*6.283;q=.10*math.sqrt(rr.random());x,y=math.cos(a)*q,math.sin(a)*q;h=.03+.05*rr.random();b=rr.random()*6.283;le=.01+.03*rr.random();w=.0018;dx,dy=math.cos(b),math.sin(b);bm.faces.new([bm.verts.new((x-dy*w,y+dx*w,0)),bm.verts.new((x+dy*w,y-dx*w,0)),bm.verts.new((x+dx*le,y+dy*le,h))])
  me=bpy.data.meshes.new('kurz');bm.to_mesh(me);bm.free();me.materials.append(M[['g1','g2','g1'][k]]);return me
KU=[kurz(k) for k in range(3)]
for i in range(15000):
  y=-8.2+14*R.random();x=R.uniform(-1,1)*(4.4+max(0,y+4)*.35)
  if abs(x)<2.82 and abs(y)<1.88:continue
  o=bpy.data.objects.new('kg',KU[R.randrange(3)]);s_=.7+R.random()*.8;o.scale=(1.15,1.15,s_);o.location=(x,y,hoehe(x,y));o.rotation_euler=(0,0,R.random()*6.28);link(o,D)
n=0
while n<46:
  a=R.random()*6.283;q=2.1+R.random()*1.3;x,y=math.cos(a)*q,math.sin(a)*q
  if abs(y)<2.02 and abs(x)<2.9 or (y<0 and R.random()<.62) or (1.5<x<2.9 and y>1.6) or (x<-2.2 and y<-1.2):continue
  tree(x,y,.75+R.random()*.8);n+=1
hs=empty('hs',(.55,2.4,.02),D)
for a,b in((-.1,-.1),(.1,-.1),(-.1,.1),(.1,.1)):box('hp',.022,.022,.62,(a,b,0),'wood',hs,bev=.003)
box('hb',.3,.3,.02,(0,0,.6),'wood',hs,bev=.004);box('hw',.28,.28,.12,(0,0,.62),'wood',hs,bev=.006);box('hd',.36,.36,.02,(0,0,.92),'roof',hs,bev=.004)
for a in(-.13,.13):box('hq',.02,.02,.3,(a,.13,.62),'wood',hs,bev=.002);box('hq',.02,.02,.3,(a,-.13,.62),'wood',hs,bev=.002)
# ---------- Traktor mit Mähwerk, wartet am oberen Rand
T=empty('tractor',(2.32,2.18,.02),D,(0,0,math.radians(218)));T.scale=(1.12,)*3
box('mh',.34,.17,.15,(.16,0,.13),'tr',T,bev=.03);box('kab',.2,.2,.24,(-.09,0,.17),'glass',T,bev=.03);box('kd',.24,.24,.03,(-.09,0,.41),'tr',T,bev=.012);box('ku',.26,.13,.09,(-.05,0,.09),'dark',T,bev=.02);cyl('ausp',.012,.22,(.2,.06,.27),'dark',T,seg=12)
for x,y,q in((-.13,.14,.13),(-.13,-.14,.13),(.25,.115,.08),(.25,-.115,.08)):
  o=cyl('rad',q,.06,(x,y+.03*(1 if y>0 else 1),q),'dark',T,seg=28);o.rotation_euler=(math.pi/2,0,0);o=cyl('nabe',q*.5,.064,(x,y+.032,q),'amber',T,seg=20);o.rotation_euler=(math.pi/2,0,0)
box('mw',.09,.78,.06,(.42,0,.05),'tr',T,bev=.02);box('mw2',.05,.74,.02,(.47,0,.03),'steel',T,bev=.004)
for y in(-.06,.06):ball('sl',.02,(.335,y,.21),'lamp',T,2)
for y in(-.09,.09):ball('sl2',.014,(.03,y,.4),'lamp',T,2)
for y in(-.06,.06):
  l=bpy.data.lights.new('sp','SPOT');l.energy=26;l.spot_size=.7;l.spot_blend=.6;l.color=(1,.86,.62);l.shadow_soft_size=.02;o=link(bpy.data.objects.new('sp',l),T);o.location=(.36,y,.21);o.rotation_euler=(math.radians(82),0,math.radians(-90))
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
buendeln('t',1.6);buendeln('kg',2.4);buendeln('nf',9)
# ---------- Kitz: Formen verschmelzen (Remesh), dann glätten
def kitz(p,rot,s):
  import bmesh
  g=empty('kitz',(p.x,p.y,.03),D,(0,0,rot));g.scale=(s,s,s)
  def blob(parts,m,vox):
    bm=bmesh.new()
    from mathutils import Matrix,Euler
    for (x,y,z),(a,b,c),(rx,ry,rz) in parts:
      t=bmesh.new();bmesh.ops.create_icosphere(t,subdivisions=3,radius=1);M4=Matrix.Translation((x,y,z))@Euler((rx,ry,rz)).to_matrix().to_4x4()@Matrix.Diagonal((a,b,c,1));t.transform(M4);me=bpy.data.meshes.new('q');t.to_mesh(me);t.free();bm.from_mesh(me)
    me=bpy.data.meshes.new('kz');bm.to_mesh(me);bm.free();me.materials.append(M[m]);o=bpy.data.objects.new('kz',me);link(o,g)
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vox;r.use_smooth_shade=True;q=o.modifiers.new('s','SMOOTH');q.iterations=9;q.factor=.6;return o
  z0=(0,0,0)
  blob([((-.12,0,.2),(.36,.21,.19),(0,.08,0)),((-.36,.02,.2),(.2,.2,.19),z0),((.14,0,.24),(.19,.165,.17),z0),((.27,.0,.38),(.095,.09,.2),(0,.42,0)),((.36,0,.52),(.085,.08,.12),(0,.3,0)),((.42,0,.6),(.125,.098,.098),(0,.12,0)),((.53,0,.565),(.085,.056,.052),(0,.3,0)),
   ((-.3,-.2,.08),(.2,.055,.06),(0,0,.15)),((-.16,-.24,.06),(.15,.036,.036),(0,0,-.1)),((.2,-.14,.07),(.18,.04,.04),(0,0,-.12)),((.3,.11,.06),(.17,.038,.038),(0,0,.1)),((-.55,.02,.24),(.05,.05,.06),z0)],'fur',.013)
  blob([((.1,-.0,.115),(.3,.15,.1),z0),((.535,0,.535),(.07,.048,.034),(0,.3,0))],'fur2',.013)
  for y in(-1,1):
    for m,a,o_ in(('fur',(.05,.028,.135),0),('ear',(.034,.02,.105),.014)):
      o=ball('ohr',1,(.35+o_,y*.105,.745),m,g,3);o.scale=a;o.rotation_euler=(-y*.5,-.25,-y*.35)
    o=ball('auge',.027,(.475,y*.081,.622),'nose',g,3);ball('glanz',.0065,(.494,y*.099,.634),'glowW',g,2)
  o=ball('nase',.026,(.607,0,.553),'nose',g,3);o.scale=(.8,1.15,.75)
  rr=random.Random(5)
  for k in range(34): # Flecken auf Rücken und Flanke
    a=rr.uniform(-.95,.95);x=rr.uniform(-.5,.16);c=-.12;rx=.42;q=max(.05,1-((x+.14)/.44)**2)**.5;y=math.sin(a)*.203*q;z=.2+math.cos(a)*.187*q
    o=ball('fl',.0165,(x,y,z),'spot',g,2);o.scale=(1.2,1,.5);o.rotation_euler=(-a,0,0)
  return g
kitz(F1,math.radians(198),.36);kitz(F2,math.radians(-60),.36)
# ---------- Helfer
def person(col,p):
  g=empty('p',(p.x,p.y,.02),D);k=[]
  for y in(-1,1):
    l=empty('bein',(0,y*.026,.2),g);box('b',.036,.036,.2,(0,0,-.2),'jean',l,bev=.012);box('sch',.06,.038,.03,(.01,0,-.205),'dark',l,bev=.01);k.append(l)
  box('rumpf',.07,.115,.17,(0,0,.19),col,g,bev=.03)
  for y in(-1,1):a=empty('arm',(0,y*.068,.34),g);box('a',.03,.03,.15,(0,0,-.15),col,a,bev=.012);ball('h',.017,(0,0,-.16),'skin',a,2);k.append(a)
  box('ref',.074,.12,.016,(0,0,.24),'glowW',g,bev=.003);ball('kopf',.045,(0,0,.415),'skin',g,3);o=ball('haar',.049,(-.008,0,.425),'trunk',g,3);o.scale=(1,1,.85);return g,k
def walk(gk,pts,t1,t2):
  g,k=gk;n=int((t2-t1)*10);L_=[0]
  for a,b in zip(pts,pts[1:]):L_.append(L_[-1]+(b-a).length)
  def P(d):
    for i in range(len(pts)-1):
      if d<=L_[i+1]+1e-6:u=(d-L_[i])/(L_[i+1]-L_[i]);return pts[i].lerp(pts[i+1],u),pts[i+1]-pts[i]
    return pts[-1],pts[-1]-pts[-2]
  for i in range(n+1):
    x=i/n;e=x*x*(3-2*x);t=t1+(t2-t1)*x;p,d=P(L_[-1]*e);sw=math.sin(L_[-1]*e*19)*.55*min(1,4*x*(1-x)+.0)
    key(g,'location',t,(p.x,p.y,.02+.008*abs(sw)));key(g,'rotation_euler',t,(0,0,math.atan2(d.y,d.x)))
    for j,l in enumerate(k):key(l,'rotation_euler',t,(0,sw*(1 if j in(0,3) else -1)*(1 if j<2 else .8),0))
  for o in [g]+k:lin(o)
anna=person('vest',MP);ben=person('teal',MP+Vector((-.1,-.2,0)))
tA,tB=bar(8.6),bar(11.3)
S1=F1+Vector((-.38,-.16,0));S2=F2+Vector((-.36,.1,0));MID=MP.lerp(S1,.5)+Vector((-.1,.3,0))
walk(anna,[MP,MID,S1],tA,tB);walk(ben,[MP+Vector((-.1,-.2,0)),S2],bar(9.6),bar(12.6))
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

# ---------- Drohne: über die Kamera hinweg, dann Bahnen von rechts nach links
h1=drone(1.35,'wall2');LX=[2.4,1.6,.8,0,-.8,-1.6,-2.4];t1=bar(1.6);LT=.62;LG=.26;Z=1.25
p0=[[T0-.55,-1.5,-2.6,.5],[T0-.1,-.45,-1.15,.62],[T0+.3,.5,.25,.95],[T0+1.1,2.0,1.5,1.5],[t1-.35,2.6,2.0,1.35]]
tt=t1;LA=[]
for i,x in enumerate(LX):
  a,b=(1.75,-1.75) if i%2==0 else (-1.75,1.75);p0+=[[tt,x,a,Z],[tt+LT,x,b,Z]];LA.append((tt,x,a,b));tt+=LT+LG
p0+=[[tt+.9,-1.2,.2,1.35],[tt+2.2,1.5,.6,1.5],[bar(8.5),1.7,.7,1.6],[bar(11),1.5,.9,1.5],[bar(13),1.5,-.2,1.6],[bar(16)+.6,1.1,-.5,1.7]]
path(h1,p0);[vis(q,T0-.55) for q in h1.children]
# Wärmebild-Streifen: Rauschen in Violett bis Blau
th=bpy.data.materials.new('therm');th.use_nodes=True;tn=th.node_tree;L=tn.links.new;tn.nodes.clear();ou=tn.nodes.new('ShaderNodeOutputMaterial');co=tn.nodes.new('ShaderNodeTexCoord');no=tn.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=9;no.inputs['Detail'].default_value=5;ra=tn.nodes.new('ShaderNodeValToRGB')
c=ra.color_ramp;c.elements[0].position=.3;c.elements[0].color=(.02,.005,.12,1);c.elements[1].position=.72;c.elements[1].color=(.55,.06,.42,1);e_=c.elements.new(.52);e_.color=(.12,.02,.42,1)
em=tn.nodes.new('ShaderNodeEmission');em.inputs[1].default_value=.85;tp=tn.nodes.new('ShaderNodeBsdfTransparent');mx=tn.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.82
L(co.outputs['Object'],no.inputs['Vector']);L(no.outputs[0],ra.inputs[0]);L(ra.outputs[0],em.inputs[0]);L(tp.outputs[0],mx.inputs[1]);L(em.outputs[0],mx.inputs[2]);L(mx.outputs[0],ou.inputs[0]);M['therm']=th
M['heat']=mat('heat','#FFD24A',.5,emit=5);M['heat2']=mat('heat2','#FF6A1A',.5,emit=2.2)
for i,(t,x,a,b) in enumerate(LA):
  o=box('st',.8,3.6,.004,(x,0,.262),'therm',D,bev=0);o.data=o.data.copy();sg=1 if b>a else -1
  for v in o.data.vertices:v.co.y+=1.8*sg
  o.location.y=-1.8*sg;anim(o,'scale',t,LT,(1,.001,1),(1,1,1),lambda q:q,6)
  for q,sc in((bar(6.0)+i*.07,1),(bar(6.0)+i*.07+.5,.001)):key(o,'scale',q,(sc,1,1))
  lin(o);vis(o,t,bar(6.0)+i*.07+.5);o.visible_shadow=False
def lane_t(p):
  t,x,a,b=min(LA,key=lambda q:abs(q[1]-p.x));return t+LT*(p.y-a)/(b-a)
q1,q2=lane_t(F1)+.08,lane_t(F2)+.08;print('Funde bei',q1,q2,'Takt',(q1-T0)/BAR,(q2-T0)/BAR,flush=True)
for p,q in((F1,q1),(F2,q2)):
  for r_,m,z in((.13,'heat2',.268),(.075,'heat',.274)):
    o=cyl('hot',r_,.003,(p.x,p.y,z),m,D,seg=32);o.scale=(1.35,.85,1);s_=tuple(o.scale);anim(o,'scale',q,.35,(.01,.01,1),s_,back);lin(o);vis(o,q,bar(6.3));o.visible_shadow=False
# Markierungen wie auf der Karte: rot offen, orange unterwegs, grün gesichert
g1,g2=bar(12.0),bar(13.2)
def ringm(p,r_,m):
  me=bpy.data.meshes.new('rg');n_=64;vs=[];fs=[]
  for i in range(n_):
    a=i/n_*6.2832
    for q in(r_,r_-.018):vs.append((math.cos(a)*q,math.sin(a)*q,0))
  for i in range(n_):a=2*i;b_=2*((i+1)%n_);fs.append((a,b_,b_+1,a+1))
  me.from_pydata(vs,[],fs);me.materials.append(M[m]);o=bpy.data.objects.new('rg',me);o.location=(p.x,p.y,.29);return link(o,D)
M['pr']=mat('pr','#EF4444',.5,emit=4);M['pa']=mat('pa','#F59E0B',.5,emit=4);M['pg']=mat('pg','#22C55E',.5,emit=4)
PN=[]
for nr,p,seqs in((1,F1,[('r',q1+.1,bar(7.0)),('a',bar(7.0),g1),('g',g1,None)]),(2,F2,[('r',q2+.1,bar(9.2)),('a',bar(9.2),g2),('g',g2,None)])):
  for c_,a,b in seqs:
    o=plane(f'kz_p{nr}{c_}',.23,(p.x,p.y,.7),D);PN.append(o);anim(o,'scale',a,.4,(.2,.2,.2),(1,1,1),back)
    if c_=='a' and nr==2:anim(o,'scale',bar(9.5),.25,(1,1,1),(.01,.01,.01),eout);anim(o,'scale',bar(11.7),.3,(.01,.01,.01),(1,1,1),back)
    lin(o);vis(o,a,b)
    s_=box('stab',.007,.007,.3,(p.x,p.y,.29),'p'+c_,D,bev=0);vis(s_,a,bar(9.55) if c_=='a' and nr==2 else b);u=ringm(p,.27,'p'+c_);anim(u,'scale',a,.5,(1.8,1.8,1),(1,1,1),eout);lin(u);vis(u,a,b)
# Annas Weg
W_=[MP,MID,S1];n=0
for a,b in zip(W_,W_[1:]):
  k=int((b-a).length/.11)
  for i in range(k):
    p=a.lerp(b,i/k);o=box('w',.055,.018,.006,(p.x,p.y,.275),'glowA',D,bev=.002,rot=math.atan2((b-a).y,(b-a).x));q=bar(7.0)+n*.035;vis(o,q,g1);anim(o,'scale',q,.25,(.1,.1,1),(1,1,1),back);lin(o);n+=1
# Kiste über dem Kitz: offenes Lattengestell
def kiste(p,t,rot):
  g=empty('kiste',(p.x,p.y,.03),D,(0,0,rot));w,d_,h=.44,.32,.36
  for z in(.02,.13,.24,.33):
    for y in(-1,1):box('l',w,.012,.045,(0,y*d_/2,z),'wood',g,bev=.004)
    for x in(-1,1):box('l',.012,d_,.045,(x*w/2,0,z),'wood',g,bev=.004)
  for x in(-1,1):
    for y in(-1,1):box('e',.022,.022,h+.02,(x*w/2,y*d_/2,0),'wood',g,bev=.004)
  l=tuple(g.location);anim(g,'location',t-.45,.5,(l[0],l[1],1.1),l,lambda q:1-(1-q)**3 if q<1 else 1);lin(g);[vis(q,t-.45) for q in g.children]
kiste(F1,g1,math.radians(18));kiste(F2,g2,math.radians(-60))
# ---------- Bildschirme
z=2.95/1328
c1=empty('Karte',(-1.0,2.75,2.6),None,(-.05,0,.2));c2=empty('Info',(2.15,2.6,2.85),None,(-.05,0,-.34))
LH=1977*z
def pan(t,par,w,top,dy=0,**k):
  o=plane(t,w,(0,dy,0),par,strength=1.22,**k);o.location.z=top-o['h']/2;return o
TOP=1.75
ST=[(0,T0+1.9,q1),(1,q1,q2),(2,q2,bar(7.0)),(3,bar(7.0),g1),(4,g1,g2),(5,g2,None)]
for i,a,b in ST:
  o=pan(f'kz_l{i}',c1,2.95,TOP,-.002*i)
  if i==0:l=tuple(o.location);anim(o,'location',a,.75,(l[0],l[1]+3,l[2]-1.4),l,eout);lin(o)
  vis(o,a,b)
o=pan('kz_info',c2,2.5,1.3);l=tuple(o.location);anim(o,'location',T0+2.3,.8,(l[0]+1.5,l[1]+3,l[2]-1),l,eout);lin(o);vis(o,T0+2.3)
# Annas Pfeil-Karte schwebt neben ihr
an=plane('kz_anna',.88,(0,0,0),None,(-.12,0,-.1),strength=1.25);an.location=(.0,0,0)
for i in range(0,int((tB-tA+1.4)*10)+1):
  t=tA-.4+i/10;x=min(1,max(0,(t-tA)/(tB-tA)));e=x*x*(3-2*x);a,b,c_=W_;la,lb=(b-a).length,(c_-b).length;d=e*(la+lb);p=a.lerp(b,d/la) if d<la else b.lerp(c_,(d-la)/lb);key(an,'location',t,(p.x+.04-.22*e,p.y-.02,.92+.02*math.sin(t*2)))
anim(an,'scale',tA-.4,.4,(.2,1,.2),(1,1,1),back);lin(an);vis(an,tA-.4,tB+.1);PN.append(an)
# Pollen
for i in range(70):
  o=ball('st',.0022+R.random()*.0032,(0,0,0),'glowW',None,1);p=Vector((R.uniform(-3,3),R.uniform(-3,2.4),R.uniform(.12,2.6)))
  for t in(0,20,42):key(o,'location',t,p+Vector((math.sin(i+t)*.3+t*.012,math.cos(i*2+t)*.2,math.sin(i*3+t)*.12)))
# ---------- Licht: tiefe Sonne von hinten rechts
W=bpy.data.worlds.new('W');S.world=W;W.use_nodes=True;wt=W.node_tree;bg=wt.nodes['Background'];tc=wt.nodes.new('ShaderNodeTexCoord');sx=wt.nodes.new('ShaderNodeSeparateXYZ');cr_=wt.nodes.new('ShaderNodeValToRGB')
q=cr_.color_ramp;q.elements[0].position=.0;q.elements[0].color=(.98,.50,.33,1);q.elements[1].position=.75;q.elements[1].color=(.05,.12,.24,1)
for a_,c_ in((.06,(.78,.42,.34,1)),(.16,(.40,.32,.37,1)),(.34,(.15,.21,.32,1))):q.elements.new(a_).color=c_
SD=Vector((.78,1.0,.27)).normalized()
wt.links.new(tc.outputs['Generated'],sx.inputs[0]);wt.links.new(sx.outputs[2],cr_.inputs[0])
dp=wt.nodes.new('ShaderNodeVectorMath');dp.operation='DOT_PRODUCT';dp.inputs[1].default_value=Vector((.78,1.0,.165)).normalized();wt.links.new(tc.outputs['Generated'],dp.inputs[0])
def pw(e,k,c):
  mx=wt.nodes.new('ShaderNodeMath');mx.operation='MAXIMUM';mx.inputs[1].default_value=0;wt.links.new(dp.outputs['Value'],mx.inputs[0]);p=wt.nodes.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=e;wt.links.new(mx.outputs[0],p.inputs[0]);v=wt.nodes.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=tuple(x*k for x in c);wt.links.new(p.outputs[0],v.inputs['Scale']);return v
acc=cr_.outputs[0]
for e,k,c in((3000,26,(1,.72,.42)),(90,1.5,(1,.55,.25)),(9,.55,(1,.45,.2))):
  v=pw(e,k,c);ad=wt.nodes.new('ShaderNodeVectorMath');ad.operation='ADD';wt.links.new(acc,ad.inputs[0]);wt.links.new(v.outputs[0],ad.inputs[1]);acc=ad.outputs[0]
wt.links.new(acc,bg.inputs[0]);bg.inputs[1].default_value=1.0
sl=bpy.data.lights.new('sonne','SUN');sl.energy=9;sl.angle=math.radians(1.6);sl.color=(1,.60,.30);so=link(bpy.data.objects.new('sonne',sl));so.rotation_euler=(-SD).to_track_quat('-Z','Y').to_euler()
def area(n,loc,size,power,col,target=(0,0,.2)):
  l=bpy.data.lights.new(n,'AREA');l.energy=power;l.size=size;l.color=col;o=link(bpy.data.objects.new(n,l));o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=False;return o
area('kante',(-6.5,4.5,3.2),2.5,330,(.50,.74,1));area('vorn',(-3.0,-9,4.5),6,800,(1,.88,.76));area('kitz',(F1.x-1.5,F1.y-1.5,.8),.7,9,(1,.88,.72),(F1.x,F1.y,.2))
# ---------- Kamera
cd=bpy.data.cameras.new('cam');cam=link(bpy.data.objects.new('cam',cd));S.camera=cam;cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.dof.use_dof=True
k1=F1+Vector((-.05,-.02,.17))
KF=[[0,(F1.x-.50,F1.y-.86,.30),tuple(k1+Vector((-.02,0,.07))),50,1.8],[bar(-2),(F1.x-.55,F1.y-.70,.31),tuple(k1+Vector((-.03,0,.07))),50,1.8],[bar(-.35),(F1.x-.60,F1.y-.56,.33),tuple(k1+Vector((-.04,0,.07))),50,1.8],
 [bar(.35),(-.6,-1.9,1.15),(.5,.6,.35),36,3],[bar(1.2),(-1.3,-6.6,3.6),(.2,.1,1.1),35,6],
 [bar(2.4),(.7,-8.4,4.7),(.05,.1,1.75),35,6],[bar(3.6),(1.9,-7.6,4.6),(-.05,.1,1.7),35,6],
 [bar(4.8),(.55,-5.9,3.9),(-.35,.9,1.95),35,5],[bar(5.8),(-.35,-3.75,3.15),(-1.0,2.7,2.8),35,5],[bar(7.9),(-.45,-3.45,3.1),(-1.0,2.7,2.7),35,5],
 [bar(8.7),(-3.05,-4.2,1.55),(-2.2,-1.2,.72),38,2.4],[bar(9.9),(-2.15,-2.45,1.2),(-1.2,-.2,.68),38,2.2],[bar(10.7),(-1.1,-1.75,1.05),(-.3,.05,.66),38,2.2],[bar(11.2),(-.65,-1.4,.95),(.2,.25,.6),39,2.2],
 [bar(11.9),(-.25,-1.15,.85),(F1.x-.1,F1.y,.42),40,2.4],[bar(12.7),(-.5,-1.25,.92),(F1.x-.12,F1.y,.45),40,2.4],
 [bar(13.6),(-1.4,-4.6,2.6),(-.1,0,1.1),36,5],[bar(14.6),(-.4,-8.3,4.0),(.02,.1,1.75),35,8],[bar(16)+.8,(.3,-8.4,4.1),(.4,.1,1.78),35,8]]
def cr(i,t):
  P=KF;n=len(P);k=0
  while k<n-2 and t>P[k+1][0]:k+=1
  a,b=P[k],P[k+1];z,c=P[max(0,k-1)],P[min(n-1,k+2)];h=b[0]-a[0];u=min(1,max(0,(t-a[0])/h));g=lambda p:(p[i] if isinstance(p[i],tuple) else (p[i],))
  o=[]
  for A,B_,Z,C_ in zip(g(a),g(b),g(z),g(c)):
    m0=(B_-Z)/max(b[0]-z[0],1e-3)*h*.9;m1=(C_-A)/max(c[0]-a[0],1e-3)*h*.9
    o.append(A*(2*u**3-3*u*u+1)+m0*(u**3-2*u*u+u)+B_*(-2*u**3+3*u*u)+m1*(u**3-u*u))
  return o
END=944
for f in range(1,END+20,1):
  t=(f-1)/FPS;p=Vector(cr(1,t));g=Vector(cr(2,t));sh=.05*math.exp(-max(0,t-T0)*5) if t>=T0 else 0
  p+=Vector((math.sin(t*1.3)*.02+sh*math.sin(t*70),0,math.sin(t*1.7)*.02+sh*math.cos(t*61)))
  cam.location=p;d=g-p;cam.rotation_mode='QUATERNION';qn=d.to_track_quat('-Z','Y')
  if f>1:qn.make_compatible(cam.rotation_quaternion)
  cam.rotation_quaternion=qn;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
  cd.lens=cr(3,t)[0];cd.keyframe_insert('lens',frame=f);cd.dof.focus_distance=d.length;cd.dof.keyframe_insert('focus_distance',frame=f);cd.dof.aperture_fstop=max(1.4,cr(4,t)[0]*.5);cd.dof.keyframe_insert('aperture_fstop',frame=f)
for o in PN:
  for f in range(100,END,10):
    t=(f-1)/FPS;d=Vector(cr(1,t))-Vector(o.location);key(o,'rotation_euler',t,(0,0,math.atan2(d.x,-d.y)))
  lin(o)
lin(cam);cd.shift_y=.075  # Platz oben für die Überschrift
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
  if m.node_tree and not m.name.startswith(('glow','rotk','kz','therm','heat','sg_','pr','pa','pg','cy')):dunst(m)
# ---------- Render
r=S.render;r.engine='CYCLES';r.fps=FPS;r.resolution_x=1080;r.resolution_y=1920;S.frame_start=1;S.frame_end=END
S.view_settings.view_transform='Khronos PBR Neutral';S.view_settings.look='None'
cy=S.cycles;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.use_adaptive_sampling=True;cy.adaptive_threshold=.05;cy.max_bounces=int(os.environ.get('MB','3'));cy.diffuse_bounces=1;cy.glossy_bounces=2;cy.transparent_max_bounces=8;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=4
cy.denoising_quality=os.environ.get('Q','HIGH');cy.denoising_prefilter=os.environ.get('PF','ACCURATE');r.use_persistent_data=True;r.use_motion_blur=not os.environ.get('NOMB');r.motion_blur_shutter=.45;r.image_settings.file_format='JPEG';r.image_settings.quality=95
if MODE=='prev':
  r.resolution_percentage=int(os.environ.get('P','37'));cy.samples=int(os.environ.get('N','10'))
  for t in sys.argv[2].split(','):
    S.frame_set(round(fr(float(t))));r.filepath=f'/tmp/l/b_{t}.jpg';a=time.time();r.image_settings.media_type='IMAGE' if hasattr(r.image_settings,'media_type') else None;r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16';r.filepath=f'/tmp/l/k_{t}.exr';bpy.ops.render.render(write_still=True);print('t',t,'s %.1f'%(time.time()-a),flush=True)
else:
  cy.samples=int(os.environ.get('N','10'));a,b=int(sys.argv[2]),int(sys.argv[3]);st=int(os.environ.get('SCHR','1'));od=os.environ.get('AUS','outkk');os.makedirs(od,exist_ok=True)
  if os.environ.get('P'):r.resolution_percentage=int(os.environ['P'])
  S_=r.image_settings
  if hasattr(S_,'media_type'):S_.media_type='IMAGE'
  S_.file_format='OPEN_EXR';S_.color_depth='16';S_.exr_codec='DWAA';r.resolution_percentage=int(os.environ.get('P','67'));cy.samples=int(os.environ.get('N','6'))
  import time as tm;t0=tm.time();n=0
  for f in range(a,b+1):
    p=f'{od}/f{f:04d}.exr'
    if os.path.exists(p):continue
    S.frame_set(f);r.filepath=os.path.abspath(od+'/tmp.exr');bpy.ops.render.render(write_still=True);os.rename(od+'/tmp.exr',p);n+=1;print('BILD',f,'%.1f s'%((tm.time()-t0)/n),flush=True)
