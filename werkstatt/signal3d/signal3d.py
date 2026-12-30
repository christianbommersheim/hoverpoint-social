# „Kein Signal“ – Rückkehrhöhe als eine Kamerafahrt. python3 signal3d.py prev 1,9,14 | python3 signal3d.py render 1 1180
import bpy,math,random,sys,os,time
from mathutils import Vector
sys.argv=[a for a in sys.argv];MODE=sys.argv[1]
FPS=30;BAR=2.4;T0=7.0            # Einsatz nach zwei Takten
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


def leafmat(n,c,tr):return mat(n,c,.8)
for a_,c_ in(('g1','#4F7A33'),('g2','#6E8F3A'),('g3','#9A9A4C')):M[a_]=mat(a_,c_,.8)
M['skin']=mat('skin','#E2A67E',.7);M['jean']=mat('jean','#2B4258',.8);M['wood']=mat('wood','#8A6238',.7);M['n1']=mat('n1','#2F6B4A',.85);M['n2']=mat('n2','#41804C',.85);M['n3']=mat('n3','#5E9145',.85);M['jacke']=mat('jacke','#14B8CE',.6,emit=.12);M['stein']=mat('stein','#8C8474',.9);M['licht']=mat('licht','#FFC56B',.5,emit=14);M['see']=mat('see','#0E3B47',.06,metal=.55)
M['pr']=mat('pr','#EF4444',.5,emit=5);M['pa']=mat('pa','#F59E0B',.5,emit=4);M['pg']=mat('pg','#22C55E',.5,emit=4);M['cy']=mat('cy','#35E0F2',.5,emit=6);M['pad']=mat('pad','#F07A2A',.6);M['weiss']=mat('weiss','#F4F4EC',.6)
m_=4.9/150  # Maßstab: 150 m Strecke
H20,H35,H60=20*m_,35*m_,60*m_
box('floor',80,80,.1,(0,0,-.72),'floor',bev=0)
D=empty('Diorama');cyl('slab',3.62,.42,(0,0,-.44),'slab',D,seg=128);cyl('grass',3.53,.05,(0,0,-.03),'grass',D,seg=128);cyl('ring',3.66,.03,(0,0,-.2),'glowT',D,seg=128)
PX=Vector((-2.5,-.45,0));PAD=Vector((-2.15,-.25,0));DX=Vector((2.4,-.1,H20))
# ---------- See mit Steg und Burgturm (das Motiv)
LK=Vector((2.55,1.25,0))
o=cyl('see',1,.012,(LK.x,LK.y,.014),'see',D,seg=64);o.scale=(.78,1.0,1);o=cyl('ufer',1,.01,(LK.x,LK.y,.009),'g3',D,seg=64);o.scale=(.86,1.08,1)
for i in range(9):box('st',.11,.05,.012,(2.05+.0*i,.35+.062*i,.05),'wood',D,bev=.003)
tu=empty('turm',(1.75,2.55,.02),D);cyl('t',.17,.62,(0,0,0),'stein',tu,seg=20);cyl('t2',.2,.08,(0,0,.62),'stein',tu,seg=20)
for i in range(8):a=i*.785;box('z',.06,.05,.07,(math.cos(a)*.18,math.sin(a)*.18,.7),'stein',tu,bev=.006,rot=a)
box('f',.05,.02,.1,(.02,-.168,.36),'licht',tu,bev=.004);box('f',.05,.02,.08,(-.07,-.16,.16),'licht',tu,bev=.004)
# ---------- Wald: Nadelbäume bis 35 m
def con(k):
  import bmesh
  rr=random.Random(40+k);bm=bmesh.new();L=7;seg=18
  for j in range(L):
    f=j/L;r0=.235*(1-f)**.85+.03;z0=.16+.80*f;z1=z0+.30*(1-.45*f);n0=rr.random()*6
    top=bm.verts.new((0,0,min(1.02,z1)));ring=[]
    for i in range(seg):
      a=i/seg*6.283;q=r0*(.80+.20*(i%2)+rr.uniform(-.09,.09));ring.append(bm.verts.new((math.cos(a+n0)*q,math.sin(a+n0)*q,z0-.05*(i%2)+rr.uniform(-.012,.012))))
    mid=bm.verts.new((0,0,z0+.05))
    for i in range(seg):bm.faces.new((ring[i],ring[(i+1)%seg],top));bm.faces.new((ring[(i+1)%seg],ring[i],mid))
  me=bpy.data.meshes.new('con');bm.to_mesh(me);bm.free();me.materials.append(M[['n1','n2','n1','n3'][k%4]]);return me
CO=[con(k) for k in range(8)]
def nadel(x,y,h):
  o=bpy.data.objects.new('n',CO[R.randrange(8)]);w=h*(.9+R.random()*.35);o.scale=(w,w,h);o.location=(x,y,.0);o.rotation_euler=(R.uniform(-.03,.03),R.uniform(-.03,.03),R.random()*6.28);link(o,D);cyl('st',.022*h,.2*h,(x,y,0),'trunk',D,seg=7)
def leafmesh(k,m):
  import bmesh
  from mathutils import noise
  bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1)
  for v in bm.verts:v.co*=1+.22*noise.noise(v.co*1.7+Vector((k*9,0,0)))+.16*noise.noise(v.co*5+Vector((0,k*7,0)))+.12*noise.noise(v.co*12+Vector((k,k,0)))
  me=bpy.data.meshes.new('lm');bm.to_mesh(me);bm.free();me.materials.append(M[m]);return me
LM=[leafmesh(k,['leaf','leaf2','leaf'][k%3]) for k in range(9)]
def tree(x,y,s):
  g=empty('tree',(x,y,.02),D);g.scale=(s,s,s);cyl('st',.022,.34,(0,0,0),'trunk',g,seg=8);k0=R.randrange(3)
  for i in range(5):
    o=bpy.data.objects.new('l',LM[k0+3*R.randrange(3)]);a=i*2.4+x*9;q=.1*(i>0);e=.125*(1-.12*i)*(1.15 if i==0 else 1);o.scale=(e,e,e);o.location=(math.cos(a)*q,math.sin(a)*q,.34+.05*i);o.rotation_euler=(R.random()*6,R.random()*6,0);link(o,g)

pts=[];tr_=0
while len(pts)<120 and tr_<6000:
  tr_+=1;x=R.uniform(-.92,.92);y=R.uniform(-1.05,2.95)
  if x*x+y*y>3.3**2 or any((x-a)**2+(y-b)**2<.205**2 for a,b in pts):continue
  pts.append((x,y));ran=min(1,(.92-abs(x))/.35);nadel(x,y,H35*(.80+.10*ran+R.random()*.10))
print('Wald',len(pts),flush=True)
nadel(.80,.0,H35);nadel(.62,.16,H35*.98);nadel(.6,-.2,H35*.97)
n=0
while n<30:
  a=R.random()*6.283;q=2.4+R.random()*1.0;x,y=math.cos(a)*q,math.sin(a)*q
  if abs(x)<1.15 or y<-.9 or (x>1.4 and y<2.3) or (x<-1.5 and y<.9):continue
  tree(x,y,.8+R.random()*.8);n+=1
# ---------- Wiese
def tuft(k):
  import bmesh
  rr=random.Random(100+k);bm=bmesh.new()
  for i in range(30):
    a=rr.random()*6.283;q=.075*math.sqrt(rr.random());x,y=math.cos(a)*q,math.sin(a)*q;h=.035+.06*rr.random();b=rr.random()*6.283;le=.01+.04*rr.random();w=.003+.002*rr.random();dx,dy=math.cos(b),math.sin(b);v=[bm.verts.new((x-dy*w,y+dx*w,0)),bm.verts.new((x+dy*w,y-dx*w,0)),bm.verts.new((x+dx*le,y+dy*le,h))];bm.faces.new(v)
  me=bpy.data.meshes.new('tuft');bm.to_mesh(me);bm.free();me.materials.append(M[['g1','g2','g1','g3'][k]]);return me
TU=[tuft(k) for k in range(4)];n=0
for i in range(5200):
  a=R.random()*6.283;q=3.45*math.sqrt(R.random());x,y=math.cos(a)*q,math.sin(a)*q
  if ((x-LK.x)/.8)**2+((y-LK.y)/1.02)**2<1 or (x-PAD.x)**2+(y-PAD.y)**2<.2**2 or (abs(x)<.8 and y>-.8):continue
  o=bpy.data.objects.new('t',TU[R.randrange(4)]);s_=.8+R.random()*.7;o.scale=(1,1,s_);o.location=(x,y,.02);o.rotation_euler=(0,0,R.random()*6.28);link(o,D);n+=1
for i in range(90):
  x,y=R.uniform(-3.2,3.2),R.uniform(-3.1,-.9)
  if x*x+y*y<11:cyl('bs',.002,.07,(x,y,.02),'g1',D,seg=5);ball('bl',.011,(x,y,.095),['weiss','amber'][i%2],D,1)
def person(col,p):
  g=empty('p',(p.x,p.y,.02),D);k=[]
  for y in(-1,1):
    l=empty('bein',(0,y*.026,.2),g);box('b',.036,.036,.2,(0,0,-.2),'jean',l,bev=.012);box('sch',.06,.038,.03,(.01,0,-.205),'dark',l,bev=.01);k.append(l)
  box('rumpf',.07,.115,.17,(0,0,.19),col,g,bev=.03)
  for y in(-1,1):a=empty('arm',(0,y*.068,.34),g);box('a',.03,.03,.15,(0,0,-.15),col,a,bev=.012);ball('h',.017,(0,0,-.16),'skin',a,2);k.append(a)
  box('ref',.074,.12,.016,(0,0,.24),'glowW',g,bev=.003);ball('kopf',.045,(0,0,.415),'skin',g,3);o=ball('haar',.049,(-.008,0,.425),'trunk',g,3);o.scale=(1,1,.85);return g,k

# ---------- Pilot mit Fernsteuerung
pil,pk=person('jacke',PX);pil.rotation_euler=(0,0,.12);pil.scale=(1.25,)*3
for j,a in enumerate(pk[2:]):a.rotation_euler=(0,-1.05,0)
box('fs',.06,.13,.022,(.135,0,.255),'dark',pil,bev=.008);box('fsb',.05,.075,.004,(.135,0,.278),'cy',pil,bev=.002)
for y in(-.05,.05):cyl('an',.003,.07,(.165,y,.27),'dark',pil,seg=6)
cyl('pad',.17,.012,(PAD.x,PAD.y,.02),'pad',D,seg=40);cyl('pad2',.13,.013,(PAD.x,PAD.y,.0205),'weiss',D,seg=40);cyl('pad3',.11,.0135,(PAD.x,PAD.y,.021),'pad',D,seg=40)
HAND=PX+Vector((.18,.0,.36))
M['mot']=mat('mot','#1B1F22',.35,metal=.6);M['lens']=mat('lens','#05080C',.04,coat=1);M['schale']=mat('schale','#DfE4E4',.32,coat=.5);M['teal2']=mat('teal2','#10AEC4',.35,coat=.4)
def drone(s=1,m=None):
  g=empty('dr');box('body',.15,.27,.062,(0,.005,-.022),'schale',g,bev=.03);box('top',.105,.17,.03,(0,.03,.028),'schale',g,bev=.014);box('naht',.154,.274,.005,(0,.005,.006),'mot',g,bev=.002);box('str',.03,.12,.004,(0,.04,.057),'teal2',g,bev=.002)
  box('nase',.10,.03,.036,(0,-.122,-.008),'mot',g,bev=.012)
  for x in(-.03,.03):ball('sen',.0115,(x,-.136,.012),'lens',g,3)
  box('gim',.05,.035,.012,(0,-.10,-.036),'mot',g,bev=.005);box('gim2',.008,.03,.045,(.034,-.112,-.072),'steel',g,bev=.003);box('kam',.05,.05,.044,(0,-.115,-.078),'mot',g,bev=.012)
  for q,l,mm in((.0185,.018,'steel'),(.015,.0215,'lens')):o=cyl('obj',q,l,(0,-.138,-.056),mm,g,seg=28);o.rotation_euler=(math.pi/2,0,0)
  for a in(-1,1):
    for c in(-1,1):
      v=Vector((a*.215,c*.2,.03));box('arm',.03,.235,.02,(a*.13,c*.12,-.002),'schale',g,bev=.009,rot=math.atan2(-a*.2,c*.2));cyl('mot',.025,.05,(v.x,v.y,-.004),'mot',g,seg=24);cyl('mk',.018,.012,(v.x,v.y,.046),'steel',g,seg=20);cyl('rotor',.135,.003,(v.x,v.y,.058),'rot',g,seg=40)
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


# ---------- Zeiten
TC=18.40;TR,TR2=19.7,21.6;TQ=22.1;TP=26.3;T2=30.9;TE=40.6
bar=lambda n:n
h1=drone(.92,'wall2')
edge=Vector((.93,-.02,H20))
pts_=[[-.2,2.42,-.1,H20],[2.5,2.36,-.13,H20+.02],[T0,2.40,-.1,H20],[9.6,2.40,-.1,H20-.01],[10.8,2.36,-.09,H20],[13.2,2.02,-.07,H20],[15.8,1.56,-.04,H20],[17.5,1.18,-.03,H20],[TC,edge.x,edge.y,edge.z]]
path(h1,pts_)
for t in(T0,TC):pass
# Aufprall, Trudeln, Rückspulen
def pk3(t,l,r):key(h1,'location',t,l);key(h1,'rotation_euler',t,r)
pk3(TC,edge,(0,-.12,0));pk3(TC+.12,edge+Vector((.07,-.03,-.02)),(.5,.6,.3))
for i in range(1,9):
  u=i/8;pk3(TC+.12+.85*u,edge+Vector((.07+.10*u,-.03-.12*u,-.02-(H20-.11)*u*u)),(.5+2.4*u,.6+1.5*u,.3+1.8*u))
fall=edge+Vector((.17,-.15,-.02-(H20-.11)));pk3(TR,fall,(2.9,2.1,2.1))
# rückwärts: hoch an die Kante, zurück zum Motiv, zurück zum Startplatz
pk3(TR+.35,edge,(0,.2,0));pk3(TR+.85,(2.4,-.1,H20),(0,.3,0));pk3(TR+1.2,(1.2,-.75,H35*1.25),(0,.3,0));pk3(TR+1.6,(-1.4,-.6,H35*1.1),(0,.2,0));pk3(TR2+.15,(PAD.x,PAD.y,.10),(0,0,0));pk3(TQ+.2,(PAD.x,PAD.y,.075),(0,0,0));pk3(28.9,(PAD.x,PAD.y,.075),(0,0,0))
lin(h1)
# Zweiter Flug: gleiche Strecke, Rückkehr auf 60 m
h2=drone(.92,'wall2')
p2=[[28.9,PAD.x,PAD.y,.075],[29.3,PAD.x+.05,PAD.y,.6],[29.8,-.9,-.5,H35*1.25],[30.3,1.4,-.4,H35*1.1],[T2-.1,2.35,-.12,H20+.03],[T2+.6,2.4,-.1,H20],[32.0,2.4,-.1,H20+.55*(H60-H20)],[32.8,2.36,-.09,H60-.02],[33.6,1.75,-.07,H60],[34.6,.45,-.06,H60],[35.5,-1.0,-.12,H60],[36.2,-1.95,-.22,H60-.02],[36.7,PAD.x,PAD.y,H60*.72],[37.5,PAD.x,PAD.y,.30],[38.0,PAD.x,PAD.y,.09],[39,PAD.x,PAD.y,.075],[41,PAD.x,PAD.y,.075]]
path(h2,p2);[vis(q,None,28.9) for q in h1.children];[vis(q,28.9) for q in h2.children]
# Nadeln und Späne beim Aufprall
for i in range(70):
  o=ball('sp',.008+R.random()*.014,(0,0,0),['n1','n2','n3','trunk'][i%4],None,1);v=Vector((R.uniform(.1,1.0),R.uniform(-.8,.8),R.uniform(-.1,1.0)));p=edge+Vector((-.05,R.uniform(-.1,.1),R.uniform(-.12,.12)))
  for j in range(9):u=j/8*1.25;q=p+v*u*.75+Vector((0,0,-1.1*u*u));q.z=max(.04,q.z);key(o,'location',TC+u,q);key(o,'location',TR+.35-u*.28,q)
  lin(o);vis(o,TC,TR+.36)
# ---------- Funkstrecke: Perlen von der Fernsteuerung zur Drohne
NB=34
def strecke(t0,t1,tv):
  ende=Vector((2.4,-.1,H20-.03))
  for i in range(NB):
    f=(i+.5)/NB;p=HAND.lerp(ende,f)
    o=ball('fu',.017,p,'cy',None,2)
    t=t0
    while t<t1:
      s_=.55+.75*max(0,math.sin((f*5-t*1.6)*6.283))**3;key(o,'scale',t,(s_,)*3);t+=.1
    lin(o);vis(o,t0,t1)
    o=ball('fr',.02,p,'pr',None,2);d=abs(f-.5)*2;anim(o,'scale',t1,.3,(1.8,)*3,(1,)*3);z=t1+.55+d*tv;anim(o,'scale',z,.25,(1,)*3,(.01,)*3,eio);key(o,'location',z,p);key(o,'location',z+.25,p+Vector((0,0,-.12)));lin(o);vis(o,t1,z+.26)
strecke(-.1,T0,1.3);strecke(30.0,T2,.7)
# ---------- Schilder
PN=[]
def schild(n,w,a,b,pos,fo=None,dz=.34):
  o=plane('sg_'+n,w,(0,0,0),strength=1.25);o.location=pos;PN.append(o);anim(o,'scale',a,.35,(.2,)*3,(1,)*3,back);anim(o,'scale',b-.2,.2,(1,)*3,(.01,)*3,eio)
  if fo:
    t=a
    while t<b:S.frame_set(round(fr(t)));q=fo.matrix_world.translation;key(o,'location',t,(q.x+.06,q.y-.30,q.z+dz));t+=.1
  lin(o);vis(o,a,b);return o
schild('kein',.6,T0+.05,10.6,DX+Vector((-.02,.02,.36)));schild('r20',.98,11.0,TC,DX,h1,.36)
schild('kein',.72,T2+.03,32.2,DX,h2,.36);schild('r60',1.25,32.5,36.6,DX,h2,.36)
# Höhenlinien als gestrichelte Bänder
def linie(z,m,a,b,x0,x1,rueck=False):
  n=int(abs(x1-x0)/.13)
  for i in range(n):
    f=i/n;x=x0+(x1-x0)*f;o=box('hl',.075,.012,.012,(x,-.1,z),m,None,bev=.003);q=a+f*.7;anim(o,'scale',q,.2,(.1,)*3,(1,)*3,back);lin(o);vis(o,q,b)
linie(H20,'pr',13.0,TR+.2,1.35,-.75);linie(H35,'pa',14.6,TR+.2,1.35,-1.25)
schild('w35',.62,14.9,TR,Vector((1.02,-.5,H35+.2)))
linie(H60,'pg',32.4,40.9,2.2,-1.95);linie(H35,'pa',33.0,40.9,1.35,-1.25);schild('w35',.62,33.2,37.2,Vector((.1,-1.05,H35+.02)))
# ---------- Frage-Karte aus dem Probeflug
K=empty('Karte',(-1.86,1.25,2.38),None,(-.04,0,.06));
for i,a,b in((0,TQ-.35,TP),(1,TP,29.2)):
  o=plane(f'sg_q{i}',2.6,(0,-.002*i,0),K,strength=1.22);o.location.z=.66-o['h']/2
  if i==0:l=tuple(o.location);anim(o,'location',a,.7,(l[0]-1.2,l[1]+2.5,l[2]+.6),l,eout)
  else:l=tuple(o.location);anim(o,'location',28.7,.5,l,(l[0]-1.4,l[1]+2.6,l[2]+1.2),eio)
  lin(o);vis(o,a,b)
# Pollen
for i in range(110):
  o=ball('st',.0035+R.random()*.005,(0,0,0),'glowW',None,1);p=Vector((R.uniform(-3,3),R.uniform(-3,2.4),R.uniform(.12,2.8)))
  for t in(0,20,42):key(o,'location',t,p+Vector((math.sin(i+t)*.3+t*.012,math.cos(i*2+t)*.2,math.sin(i*3+t)*.12)))
# ---------- Licht: Sonne steht links hinten knapp über dem Horizont
W=bpy.data.worlds.new('W');S.world=W;W.use_nodes=True;wt=W.node_tree;bg=wt.nodes['Background'];tc=wt.nodes.new('ShaderNodeTexCoord');sx=wt.nodes.new('ShaderNodeSeparateXYZ');cr_=wt.nodes.new('ShaderNodeValToRGB')
q=cr_.color_ramp;q.elements[0].position=.0;q.elements[0].color=(1.0,.36,.12,1);q.elements[1].position=.62;q.elements[1].color=(.006,.018,.034,1)
for a_,c_ in((.05,(.62,.20,.10,1)),(.13,(.17,.085,.12,1)),(.27,(.024,.042,.075,1))):q.elements.new(a_).color=c_
wt.links.new(tc.outputs['Generated'],sx.inputs[0]);wt.links.new(sx.outputs[2],cr_.inputs[0]);wt.links.new(cr_.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.85
def area(n,loc,size,power,col,target=(0,0,.2)):
  l=bpy.data.lights.new(n,'AREA');l.energy=power;l.size=size;l.color=col;o=link(bpy.data.objects.new(n,l));o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=False;return o
area('sonne',(-7.0,6.2,2.9),1.0,3600,(1,.60,.29));area('vorn',(4.5,-6.5,4.5),4,1050,(1,.82,.64));area('links',(-6,-5,3.5),4,320,(.75,.85,1));area('kalt',(6,5,5),3,520,(.45,.78,1))
# ---------- Kamera
cd=bpy.data.cameras.new('cam');cam=link(bpy.data.objects.new('cam',cd));S.camera=cam;cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.dof.use_dof=True
KF=[[0,(3.12,-1.02,.86),(2.30,-.04,.80),40,5],[3.3,(2.86,-1.12,.80),(2.26,-.04,.80),40,5],[5.2,(1.0,-7.3,2.5),(.05,0,1.2),34,6],[6.7,(.35,-8.4,2.8),(0,0,1.25),33,6],
 [7.7,(1.75,-2.35,1.05),(2.3,0,.86),38,3],[10.2,(2.05,-2.15,.98),(2.3,0,.86),38,3],[12.6,(1.85,-3.3,1.2),(1.85,0,.98),36,4],[15.4,(1.35,-3.7,1.25),(1.32,0,1.02),36,4],[17.8,(1.25,-2.5,.98),(1.0,0,.86),37,3],[18.9,(1.32,-2.35,.92),(1.02,0,.66),37,3],[19.6,(1.3,-2.5,.95),(1.02,0,.66),36,3],[20.5,(.7,-4.9,1.7),(1.0,0,1.15),35,4],
 [21.8,(-1.95,-4.9,1.62),(-1.74,.6,1.5),35,5],[28.6,(-1.85,-4.45,1.62),(-1.74,.6,1.5),35,5],
 [30.4,(1.4,-5.4,2.0),(1.3,0,1.25),34,5],[31.6,(2.0,-4.3,1.75),(2.05,0,1.35),35,5],[32.9,(1.6,-4.7,2.6),(1.7,0,1.85),35,5],[34.4,(.45,-4.9,3.0),(.35,0,1.75),34,5],[35.8,(-1.1,-4.6,2.7),(-1.25,0,1.6),34,5],[37.4,(-1.75,-3.3,1.45),(-2.1,-.2,.95),35,4],[38.6,(-1.5,-4.6,2.0),(-1.6,-.1,1.2),33,5],[41.5,(.1,-8.6,3.0),(0,0,1.45),30,8]]
def cr(i,t):
  P=KF;n=len(P);k=0
  while k<n-2 and t>P[k+1][0]:k+=1
  a,b=P[k],P[k+1];z,c=P[max(0,k-1)],P[min(n-1,k+2)];h=b[0]-a[0];u=min(1,max(0,(t-a[0])/h));g=lambda p:(p[i] if isinstance(p[i],tuple) else (p[i],))
  o=[]
  for A,B_,Z,C_ in zip(g(a),g(b),g(z),g(c)):
    m0=(B_-Z)/max(b[0]-z[0],1e-3)*h*.9;m1=(C_-A)/max(c[0]-a[0],1e-3)*h*.9
    o.append(A*(2*u**3-3*u*u+1)+m0*(u**3-2*u*u+u)+B_*(-2*u**3+3*u*u)+m1*(u**3-u*u))
  return o
END=1218
for f in range(1,END+20,1):
  t=(f-1)/FPS;p=Vector(cr(1,t));g=Vector(cr(2,t));sh=.05*math.exp(-max(0,t-T0)*5) if t>=T0 else 0
  sh+=.07*math.exp(-(t-TC)*5) if t>=TC and t<TR else 0
  p+=Vector((math.sin(t*1.3)*.02+sh*math.sin(t*70),0,math.sin(t*1.7)*.02+sh*math.cos(t*61)))
  cam.location=p;d=g-p;cam.rotation_mode='QUATERNION';qn=d.to_track_quat('-Z','Y')
  if f>1:qn.make_compatible(cam.rotation_quaternion)
  cam.rotation_quaternion=qn;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
  cd.lens=cr(3,t)[0];cd.keyframe_insert('lens',frame=f);cd.dof.focus_distance=d.length;cd.dof.keyframe_insert('focus_distance',frame=f);cd.dof.aperture_fstop=max(1.4,cr(4,t)[0]*.5);cd.dof.keyframe_insert('aperture_fstop',frame=f)
for o in PN:
  for f in range(1,END,10):
    t=(f-1)/FPS;d=Vector(cr(1,t))-Vector(o.location);key(o,'rotation_euler',t,(0,0,math.atan2(d.x,-d.y)))
  lin(o)
lin(cam);cd.shift_y=.075  # Platz oben für die Überschrift
# ---------- Render
r=S.render;r.engine='CYCLES';r.fps=FPS;r.resolution_x=1080;r.resolution_y=1920;S.frame_start=1;S.frame_end=END
S.view_settings.view_transform='Khronos PBR Neutral';S.view_settings.look='None'
cy=S.cycles;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.use_adaptive_sampling=True;cy.adaptive_threshold=.05;cy.max_bounces=int(os.environ.get('MB','3'));cy.diffuse_bounces=1;cy.glossy_bounces=2;cy.transparent_max_bounces=8;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=4
cy.denoising_quality=os.environ.get('Q','HIGH');cy.denoising_prefilter=os.environ.get('PF','ACCURATE');r.use_persistent_data=True;r.use_motion_blur=not os.environ.get('NOMB');r.motion_blur_shutter=.45;r.image_settings.file_format='JPEG';r.image_settings.quality=95
if MODE=='prev':
  r.resolution_percentage=int(os.environ.get('P','37'));cy.samples=int(os.environ.get('N','10'))
  for t in sys.argv[2].split(','):
    S.frame_set(round(fr(float(t))));r.filepath=f'/tmp/l/b_{t}.jpg';a=time.time();bpy.ops.render.render(write_still=True);print('t',t,'s %.1f'%(time.time()-a),flush=True)
else:
  cy.samples=int(os.environ.get('N','10'));a,b=int(sys.argv[2]),int(sys.argv[3]);st=int(os.environ.get('SCHR','1'));od=os.environ.get('AUS','outs');os.makedirs(od,exist_ok=True)
  if os.environ.get('P'):r.resolution_percentage=int(os.environ['P'])
  def plan(f):
    t=(f-1)/FPS
    if TQ<t<28.7:return 100,1,4
    return 85,1,4
  for f in range(a,b+1):
    pz,st,ns=plan(f)
    if (f-1)%st and a!=b:continue
    p=f'{od}/f{f:04d}.jpg'
    if os.path.exists(p):continue
    r.resolution_percentage=pz;cy.samples=ns;S.frame_set(f);r.filepath=os.path.abspath(od+'/tmp.jpg');bpy.ops.render.render(write_still=True);os.rename(od+'/tmp.jpg',p)
