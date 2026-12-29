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
box('floor',80,80,.1,(0,0,-.72),'floor',bev=0)
D=empty('Diorama')
_v=lambda *a:[vis(o,T0-.25) for o in a]
sl=cyl('slab',3.45,.42,(0,0,-.44),'slab',D,seg=128);cyl('grass',3.36,.05,(0,0,-.03),'grass',D,seg=128);ring=cyl('ring',3.49,.03,(0,0,-.2),'glowT',D,seg=128)
box('yard',4.3,3.1,.03,(-.1,.2,.012),'yard',D);box('road',.62,3.0,.034,(1.35,-1.75,.012),'road',D);box('road2',4.9,.5,.034,(-.1,-1.62,.013),'road',D)
for i in range(9):box('ml',.03,.2,.004,(1.35,-3.0+i*.34,.047),'wall',D,bev=0)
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
  from mathutils import noise
  bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1)
  for v in bm.verts:v.co*=1+.22*noise.noise(v.co*1.7+Vector((k*9,0,0)))+.16*noise.noise(v.co*5+Vector((0,k*7,0)))+.12*noise.noise(v.co*12+Vector((k,k,0)))
  me=bpy.data.meshes.new('lm');bm.to_mesh(me);bm.free();me.materials.append(M[m]);[setattr(q,'use_smooth',False) for q in me.polygons];return me
LM=[leafmesh(k,['leaf','leaf2','leaf3'][k%3]) for k in range(9)]
def tree(x,y,s):
  g=empty('tree',(x,y,.02),D);g.scale=(s,s,s);cyl('st',.022,.3,(0,0,0),'trunk',g,seg=8);kind=R.randrange(3);tall=R.random()<.3
  for i in range(3 if tall else 5):
    o=bpy.data.objects.new('l',LM[kind+3*R.randrange(3)]);a=i*2.4+x*9;q=.10*(i>0)*(not tall);e=(.12 if tall else .125)*(1-.13*i)*(1.15 if i==0 else 1);o.scale=(e,e,e*1.05);o.location=(math.cos(a)*q,math.sin(a)*q,.3+(.13 if tall else .05)*i);o.rotation_euler=(R.random()*6,R.random()*6,0);link(o,g)
  B.append(g)
n=0
while n<62:
  a=R.random()*6.283;q=2.45+R.random()*.82;x,y=math.cos(a)*q,math.sin(a)*q
  if abs(x-1.35)<.5 and y<0 or (abs(x)<2.35 and abs(y+1.62)<.4):continue
  tree(x,y,.62+R.random()*.75);n+=1
for x in(-2.0,-1.0,0,.95):
  g=empty('la',(x,-1.3,.03),D);cyl('m',.012,.52,(0,0,0),'steel',g,seg=10);box('k',.1,.05,.02,(0,-.04,.52),'glowW',g,bev=.004);B.append(g)
_v(sl,*[o for o in D.children if o.name.split('.')[0] in('grass','ring','yard','road','road2','ml')])
# Aufbau auf dem Einsatz: von innen nach außen
for o in B:
  d=math.hypot(o.location.x+.3,o.location.y);rise(o,T0+.05+d*.23+(.1 if 'kamin' in o.name or o.name[0]=='k' else 0)+R.random()*.07+max(0,o.location.z-.1)*.2,.5)
D.location=(0,0,-1.6);anim(D,'location',T0-.25,.85,(0,0,-1.6),(0,0,0),eout);lin(D)
# ---------- Drohnen
def drone(s=1,m='dark'):
  g=empty('dr');b=box('body',.16,.24,.055,(0,0,-.02),m,g,bev=.025);box('top',.1,.14,.03,(0,.01,.03),'wall2',g,bev=.012);ball('cam',.032,(0,-.125,-.03),'glass',g,2);box('gim',.07,.03,.035,(0,-.115,-.035),'steel',g,bev=.01)
  for a in(-1,1):
    for c in(-1,1):
      v=Vector((a*.21,c*.2,.03));u=box('arm',.028,.24,.018,(a*.125,c*.12,.0),'dark',g,bev=.006,rot=math.atan2(-a*.2,c*.2));cyl('mot',.028,.05,(v.x,v.y,-.005),'steel',g,seg=20);cyl('rotor',.135,.004,(v.x,v.y,.052),'rot',g,seg=40)
      ball('led',.011,(v.x*1.02,v.y*1.02,-.012),'glowT' if c<0 else 'glowR',g,1)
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
for i in range(70):
  o=ball('st',.008+R.random()*.012,(0,0,0),'glowW' if i%3 else 'glowT',None,1);p=Vector((R.uniform(-5,5),R.uniform(-15,3),R.uniform(.2,6)))
  for t in((-5,0,10,20) if HK else (0,10,20)):key(o,'location',t,p+Vector((math.sin(i+t)*.3,t*.04,t*.05)))
# ---------- Licht
W=bpy.data.worlds.new('W');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.0035,.014,.018,1);W.node_tree.nodes['Background'].inputs[1].default_value=1.0
def area(n,loc,size,power,col,target=(0,0,.5)):
  l=bpy.data.lights.new(n,'AREA');l.energy=power;l.size=size;l.color=col;o=link(bpy.data.objects.new(n,l));o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=False;return o
area('key',(-7.5,-3.2,4.2),.9,2300,(1,.62,.30));area('key2',(-6,5,3.5),1.2,900,(1,.55,.25));area('fill',(5.5,-6,6),5,230,(.45,.8,1));area('rim',(5,7,5),3,1100,(.25,.85,1));area('chaos',(-4,-17,8),2.5,520,(1,.8,.6),(0,-13,4))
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
lin(cam);cd.shift_y=.075  # Platz oben für die Überschrift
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
  B0=1.96721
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
  os.makedirs('out2',exist_ok=True)
  for n in sys.argv[2].split(','):
    pl=plan(n);idx=range(len(pl))
    if os.environ.get('ST'):idx=[int(len(pl)*float(q)) for q in os.environ['ST'].split(',')];r.resolution_percentage=36
    for i in idx:
      p=('/tmp/l/w_' if os.environ.get('ST') else 'out2/')+f'{n}_{i:04d}.jpg'
      if os.path.exists(p) and not os.environ.get('ST'):continue
      t,sl_,am=pl[i];ff=t*30+1;S.frame_set(math.floor(ff),subframe=ff-math.floor(ff));r.motion_blur_shutter=.45*sl_
      cam.delta_location=(cam.matrix_world.to_quaternion()@Vector((0,0,-1)))*am
      r.filepath=os.path.abspath('out2/tmp.jpg');bpy.ops.render.render(write_still=True);os.rename('out2/tmp.jpg',p)
