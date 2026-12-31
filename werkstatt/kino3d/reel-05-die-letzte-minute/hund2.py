# Golden Retriever im Sprung: anatomischer Koerper (SDF) + echtes Haar (Cycles, Hair Curves). x = vorn, y = hoch, z = Seite
# python3 hund2.py modell | bild AUS.png BREITE PROBEN HAARE
import numpy as np,sys,os
from scipy.ndimage import gaussian_filter as gf,map_coordinates
D=.0055;lo=np.array([-.92,-.02,-.24]);hi=np.array([.80,1.02,.24]);n=((hi-lo)/D).astype(int)
def bauen():
  G=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*D for i in range(3)],indexing='ij'),-1).astype(np.float32)
  def kap(a,b,ra,rb,fl=1):
    a,b=np.array(a,'f'),np.array(b,'f');F=np.array([1,1,1/fl],'f');P=G*F;a=a*F;b=b*F;d=b-a;h=np.clip(((P-a)@d)/(d@d+1e-9),0,1);return (np.linalg.norm(P-a-h[...,None]*d,axis=-1)-(ra+(rb-ra)*h)).astype('f')
  def ell(c,r,w=0):
    P=G-np.array(c,'f');co,si=np.cos(w),np.sin(w);x=P[...,0]*co+P[...,1]*si;y=-P[...,0]*si+P[...,1]*co;q=np.stack([x/r[0],y/r[1],P[...,2]/r[2]],-1);k=np.linalg.norm(q,axis=-1);return ((k-1)*min(r)*1.0).astype('f')
  def su(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
  S=[ell((.10,.585,0),(.225,.138,.090),.05)]
  def add(d,k=.03):S[0]=su(S[0],d,k)
  def weg(d,k=.01):h=np.clip(.5-.5*(S[0]+d)/k,0,1);S[0]=S[0]*(1-h)-d*h+k*h*(1-h)
  add(kap((-.06,.648,0),(-.30,.662,0),.074,.072,.84),.07);add(kap((.20,.690,0),(-.32,.700,0),.040,.040,1.1),.06)          # Lende, Ruecken
  add(ell((-.35,.640,0),(.105,.085,.078),-.25),.05);add(ell((.285,.560,0),(.070,.095,.070),.4),.05)                       # Kruppe, Vorbrust
  add(kap((.24,.665,0),(.43,.802,0),.084,.058,.82),.07);add(kap((.29,.600,0),(.45,.765,0),.050,.040,.85),.05)             # Hals, Kehle
  # Kopf
  add(ell((.500,.850,0),(.086,.062,.065),-.08),.035);add(kap((.555,.836,0),(.668,.813,0),.0400,.0310,1.0),.034);add(kap((.60,.846,0),(.672,.834,0),.016,.013,1.3),.015)
  for s in(-1,1):
    add(ell((.535,.825,.034*s),(.040,.034,.026)),.02);add(ell((.543,.880,.029*s),(.030,.013,.020),-.42),.022)                 # Wange, Braue
    add(kap((.578,.806,.020*s),(.656,.799,.0155*s),.0205,.0165),.012);weg(ell((.566,.857,.0535*s),(.013,.010,.012)),.008)      # Lefze, Augenhoehle
    add(kap((.470,.884,.050*s),(.420,.868,.088*s),.018,.027,.42),.014);add(kap((.420,.868,.088*s),(.368,.812,.106*s),.027,.017,.42),.012)  # Ohr fliegt nach hinten
  add(kap((.520,.790,0),(.632,.752,0),.024,.0145,1.25),.014);weg(kap((.585,.787,0),(.690,.768,0),.004,.0125,1.9),.008)       # Unterkiefer, offenes Maul
  add(ell((.688,.826,0),(.0135,.0125,.016)),.006)
  def bein(p,r,k=.03,fl=None):
    for i in range(len(p)-1):add(kap(p[i],p[i+1],r[i],r[i+1]),k if i==0 else .012)
  def pfote(c,w,s):
    c=np.array(c,'f');co,si=np.cos(w),np.sin(w);f=lambda x,y,z:(c[0]+x*co-y*si,c[1]+x*si+y*co,c[2]+z)
    add(ell(f(-.004,.002,0),(.034,.019,.024),w),.012)
    for z,x in((-.0195,.020),(-.0068,.030),(.0068,.030),(.0195,.020)):add(kap(f(x-.012,.005,z*.9),f(x+.004,-.001,z),.0100,.0092),.004);add(ell(f(x-.010,-.0135,z*.95),(.011,.0065,.0072),w),.003)
    add(ell(f(-.010,-.0135,0),(.014,.008,.015),w),.004)
  for s,(sh,el,ca,pa,pf,w) in{1:((.265,.555),(.360,.468),(.535,.430),(.600,.392),(.640,.372),-.42),-1:((.245,.545),(.318,.435),(.480,.352),(.540,.305),(.577,.280),-.50)}.items():
    z=.082*s;add(ell((sh[0]-.03,sh[1]+.065,.070*s),(.070,.110,.036),-.5),.035);bein([(*sh,.074*s),(*el,z)],[.056,.040],.04);add(ell((el[0]-.018,el[1]+.004,z),(.018,.015,.016)),.015)
    bein([(*el,z),((el[0]*.6+ca[0]*.4),(el[1]*.6+ca[1]*.4)+.006,z),(*ca,z)],[.036,.030,.0205],.02);add(ell((*ca,z),(.022,.020,.021)),.012);bein([(*ca,z),(*pa,z)],[.0195,.0185],.012);pfote((*pf,z),w,s)
  for s,(hu,kn,sp,mi,pf,w) in{1:((-.425,.652),(-.505,.575),(-.655,.535),(-.745,.440),(-.777,.410),-2.35),-1:((-.335,.615),(-.322,.488),(-.500,.425),(-.592,.322),(-.625,.290),-2.30)}.items():
    z=.080*s;add(ell((hu[0]-.012,hu[1]-.055,.066*s),(.098,.112,.046),.25),.04);bein([(*hu,.068*s),(*kn,.092*s)],[.080,.046],.04);bein([(*kn,.092*s),((kn[0]+sp[0])/2,(kn[1]+sp[1])/2+.004,.088*s),(*sp,z)],[.044,.031,.0175],.025)
    add(ell((*sp,z),(.020,.017,.0165)),.010);bein([(sp[0]+.03,sp[1]+.055,.082*s),(*sp,z)],[.012,.010],.02);bein([(*sp,z),(*mi,z)],[.0170,.0175],.012);pfote((*pf,z),w,s)
  t=[(-.43,.690,0),(-.53,.735,.008),(-.65,.815,.016),(-.78,.900,.020)];r=[.032,.026,.019,.007]
  for i in range(3):add(kap(t[i],t[i+1],r[i],r[i+1]),.03 if i==0 else .012)
  return S[0]
if sys.argv[1]=='modell':
  S=bauen();np.save('sdf.npy',S.astype('f'));print('ok',S.shape);sys.exit()
import bpy
from skimage import measure
S=np.load('sdf.npy');v,t,_,_=measure.marching_cubes(S,0,spacing=(D,)*3);v+=lo
gr=np.stack(np.gradient(gf(S,1.0),D),0)
def nor(p):q=((p-lo)/D).T;g=np.stack([map_coordinates(gr[i],q,order=1,mode='nearest') for i in range(3)],1);return g/np.linalg.norm(g,axis=1,keepdims=True)
B=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1)    # y-hoch -> Blender z-hoch
aus,BR,PR,NH=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
bpy.ops.wm.read_factory_settings(use_empty=True);C=bpy.context;SC=C.scene;Da=bpy.data
def mat(n,c,ro,**k):
  m=Da.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=ro
  for a,w in k.items():b.inputs[a.replace('_',' ')].default_value=w
  return m
me=Da.meshes.new('k');me.from_pydata(B(v).tolist(),[],t[:,::-1].tolist());me.update();o=Da.objects.new('k',me);SC.collection.objects.link(o)
for p in me.polygons:p.use_smooth=True
me.materials.append(mat('haut',(.50,.265,.095),.85))
def ku(p,r,sc,m,rot=0):
  bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=tuple(B(np.array(p,float))),segments=48,ring_count=32);q=C.object;q.scale=(sc[0],sc[2],sc[1]);q.rotation_euler=(0,-rot,0);bpy.ops.object.shade_smooth();q.data.materials.append(m);return q
au=mat('auge',(.012,.005,.002),.05,Coat_Weight=1.0);li=mat('lid',(.012,.008,.007),.4);na=mat('nase',(.012,.011,.012),.32,Coat_Weight=.35);zu=mat('zunge',(.50,.11,.11),.28,Subsurface_Weight=.3,Coat_Weight=.5);kr=mat('kralle',(.05,.035,.028),.35);za=mat('zahn',(.75,.70,.58),.25)
for s in(-1,1):ku((.5645,.8575,.0436*s),.0121,(1,1,1),au);ku((.5635,.8572,.0424*s),.0131,(1.22,.92,.96),li);ku((.5600,.8652,.0420*s),.0130,(1.10,.55,1.0),mat('oberlid',(.30,.145,.055),.7),-.22)
ku((.6890,.8285,0),.0160,(.80,.84,1.16),na,-.20)
z=ku((.632,.7705,.002),.030,(1.45,.20,.62),zu,-.33);ku((.672,.754,.004),.018,(1.05,.24,.95),zu,-.75)
for s in(-1,1):ku((.655,.7925,.0135*s),.0042,(.7,1.9,.7),za);ku((.630,.776,.0125*s),.0036,(.7,1.9,.7),za)
# --- Haare
rg=np.random.default_rng(7);T=v[t];ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);ce=T.mean(1)
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
def felder(p,N):
  x,y,z_=p[:,0],p[:,1],p[:,2];az=np.abs(z_);R={}
  R['kopf']=ss(.455,.50,x)*(y>.70);R['schn']=ss(.565,.60,x)*(y>.70);R['ohr']=((x<.475)&(x>.33)&(y>.80)&(az>.062)).astype(float);R['schw']=ss(-.42,-.47,x)*(y>.655)
  R['vorn']=ss(.335,.40,x)*ss(.52,.49,y);R['hint']=ss(-.30,-.38,x)*ss(.50,.45,y);R['fuss']=np.clip(ss(.545,.60,x)*(y<.5)+ss(.49,.545,x)*(y<.36)+ss(-.60,-.64,x)*(y<.40)+ss(-.545,-.58,x)*(y<.31),0,1)
  R['hals']=ss(.20,.30,x)*ss(.50,.44,x)*(y>.52);R['bauch']=ss(.53,.47,y)*ss(-.30,-.15,x)*ss(.30,.22,x);R['hose']=ss(-.33,-.42,x)*ss(.66,.60,y)*ss(.40,.45,y)*ss(-.52,-.46,x);return R
def strae(NN,seed,lm=1,duenn=1):
  rg=np.random.default_rng(seed);w=ar*(1+4.5*(ce[:,0]>.45)*(ce[:,1]>.7)+4*((ce[:,1]<.43)&(np.abs(ce[:,0])>.33)));f=rg.choice(len(ar),NN,p=w/w.sum());u=rg.random((NN,2));q=u.sum(1)>1;u[q]=1-u[q];p=T[f,0]*(1-u.sum(1))[:,None]+T[f,1]*u[:,:1]+T[f,2]*u[:,1:];N=nor(p);R=felder(p,N);x,y,zz=p.T
  ok=np.ones(NN,bool)
  for s in(-1,1):ok&=np.linalg.norm((p-[.5645,.8565,.046*s])*[1,1.25,.8],axis=1)>.0145
  ok&=np.linalg.norm(p-[.689,.8285,0],axis=1)>.0190;ok&=~((x>.575)&(np.abs(y-(.7835-.18*(x-.585)))<.0085)&(np.abs(zz)<.026));ok&=~((x>.585)&(y<.792)&(N[:,1]>.2))
  p,N=p[ok],N[ok];R={k:a[ok] for k,a in R.items()};x,y,zz=p.T;m=len(p)
  L=np.full(m,.040);mx=lambda k,l:(L*(1-R[k])+l*R[k]);L=L+.016*ss(.05,.25,x);L=mx('hals',.070);L=mx('bauch',.068)
  for k,l in(('vorn',.015),('hint',.017)):L=mx(k,l)
  hinter=np.clip(-N[:,0]*.8-N[:,1]*.6,0,1)*(1-R['fuss']);L=L+hinter*(R['vorn']*.062+R['hint']*.034);L=np.maximum(L,R['hose']*(.045+.045*np.clip(-N[:,0],0,1)));L=mx('kopf',.015)
  L=np.where((x>.44)&(x<.53)&(y>.70),np.maximum(L,.020*(1-ss(.47,.54,x))+.010),L);L=mx('schn',.0085);L=mx('ohr',.040);L=mx('schw',.0);L=np.where(R['schw']>.01,L+R['schw']*(.060+.085*np.clip(-N[:,1]*.8+.3,0,1)*ss(-.80,-.62,x)),L);L=mx('fuss',.0125);L*=lm*rg.uniform(.62,1.12,m)
  # Strich: nach hinten, an den Beinen am Bein entlang
  st=np.tile([-1.,-.22,0.],(m,1));be=np.clip(R['vorn'],0,1)[:,None];st=st*(1-be)+np.array([.55,-.55,0])*be;hb=R['hint'][:,None];st=st*(1-hb)+np.array([-.75,-.60,0])*hb;fu=(R['fuss'])[:,None];st=st*(1-fu)+np.where(x[:,None]>0,np.array([[.9,-.4,0]]),np.array([[-.6,-.75,0]]))*fu
  sc=(R['schn'])[:,None];st=st*(1-sc)+np.array([-1.,-.12,0])*sc;oh=R['ohr'][:,None];st=st*(1-oh)+np.stack([np.full(m,-.8),np.full(m,-.35),np.sign(zz)*.5],1)*oh;sw=R['schw'][:,None];st=st*(1-sw)+np.array([-.75,-.55,0])*sw
  st+=np.stack([np.zeros(m),np.zeros(m),np.sign(zz)*np.clip(np.abs(zz)/.1,0,1)*.10],1);tt=st-(st*N).sum(1)[:,None]*N;tt/=np.linalg.norm(tt,axis=1,keepdims=True)+1e-6
  # Straehnen: Haare laufen zur Spitze ihres Bueschels zusammen
  zg=.0085+.021*np.clip((L-.008)/.05,0,1);ze=np.floor(p/zg[:,None]);hs=lambda k:(np.sin((ze*[127.1,311.7,74.7]).sum(1)+k*19.19)*43758.5453)%1-.5;off=np.stack([hs(1),hs(2),hs(3)],1);mit=(ze+.5+off*.7)*zg[:,None]
  auf=(.20+.18*np.clip(L/.05,0,1))*(1-.5*R['kopf']);d=tt+N*auf[:,None]+off*.95*np.clip(L/.035,.12,1)[:,None]+rg.normal(0,.10,(m,3));d/=np.linalg.norm(d,axis=1,keepdims=True)
  K=8;P=np.zeros((m,K,3));P[:,0]=p-N*.0012;q=P[:,0].copy();dr=d.copy();g=np.array([-.55,-.62,0.]);bg=(np.clip(L/.05,0,1.3)*.20)[:,None];ph=hs(4)*6.28;am=np.clip(L/.05,0,1)*.16;se=np.cross(d,N)
  for k in range(1,K):
    dr=dr+g*bg+se*(np.sin(ph+k*1.15)*am)[:,None];q0=((q-lo)/D).T;dd=map_coordinates(S,q0,order=1,mode='nearest');nn=nor(q);dr+=nn*(np.clip(.0035+.10*L*k/K-dd,0,.02)*28)[:,None];dr/=np.linalg.norm(dr,axis=1,keepdims=True);q=q+dr*(L/(K-1))[:,None]
    kl=(.80*np.clip((L-.012)/.03,0,1)*(k/(K-1))**1.5)[:,None];zi=mit+(q-p);P[:,k]=q*(1-kl)+zi*kl
  he=np.clip(.27+.55*R['schw']*np.clip(-N[:,1]+.4,0,1)+.5*R['bauch']+.40*R['hose']+.55*hinter*(R['vorn']+R['hint'])+.35*R['hals']*np.clip(-N[:,1]+.3,0,1)+.12*R['kopf']-.42*R['ohr']-.20*np.clip(N[:,1],0,1)+hs(5)*.22+rg.normal(0,.10,m),0,1)
  return P,he,duenn*(.000105+.00008*np.clip(L/.03,0,1))
def haar(NN,seed,lm=1,duenn=1):
  P,he,ra=strae(NN,seed,lm,duenn);m,K=P.shape[:2];h=Da.hair_curves.new('h');h.add_curves([K]*m);h.position_data.foreach_set('vector',B(P).astype('f').ravel());r=(ra[:,None]*np.linspace(1,.18,K)[None]).astype('f').ravel();a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',r);a=h.attributes.new('hell','FLOAT','CURVE');a.data.foreach_set('value',he.astype('f'))
  M=Da.materials.new('haar');M.use_nodes=True;nt=M.node_tree;nt.nodes.clear();b=nt.nodes.new('ShaderNodeBsdfHairPrincipled');b.parametrization='COLOR';ou=nt.nodes.new('ShaderNodeOutputMaterial');at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name='hell';cr=nt.nodes.new('ShaderNodeValToRGB');e=cr.color_ramp;e.elements[0].color=(.40,.150,.034,1);e.elements[1].color=(.93,.69,.39,1);x=e.elements.new(.45);x.color=(.80,.415,.125,1)
  nt.links.new(at.outputs['Fac'],cr.inputs[0]);nt.links.new(cr.outputs[0],b.inputs['Color']);nt.links.new(b.outputs[0],ou.inputs[0]);b.inputs['Roughness'].default_value=.34;b.inputs['Radial Roughness'].default_value=.55;h.materials.append(M);ob=Da.objects.new('h',h);SC.collection.objects.link(ob)
haar(NH,11);haar(NH//4,12,1.22,.8)
# Licht wie in der Szene: Sonne tief hinten, heller Himmel, Wiese
from mathutils import Vector
sun=Vector(B(np.array([-.72670,.21454,.65259])));l=Da.lights.new('s','SUN');l.energy=6.5;l.angle=.02;l.color=(1,.66,.38);ob=Da.objects.new('s',l);SC.collection.objects.link(ob);ob.rotation_euler=sun.to_track_quat('Z','Y').to_euler()
W=Da.worlds.new('w');SC.world=W;W.use_nodes=True;nt=W.node_tree;nt.nodes.clear();g=nt.nodes.new;ge=g('ShaderNodeTexCoord');sp=g('ShaderNodeSeparateXYZ');cr=g('ShaderNodeValToRGB');mr=g('ShaderNodeMapRange');mr.inputs[1].default_value=-1;bg=g('ShaderNodeBackground');wo=g('ShaderNodeOutputWorld');e=cr.color_ramp
e.elements[0].position=0;e.elements[0].color=(.030,.036,.012,1);e.elements[1].position=1;e.elements[1].color=(.30,.42,.60,1);x=e.elements.new(.485);x.color=(.085,.075,.030,1);x=e.elements.new(.51);x.color=(.95,.86,.74,1);x=e.elements.new(.66);x.color=(.52,.60,.70,1)
nt.links.new(ge.outputs['Generated'],sp.inputs[0]);nt.links.new(sp.outputs['Z'],mr.inputs[0]);nt.links.new(mr.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs[0]);nt.links.new(bg.outputs[0],wo.inputs[0]);bg.inputs[1].default_value=1.0
l=Da.lights.new('f','AREA');l.energy=62;l.size=2.6;l.color=(1,.90,.78);ob=Da.objects.new('f',l);SC.collection.objects.link(ob);fp=Vector(B(np.array([2.6,1.9,-2.2])));ob.location=fp;ob.rotation_euler=(fp-Vector(B(np.array([0,.55,0.])))).to_track_quat('Z','Y').to_euler()
# Kamera der Szene bei 14,7 s, Ausschnitt um den Hund
P0=np.array([2.51966,.47853,-1.83825]);ZI=np.array([-.03,.560,0.]);c=Da.cameras.new('c');co=Da.objects.new('c',c);SC.collection.objects.link(co);SC.camera=co;co.location=tuple(B(P0));dv=Vector(B(ZI-P0));co.rotation_euler=dv.to_track_quat('-Z','Y').to_euler();c.sensor_fit='VERTICAL';c.angle=2*np.arctan(.62/dv.length);print('ABSTAND',dv.length)
if len(sys.argv)>6:c.angle=2*np.arctan(.17/dv.length);co.rotation_euler=Vector(B(np.array([.53,.83,0])-P0)).to_track_quat('-Z','Y').to_euler()
SC.render.engine='CYCLES';cy=SC.cycles;cy.samples=PR;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=10;cy.transparent_max_bounces=16;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.02;SC.render.film_transparent=True;SC.render.resolution_x=int(BR*1.25);SC.render.resolution_y=BR;SC.cycles_curves.shape='RIBBONS';SC.view_settings.view_transform='Standard';SC.render.image_settings.file_format='OPEN_EXR';SC.render.image_settings.color_mode='RGBA';SC.render.image_settings.color_depth='16';SC.render.filepath=os.path.abspath(aus)
bpy.ops.render.render(write_still=True)
