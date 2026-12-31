# „Kein Signal“ in echten Maßen (1 Einheit = 1 m): Schnitte statt einer Fahrt. EINST=A python3 signal_m.py prev 1,2 | film
import bpy,math,random,sys,os,time
import numpy as np
from mathutils import Vector,Matrix,noise as NZ
MODE=sys.argv[1];EI=os.environ['EINST'];FPS=24;T0=7.0;TC=18.40
fr=lambda t:t*FPS+1
q_=open('/home/claude/b3/signal_kino.py').read()
def aus(a,b):i=q_.index(a);exec(compile(q_[i:q_.index(b,i)],a,'exec'),globals())
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;C=bpy.context.collection;R=random.Random(4);D=None
aus('# ---------- Materialien','def tex(');aus('def tex(','# ---------- Bausteine');aus('# ---------- Bausteine','# ---------- Animation');aus('# ---------- Animation','def rise(')
aus('def vis(','def fly(');aus('def struktur(',"M['g1']=")
PLAN=dict(A=(0,3.3),B=(3.3,7.0),C=(7.0,10.6),D=(10.6,14.2),E=(14.2,16.6),F=(16.6,19.7),G=(21.6,29.1),H=(29.1,30.9),I=(30.9,33.0),J=(33.0,36.7),K=(36.7,40.7))
TA,TE=PLAN[EI];F0,F1=round(fr(TA)),round(fr(TE))-1
# Grasfarben
for n,c in(('g1','#55682B'),('g2','#74782F'),('g3','#9C8A4C')):M[n]=leafmat(n,c,.5)
for n,c in(('n1','#1F3A26'),('n2','#284626'),('n3','#354D28')):M[n]=leafmat(n,c,.25)
M['leaf']=leafmat('leaf','#4A6428',.4);M['leaf2']=leafmat('leaf2','#66702C',.4);M['schilf']=leafmat('schilf','#8C8147',.4)
M['trunk']=struktur(mat('trunk','#4A3526',.9),3,.4,.05,.6);M['wood']=struktur(mat('wood','#6E5238',.6),6,.4,.15,.4);M['stein']=struktur(mat('stein','#8A8172',.9),1.6,.4,.1,.9)
M['licht']=mat('licht','#FFB95A',.5,emit=16);M['pr']=mat('pr','#EF4444',.5,emit=5);M['pa']=mat('pa','#F59E0B',.5,emit=4);M['pg']=mat('pg','#22C55E',.5,emit=4);M['cy']=mat('cy','#35E0F2',.5,emit=7);M['pad']=struktur(mat('pad','#E8702A',.75),30,.12,.05,.2);M['weiss']=struktur(mat('weiss','#E9E9E0',.7),20,.08)
# ---------- Gelände
m1=30.6
def hoehe(x,y):
  x/=m1;y/=m1;d=math.hypot(x,y*.9);u=min(1,max(0,(d-4.9)/9));u=u*u*(3-2*u);h=NZ.fractal(Vector((x*.045+3,y*.045+7,0)),1,2,4)
  berg=max(0,(y-9)/26);return m1*u*(1.1*h+.5+2.6*berg*(.55+.6*NZ.noise(Vector((x*.05+1.7,4,0)))))
SEE=(96,42,47,62)
def imsee(x,y,plus=0):
  a=math.atan2(y-SEE[1],x-SEE[0]);k=1+.10*math.sin(3*a+1)+.06*math.sin(5*a+.4)+.03*math.sin(9*a);return math.hypot((x-SEE[0])/(SEE[2]*k+plus),(y-SEE[1])/(SEE[3]*k+plus))<1
def erde():
  m=mat('erde','#4C5227',.95);t=m.node_tree;p=t.nodes['Principled BSDF'];g=t.nodes.new('ShaderNodeNewGeometry');L=t.links.new;v=None
  for sc,a,b in((.035,(.055,.075,.018,1),(.17,.15,.05,1)),(.9,(.6,.6,.6,1),(1.35,1.3,1.2,1)),(9,(.55,.55,.55,1),(1.4,1.4,1.35,1))):
    n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=5;L(g.outputs['Position'],n.inputs['Vector']);r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.34;r.color_ramp.elements[1].position=.66;r.color_ramp.elements[0].color=a;r.color_ramp.elements[1].color=b;L(n.outputs[0],r.inputs[0])
    if v is None:v=r.outputs[0]
    else:
      mu=t.nodes.new('ShaderNodeMix');mu.data_type='RGBA';mu.blend_type='MULTIPLY';mu.inputs[0].default_value=1;L(v,mu.inputs[6]);L(r.outputs[0],mu.inputs[7]);v=mu.outputs[2]
  L(v,p.inputs['Base Color']);b=t.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=.15;L(n.outputs[0],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal']);return m
M['erde']=erde()
def netz(n,vs,fs,m,sm=True):
  me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.materials.append(M[m]);me.polygons.foreach_set('use_smooth',[sm]*len(me.polygons));return me
def boden():
  n=230;vs=[];fs=[]
  for j in range(n+1):
    for i in range(n+1):
      a=(i/n*2-1);b=j/n*2-1;x=math.copysign(abs(a)**1.9,a)*1450;y=45+(math.copysign(abs(b)**1.9,b)*(1650 if b>0 else 700));z=hoehe(x,y);vs.append((x,y,z-(1.2 if imsee(x,y,-1.5) else 0)))
  for j in range(n):
    for i in range(n):k=j*(n+1)+i;fs.append((k,k+1,k+n+2,k+n+1))
  link(bpy.data.objects.new('boden',netz('boden',vs,fs,'erde')))
boden()
# See: spiegelnd mit leichten Wellen
m=mat('see','#04141A',.03);t=m.node_tree;p=t.nodes['Principled BSDF'];p.inputs['IOR'].default_value=1.33;g=t.nodes.new('ShaderNodeNewGeometry');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,.45,1);t.links.new(g.outputs['Position'],mp.inputs[0]);h=None
for sc,k in((.55,1),(2.6,.35)):
  n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=3;t.links.new(mp.outputs[0],n.inputs['Vector']);b=t.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=.05*k;b.inputs['Strength'].default_value=.8;t.links.new(n.outputs[0],b.inputs['Height'])
  if h:t.links.new(h,b.inputs['Normal'])
  h=b.outputs[0]
t.links.new(h,p.inputs['Normal']);M['see']=m
vs=[(SEE[0],SEE[1],-.05)];fs=[]
for k in range(160):
  a=k/160*2*math.pi;q=1+.10*math.sin(3*a+1)+.06*math.sin(5*a+.4)+.03*math.sin(9*a);vs.append((SEE[0]+math.cos(a)*SEE[2]*q,SEE[1]+math.sin(a)*SEE[3]*q,-.05));fs.append((0,k+1,(k+1)%160+1))
link(bpy.data.objects.new('see',netz('see',vs,fs,'see',False)))
# ---------- Fichten: Quirle, Äste, Nadelzweige
def fichte(k,H=33,fein=1):
  rr=random.Random(300+k);vs=[];fs=[];mi=[];z=1.6 if k%2 else 3.2
  def rohr(p,r,ma,ns=7):
    b=len(vs)
    for (a,ra) in zip(p,r):
      for i in range(ns):q=6.2832*i/ns;vs.append((a[0]+ra*math.cos(q),a[1]+ra*math.sin(q),a[2]))
    for j in range(len(p)-1):
      for i in range(ns):fs.append((b+j*ns+i,b+j*ns+(i+1)%ns,b+(j+1)*ns+(i+1)%ns,b+(j+1)*ns+i));mi.append(ma)
  rohr([(math.sin(q*.4)*.05,0,H*q/12) for q in range(13)],[.30*(1-q/12)**.8+.012 for q in range(13)],1,9)
  fq=1 if fein<2 else .36
  while z<H-.25:
    f=z/H;L0=.168*H*(1-f)**.72+.30;n=5+(rr.random()<.5)
    a0=rr.random()*6.28
    for i in range(n):
      a=a0+6.2832*i/n+rr.uniform(-.25,.25);L=L0*rr.uniform(.70,1.14)*(rr.uniform(.4,.8) if rr.random()<.12 else 1);ca,sa=math.cos(a),math.sin(a);dr=.34*(1-f)**.7+.02;z0=z+rr.uniform(-.2,.2)
      P=lambda u:(ca*L*u,sa*L*u,z0-dr*L*u*(1.25-u*.85)+.10*L*u*u)
      # Ast als dünnes Dreikant
      b=len(vs)
      for u in(0,.35,.7,1):
        x,y,zz=P(u);w=.030*(1-u*.9)*(L/3+.3);vs.extend([(x-sa*w,y+ca*w,zz),(x+sa*w,y-ca*w,zz),(x,y,zz+w)])
      for j in range(3):
        for q in range(3):fs.append((b+j*3+q,b+j*3+(q+1)%3,b+(j+1)*3+(q+1)%3,b+(j+1)*3+q));mi.append(1)
      nz=max(5,int(L*(9 if fein==2 else 5.8 if fein else 3.4)))
      for j in range(nz):
        u=.10+.90*(j+rr.random()*.6)/nz
        for s in(-1,1):
          x,y,zz=P(min(u,1));l=(.36*L*(1-u)**.70+.22)*rr.uniform(.7,1.2);an=a+s*rr.uniform(.75,1.15);dx,dy=math.cos(an),math.sin(an);dz=-rr.uniform(.18,.55);nn=max(3,int(l/((.075 if fein else .17)*fq)))
          w=(.085 if fein else .17)*(.55 if fein==2 else 1)
          for e in range(nn):
            v=e/nn;px,py,pz=x+dx*l*v,y+dy*l*v,zz+dz*l*v*(.6+.7*v);st=l/nn*2.1;ww=w*(1-.55*v)*rr.uniform(.8,1.25)
            for s2 in(-1,1):
              b=len(vs);vs.extend([(px,py,pz),(px+dx*st*.45,py+dy*st*.45,pz+dz*st*.45),(px+dx*st*.75-dy*s2*ww,py+dy*st*.75+dx*s2*ww,pz+dz*st*.6+rr.uniform(-.018,.012))]);fs.append((b,b+1,b+2));mi.append(0)
    z+=(.60 if fein else .75)*(1-.45*f)*rr.uniform(.8,1.2)
  me=bpy.data.meshes.new('fi');me.from_pydata(vs,[],fs);me.materials.append(M[['n1','n2','n1','n3'][k%4]]);me.materials.append(M['trunk']);me.polygons.foreach_set('material_index',mi);return me
nah_w=EI in'DEFJ'
FI=[fichte(k,fein=2 if EI=='F' and k<2 else 1 if nah_w else 0) for k in range(5 if nah_w else 4)]
print('Fichte',len(FI[0].polygons),flush=True)
def baum(x,y,h,k=None,z=0):
  o=bpy.data.objects.new('fi',FI[R.randrange(len(FI)) if k is None else k]);s=h/33;w=s*R.uniform(.88,1.12);o.scale=(w,w,s);o.location=(x,y,z);o.rotation_euler=(R.uniform(-.02,.02),R.uniform(-.02,.02),R.random()*6.28);return link(o)
WX=28;pts=[(31.2,-3.0)];baum(31.2,-3.0,34,0).rotation_euler=(0,0,.4)
n_=0
while len(pts)<330 and n_<30000:
  n_+=1;x=R.uniform(-WX,WX);y=R.uniform(-62,135)
  if any((x-a)**2+(y-b)**2<4.6**2 for a,b in pts) or imsee(x,y,4):continue
  pts.append((x,y));ra=min(1,(WX-abs(x))/7);baum(x,y,26+5*ra+R.random()*4)
print('Wald',len(pts),flush=True)
# Büsche und Laubbäume am Rand
def laub(k,m):
  rr=random.Random(k*7+1);vs=[];fs=[]
  for i in range(5200):
    d=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1))).normalized();q=(.55+.5*rr.random()**.5)*(1+.36*NZ.noise(d*1.9+Vector((k*9,0,0))));p=d*q
    n=(d+Vector((rr.uniform(-.8,.8),rr.uniform(-.8,.8),rr.uniform(-.3,.9)))).normalized();u=n.orthogonal().normalized();a=rr.random()*6.28;w=n.cross(u);e1=u*math.cos(a)+w*math.sin(a);e2=n.cross(e1);l=rr.uniform(.035,.065);b=len(vs);vs+=[p+e1*l,p+e2*l*.5,p-e1*l,p-e2*l*.5];fs.append((b,b+1,b+2,b+3))
  return netz('lm',vs,fs,m,False)
LB=[laub(k,['leaf','leaf2'][k%2]) for k in range(4)]
def busch(x,y,s,z=0,stamm=0):
  if stamm:cyl('st',.16,s*1.2,(x,y,z),'trunk',seg=9)
  for i in range(4 if stamm else 2):
    o=bpy.data.objects.new('l',LB[R.randrange(4)]);a=R.random()*6.28;q=s*.45*(i>0);o.scale=(s*R.uniform(.7,1),s*R.uniform(.7,1),s*R.uniform(.6,.9));o.location=(x+math.cos(a)*q,y+math.sin(a)*q,z+s*(.45+1.1*stamm+.28*i*stamm));o.rotation_euler=(0,0,R.random()*6);link(o)
for i in range(95):
  s=R.choice([-1,1]);y=R.uniform(-62,130);x=s*(WX+R.uniform(2.5,7.5))
  if imsee(x,y,2) or (s>0 and abs(y+3)<6):continue
  busch(x,y,R.uniform(.7,2.0))
for i in range(46):
  a=R.random()*6.28;q=R.uniform(150,260);x,y=math.cos(a)*q,math.sin(a)*q
  if imsee(x,y,5) or abs(x)<45 or(x<-60 and abs(y)<60):continue
  busch(x,y,R.uniform(3,5),hoehe(x,y),1)
for i in range(230):
  a=R.random()*6.28;gx,gy=R.choice([(-150,-60),(-190,70),(-130,130),(-260,-20),(-330,120),(-240,-150),(190,150),(230,30)]);x=gx+R.gauss(0,22);y=gy+R.gauss(0,16)
  if imsee(x,y,6) or math.hypot(x+73,y)<45:continue
  busch(x,y,R.uniform(2.6,5.2),hoehe(x,y)-.3,1)
# ferne Wälder auf den Hügeln
import types
def fern():
  L=[fichte(20+k,30,0) for k in range(3)] if False else None
  rr=random.Random(77);cone=[]
  for k in range(4):
    vs=[];fs=[]
    for i in range(110):
      f=(i+rr.random())/110;z=1.5+27*f;Lq=4.6*(1-f)**.85+.3;a=i*2.4;ca,sa=math.cos(a),math.sin(a);w=Lq*.30
      for s in(-1,1):
        for u0 in(.05,.4,.7):b=len(vs);u1=min(1,u0+.42);zz=lambda u:z-.42*Lq*u;ww=w*(1-u0*.7)*rr.uniform(.7,1.2)*s;vs+=[(ca*Lq*u0,sa*Lq*u0,zz(u0)),(ca*Lq*u1,sa*Lq*u1,zz(u1)),(ca*Lq*u1*.95-sa*ww,sa*Lq*u1*.95+ca*ww,zz(u1)-abs(ww)*.3)];fs.append((b,b+1,b+2))
    cone.append((np.array(vs,np.float32),np.array(fs,np.int32)))
  gr={};n=0
  for i in range(15000):
    y=150+1150*rr.random()**1.3;x=rr.uniform(-1,1)*(260+y*.75)
    if NZ.noise(Vector((x*.0052+5,y*.0052,2)))<-.02 or imsee(x,y,12):continue
    gr.setdefault((round(x/300),round(y/300),n%4),[]).append((x,y,hoehe(x,y)-.6,rr.uniform(.75,1.15),rr.random()*6.28,rr.random()));n+=1
    if n>5200:break
  for (a,b,k),L in gr.items():
    v,f=cone[k];A=np.array(L,np.float32);c,s=np.cos(A[:,4]),np.sin(A[:,4]);X=v[None,:,0]*A[:,3,None];Y=v[None,:,1]*A[:,3,None];V=np.stack([X*c[:,None]-Y*s[:,None]+A[:,0,None],X*s[:,None]+Y*c[:,None]+A[:,1,None],v[None,:,2]*A[:,3,None]+A[:,2,None]],-1).reshape(-1,3)
    roh('fern',V,(f[None]+np.arange(len(L),dtype=np.int32)[:,None,None]*len(v)).reshape(-1,3),np.repeat(A[:,5],len(v)),['n1','n2','n3','n1'][k])
def roh(n,V,Fa,rnd,m):
  me=bpy.data.meshes.new(n);k=Fa.shape[1];me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(Fa.size);me.loops.foreach_set('vertex_index',Fa.ravel().astype(np.int32));me.polygons.add(len(Fa));me.polygons.foreach_set('loop_start',np.arange(len(Fa),dtype=np.int32)*k);a=me.attributes.new('rnd','FLOAT','POINT');a.data.foreach_set('value',rnd.astype(np.float32));me.materials.append(M[m]);me.update(calc_edges=False);o=bpy.data.objects.new(n,me);return link(o)
fern()
# ---------- Gras als Fliesen
def fliese(k,g,nb,h0,h1,w,m,seg=3,haeuf=.5):
  rg=np.random.default_rng(50+k);n=nb;cx=rg.random((max(1,n//22),2))*g;ci=rg.integers(0,len(cx),n);p=np.where((rg.random(n)<haeuf)[:,None],cx[ci]+rg.normal(0,.06*g/3,(n,2)),rg.random((n,2))*g)-g/2
  h=h0+(h1-h0)*rg.random(n)**1.6;b=rg.random(n)*6.283;le=h*rg.uniform(.12,.75,n);ww=w*rg.uniform(.7,1.3,n);dx,dy=np.cos(b),np.sin(b);V=[]
  for j in range(seg+1):
    f=j/seg;x=p[:,0]+dx*le*f*f;y=p[:,1]+dy*le*f*f;z=h*(f-.18*f*f);q=ww*(1-f*.92);V+=[np.stack([x-dy*q,y+dx*q,z],-1),np.stack([x+dy*q,y-dx*q,z],-1)]
  V=np.stack(V,1).reshape(-1,3).astype(np.float32);i0=np.arange(n,dtype=np.int32)[:,None]*(2*seg+2);Fa=np.concatenate([np.concatenate([i0+2*j,i0+2*j+1,i0+2*j+3,i0+2*j+2],1) for j in range(seg)]);o=roh('gras',V,Fa,np.repeat(rg.random(n),2*seg+2),m);me=o.data;bpy.data.objects.remove(o);return me
def lege(L,g,ok,x0,x1,y0,y1,s=(.85,1.25)):
  n=0
  for i in range(int((x1-x0)/g)+1):
    for j in range(int((y1-y0)/g)+1):
      x=x0+i*g;y=y0+j*g
      if not ok(x,y):continue
      for me in L if isinstance(L[0],bpy.types.Mesh) else L:
        o=bpy.data.objects.new('g',me[R.randrange(len(me))] if isinstance(me,list) else me);o.location=(x,y,hoehe(x,y));q=R.uniform(*s);o.scale=(R.choice([-1,1]),1,q);o.rotation_euler=(0,0,R.randrange(4)*math.pi/2);link(o);n+=1
  return n
PIL=Vector((-75,0,0));PAD=Vector((-72.2,-1.5,0))
grob=[[fliese(k,6,5200,.25,.62,.0085,'g1',2) for k in range(2)],[fliese(5+k,6,2300,.3,.75,.0075,'g2',2) for k in range(2)],[fliese(9,6,900,.4,.95,.006,'g3',2)]]
frei=lambda x,y,p=3:not imsee(x,y,p) and not(abs(x)<WX-2 and -60<y<134)
nahw=EI in'BCGHK'
print('grob',lege(grob,6,lambda x,y:frei(x,y) and not(nahw and math.hypot(x+73,y+1)<13),-150,165,-85,150) if EI not in'A' else lege(grob,6,lambda x,y:frei(x,y) and x>20,20,165,-60,150),flush=True)
if nahw:
  fein=[[fliese(20+k,2,5200,.05,.20,.0026,'g1') for k in range(3)],[fliese(30+k,2,2100,.08,.30,.0022,'g2') for k in range(3)],[fliese(40+k,2,240,.25,.52,.0014,'g3') for k in range(2)]]
  print('fein',lege(fein,2,lambda x,y:math.hypot(x+73,y+1)<15.5,-90,-56,-18,16),flush=True)
  for o in[o for o in C.objects if o.name.split('.')[0]=='g' and (o.location-PAD).length<2.6 and len(o.data.vertices)%8==0 and max(abs(o.location.x-PAD.x),abs(o.location.y-PAD.y))<1.7]:
    bpy.context.view_layer.update();me=o.data.copy();n8=len(me.vertices);v=np.empty(n8*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,8,3);M4=np.array(o.matrix_world,np.float32);w=v[:,0]@M4[:3,:3].T+M4[:3,3];k=np.hypot(w[:,0]-PAD.x,w[:,1]-PAD.y)<.60;v[k]=(0,0,-2);me.vertices.foreach_set('co',v.ravel());o.data=me;print('frei',int(k.sum()))
  for i in range(420):
    a=R.random()*6.28;q=R.uniform(1.6,14);x,y=PAD.x+math.cos(a)*q,PAD.y+math.sin(a)*q;h=R.uniform(.16,.34)
    if (x>-71.8 and y<-1.7) or math.hypot(x-PAD.x,y-PAD.y)<.7:continue
    cyl('bs',.0016,round(h,2),(x,y,0),'g1',seg=5);k=i%3
    o=ball('bl',.008,(x,y,h),['pa','weiss','pad'][k] if k!=0 else 'gelb',None,1) if k else ball('bl',.009,(x,y,h),'g3',None,1)
    if k:
      for q2 in range(6):e=ball('bb',.006,(x+math.cos(q2*1.047)*.012,y+math.sin(q2*1.047)*.012,h),'weiss',None,1)
# Schilf
sch=[fliese(60,3,700,.7,1.9,.007,'schilf',3,.8)]
for k in range(110):
  a=k/110*6.2832;q=1+.10*math.sin(3*a+1)+.06*math.sin(5*a+.4)+.03*math.sin(9*a);x,y=SEE[0]+math.cos(a)*(SEE[2]*q-.5),SEE[1]+math.sin(a)*(SEE[3]*q-.5)
  if NZ.noise(Vector((a*3,1,0)))>-.12:o=bpy.data.objects.new('sf',sch[0]);o.location=(x,y,-.15);o.rotation_euler=(0,0,R.random()*6);link(o)
# ---------- Burgturm und Steg am anderen Ufer
tu=empty('turm',(86,118,0));cyl('t',5.0,19,(0,0,-1),'stein',tu,seg=48,r2=4.6);cyl('t2',5.5,1.1,(0,0,17.6),'stein',tu,seg=48)
for i in range(14):a=i*.4488;box('z',1.25,.7,1.5,(math.cos(a)*5.1,math.sin(a)*5.1,18.6),'stein',tu,bev=.08,rot=a+math.pi/2)
for x,z,h in((-1.6,12.4,1.7),(1.5,8.2,1.5),(-.4,4.6,1.4)):
  a=-math.pi/2+x/4.8;box('f',.75,.5,h,(math.cos(a)*4.75,math.sin(a)*4.75,z),'licht',tu,bev=.1,rot=a+math.pi/2)
for i in range(26):box('st',2.0,.24,.05,(62,8+i*.27,.42),'wood',bev=.01) if imsee(62,8+i*.27,-1) else None
# ---------- Pilot und Drohne aus eigenen Dateien
def hole(p,wurzel):
  with bpy.data.libraries.load(p) as (a,b):b.objects=a.objects
  L=[o for o in b.objects if o];[C.objects.link(o) for o in L];return next(o for o in L if o.name.split('.')[0]==wurzel),L
def rampe(P,t):
  for (a,x),(b,y) in zip(P,P[1:]):
    if t<=b:u=min(1,max(0,(t-a)/(b-a)));u=u*u*(3-2*u);return x+(y-x)*u
  return P[-1][1]
KOPF=[(0,.55),(5,.6),(7,.0),(10.8,.0),(21.6,.05),(26.2,.0),(27.4,.12),(28.3,.0),(28.9,.10),(29.6,.18),(30.9,.80),(36.7,.80),(39.2,.22),(40.0,.18),(41,.24)]
def daumen(t,k):
  if 7.15<t<10.7:g=.95*rampe([(7.15,0),(7.5,1),(9.6,1),(10.4,.25),(10.7,.2)],t);return g*(math.sin(t*(7.3 if k else 6.1)+k)*.75+.35*math.sin(t*12.7+k*2))
  if 21<t<29:return .12*math.sin(t*1.3+k)
  if t<7:return .22*math.sin(t*1.9+k*2)
  return .32*math.sin(t*2.1+k*1.7)*(1 if t<39.4 else .15)
def bewege(L,t,f):
  kv=rampe(KOPF,t)+.015*math.sin(t*1.7)+.01*math.sin(t*2.9+1)
  for o in L:
    sk=getattr(o.data,'shape_keys',None) if o.data else None
    if sk:
      for b in sk.key_blocks:
        if b.name=='kopf':b.value=max(0,kv);b.keyframe_insert('value',frame=f)
        elif b.name.startswith('daumen'):b.value=max(-1,min(1,daumen(t,b.name[-1]=='R')));b.keyframe_insert('value',frame=f)
    if o.name.startswith('KNUEPPEL'):o.rotation_euler=Matrix.Rotation(o['wi']*max(-1,min(1,daumen(t,o.name[9]=='R'))),3,Vector(o['ax'])).to_euler();o.keyframe_insert('rotation_euler',frame=f)
def szenen_pilot():
  w,L=hole('/home/claude/mh/pilot.blend','PILOT');w.location=PIL;w.rotation_euler=(0,0,math.pi/2)
  im=bpy.data.materials['p_screen'].node_tree.nodes['BILD'];im.image=bpy.data.images.load('/home/claude/b3/tex/scr_%s.png'%('kein' if EI=='C' else 'live'))
  for f in range(F0-1,F1+3):
    t=(f-1)/FPS;bewege(L,t,f);w.rotation_euler=(.004*math.sin(t*1.1),.005*math.sin(t*.8+1),math.pi/2+.012*math.sin(t*.55));w.keyframe_insert('rotation_euler',frame=f)
  return w
if EI in'BCGHJK':szenen_pilot()
if EI in'BGHJK':cyl('pad',.42,.012,(PAD.x,PAD.y,.03),'pad',seg=64);cyl('pad2',.32,.0135,(PAD.x,PAD.y,.03),'weiss',seg=64);cyl('pad3',.27,.015,(PAD.x,PAD.y,.03),'pad',seg=64)
def weich(x):x=min(1,max(0,x));return x*x*x*(x*(x*6-15)+10)
def mix(a,b,u):return Vector(a)*(1-u)+Vector(b)*u
HOV=Vector((75,-3,20));ANF=34.2
def pos1(t):
  # Schwebeflug, ab 10,6 s Rückflug auf 20 m
  w=Vector((.10*math.sin(t*.9),.10*math.sin(t*.7+1),.07*math.sin(t*1.3)))
  if t<=10.6:return HOV+w
  d=t-10.6;v=(HOV.x-ANF)/(TC-10.6-.7);s=v*(d*d/2.8 if d<1.4 else d-.7);return Vector((HOV.x-s,-3,20))+w*max(0,1-d/3)
def pos2(t):
  if t<29.35:return PAD+Vector((0,0,.105))
  if t<30.95:u=t-29.35;return PAD+Vector((.25*u*u,-.1*u,.105+3.3*u*u))
  if t<33.0:u=max(0,t-31.75);return HOV+Vector((.06*math.sin(t*2),0,.05*math.sin(t*3)+8.5*u*u*(1 if u<1 else 1)))
  if t<36.7:return Vector((33-13.5*(t-33),-3+.1*math.sin(t),60))
  u=min(1,(t-36.7)/2.75);return PAD+Vector((0,0,.105+4.2*(1-u)**1.7))+Vector((.03*math.sin(t*2),.03*math.sin(t*1.7),0))*(1-u)
dr,DL=hole('/home/claude/mh/drohne.blend','DROHNE');dr.rotation_mode='XYZ'
P1=EI in'ABCDEF';pos=pos1 if P1 else pos2
def lage(t):
  e=.12;v=(pos(t+e)-pos(t-e))/(2*e);a=(pos(t+e)-pos(t)*2+pos(t-e))/(e*e);kurs=-math.pi/2
  nick=max(-.40,min(.40,-(v.x*.022+a.x*.035)));roll=max(-.3,min(.3,(v.y*.03+a.y*.03)))
  if P1 and EI in'ABC':kurs=-.35+.10*math.sin(t*.5)  # blickt über den See
  if not P1 and t<31 or not P1 and t>36.7:kurs=-math.pi/2+math.pi*.0
  return pos(t),(nick+.012*math.sin(t*5.1),roll+.012*math.sin(t*4.3),kurs+.01*math.sin(t*2))
blaetter=[o for o in DL if o.name.split('.')[0]=='blatt'];scheiben=[o for o in DL if o.name.split('.')[0]=='scheibe'];props=[o for o in DL if o.name.startswith('PROP')]
def steht(t):return (not P1) and (t<29.0 or t>40.15)
RZ=random.Random(9);GH={}
def pose_drohne(t):
  p,r=lage(t)
  if EI=='F' and t>TC:
    u=t-TC;edge=pos1(TC);x=u;f=max(0,u-.10)
    p=edge+Vector((-.25*min(1,u*8)+.55*f,-.35*f,.05*min(1,u*8)-4.4*f*f));r=(.3+3.6*f,.5*u+3.1*f,-math.pi/2+4.2*f)
  return p,r
for f in range(F0-2,F1+4):
  t=(f-1)/FPS;p,r=pose_drohne(t);dr.location=p;dr.rotation_euler=r;dr.keyframe_insert('location',frame=f);dr.keyframe_insert('rotation_euler',frame=f)
  st=steht(t)
  for o in blaetter:o.hide_render=not st;o.keyframe_insert('hide_render',frame=f)
  for o in scheiben:o.hide_render=st;o.keyframe_insert('hide_render',frame=f)
  for i,o in enumerate(props):
    a=(t-40.15)*FPS;w=(f*1.31+i) if not st else(i*1.1+.4 if t<29.0 else i+.9*(1-math.exp(-a*.30))/.30);o.rotation_euler=(0,0,o['ri']*w);o.keyframe_insert('rotation_euler',frame=f)
for o in[dr]+props:lin(o)
# ---------- Kamera je Einstellung: [t,Ort,Ziel,mm,Blende], Orte dürfen von t abhängen
d1=lambda *a:(lambda t:pos(t)+Vector(a))
fe=lambda *a:(lambda t:Vector(a))
KAM=dict(
 A=[[0,d1(.62,-1.12,-.12),d1(.02,0,.10),54,2.8],[3.4,d1(-.22,-1.36,.10),d1(.0,0,.13),54,2.8]],
 B=[[3.3,fe(-78.1,-1.15,1.95),fe(-62,.6,3.6),30,5.6],[4.2,fe(-80.3,-2.2,3.6),fe(-52,0,6.0),30,5.6],[5.6,fe(-104,-18,44),fe(-14,2,12),29,8],[6.7,fe(-127,-33,84),fe(0,4,0),29,8],[7.1,fe(-128,-34,87),fe(1,4,-1),29,8]],
 C=[[7.0,fe(-75.06,.27,1.88),fe(-74.66,.02,1.13),40,2.8],[10.7,fe(-74.80,.075,1.655),fe(-74.645,.0,1.125),40,2.8]],
 D=[[10.6,d1(-1.35,-1.15,-.18),d1(.05,0,.17),42,2.8],[12.4,d1(-.75,-1.6,.0),d1(0,0,.17),42,2.8],[14.3,d1(1.35,-1.45,.28),d1(-.25,0,.13),34,4]],
 E=[[14.2,fe(48,-37,6.6),fe(39,-3,21.0),21,8],[16.7,fe(45,-35,7.4),fe(36.5,-3,20.6),21,8]],
 F=[[16.6,d1(1.75,-.55,.42),d1(-1.2,.05,.12),30,4],[17.9,d1(1.55,-.5,.34),d1(-1.2,.05,.12),30,4],[18.45,fe(36.2,-3.7,20.40),fe(33.6,-3.0,19.95),30,4],[19.8,fe(36.7,-3.9,20.7),fe(34.4,-3.2,17.4),30,4]],
 G=[[21.6,fe(-72.35,-.75,1.50),fe(-75,.10,2.03),44,4],[29.2,fe(-72.5,-.45,1.50),fe(-75,.10,2.03),44,4]],
 H=[[29.1,fe(-70.9,-2.45,.42),fe(-73.0,-.9,.85),30,2.8],[30.0,fe(-70.75,-2.55,.38),fe(-72.8,-1.0,1.55),26,2.8],[31.0,fe(-70.6,-2.7,.36),fe(-72.7,-1.1,2.75),23,2.8]],
 I=[[30.9,d1(.75,-1.75,-.36),d1(-.05,0,.20),42,2.8],[31.9,d1(1.0,-2.0,-.55),d1(-.05,0,.16),38,2.8],[33.1,d1(1.9,-2.6,-1.5),d1(-.05,0,.05),30,4]],
 J=[[33.0,d1(1.75,-.95,.88),d1(-1.0,.38,-.58),30,5.6],[36.8,d1(1.45,.75,.80),d1(-1.0,-.36,-.60),30,5.6]],
 K=[[36.7,fe(-69.6,-3.0,.55),fe(-73.4,-.8,1.75),30,2.8],[38.4,fe(-69.9,-2.95,.50),fe(-73.3,-.9,1.10),32,2.8],[40.8,fe(-70.4,-2.7,.42),fe(-73.2,-.95,.80),34,2.8]])[EI]
if os.environ.get('HALB'):KAM=[[0,fe(-73.35,-.95,1.38),fe(-74.85,-.02,1.33),50,2.8],[50,fe(-73.35,-.95,1.38),fe(-74.85,-.02,1.33),50,2.8]]
def kam(t):
  P=KAM;n=len(P);k=0
  while k<n-2 and t>P[k+1][0]:k+=1
  a,b=P[k],P[k+1];z,c=P[max(0,k-1)],P[min(n-1,k+2)];h=b[0]-a[0];u=(t-a[0])/h;o=[]
  for i in(1,2,3,4):
    g=lambda p:p[i](t) if callable(p[i]) else p[i]
    A,B_,Z,C_=g(a),g(b),g(z),g(c)
    if n==2:e=u;o.append(A*(1-e)+B_*e);continue
    m0=(B_-Z)*(h/max(b[0]-z[0],1e-3))*.9;m1=(C_-A)*(h/max(c[0]-a[0],1e-3))*.9;o.append(A*(2*u**3-3*u*u+1)+m0*(u**3-2*u*u+u)+B_*(-2*u**3+3*u*u)+m1*(u**3-u*u))
  return o
cd=bpy.data.cameras.new('cam');cam=link(bpy.data.objects.new('cam',cd));S.camera=cam;cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.dof.use_dof=True;cd.clip_start=.03;cd.clip_end=6000;cam.rotation_mode='QUATERNION';cd.shift_y=.06
FOK=dict(C=lambda t:Vector((-74.62,0,1.13)),G=lambda t:Vector((-74.85,0,1.62)),B=lambda t:mix(PIL+Vector((0,0,1.5)),(0,0,20),weich((t-4)/1.6)),E=lambda t:pos(t),H=lambda t:pos(t),K=lambda t:pos(t)).get(EI,lambda t:pos(t))
CAMS={}
for f in range(F0-2,F1+4):
  t=(f-1)/FPS;p,z,l,b=kam(t);dd=(z-p).length;ha=.0035*dd if EI not in'BEJ' else .0012*dd;sh=.05*math.exp(-(t-TC)*6) if EI=='F' and t>=TC else 0
  z=z+Vector((ha*math.sin(t*1.7)+ha*.5*math.sin(t*3.9+1),ha*math.sin(t*1.3+2),ha*.8*math.sin(t*2.1)+ha*.4*math.sin(t*4.7)));p=p+Vector((sh*math.sin(t*70),0,sh*math.cos(t*61)))
  q=(z-p).to_track_quat('-Z','Y')
  if f>F0-2:q.make_compatible(cam.rotation_quaternion)
  cam.location=p;cam.rotation_quaternion=q;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f);cd.lens=l;cd.keyframe_insert('lens',frame=f);cd.dof.focus_distance=max(.2,(FOK(t)-p).dot((z-p).normalized()));cd.dof.keyframe_insert('focus_distance',frame=f);cd.dof.aperture_fstop=b;cd.dof.keyframe_insert('aperture_fstop',frame=f);CAMS[f]=(p.copy(),q.copy(),l)
lin(cam)
# ---------- Schilder und Karte: im Bildraum gesetzt, damit sie immer lesbar sind
def bildschild(n,b,a,e,ort,strength=1.2,rein=.35):
  # b = Breite als Anteil der Bildbreite; ort(t,p,q,l) -> (x,y im Bild -.5..+.5 von Breite/Höhe, Abstand)
  o=plane(n,1,(0,0,0),strength=strength);o.rotation_mode='QUATERNION';old=None
  for f in range(F0-2,F1+4):
    t=(f-1)/FPS;p,q,l=CAMS[f];x,y,d=ort(t,p,q,l);H_=36/l*d;B_=H_*9/16
    v=Vector((x*B_,(y+.06)*H_,-d));o.location=p+q@v;q2=q@Matrix.Rotation(-math.pi/2,3,'X').to_quaternion()
    if old:q2.make_compatible(old)
    old=q2.copy();o.rotation_quaternion=q2;s=back(min(1,max(.02,(t-a)/rein))) if t>=a else .001
    if e-t<.2:s=max(.001,(e-t)/.2)
    o.scale=(b*B_*s,)*3;[o.keyframe_insert(c,frame=f) for c in('location','rotation_quaternion','scale')];o.hide_render=not(a<=t<e);o.keyframe_insert('hide_render',frame=f)
  lin(o);o.visible_glossy=False;return o
def ueber(dy):
  def g(t,p,q,l):
    w=dr_pos(t);v=q.inverted()@(w-p);d=-v.z;H_=36/l*d;return max(-.20,min(.20,v.x/(H_*9/16))),v.y/H_-.06+dy,d*.97
  return g
dr_pos=lambda t:pose_drohne(t)[0]
if EI=='D':bildschild('sg_r20',.60,11.0,14.3,ueber(.135))
if EI=='E':bildschild('sg_r20',.46,14.0,16.8,ueber(.045),rein=.01)
if EI=='I':bildschild('sg_kein',.42,30.95,32.0,ueber(.135))
if EI=='J':bildschild('sg_r60',.62,33.1,36.6,ueber(.125))
if EI=='G' and not os.environ.get('HALB'):
  bildschild('sg_q0',.90,21.75,26.3,lambda t,p,q,l:(0,.118,2.50));bildschild('sg_q1',.90,26.3,28.9,lambda t,p,q,l:(0,.050,2.50),rein=.01)
if EI=='E':
  def lini(z,m,a):
    for i in range(46):
      x=30.5+i*.78;o=box('hl',.42,.09,.09,(x,-4.5,z),m,None,bev=.03);q=a+i*.012;anim(o,'scale',q,.2,(.1,)*3,(1,)*3,back);lin(o);vis(o,q,99)
  lini(20,'pr',14.3);lini(35,'pa',14.9)
  bildschild('sg_w35',.40,15.0,16.8,lambda t,p,q,l:(.20,(q.inverted()@(Vector((44,-4.5,38.6))-p)).y/(36/l*-(q.inverted()@(Vector((44,-4.5,38.6))-p)).z)-.06,40))
if EI=='B':  # Funkstrecke
  a=Vector((-74.6,0,1.2));N=62
  for i in range(N):
    s_=(i+.5)/N;o=ball('fu',.24,a.lerp(HOV,s_),'cy',None,2)
    for f in range(F0-2,F1+4,2):t=(f-1)/FPS;w=.45+1.0*max(0,math.sin((s_*6-t*1.5)*6.283))**3;w*=(.25+.75*min(1,(1-s_)*8))*min(1,.10+s_*170/30);o.scale=(w,)*3;o.keyframe_insert('scale',frame=f)
    lin(o)
if EI=='F':  # Zweige und Nadeln
  for i in range(150):
    o=ball('sp',.006+R.random()*.016,(0,0,0),['n1','n2','n3','trunk'][i%4],None,1);o.scale=(R.uniform(.3,1),R.uniform(1,3.5),R.uniform(.3,1));e=pos1(TC);v=Vector((R.uniform(-.2,2.2),R.uniform(-1.3,1.3),R.uniform(-.4,1.7)))
    for f in range(round(fr(TC)),F1+4):u=(f-1)/FPS-TC;o.location=e+Vector((-.2,0,0))+v*(1-math.exp(-1.8*u))/1.8+Vector((0,0,-1.6*u*u));o.rotation_euler=(u*7+i,u*5,i);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    lin(o);vis(o,TC,None)
# Schwebeteilchen im Gegenlicht
c0,q0,l0=CAMS[(F0+F1)//2]
if 0:
  for i in range(90):
    d=R.uniform(.7,9);p=c0+q0@Vector((R.uniform(-.35,.35)*d,R.uniform(-.55,.55)*d,-d));o=ball('st',.0012+.0009*R.random()*min(d,3),p,'glowW',None,1);v=Vector((R.uniform(-.1,.2),R.uniform(-.1,.1),R.uniform(-.05,.09)))
    key(o,'location',TA-.1,p);key(o,'location',TE+.1,p+v*(TE-TA));lin(o)
# ---------- Licht
aus('W=bpy.data.worlds.new',"def area(")
wm=wt.nodes.new('ShaderNodeMapping') if False else None
sl.energy=8;sl.angle=math.radians(1.2)
f2=bpy.data.lights.new('fuell','SUN');f2.energy=dict(F=4.2,B=1.4,E=1.3,C=1.2).get(EI,.9);f2.angle=1.2;f2.color=(.80,.88,1);o=link(bpy.data.objects.new('fuell',f2));o.rotation_euler=(-Vector((.75,-.7,.75))).to_track_quat('-Z','Y').to_euler()
dq=q_[q_.index('def dunst('):q_.index('for m in bpy.data.materials:\n  if m.node_tree and not m.name.startswith')].replace("'View Distance'],3.8","'View Distance'],25").replace("-.30))","-.012))").replace('k=.024','k=.0017')
exec(dq)
for m in bpy.data.materials:
  m.cycles.emission_sampling='NONE'
  if m.node_tree and not m.name.startswith(('glow','sg_','Tsg','pr','pa','pg','cy','d_scheibe','d_led')):dunst(m)
# ---------- Render
END=F1;i=q_.index('# ---------- Render');rq=q_[i:].replace("'outsk'","'outsm'")
if MODE=='film':sys.argv=[sys.argv[0],'film',str(F0),str(F1)]
exec(compile(rq,'render','exec'))
