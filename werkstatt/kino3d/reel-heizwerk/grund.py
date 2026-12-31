# Grundbausteine: Materialien aus Foto-Texturen (Meter-genau), Platten, Kaesten, Rohre, Vorlagen von Poly Haven, Welt, Kamera, Rechnen
import bpy,os,sys,math,glob,random,time,shutil
import numpy as np
from mathutils import Vector,Matrix
HIER=os.path.dirname(os.path.abspath(__file__));PH='/home/claude/ph/';TX=HIER+'/tex/';REPO=os.environ.get('REPO','/home/claude/hoverpoint-social/')
D=bpy.data;bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;R=random.Random(7)
H=lambda h:tuple(((int(h[i:i+2],16)/255)**2.2) for i in(1,3,5))
def link(o,par=None):
  S.collection.objects.link(o)
  if par:o.parent=par
  return o
def leer(n,par=None,loc=(0,0,0),rot=(0,0,0)):o=link(D.objects.new(n,None),par);o.location=loc;o.rotation_euler=rot;return o
def mat(n,c,r=.5,m=0.,em=0,spec=.5,coat=0,korn=0,ks=900):
  x=D.materials.new(n);x.use_nodes=True;t=x.node_tree;b=t.nodes['Principled BSDF'];I=b.inputs;I['Base Color'].default_value=(*H(c),1);I['Roughness'].default_value=r;I['Metallic'].default_value=m;I['Specular IOR Level'].default_value=spec;I['Coat Weight'].default_value=coat
  if em:I['Emission Color'].default_value=(*H(c),1);I['Emission Strength'].default_value=em
  N=t.nodes.new;L=t.links.new;tc=N('ShaderNodeTexCoord')
  if korn:
    n1=N('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=ks;L(tc.outputs['Object'],n1.inputs['Vector']);u=N('ShaderNodeBump');u.inputs['Strength'].default_value=korn;u.inputs['Distance'].default_value=.3/ks;L(n1.outputs[0],u.inputs['Height']);L(u.outputs[0],I['Normal'])
    n2=N('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=ks/70;n2.inputs['Detail'].default_value=8;L(tc.outputs['Object'],n2.inputs['Vector']);mr=N('ShaderNodeMapRange');mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=r*(.88 if m else .75);mr.inputs[4].default_value=min(1,r*(1.12 if m else 1.3));L(n2.outputs[0],mr.inputs[0]);L(mr.outputs[0],I['Roughness'])
  return x
def foto(n,name,m_,farbe=None,misch=0.,hell=1.,satt=1.,rauh=1.,nor=.8,metall=0.,schmutz=.35,fuss=0.,dreh=0.,welt=True,box=True,spec=.5,nass=0.):
  "Foto-Textur: Kachel = m_ Meter. farbe+misch faerbt ein, schmutz = grosse Flecken, fuss = Dreckrand ueber dem Boden (Meter)"
  x=D.materials.new(n);x.use_nodes=True;t=x.node_tree;b=t.nodes['Principled BSDF'];N=t.nodes.new;L=t.links.new;tc=N('ShaderNodeTexCoord');geo=N('ShaderNodeNewGeometry');P_=geo.outputs['Position'] if welt else tc.outputs['Object']
  mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/m_,)*3;mp.inputs['Rotation'].default_value=(0,0,dreh);L(P_,mp.inputs[0])
  def i(k,cs):
    q=N('ShaderNodeTexImage');q.image=D.images.load(glob.glob(f'{PH}{name}/{k}.*')[0],check_existing=True);q.image.colorspace_settings.name=cs
    if box:q.projection='BOX';q.projection_blend=.15
    L(mp.outputs[0],q.inputs[0]);return q
  c=i('Diffuse','sRGB');h=N('ShaderNodeHueSaturation');h.inputs['Value'].default_value=hell;h.inputs['Saturation'].default_value=satt;L(c.outputs[0],h.inputs['Color']);aus=h.outputs[0]
  def mix(a,fak,col,art='MIX'):
    m=N('ShaderNodeMix');m.data_type='RGBA';m.blend_type=art
    if hasattr(fak,'node'):L(fak,m.inputs[0])
    else:m.inputs[0].default_value=fak
    L(a,m.inputs[6]);m.inputs[7].default_value=(*col,1);return m.outputs[2]
  if farbe:
    g=N('ShaderNodeRGBToBW');L(aus,g.inputs[0]);d=N('ShaderNodeMath');d.operation='MULTIPLY';d.inputs[1].default_value=2.1;L(g.outputs[0],d.inputs[0]);m=N('ShaderNodeMix');m.data_type='RGBA';m.blend_type='MULTIPLY';m.inputs[0].default_value=1;m.inputs[6].default_value=(*H(farbe),1);L(d.outputs[0],m.inputs[7]);q=N('ShaderNodeMix');q.data_type='RGBA';q.inputs[0].default_value=misch;L(aus,q.inputs[6]);L(m.outputs[2],q.inputs[7]);aus=q.outputs[2]
  if schmutz:
    n1=N('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=.45;n1.inputs['Detail'].default_value=9;n1.inputs['Roughness'].default_value=.65;v=N('ShaderNodeMapping');v.inputs['Scale'].default_value=(1,1,.35);L(P_,v.inputs[0]);L(v.outputs[0],n1.inputs['Vector']);r_=N('ShaderNodeMapRange');r_.inputs[1].default_value=.42;r_.inputs[2].default_value=.72;r_.inputs[4].default_value=schmutz;L(n1.outputs[0],r_.inputs[0]);aus=mix(aus,r_.outputs[0],(.055,.048,.040))
  if fuss:
    s=N('ShaderNodeSeparateXYZ');L(P_,s.inputs[0]);r_=N('ShaderNodeMapRange');r_.inputs[1].default_value=0;r_.inputs[2].default_value=fuss;r_.inputs[3].default_value=.62;r_.inputs[4].default_value=0;r_.interpolation_type='SMOOTHSTEP';L(s.outputs[2],r_.inputs[0]);aus=mix(aus,r_.outputs[0],(.075,.062,.048))
  pf=None
  if nass:   # Pfuetzen und feuchte Stellen
    n3=N('ShaderNodeTexNoise');n3.inputs['Scale'].default_value=.33;n3.inputs['Detail'].default_value=5;L(P_,n3.inputs['Vector']);pf=N('ShaderNodeMapRange');pf.inputs[1].default_value=.60-nass*.12;pf.inputs[2].default_value=.64-nass*.10;pf.interpolation_type='SMOOTHSTEP';L(n3.outputs[0],pf.inputs[0]);g3=N('ShaderNodeMath');g3.operation='MULTIPLY';g3.inputs[1].default_value=.62;L(pf.outputs[0],g3.inputs[0]);aus=mix(aus,g3.outputs[0],(.012,.012,.013))
  L(aus,b.inputs['Base Color']);b.inputs['Metallic'].default_value=metall;b.inputs['Specular IOR Level'].default_value=spec
  ro=i('Rough','Non-Color');m=N('ShaderNodeMath');m.operation='MULTIPLY';m.inputs[1].default_value=rauh;m.use_clamp=True;L(ro.outputs[0],m.inputs[0])
  if pf:q=N('ShaderNodeMix');L(pf.outputs[0],q.inputs[0]);L(m.outputs[0],q.inputs[2]);q.inputs[3].default_value=.045;L(q.outputs[0],b.inputs['Roughness'])
  else:L(m.outputs[0],b.inputs['Roughness'])
  if box:   # Hoehenbild statt Normalenbild, damit die Kastenprojektion stimmt
    if glob.glob(f'{PH}{name}/Displacement.*'):hb=i('Displacement','Non-Color');bu=N('ShaderNodeBump');bu.inputs['Strength'].default_value=nor;bu.inputs['Distance'].default_value=.02*m_/2
    if glob.glob(f'{PH}{name}/Displacement.*'):
      if pf:iv=N('ShaderNodeMath');iv.operation='SUBTRACT';iv.inputs[0].default_value=nor;L(pf.outputs[0],iv.inputs[1]);iv.use_clamp=True;L(iv.outputs[0],bu.inputs['Strength'])
      L(hb.outputs[0],bu.inputs['Height']);L(bu.outputs[0],b.inputs['Normal'])
  else:n_=i('nor_gl','Non-Color');nm=N('ShaderNodeNormalMap');nm.inputs[0].default_value=nor;L(n_.outputs[0],nm.inputs[1]);L(nm.outputs[0],b.inputs['Normal'])
  return x
def kasten(n,x0,x1,y0,y1,z0,z1,m,par=None,b=.02):
  v=[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))];f=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)];me=D.meshes.new(n);me.from_pydata(v,[],f);me.materials.append(m);o=link(D.objects.new(n,me),par)
  if b:mo=o.modifiers.new('b','BEVEL');mo.width=b;mo.segments=2
  return o
def platte(n,w,d,h,r,mt,loc,par=None,bev=.001,seg=4,rot=(0,0,0)):
  v=[];k=10
  for z in(0,h):
    for cx,cy,a0 in((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
      for q in range(k+1):a=math.radians(a0+90*q/k);v.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
  c=len(v)//2;f=[tuple(range(c))[::-1],tuple(range(c,2*c))]+[(i,(i+1)%c,c+(i+1)%c,c+i) for i in range(c)];me=D.meshes.new(n);me.from_pydata(v,[],f);me.materials.append(mt);o=link(D.objects.new(n,me),par);o.location=loc;o.rotation_euler=rot
  for p in me.polygons:p.use_smooth=True
  m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=seg;m.limit_method='ANGLE';m.angle_limit=math.radians(40);m.harden_normals=True;return o
def dreh(n,pr,mt,loc=(0,0,0),par=None,k=96,rot=(0,0,0)):
  v=[(r*math.cos(2*math.pi*i/k),r*math.sin(2*math.pi*i/k),z) for r,z in pr for i in range(k)];f=[(a*k+i,a*k+(i+1)%k,(a+1)*k+(i+1)%k,(a+1)*k+i) for a in range(len(pr)-1) for i in range(k)];me=D.meshes.new(n);me.from_pydata(v,[],f);me.materials.append(mt);o=link(D.objects.new(n,me),par);o.location=loc;o.rotation_euler=rot
  for p in me.polygons:p.use_smooth=True
  o.modifiers.new('e','EDGE_SPLIT').split_angle=math.radians(35);return o
def rohr(n,P,r,m,par=None,rund=0,k=8):
  "Rohr entlang Punkten; rund = Bogenradius an den Ecken"
  P=[Vector(p) for p in P];Q=[P[0]]
  for a,b,c in zip(P,P[1:],P[2:]):
    if not rund:Q.append(b);continue
    u=(a-b).normalized();w=(c-b).normalized();Q+=[(b+u*rund*(1-t)**2+w*rund*t**2) for t in [i/10 for i in range(11)]]
  Q.append(P[-1]);cu=D.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=k;cu.use_fill_caps=True;s=cu.splines.new('POLY');s.points.add(len(Q)-1)
  for i,q in enumerate(Q):s.points[i].co=(*q,1)
  s.use_smooth=True;cu.materials.append(m);return link(D.objects.new(n,cu),par)
def bild(n,w,h,file,par,loc,rot=(0,0,0),em=1.,rauh=.18,licht=True,rund=0):
  me=D.meshes.new(n);me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]);u=me.uv_layers.new();[setattr(u.data[i],'uv',q) for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)])];x=D.materials.new(n);x.use_nodes=True;t=x.node_tree;b=t.nodes['Principled BSDF'];i=t.nodes.new('ShaderNodeTexImage');i.image=D.images.load(file);b.inputs['Roughness'].default_value=rauh
  if licht:b.inputs['Base Color'].default_value=(.004,.004,.005,1);b.inputs['IOR'].default_value=1.24;b.inputs['Specular IOR Level'].default_value=.3;t.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=em
  else:t.links.new(i.outputs[0],b.inputs['Base Color'])
  me.materials.append(x);o=link(D.objects.new(n,me),par);o.location=loc;o.rotation_euler=rot;return o
_V={}
def vorlage(f,nur=None):
  "laedt Objekte einer Poly-Haven-Datei ohne sie ins Bild zu setzen"
  if f not in _V:
    with D.libraries.load(f'{PH}{f}/{f}.blend',link=False) as (a,b):b.objects=a.objects
    _V[f]=[o for o in b.objects if o]
    for im in D.images:
      if im.filepath and not os.path.exists(bpy.path.abspath(im.filepath)):
        q=PH+f+'/textures/'+os.path.basename(im.filepath.replace('\\','/'))
        if os.path.exists(q):im.filepath=q
  return [o for o in _V[f] if o.type=='MESH' and (nur is None or any(k==o.name.split('.')[0] or (k[-1]=='*' and o.name.startswith(k[:-1])) for k in nur))]
def setz(f,nur,loc,rz=0,sk=1.,par=None,null=True):
  g=leer(f,par,loc,(0,0,rz));g.scale=(sk,)*3
  for o in vorlage(f,nur):q=D.objects.new(o.name,o.data);link(q,g);q.location=(0,0,0) if null else o.location;q.rotation_euler=o.rotation_euler;q.scale=o.scale;[q.modifiers.new(m.name,m.type) for m in o.modifiers if m.type in('WEIGHTED_NORMAL',)]
  return g
def licht(n,loc,ziel,w,h,e,c,sicht=False):
  l=D.lights.new(n,'AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=e;l.color=H(c);o=link(D.objects.new(n,l));o.location=loc;o.rotation_euler=(Vector(ziel)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=sicht;return o
def welt(datei,dreh_,st=1.,ton=(1,1,1),satt=1.):
  W=D.worlds.new('w');S.world=W;W.use_nodes=True;t=W.node_tree;N=t.nodes.new;L=t.links.new;e=N('ShaderNodeTexEnvironment');e.image=D.images.load(datei);tc=N('ShaderNodeTexCoord');m=N('ShaderNodeMapping');m.inputs['Rotation'].default_value=(0,0,dreh_);L(tc.outputs['Generated'],m.inputs[0]);L(m.outputs[0],e.inputs[0]);h=N('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=satt;L(e.outputs[0],h.inputs['Color']);x=N('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(*ton,1);L(h.outputs[0],x.inputs[6]);L(x.outputs[2],t.nodes['Background'].inputs[0]);t.nodes['Background'].inputs[1].default_value=st;W.cycles.sampling_method='MANUAL';W.cycles.sample_map_resolution=4096;return W
def sonne(az,el,e,c,gr=.6):
  so=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)));l=D.lights.new('sonne','SUN');l.energy=e;l.color=c;l.angle=math.radians(gr);o=link(D.objects.new('sonne',l));o.rotation_euler=(-so).to_track_quat('-Z','Y').to_euler();return so
def kamera(P,Z,brenn,F,bl,rolle=0,nah=.02):
  P,Z,F=map(Vector,(P,Z,F));c=D.cameras.new('c');c.sensor_fit='VERTICAL';c.sensor_height=36;c.lens=brenn;c.clip_start=nah;c.clip_end=3000;o=link(D.objects.new('c',c));o.location=P;q=(Z-P).to_track_quat('-Z','Y');o.rotation_euler=(q@Matrix.Rotation(math.radians(rolle),3,'Z').to_quaternion()).to_euler();S.camera=o;c.dof.use_dof=True;c.dof.focus_distance=abs((F-P).dot((Z-P).normalized()));c.dof.aperture_fstop=bl;c.dof.aperture_blades=9;return o
def karte():
  if os.environ.get('GPU')!='1':return 'CPU'
  p=bpy.context.preferences.addons['cycles'].preferences
  for art in('OPTIX','CUDA'):
    try:p.compute_device_type=art;p.refresh_devices();d=[x for x in p.devices if x.type==art]
    except Exception as e:print(art,e,flush=True);continue
    if d:
      for x in p.devices:x.use=x.type==art
      S.cycles.device='GPU';return art
  raise SystemExit('keine Grafikkarte')
def weich(u):u=max(0,min(1,u));return u*u*(3-2*u)
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
FPS=24;TICK=[]      # TICK: Funktionen (t) vor jedem Bild, z. B. Bildschirme wechseln
def schluessel(o,f,**k):
  for a,v in k.items():setattr(o,a,v);o.keyframe_insert(a,frame=f)
def fahrt(t0,t1,A,B,hand=1.,nah=.02,ruhe=.35):
  "Kamerafahrt von A nach B, je (Ort, Ziel, Brennweite, Schaerfepunkt oder Funktion(t), Blende); hand = Handzittern"
  o=kamera(A[0],A[1],A[2],(0,0,0),A[4],nah=nah);c=o.data;o.rotation_mode='QUATERNION';letzt=None;f0,f1=round(t0*FPS)-1,round(t1*FPS)+3
  for f in range(f0,f1):
    t=(f-1)/FPS;u=(t-t0)/(t1-t0);u=(1-ruhe)*weich(u)+ruhe*max(-.05,min(1.05,u));mi=lambda a,b:Vector(a).lerp(Vector(b),u) if u<=1 else Vector(b)+(Vector(b)-Vector(a))*(u-1);P,Z_=mi(A[0],B[0]),mi(A[1],B[1]);d=(Z_-P).length
    Z_=Z_+Vector((math.sin(t*1.7+.4)+.6*math.sin(t*3.1+1),math.sin(t*1.3+2)*.5,math.sin(t*2.1)+.5*math.sin(t*3.9+.7)))*d*.0011*hand;q=(Z_-P).to_track_quat('-Z','Y')
    if letzt and letzt.dot(q)<0:q.negate()
    letzt=q;F=A[3](t) if callable(A[3]) else mi(A[3],B[3]);schluessel(o,f,location=P,rotation_quaternion=q);schluessel(c,f,lens=A[2]+(B[2]-A[2])*u);schluessel(c.dof,f,focus_distance=abs((Vector(F)-P).dot((Z_-P).normalized())),aperture_fstop=A[4]+(B[4]-A[4])*u)
  return o
def handy(par,loc,rot,datei,em=.9,b_=.0700,v=2714/1234,rauh=.10):
  "Handy mit runden Ecken, Mitte im Ursprung, Bildschirm nach +z; gibt (Gruppe, Texturknoten, Material) zurueck"
  g=leer('handy',par,loc,rot);h=b_*v;TI=mat('titan','#33383c',.28,1.,korn=.04,ks=1800);GL=mat('handyglas','#020203',.06);r_=b_*.17
  platte('hr',b_+.0042,h+.0042,.0080,r_+.0021,TI,(0,0,-.0043),g,.0014,seg=5);platte('hg',b_+.0028,h+.0028,.0004,r_+.0014,GL,(0,0,.0037),g,.0001)
  s=bild('hs',b_,h,TX+datei,g,(0,0,.00425),em=em,rauh=rauh);t=s.data.materials[0].node_tree;q=next(n for n in t.nodes if n.type=='TEX_IMAGE');t.links.new(q.outputs[1],t.nodes['Principled BSDF'].inputs['Alpha']);return g,q,t.nodes['Principled BSDF']
def rechnen(EI,F,ex):
  import look
  r=S.render;r.engine='CYCLES';print('Karte',karte(),flush=True);W=int(os.environ.get('W','1080'));r.resolution_x=W;r.resolution_y=W*16//9;r.resolution_percentage=100;r.fps=FPS;c=S.cycles;c.samples=int(os.environ.get('SP','160'));c.use_adaptive_sampling=True;c.adaptive_threshold=float(os.environ.get('RAUSCH','.02'));c.use_denoising=True;c.max_bounces=8;c.diffuse_bounces=3;c.transparent_max_bounces=24;c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=6
  v=S.view_settings;v.view_transform='AgX';v.look='AgX - Medium High Contrast';v.exposure=ex+float(os.environ.get('EX','0'));r.image_settings.file_format='PNG';r.use_persistent_data=True;r.use_motion_blur=True;r.motion_blur_shutter=.5;Z=os.environ.get('ZIEL','/tmp/film');os.makedirs(Z,exist_ok=True)
  for f in F:
    a=time.time();S.frame_set(f);[k((f-1)/FPS) for k in TICK];c.seed=f;r.filepath=f'/tmp/r_{EI}.png';bpy.ops.render.render(write_still=True);look.ent(r.filepath,f'/tmp/r_{EI}.jpg',f);shutil.copyfile(f'/tmp/r_{EI}.jpg',f'{Z}/f{f:04d}.jpg');print('BILD',EI,f,'%.1f s'%(time.time()-a),flush=True)
