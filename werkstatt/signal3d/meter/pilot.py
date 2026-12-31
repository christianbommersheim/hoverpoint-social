# Pilot aus MakeHuman (CC0): Haltung, Jacke/Hose per Stoffsimulation, Kappe, Fernsteuerung -> pilot.blend
import bpy,math,random,sys,bmesh
from mathutils import Vector,Matrix,noise
bpy.ops.wm.open_mainfile(filepath='/home/claude/mh/mann.blend')
C=bpy.context;S=C.scene;D=bpy.data;H=[o for o in D.objects if o.type=='MESH'][0];A=[o for o in D.objects if o.type=='ARMATURE'][0]
for m in list(H.modifiers):print('MOD',m.type,m.name)
if H.data.shape_keys:
  C.view_layer.objects.active=H;H.select_set(True);bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
C.view_layer.update()
co=lambda b:(A.matrix_world@A.pose.bones[b].head)
print('Schulter',co('upperarm01.L'),'Hand',co('wrist.L'),'Kopf',co('head'),'Blick -y?',co('toe1-1.L')-co('foot.L'))
# Haltung: Griffpunkte der Fernsteuerung vor dem Bauch
RC=Vector((0,-.36,1.12))
def leer(n,p):o=D.objects.new(n,None);S.collection.objects.link(o);o.location=p;return o
def dreh(b,ax,g):
  p=A.pose.bones[b];C.view_layer.update();M=A.matrix_world@p.matrix;R=Matrix.Rotation(math.radians(g),4,ax);T=Matrix.Translation(M.translation);p.matrix=A.matrix_world.inverted()@(T@R@T.inverted()@M)
def welt(b,R):
  C.view_layer.update();p=A.pose.bones[b];M=A.matrix_world@p.matrix;T=Matrix.Translation(M.translation);p.matrix=A.matrix_world.inverted()@(T@R.to_4x4()@T.inverted()@M);C.view_layer.update()
def basis(d,u):
  d=d.normalized();x=d.cross(u).normalized();u=x.cross(d);return Matrix((x,d,u)).transposed()
# Griff: Hand und Finger werden rechnerisch an das Gehäuse angelegt (Kontakt ohne Durchdringung)
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
RCR=np.array(Matrix.Rotation(math.pi,3,'Z')@Matrix.Rotation(.50,3,'X'));RCP=np.array(RC)
KA=[((0,0,0),(.093,.056,.013),.011),((.071,-.030,-.017),(.018,.029,.013),.011),((-.071,-.030,-.017),(.018,.029,.013),.011)]
def sdf(p):  # p im Gerät
  d=[]
  for c,h,r in KA:q=np.abs(p-np.array(c))-(np.array(h)-r);d.append(np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r)
  return np.min(d,0)
def geraet(p):return (p-RCP)@RCR
LOES={}
def loese(s_,x):
  C.view_layer.update();W0=np.array(co('wrist.'+s_));g=lambda v:np.array(v)
  F={f:[g(co(f'finger{f}-{j}.{s_}'))-W0 for j in(1,2,3)]+[g(A.matrix_world@A.pose.bones[f'finger{f}-3.{s_}'].tail)-W0] for f in(1,2,3,4,5)}
  quer=F[2][0]-F[5][0];quer/=np.linalg.norm(quer);vor=(F[3][0])/np.linalg.norm(F[3][0]);palm=np.cross(quer,vor)*x   # Vorzeichen unten geprüft
  dm=F[1][3]-F[3][0];palm=palm if np.dot(F[1][2]-F[2][0],palm)>0 else -palm;palm/=np.linalg.norm(palm)
  beug=np.cross(vor,palm);beug/=np.linalg.norm(beug)            # Drehung um beug führt vor -> palm
  dq=F[1][3]-F[1][0];dq/=np.linalg.norm(dq);ab=vor*.3+palm*-.2-quer*1.0;tb=np.cross(dq,ab);tb/=np.linalg.norm(tb)    # Daumen beugt zur Handfläche/kleinem Finger
  # Startlage: Finger zeigen vom Piloten weg und leicht nach innen, Handfläche nach innen oben
  B0=np.stack([vor,palm,np.cross(vor,palm)],1);v1=np.array((-x*.62,-.78,.10));v1/=np.linalg.norm(v1);p1=np.array((-x*.45,.20,.85));p1-=v1*p1@v1;p1/=np.linalg.norm(p1);B1=np.stack([v1,p1,np.cross(v1,p1)],1)
  if np.linalg.det(B0)*np.linalg.det(B1)<0:B1[:,2]*=-1
  R0=B1@B0.T;ell0=np.array((x*.30,-.02,1.04))
  def fk(v):
    RW=Ro.from_rotvec(v[3:6]).as_matrix()@R0;W=RCP+RCR@np.array((-x*(.122),-.098,-.034))+v[:3]*.1;P={};rot={}
    for i,f in enumerate((2,3,4,5)):
      a1,a2,sp=v[6+3*i:9+3*i];pts=[RW@q for q in F[f]];ax=RW@beug;pa=RW@palm;rs=[]
      R1=Ro.from_rotvec(pa*sp).as_matrix();R1=Ro.from_rotvec((R1@ax)*a1).as_matrix()@R1;ax1=R1@ax;pts=[pts[0]]+[pts[0]+R1@(q-pts[0]) for q in pts[1:]];rs.append(R1)
      R2=Ro.from_rotvec(ax1*a2).as_matrix();pts=pts[:2]+[pts[1]+R2@(q-pts[1]) for q in pts[2:]];rs.append(R2)
      R3=Ro.from_rotvec(ax1*a2*.6).as_matrix();pts=pts[:3]+[pts[2]+R3@(q-pts[2]) for q in pts[3:]];rs.append(R3);P[f]=np.array(pts)+W;rot[f]=rs
    t=v[18:23];pts=[RW@q for q in F[1]];ax=RW@tb;R1=Ro.from_rotvec(RW@t[:3]).as_matrix();pts=[pts[0]]+[pts[0]+R1@(q-pts[0]) for q in pts[1:]];ax=R1@ax;rs=[R1]
    for j,a in((1,t[3]),(2,t[4])):Rj=Ro.from_rotvec(ax*a).as_matrix();pts=pts[:j+1]+[pts[j]+Rj@(q-pts[j]) for q in pts[j+1:]];rs.append(Rj)
    P[1]=np.array(pts)+W;rot[1]=rs;return W,RW,P,rot
  S_=lambda q:np.array((-x*q[0],q[1],q[2]))
  ZT={1:S_((.0600,.0235,.0430)),2:S_((.036,.036,-.0215)),3:S_((.030,.016,-.0212)),4:S_((.032,-.005,-.0212)),5:S_((.040,-.024,-.0205))}
  RA={1:.0095,2:.0085,3:.0085,4:.0082,5:.0072}
  def res(v):
    W,RW,P,_=fk(v);e=[]
    for f in(1,2,3,4,5):
      G=geraet(P[f]);e+=list((G[3]-ZT[f])*(90 if f==1 else 32 if f==2 else 28));u=np.linspace(0,1,5)[:,None];seg=np.concatenate([G[j]*(1-u)+G[j+1]*u for j in range(3)]);d=sdf(seg)-RA[f]*np.where(np.arange(15)<5,1.15,1);e+=list(np.minimum(d,0)*260)
      if f>1:e+=list(np.maximum(0,G[:,1]-.050)*150)
      if f in(2,3,4,5):e+=list((sdf(G[2:4])-RA[f])*70)
    T=geraet(P[1]);dt=T[3]-T[1];dt/=np.linalg.norm(dt);e+=[max(0,.93-dt@(S_((-.42,.86,.12))/np.linalg.norm((.42,.86,.12))))*30]
    e+=list((T[1]-S_((.103,-.034,.012)))*30)
    k=[(P[f][0]*(1-q)+W*q) for f in(2,3,4,5) for q in(0,.35,.7)];d=sdf(geraet(np.array(k)))-.0145;e+=list(np.minimum(d,0)*260);e+=[max(0,d.min())*60]
    uar=W-ell0;uar/=np.linalg.norm(uar);h=P[3][0]-W;h/=np.linalg.norm(h);e+=[max(0,.90-uar@h)*22]
    a=v[6:18].reshape(4,3)
    lim=lambda q,l,h,w:(max(0,l-q)+max(0,q-h))*w
    for i in range(4):e+=[lim(a[i,0],.05,1.35,6),lim(a[i,1],.12,1.75,6),lim(a[i,2],-.16,.16,12),a[i,2]*.6]
    for i in range(3):e+=[(a[i+1,0]-a[i,0])*.35*(i>0),(a[i+1,1]-a[i,1])*.35*(i>0)]
    e+=list(v[18:21]*.8)+[lim(v[21],-.05,.8,6),lim(v[22],.0,1.0,6)]+list(v[3:6]*.5);return np.array(e)
  best=None
  for a1,a2 in((.5,.9),(.8,1.1),(.3,1.3),(.9,.6),(.2,.6),(1.1,1.2)):
    v0=np.zeros(23);v0[6:18]=np.tile((a1,a2,0),4);v0[6:8]=(.3,.5);v0[21:23]=(.2,.3);r=least_squares(res,v0,max_nfev=300)
    if best is None or r.cost<best.cost:best=r
  W,RW,P,rot=fk(best.x);print('Daumen',np.round(geraet(P[1]),3).tolist(),'Knöchel',[np.round(geraet(P[f][0]),3).tolist() for f in(2,5)],'Handgelenk',np.round(geraet(W),3));print(s_,'Fehler %.3f'%best.cost,'Daumen mm',np.round(1000*np.linalg.norm(geraet(P[1])[3]-ZT[1]),1),'Abstände mm',[round(1000*float(sdf(geraet(P[f])[3])-RA[f]),1) for f in(1,2,3,4,5)],'tiefste',round(1000*min(float((sdf(geraet(P[f]))-RA[f]).min()) for f in P),1),'Winkel',np.round(np.degrees(best.x[6:]),0));return W,RW,rot
RUHE={s_:(A.matrix_world@A.pose.bones['wrist.'+s_].matrix).to_3x3().to_4x4() for s_ in 'LR'}
LOES={'L':loese('L',1)};_W,_R,_r=LOES['L'];MS=np.diag((-1.,1,1));LOES['R']=(MS@_W,MS@_R@MS,{f:[MS@q@MS for q in v] for f,v in _r.items()})
for s,x in(('L',1),('R',-1)):
  z=leer('ziel'+s,Vector(LOES[s][0]));pl=leer('pol'+s,Vector((x*.62,.35,.95)))
  k=A.pose.bones['lowerarm02.'+s].constraints.new('IK');k.target=z;k.pole_target=pl;k.pole_angle=math.radians(-90);k.chain_count=4
C.view_layer.update()
for b,g in(('neck01',6),('neck02',5),('head',8)):dreh(b,'X',g)
dreh('upperleg01.L','Z',7);dreh('upperleg01.R','Y',-3);dreh('upperleg01.L','Y',3)
C.view_layer.update()

# IK festschreiben
bpy.context.view_layer.objects.active=A;A.select_set(True);bpy.ops.object.mode_set(mode='POSE');bpy.ops.pose.select_all(action='SELECT');bpy.ops.pose.visual_transform_apply()
for p in A.pose.bones:
  for k in list(p.constraints):p.constraints.remove(k)
bpy.ops.object.mode_set(mode='OBJECT');C.view_layer.update()
HAND0={}
for s_,x in(('L',1),('R',-1)):
  W,RW,rot=LOES[s_];h=A.pose.bones['wrist.'+s_];C.view_layer.update()
  soll=Matrix(RW.tolist()).to_4x4()@RUHE[s_];ist=(A.matrix_world@h.matrix).to_3x3();R=(soll.to_3x3()@ist.inverted()).to_quaternion();ax=(co('wrist.'+s_)-co('lowerarm02.'+s_)).normalized()
  tw=2*math.atan2(Vector((R.x,R.y,R.z)).dot(ax),R.w);tw=(tw+math.pi)%(2*math.pi)-math.pi;print('Drehung Unterarm',s_,round(math.degrees(tw)))
  welt('lowerarm02.'+s_,Matrix.Rotation(tw*.6,3,ax));ist=(A.matrix_world@h.matrix).to_3x3();welt('wrist.'+s_,(soll.to_3x3()@ist.inverted()).to_quaternion().to_matrix())
  print('Handgelenk Abweichung mm',round(1000*(co('wrist.'+s_)-Vector(W)).length,1))
  for f in(1,2,3,4,5):
    for j in(1,2,3):welt(f'finger{f}-{j}.{s_}',Matrix(rot[f][j-1].tolist()))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/mh/pilot1.blend')
# grobe Fernsteuerung zur Kontrolle
bpy.ops.mesh.primitive_cube_add(size=1,location=RC);b=C.object;b.scale=(.165,.105,.03);b.rotation_euler=(.50,0,math.pi)
# Ansicht
import os
def bild(p,cams):
  r=S.render;r.engine='CYCLES';S.cycles.samples=12;S.cycles.use_denoising=True;r.resolution_x=480;r.resolution_y=720
  if not S.world:S.world=D.worlds.new('w')
  S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1)
  l=D.lights.new('s','SUN');l.energy=3;o=D.objects.new('s',l);S.collection.objects.link(o);o.rotation_euler=(.9,.3,.6)
  cd=D.cameras.new('c');cam=D.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cd.lens=50
  for i,(l_,z) in enumerate(cams):
    cam.location=l_;cam.rotation_euler=(Vector(z)-Vector(l_)).to_track_quat('-Z','Y').to_euler();r.filepath=f'{p}{i}.png';bpy.ops.render.render(write_still=True)
if __name__=='__main__':
  bpy.ops.mesh.primitive_cube_add(size=1);
  import numpy
  for c,h in((( .071,-.030,-.017),(.036,.058,.026)),((-.071,-.030,-.017),(.036,.058,.026)),((.0765,.012,.0225),(.012,.012,.018)),((-.0765,.012,.0225),(.012,.012,.018))):
    bpy.ops.mesh.primitive_cube_add(size=1);o=C.object;o.scale=h;R_=Matrix.Rotation(math.pi,3,'Z')@Matrix.Rotation(.5,3,'X');o.location=RC+R_@Vector(c);o.rotation_euler=(.5,0,math.pi)
  bild('/tmp/l/ha',[((0,-.80,1.22),(0,-.33,1.10)),((0,-.24,1.72),(0,-.345,1.10)),((.48,-.62,1.2),(0.05,-.32,1.10)),((0,-.62,.72),(0,-.33,1.10))])
  from PIL import Image
  c=Image.new('RGB',(1920,720));[c.paste(Image.open(f'/tmp/l/ha{i}.png').convert('RGB'),(i*480,0)) for i in range(4)];c.save('/tmp/l/ha.jpg')
