# Heizwerk Nord in Originalgroesse am Morgen. W = Ankunft mit Jana, H = Janas Handy, D = Drohne ueber dem Dach
EI=os.environ['EINST'];HI=os.environ.get('HIMMEL','4k')
AZ=math.radians(212);UA=math.pi-2*math.pi*.59985;welt(PH+'abandoned_tank_farm_05/abandoned_tank_farm_05.hdr',-(AZ-UA),1.0,(1.03,1,.96));SO=sonne(AZ,math.radians(18.5),4.3,(1,.80,.56))
Z=foto('ziegel','brick_wall_006',2.4,hell=.80,satt=.92,schmutz=.42,fuss=.9);ZD=foto('ziegel_d','brick_wall_006',2.4,farbe='#5b3b30',misch=.55,hell=.7,schmutz=.5,fuss=1.2)
BE=foto('beton','concrete_wall_008',3.,hell=.85,schmutz=.45,fuss=.35);ASP=foto('asphalt','asphalt_02',3.2,hell=.62,schmutz=.42,rauh=.86,nor=1.,nass=.35);KIES=foto('kies','gravel_floor',1.7,hell=.60,satt=.45,schmutz=.45,nor=1.,nass=.45);BIT=foto('bitumen','bitumen',3.,hell=.95,schmutz=.4,rauh=.9,nor=1.,nass=.75);ERD=foto('erde','brown_mud_leaves_01',3.4,hell=.8,schmutz=.3)
PFL=foto('pflaster','concrete_pavers',2.,hell=.8,schmutz=.35)
def trapez(n,c,r=.42,m=.25,teil=.25,tief=.035,hoch=True):
  "Trapezblech: Sicken als Hoehe, dazu Wasserlaeufer und leichte Dellen"
  x=mat(n,c,r,m);t=x.node_tree;b=t.nodes['Principled BSDF'];N=t.nodes.new;L=t.links.new;gq=N('ShaderNodeNewGeometry');sp=N('ShaderNodeSeparateXYZ');L(gq.outputs['Position'],sp.inputs[0])
  def M(op,a,c_=None,d=None):
    q=N('ShaderNodeMath');q.operation=op
    for j,v in enumerate((a,c_,d)):
      if v is None:continue
      L(v,q.inputs[j]) if hasattr(v,'node') else setattr(q.inputs[j],'default_value',v)
    return q.outputs[0]
  u=M('ADD',sp.outputs[0],sp.outputs[1]) if hoch else sp.outputs[2];w=M('PINGPONG',u,teil/2);h_=N('ShaderNodeMapRange');h_.inputs[1].default_value=teil*.16;h_.inputs[2].default_value=teil*.26;L(w,h_.inputs[0])
  no=N('ShaderNodeTexNoise');no.inputs['Scale'].default_value=.8;no.inputs['Detail'].default_value=4;ma=N('ShaderNodeMapping');ma.inputs['Scale'].default_value=(4,4,.35);L(gq.outputs['Position'],ma.inputs[0]);L(ma.outputs[0],no.inputs['Vector']);bu=N('ShaderNodeBump');bu.inputs['Distance'].default_value=tief;bu.inputs['Strength'].default_value=1;L(M('ADD',h_.outputs[0],M('MULTIPLY',no.outputs[0],.10)),bu.inputs['Height']);L(bu.outputs[0],b.inputs['Normal'])
  # Laengsstoesse alle 6 m in der Hoehe, Schmutzlaeufer
  st=M('LESS_THAN',M('PINGPONG',sp.outputs[2],3.),.012);la=N('ShaderNodeMapRange');la.inputs[1].default_value=.46;la.inputs[2].default_value=.80;la.inputs[4].default_value=.45;L(no.outputs[0],la.inputs[0]);mi=N('ShaderNodeMix');mi.data_type='RGBA';L(M('MAXIMUM',la.outputs[0],M('MULTIPLY',st,.8)),mi.inputs[0]);mi.inputs[6].default_value=(*H(c),1);mi.inputs[7].default_value=(.07,.062,.052,1);L(mi.outputs[2],b.inputs['Base Color']);return x
TA=trapez('blech_dunkel','#59636a',.40,.35);TH=trapez('blech_hell','#b9bfc0',.38,.45,teil=.2);TS=trapez('speicher','#c3c9ca',.36,.6,teil=.6,tief=.02,hoch=False)
STA=mat('edelstahl','#a9afb1',.30,1.,korn=.08,ks=60);VZ=mat('verzinkt','#8b9397',.44,.9,korn=.12,ks=90);DU=mat('stahl_dunkel','#22282b',.5,.4,korn=.1,ks=120);TUE=mat('tuerkis','#1d7f86',.42,.1,korn=.08,ks=80);GEL=mat('gelb','#d9a51e',.5,korn=.1,ks=90);WS=mat('markierung','#b9b8ae',.8,korn=.3,ks=60);DICH=mat('fuge','#0c0e0f',.7)
def glas():
  x=mat('fenster','#0b1013',.05,0,spec=.9);t=x.node_tree;b=t.nodes['Principled BSDF'];n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.9;g_=t.nodes.new('ShaderNodeNewGeometry');t.links.new(g_.outputs['Position'],n.inputs['Vector']);bu=t.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.02;bu.inputs['Strength'].default_value=.35;t.links.new(n.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal'])
  # jede Scheibe steht minimal anders und mancher Raum dahinter ist beleuchtet
  sn=t.nodes.new('ShaderNodeVectorMath');sn.operation='SNAP';sn.inputs[1].default_value=(1.5,1.5,1.55);t.links.new(g_.outputs['Position'],sn.inputs[0]);wn=t.nodes.new('ShaderNodeTexWhiteNoise');t.links.new(sn.outputs[0],wn.inputs[0]);mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=.72;mr.inputs[2].default_value=1;mr.inputs[4].default_value=.55;t.links.new(wn.outputs[0],mr.inputs[0]);b.inputs['Emission Color'].default_value=(1,.62,.28,1);t.links.new(mr.outputs[0],b.inputs['Emission Strength']);return x
GL=glas()
# ---- Boden
def flaeche(n,x0,x1,y0,y1,z,m):me=D.meshes.new(n);me.from_pydata([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[],[(0,1,2,3)]);me.materials.append(m);return link(D.objects.new(n,me))
flaeche('erde',-66,76,-56,46,-.03,ERD);flaeche('hof',-60,70,-48,40,0,ASP)
for x in range(-20,44,3):kasten('linie',x-.05,x+.05,-13,-8,.002,.004,WS,b=0)
kasten('bord',-1.2,32,-1.5,-1.35,0,.12,BE);kasten('gehweg',-1.2,32,-1.35,0,-.02,.10,PFL,b=0)
# ---- Halle A: 30 x 16 x 9 m, Ziegelpfeiler, hohe Stahlfenster
HX,HY,HZ=30.,16.,9.;PF=1.35;n_=5;w_=HX/n_
kasten('kern',.45,HX-.02,.45,HY,0,HZ-.45,DICH,b=0)
kasten('seite_w',0,.5,0,HY,0,HZ,Z);kasten('seite_o',HX-.5,HX,0,HY,0,HZ,Z);kasten('hinten',0,HX,HY-.5,HY,0,HZ,Z)
kasten('sockel',-.06,HX+.06,-.06,.3,0,.75,BE,b=.03)
def fenster(x0,x1,z0,z1,y=.30,nx=4,nz=5,par=None):
  kasten('scheibe',x0,x1,y,y+.02,z0,z1,GL,b=0)
  for i in range(nx+1):q=x0+(x1-x0)*i/nx;d=.045 if i in(0,nx) else .022;kasten('spr',q-d,q+d,y-.05,y+.01,z0,z1,DU,b=.005)
  for i in range(nz+1):q=z0+(z1-z0)*i/nz;d=.045 if i in(0,nz) else .022;kasten('spr',x0,x1,y-.047,y+.01,q-d,q+d,DU,b=.005)
for i in range(n_):
  a=i*w_;kasten('pfeiler',a-(PF/2 if i else 0),a+PF/2,-.10,.5,.70,HZ-.9,Z,b=.015)
  x0,x1=a+PF/2,a+w_-PF/2
  if i==1:   # Tor
    kasten('ueber_tor',x0,x1,0,.5,4.3,HZ-.9,Z);kasten('sturz',x0-.2,x1+.2,-.03,.5,4.05,4.32,BE);kasten('tor',x0,x1,.22,.28,.0,4.05,trapez('tor_'+str(i),'#2c6f77',.45,.25,teil=.11,tief=.012,hoch=False),b=0);kasten('torkasten',x0-.02,x1+.02,-.06,.3,3.62,4.05,TUE)
    for s in(x0+.05,x1-.05):kasten('schiene',s-.06,s+.06,.10,.30,0,3.7,VZ)
    for s in(x0-.30,x1+.30):dreh('poller',[(0,0),(.09,0),(.09,1.0),(.07,1.06),(0,1.07)],GEL,(s,-1.75,0))
    continue
  kasten('bruest',x0,x1,.02,.5,.70,1.55,Z);kasten('bank',x0-.08,x1+.08,-.10,.4,1.55,1.66,BE,b=.012);kasten('oben',x0,x1,.02,.5,6.9,HZ-.9,Z);kasten('sturz',x0-.15,x1+.15,-.04,.5,6.62,6.92,BE,b=.012);fenster(x0,x1,1.66,6.62)
kasten('pfeiler',HX-PF/2,HX,-.10,.5,.70,HZ-.9,Z);kasten('fries',-.02,HX+.02,-.14,.5,HZ-.9,HZ+.32,Z,b=.02)
for q in range(0,100):kasten('zahn',q*.3+.04,q*.3+.18,-.20,-.13,HZ-1.02,HZ-.86,Z,b=0)
# ---- Dach: Attika mit Blechabdeckung, Bitumenbahn, Kies
kasten('dach',.4,HX-.4,.4,HY-.4,HZ-.35,HZ-.28,KIES,b=0);DZ=HZ-.28
for a in((0,HX,-.02,.42),(0,HX,HY-.42,HY),(0,.42,0,HY),(HX-.42,HX,0,HY)):kasten('attika',*a,HZ-.3,HZ+.32,Z,b=0);kasten('blech',a[0]-.05,a[1]+.05,a[2]-.05,a[3]+.05,HZ+.32,HZ+.37,VZ,b=.012)
for i in range(0):kasten('naht',i*2+.0,i*2+.10,.42,HY-.42,DZ,DZ+.008,BIT,b=.003)
def kuppel(x,y,w=1.5,l=2.2):
  kasten('kranz',x-w/2,x+w/2,y-l/2,y+l/2,DZ,DZ+.38,VZ,b=.02);n=18;v=[];f=[]
  for j in range(n+1):
    for i in range(n+1):s,t=i/n*2-1,j/n*2-1;v.append((x+s*(w/2-.02),y+t*(l/2-.02),DZ+.38+.42*(max(0,(1-abs(s)**2.6)*(1-abs(t)**2.6)))**.62))
  for j in range(n):
    for i in range(n):a=j*(n+1)+i;f.append((a,a+1,a+n+2,a+n+1))
  me=D.meshes.new('kup');me.from_pydata(v,[],f);me.materials.append(KU);[setattr(p,'use_smooth',True) for p in me.polygons];link(D.objects.new('kup',me));kasten('rahmen',x-w/2-.03,x+w/2+.03,y-l/2-.03,y+l/2+.03,DZ+.35,DZ+.40,DU,b=.01)
KU=mat('kuppel','#c9d4d6',.16,0,spec=.7,coat=.6);KU.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.35;KU.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.15
for x in(4.2,9.2):
  for y in(3.4,):kuppel(x,y)
# Solarmodule, 10 Grad aufgestaendert
def modul_mat():
  x=mat('modul','#070c16',.13,.0,spec=.5);t=x.node_tree;b=t.nodes['Principled BSDF'];b.inputs['IOR'].default_value=1.20;N=t.nodes.new;L=t.links.new;uv=N('ShaderNodeUVMap');br=N('ShaderNodeTexBrick');br.offset=0;br.inputs['Scale'].default_value=1;br.inputs['Color1'].default_value=(.006,.011,.032,1);br.inputs['Color2'].default_value=(.009,.015,.042,1);br.inputs['Mortar'].default_value=(.20,.22,.24,1);br.inputs['Mortar Size'].default_value=.010;br.inputs['Brick Width'].default_value=1;br.inputs['Row Height'].default_value=1;m=N('ShaderNodeMapping');m.inputs['Scale'].default_value=(6,18,1);L(uv.outputs[0],m.inputs[0]);L(m.outputs[0],br.inputs[0]);n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=3;n.inputs['Detail'].default_value=8;g_=N('ShaderNodeNewGeometry');L(g_.outputs['Position'],n.inputs['Vector']);r_=N('ShaderNodeMapRange');r_.inputs[1].default_value=.45;r_.inputs[2].default_value=.75;r_.inputs[4].default_value=.09;L(n.outputs[0],r_.inputs[0]);q=N('ShaderNodeMix');q.data_type='RGBA';L(r_.outputs[0],q.inputs[0]);L(br.outputs[0],q.inputs[6]);q.inputs[7].default_value=(.16,.14,.115,1);L(q.outputs[2],b.inputs['Base Color']);r2=N('ShaderNodeMapRange');r2.inputs[1].default_value=.35;r2.inputs[2].default_value=.75;r2.inputs[3].default_value=.08;r2.inputs[4].default_value=.19;L(n.outputs[0],r2.inputs[0]);L(r2.outputs[0],b.inputs['Roughness']);return x
MO=modul_mat();_m=None
def modul(x,y):
  global _m
  g=leer('mod',None,(x,y,DZ+.16),(math.radians(11),0,0))
  if not _m:
    me=D.meshes.new('mf');me.from_pydata([(0,0,.036),(1.13,0,.036),(1.13,1.72,.036),(0,1.72,.036)],[],[(0,1,2,3)]);u=me.uv_layers.new();[setattr(u.data[i],'uv',q) for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)])];me.materials.append(MO);_m=[me]+[kasten('mr',*a,0,.040,STA,b=.004) for a in((0,1.13,0,.03),(0,1.13,1.69,1.72),(0,.03,0,1.72),(1.10,1.13,0,1.72))]
    for o in _m[1:]:o.parent=g
    link(D.objects.new('mf',me),g)
  else:
    for o in _m[1:]:
      q=o.copy();S.collection.objects.link(q);q.parent=g
    link(D.objects.new('mf',_m[0]),g)
  for s in(.15,.95):kasten('fuss',x+s,x+s+.05,y+1.60,y+1.66,DZ,DZ+.48,VZ,b=0);kasten('stein',x+s-.1,x+s+.15,y+1.45,y+1.80,DZ,DZ+.09,BE,b=.01)
for r_ in range(3):
  for i in range(12):
    modul(13.2+i*1.16,1.5+r_*2.55)
for x,y in((3.2,7.6),(4.3,7.6),(5.4,7.6)):setz('exterior_aircon_unit',['exterior_aircon_unit'],(x,y,DZ+.12),math.pi,1.15);kasten('kon',x-.6,x+.6,y-.3,y+.3,DZ,DZ+.10,BE)
kasten('luft',7.4,10.4,6.6,8.6,DZ+.25,DZ+1.75,trapez('rlt','#a9b0b1',.4,.5,teil=1.0,tief=.004),b=.02)
for a in(7.5,8.9,10.2):kasten('trg',a-.05,a+.05,6.5,8.7,DZ,DZ+.25,VZ)
for i in range(9):kasten('lam',7.36,7.42,6.8,8.4,DZ+.5+i*.12,DZ+.56+i*.12,DU,b=0)
rohr('kanal',[(10.4,7.6,DZ+1.0),(12.2,7.6,DZ+1.0),(12.2,12.6,DZ+1.0),(12.2,12.6,DZ-.2)],.30,STA,rund=.5)
for y in(8.6,9.8,11.0):dreh('schelle',[(.31,-.03),(.325,-.03),(.325,.03),(.31,.03)],VZ,(12.2,y,DZ+1.0),rot=(math.pi/2,0,0));kasten('st',12.14,12.26,y-.03,y+.03,DZ,DZ+.7,VZ,b=0)
for x,y in((1.6,1.6),(6.7,1.8),(6.8,5.4),(11.6,5.2)):dreh('hut',[(.07,0),(.07,.45),(.16,.45),(.16,.50),(.02,.62),(0,.62)],VZ,(x,y,DZ))
# Blitzschutz: Draht auf Betonfuessen
for y in(5.9,):
  rohr('draht',[(.7,y,DZ+.10),(12.6,y,DZ+.10)],.004,STA)
  for i in range(13):dreh('fu',[(0,0),(.07,0),(.055,.07),(0,.07)],BE,(.8+i,y,DZ),k=20)
# Gelaender an der Vorderkante
for i in range(16):rohr('pf',[(i*2,.55,DZ),(i*2,.55,HZ+1.12)],.022,VZ,k=3)
for z in(HZ+.72,HZ+1.12):rohr('hl',[(0,.55,z),(HX,.55,z)],.020,VZ,k=3)
# ---- Kesselhaus B: 13 x 14 x 17 m, Trapezblech
BX0,BX1,BY0,BY1,BZ=.8,11.6,8.9,HY+6,17.
kasten('kessel',BX0,BX1,BY0,BY1,0,BZ,TA,b=.03);kasten('band',BX0-.04,BX1+.04,BY0-.04,BY1+.04,BZ-1.5,BZ-.75,TUE,b=.01);kasten('kap',BX0-.12,BX1+.12,BY0-.12,BY1+.12,BZ,BZ+.16,VZ,b=.02)
for i in range(3):fenster(BX0+1.0+i*3.3,BX0+3.2+i*3.3,12.0,14.4,BY0-.02,3,3)
kasten('eckl',BX0-.05,BX0+.10,BY0-.05,BY0+.10,0,BZ,VZ,b=.01);kasten('eckr',BX1-.10,BX1+.05,BY0-.05,BY0+.10,0,BZ,VZ,b=.01)
for i in range(2):kasten('gitter',BX0-.06,BX0,10.4+i*5,13.0+i*5,3,5.2,DU);[kasten('la',BX0-.10,BX0-.02,10.45+i*5,12.95+i*5,3.05+j*.18,3.13+j*.18,VZ,b=0) for j in range(12)]
# ---- zwei Edelstahl-Kamine, 34 und 29 m, mit Steigleiter und Buehne
def kamin(x,y,h,r):
  dreh('fund',[(0,0),(1.5,0),(1.5,.5),(1.4,.56),(0,.56)],BE,(x,y,0));P=[(r+.10,.56),(r+.10,.62),(r,.62)]
  for i in range(1,int(h/3.2)):z=.6+i*3.2;P+=[(r,z-.06),(r+.075,z-.06),(r+.075,z+.06),(r,z+.06)]
  P+=[(r,h),(r+.05,h),(r+.05,h+.12),(r-.07,h+.12),(r-.07,h-2)];dreh('kamin',P,STA,(x,y,0),k=128)
  a=math.radians(250);ex,ey=math.cos(a),math.sin(a);tx,ty=-ey,ex;L_=lambda q,s,z:(x+ex*q+tx*s,y+ey*q+ty*s,z)
  for s in(-.22,.22):rohr('holm',[L_(r+.22,s,2.4),L_(r+.22,s,h-.5)],.022,VZ,k=3)
  for i in range(int((h-3)/.3)):rohr('spr',[L_(r+.22,-.22,2.5+i*.3),L_(r+.22,.22,2.5+i*.3)],.013,VZ,k=2)
  for i in range(int((h-6)/.9)):z=4.4+i*.9;rohr('korb',[L_(r+.22+.62*math.sin(w)*1.05,-.36*math.cos(w),z) for w in [math.pi*j/10 for j in range(11)]],.012,VZ,k=2)
  for w in(.5,1.57,2.64):rohr('ks',[L_(r+.22+.62*math.sin(w)*1.05,-.36*math.cos(w),4.4),L_(r+.22+.62*math.sin(w)*1.05,-.36*math.cos(w),h-1.5)],.011,VZ,k=2)
  z=h-4.6;dreh('buehne',[(r,z),(r+1.05,z),(r+1.05,z+.08),(r,z+.08)],VZ,(x,y,0),k=48)
  for zz in(.55,1.1):rohr('br',[(x+(r+1.0)*math.cos(w),y+(r+1.0)*math.sin(w),z+zz) for w in [2*math.pi*j/36 for j in range(37)]],.02,VZ,k=3)
  for j in range(12):w=2*math.pi*j/12;rohr('bp',[(x+(r+1.0)*math.cos(w),y+(r+1.0)*math.sin(w),z),(x+(r+1.0)*math.cos(w),y+(r+1.0)*math.sin(w),z+1.1)],.02,VZ,k=3)
kamin(-4.6,14.2,34,.85);kamin(-7.9,18.2,29,.70)
for y,z,rr in((14.2,9.6,.52),(18.2,8.2,.45)):
  rohr('abgas',[(BX0+.1,y,z),((-4.6 if y<15 else -7.9)+.5,y,z)],rr,TH)
  for x in(-2.6,-.8):dreh('sch',[(rr,-.05),(rr+.06,-.05),(rr+.06,.05),(rr,.05)],VZ,(x,y,z),rot=(0,math.pi/2,0))
# ---- Waermespeicher, 21 m hoch
dreh('speicher',[(0,0),(4.3,0),(4.3,.5),(4.1,.5),(4.1,20),(4.16,20),(4.16,20.15),(2.2,21.2),(0,21.5)],TS,(-14.5,19,0),k=160)
# ---- Rohrbruecke am Kesselhaus und Fassadenteile
for i,(z,rr,m) in enumerate(((5.6,.20,STA),(6.2,.20,STA),(5.9,.09,VZ))):rohr('leit',[(-10.6,17+i*.1,z),(-7.6,12.4-i*.1,z),(-1.6,12.4-i*.1,z),(BX0,12.4-i*.1,z)],rr,m,rund=.6)
for x in(-7.4,-2.2):
  for s in(12.0,12.8):kasten('stz',x-.09,x+.09,s-.09,s+.09,0,6.6,DU)
  kasten('tr',x-.09,x+.09,11.8,13.0,5.2,5.36,DU)
for x in(HX-.35,12.0):rohr('fall',[(x,-.22,.15),(x,-.22,HZ-1.1)],.055,VZ,k=5);[dreh('sc',[(.056,-.02),(.066,-.02),(.066,.02),(.056,.02)],DU,(x,-.22,z),k=24) for z in(1.8,3.8,5.8)]
setz('utility_box_01',['utility_box_01_box_low'],(-.9,3.2,0),math.radians(-90),1.4);setz('utility_box_01',['utility_box_01_box_low'],(-.9,4.6,0),math.radians(-90),1.4)
setz('security_light',None,(9.0,-.1,5.0),math.pi/2*0);setz('security_light',None,(.4,-.1,7.2))
# Schild
from bpy import ops
tx=D.curves.new('sch','FONT');tx.body='HEIZWERK NORD';tx.size=.62;tx.extrude=.02;tx.bevel_depth=.004;tx.materials.append(mat('schrift','#d6dcdc',.35,.3));tx.font=D.fonts.load(HIER+'/tex/plex.ttf') if os.path.exists(HIER+'/tex/plex.ttf') else tx.font
o=link(D.objects.new('sch',tx));o.location=(.75,-.17,HZ-.55);o.rotation_euler=(math.pi/2,0,0)
# ---- Zaun, Nachbarhallen, Gestruepp am Horizont
for i in range(-15,32):
  if -4<i*1.9<6:continue
  setz('modular_chainlink_fence',['modular_chainlink_fence_double'],(i*1.9,31,0));setz('modular_chainlink_fence',['modular_chainlink_fence_post'],(i*1.9+.95,31,0))
for a in((26,70,50,66,0,10),):
  kasten('nachbar',*a,(TH if a[0]%2 else TA),b=.05);kasten('nd',a[0]+.3,a[1]-.3,a[2]+.3,a[3]-.3,a[5],a[5]+.05,BIT,b=0)
# ---- Jana
def jana(loc,rz,schirm):
  with D.libraries.load(REPO+'werkstatt/kitz3d/meter/anna_neu.blend') as (a,b):b.objects=a.objects
  L_=[o for o in b.objects if o];[S.collection.objects.link(o) for o in L_];w=next(o for o in L_ if o.name.split('.')[0]=='PILOT');w.scale=(.95,)*3;w.location=loc;w.rotation_euler=(0,0,rz)
  for o in L_:
    k=o.name.split('.')[0]
    if k in('Kappe','Schirm','Knopf','Druck','Oese'):o.hide_render=True
    if k=='Naht':
      z=sum((Vector(c).z for c in o.bound_box))/8
      if z>1.60:o.hide_render=True
  for o in L_:
    if o.name.split('.')[0] in('hr','hd','kam','kam2','Bildschirm'):o.hide_render=True
  fe=next(o for o in L_ if o.name.startswith('Fernsteuerung'));handy(fe,(0,0,0),(0,0,0),schirm,2.0,b_=.0692)
  # dunkle Handschuhe mit feinem Gewebe
  m=next(x for x in D.materials if x.name.startswith('s_handschuh'))
  b=m.node_tree.nodes['Principled BSDF'];[m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)];b.inputs['Base Color'].default_value=(.020,.023,.026,1);b.inputs['Sheen Weight'].default_value=0
  for n in m.node_tree.nodes:
    if n.type=='TEX_WAVE':n.inputs['Scale'].default_value*=2.1
    if n.type=='VALTORGB':
      for q in n.color_ramp.elements:c=q.color;l=(c[0]+c[1]+c[2])/3;q.color=(l*.045+.004,l*.052+.0045,l*.058+.005,1)
    if n.type=='BUMP':n.inputs['Distance'].default_value*=.6

  # Schutzhelm
  hw=mat('helm','#d9dcda',.30,spec=.55,coat=.35,korn=.05,ks=300);hc=Vector((0,-.052,1.655));n,mm=64,22;v=[];f=[]
  for j in range(mm+1):
    t=j/mm*math.pi/2
    for i in range(n):
      a=2*math.pi*i/n;ca,sa=math.cos(a),math.sin(a);rx,ry,rz_=.116,.146,.150;c=math.cos(t)**.82;zz=math.sin(t);ri=1+.022*(1 if abs(ca*c)<.10 and t>.35 else 0)+.014*(1 if .33<abs(ca*c)<.42 and t>.5 else 0);v.append((hc.x+rx*c*ca*ri,hc.y+ry*c*sa*ri,hc.z+rz_*zz*ri))
  for j in range(mm):
    for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
  me=D.meshes.new('helm');me.from_pydata(v,[],f);me.materials.append(hw);[setattr(p,'use_smooth',True) for p in me.polygons];o=link(D.objects.new('helm',me),w);x=o.modifiers.new('s','SOLIDIFY');x.thickness=.004;x=o.modifiers.new('u','SUBSURF');x.levels=x.render_levels=2
  v=[];f=[]   # Krempe, vorn laenger
  for i in range(n):
    a=2*math.pi*i/n;ca,sa=math.cos(a),math.sin(a);vo=max(0,-sa)**3*.052;v+=[(.114*ca,hc.y+.144*sa,hc.z+.010),(.128*ca,hc.y+(.158+vo)*sa,hc.z-.004-vo*.25)]
  for i in range(n):f.append((2*i,2*i+1,2*((i+1)%n)+1,2*((i+1)%n)))
  me=D.meshes.new('krempe');me.from_pydata(v,[],f);me.materials.append(hw);[setattr(p,'use_smooth',True) for p in me.polygons];o=link(D.objects.new('krempe',me),w);x=o.modifiers.new('s','SOLIDIFY');x.thickness=.005;x=o.modifiers.new('u','SUBSURF');x.levels=x.render_levels=2
  # Ruecken: Schriftzug auf der Weste
  we=next(o for o in L_ if o.name.startswith('Weste'));tm=mat('druck','#15181a',.8,korn=.3,ks=700)
  for i,(z,t_,g_) in enumerate(((1.255,'LUFTBILD',.030),(1.215,'RHEINFELD',.026))):
    c=D.curves.new('dr','FONT');c.body=t_;c.size=g_;c.align_x='CENTER';c.font=D.fonts.load(HIER+'/tex/plex.ttf');o=D.objects.new('dr',c);S.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=D.meshes.new_from_object(o.evaluated_get(dg));D.objects.remove(o);me.materials.clear();me.materials.append(tm)
    o=link(D.objects.new('dr',me),w);o.rotation_euler=(math.pi/2,0,math.pi);o.location=(0,.30,z);bpy.context.view_layer.objects.active=o;x=o.modifiers.new('r','REMESH') if 0 else None;x=o.modifiers.new('w','SHRINKWRAP');x.target=we;x.wrap_method='PROJECT';x.use_project_z=True;x.use_negative_direction=True;x.use_positive_direction=True;x.offset=.0025
  return w
# ---- Drohne (0,38 m breit)
def drohne(loc,rot,br=.38):
  vor=set(D.objects);bpy.ops.import_scene.gltf(filepath=REPO+'werkstatt/kino3d/drohne-modell/hoverpoint-drohne.glb');N_=[o for o in D.objects if o not in vor];w=leer('DR',None,loc,rot)
  for o in N_:
    if o.parent is None:o.parent=w
  w.scale=(br,)*3;w.rotation_mode='XYZ'
  for i,o in enumerate([o for o in N_ if o.name.startswith('propeller') and o.type=='EMPTY']):
    o.rotation_mode='XYZ'
    for f,a in((0,-1.2),(1,0),(2,1.2)):o.rotation_euler=(0,0,(1 if i%2 else -1)*a+i);o.keyframe_insert('rotation_euler',frame=f)
  S.render.use_motion_blur=True;S.render.motion_blur_shutter=.9;S.frame_set(1);return w
def fliegen(w,ort,gier,nick=lambda t:-.07,roll=lambda t:.03):
  PR=[o for o in D.objects if o.name.startswith('propeller') and o.type=='EMPTY']
  for o in PR:o.animation_data_clear();o.rotation_mode='XYZ'
  for f in range(round(T0*FPS)-1,round(T1*FPS)+3):
    t=(f-1)/FPS;schluessel(w,f,location=Vector(ort(t))+Vector((.018*math.sin(t*1.9),.015*math.sin(t*1.5+1),.014*math.sin(t*2.3))),rotation_euler=(nick(t)+.012*math.sin(t*2.7),roll(t)+.012*math.sin(t*2.1),gier(t)))
    for i,o in enumerate(PR):schluessel(o,f,rotation_euler=(0,0,(1 if i%2 else -1)*(f*2.35+i)))
if EI=='W':
  jana((-3.0,-22.2,0),math.pi-.20,'h_phone3.png');w=drohne((0,0,0),(0,0,0));u=lambda t:(t-T0)/(T1-T0)
  fliegen(w,lambda t:(-2.45+1.0*u(t),-19.9+3.4*u(t),5.0+1.9*u(t)),lambda t:math.radians(-22),lambda t:-.10)
  fahrt(T0,T1,((-4.0,-27.4,1.50),(-3.5,0,11.6),27,(-3.0,-22.2,1.4),5.0),((-3.75,-26.4,1.62),(-3.45,0,11.6),27,(-3.0,-22.2,1.4),5.0),.6);EXP=-.15
elif EI=='H':
  w=jana((-3.0,-22.2,0),math.pi+.10,'h_phone3.png');bpy.context.view_layer.update();p=lambda x,y,z:w.matrix_world@Vector((x,y,z))
  for o in S.objects:   # nur Haende, Aermel und Handy bleiben, die Kamera sitzt dort, wo der Kopf waere
    if o.parent==w and o.name.split('.')[0] not in('Koerper','BundL','BundR','Fernsteuerung','handy'):o.hide_render=True
  a=math.radians(29);k_=lambda d,s,a:p(s,-.335+d*math.cos(a),1.215+d*math.sin(a));licht('hell',p(.7,-.1,1.9),p(0,-.33,1.2),.5,.5,9,'#ffcf9a')
  fahrt(T0,T1,(k_(.375,.016,a),p(.006,-.395,1.258),40,p(0,-.330,1.225),2.8),(k_(.350,.010,a+.05),p(.003,-.390,1.250),41,p(0,-.330,1.225),2.8),1.3,nah=.215);EXP=.2
else:
  w=drohne((0,0,0),(0,0,0));u=lambda t:(t-T0)/(T1-T0);DP=lambda t:Vector((22.45+.42*u(t),8.55+1.55*u(t),DZ+4.24+.07*u(t)))
  fliegen(w,DP,lambda t:math.radians(-14+6*u(t)),lambda t:-.09,lambda t:.05);K_=Vector((24.6,11.2,DZ+4.05));zi=lambda g_,h:K_+Vector((math.cos(math.radians(g_))*9.7,math.sin(math.radians(g_))*9.7,h))
  fahrt(T0,T1,(K_,zi(228,-1.35),31,DP,5.6),(K_+Vector((-.25,-.1,.12)),zi(217,-1.25),31,DP,5.6),.7);EXP=-.35
