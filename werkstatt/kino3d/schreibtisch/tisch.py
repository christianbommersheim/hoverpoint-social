# Schreibtisch: python tisch.py BREITE SAMPLES AUS KAMERA(px,py,pz) ZIEL(x,y,z) BRENNWEITE FOKUS(x,y,z)
import bpy,sys,os,math,numpy as np,glob,time
sys.path.insert(0,'/home/claude/geo');import weg1 as W1;WEB='/home/claude/geo/web/';C_=W1.CFG
from mathutils import Vector,Matrix
from PIL import Image,ImageDraw
BR,SPP,AUS=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];P,Z=Vector(eval(sys.argv[4])),Vector(eval(sys.argv[5]));FL=float(sys.argv[6]);FO=Vector(eval(sys.argv[7]))
D=bpy.data;bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;PH='/home/claude/ph/';T='/tmp/tx/';os.makedirs(T,exist_ok=True);H=lambda h:tuple(((int(h[i:i+2],16)/255)**2.2) for i in(1,3,5))
def link(o,par=None):bpy.context.collection.objects.link(o);o.parent=par;return o
def mat(n,c,r=.5,m=0.,em=0,spec=.5,coat=0):
    x=D.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*H(c),1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Coat Weight'].default_value=coat
    if em:b.inputs['Emission Color'].default_value=(*H(c),1);b.inputs['Emission Strength'].default_value=em
    return x
def fein(x,s=900,st=.08):      # feine Koernung gegen Plastiklook
    t=x.node_tree;b=t.nodes['Principled BSDF'];tc=t.nodes.new('ShaderNodeTexCoord');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;t.links.new(tc.outputs['Object'],n.inputs['Vector']);u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=st;u.inputs['Distance'].default_value=.0003;t.links.new(n.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal']);n2=t.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=14;n2.inputs['Detail'].default_value=8;t.links.new(tc.outputs['Object'],n2.inputs['Vector']);mr=t.nodes.new('ShaderNodeMapRange');r=b.inputs['Roughness'].default_value;mr.inputs[3].default_value=r*.8;mr.inputs[4].default_value=min(1,r*1.25);t.links.new(n2.outputs[0],mr.inputs[0]);t.links.new(mr.outputs[0],b.inputs['Roughness']);return x
def tex(n,ord_,sx,sy,drehen=0,rauh=1.,dunkel=1.):
    x=D.materials.new(n);x.use_nodes=True;t=x.node_tree;b=t.nodes['Principled BSDF'];tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/sx,1/sy,1);mp.inputs['Rotation'].default_value[2]=drehen;t.links.new(tc.outputs['Object'],mp.inputs[0])
    def i(k,cs):
        f=glob.glob(f'{PH}{ord_}/{k}.*')[0];q=t.nodes.new('ShaderNodeTexImage');q.image=D.images.load(f);q.image.colorspace_settings.name=cs;t.links.new(mp.outputs[0],q.inputs[0]);return q
    c=i('Diffuse','sRGB');h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=dunkel;h.inputs['Saturation'].default_value=1.25;t.links.new(c.outputs[0],h.inputs['Color']);t.links.new(h.outputs[0],b.inputs['Base Color']);r=i('Rough','Non-Color');m=t.nodes.new('ShaderNodeMath');m.operation='MULTIPLY';m.inputs[1].default_value=rauh;t.links.new(r.outputs[0],m.inputs[0]);t.links.new(m.outputs[0],b.inputs['Roughness']);n_=i('nor_gl','Non-Color');nm=t.nodes.new('ShaderNodeNormalMap');nm.inputs[0].default_value=.6;t.links.new(n_.outputs[0],nm.inputs[1]);t.links.new(nm.outputs[0],b.inputs['Normal']);return x
def platte(n,w,d,h,r,mt,loc,par=None,bev=.001,seg=4,rot=(0,0,0)):
    "abgerundete Platte, Grundflaeche w x d mit Eckradius r, Hoehe h, Unterkante bei loc.z"
    v=[];k=10
    for z in(0,h):
        for cx,cy,a0 in((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
            for q in range(k+1):a=math.radians(a0+90*q/k);v.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
    c=len(v)//2;f=[tuple(range(c))[::-1],tuple(range(c,2*c))]+[(i,(i+1)%c,c+(i+1)%c,c+i) for i in range(c)];me=D.meshes.new(n);me.from_pydata(v,[],f);me.materials.append(mt);o=link(D.objects.new(n,me),par);o.location=loc;o.rotation_euler=rot
    for p in me.polygons:p.use_smooth=True
    m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=seg;m.limit_method='ANGLE';m.angle_limit=math.radians(40);m.harden_normals=True;return o
def dreh(n,pr,mt,loc,par=None,k=128):
    v=[(r*math.cos(2*math.pi*i/k),r*math.sin(2*math.pi*i/k),z) for r,z in pr for i in range(k)];f=[(a*k+i,a*k+(i+1)%k,(a+1)*k+(i+1)%k,(a+1)*k+i) for a in range(len(pr)-1) for i in range(k)];me=D.meshes.new(n);me.from_pydata(v,[],f);me.materials.append(mt);o=link(D.objects.new(n,me),par);o.location=loc
    for p in me.polygons:p.use_smooth=True
    o.modifiers.new('e','EDGE_SPLIT').split_angle=math.radians(35);return o
def bild(n,w,h,file,par,loc,rot=(0,0,0),em=1.,alpha=False):
    me=D.meshes.new(n);me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]);u=me.uv_layers.new();[setattr(u.data[i],'uv',q) for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)])];x=D.materials.new(n);x.use_nodes=True;t=x.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.004,.004,.005,1);b.inputs['Roughness'].default_value=.16;i=t.nodes.new('ShaderNodeTexImage');i.image=D.images.load(file);t.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=em
    if alpha:t.links.new(i.outputs[1],b.inputs['Alpha'])
    me.materials.append(x);o=link(D.objects.new(n,me),par);o.location=loc;o.rotation_euler=rot;return o
def hole(f,nur=None):
    with D.libraries.load(f'{PH}{f}/{f}.blend',link=False) as (a,b):b.objects=[o for o in a.objects if nur is None or any(k in o for k in nur)]
    g=link(D.objects.new(f,None));bpy.context.view_layer.update()
    for o in b.objects:
        if o is None:continue
        if o.name not in bpy.context.collection.objects:bpy.context.collection.objects.link(o)
        if o.parent is None:o.parent=g
        for m in (o.data.materials if o.type=='MESH' else []):pass
    for im in D.images:
        if im.filepath and not os.path.exists(bpy.path.abspath(im.filepath)):
            q=PH+f+'/textures/'+os.path.basename(im.filepath.replace('\\','/'))
            if os.path.exists(q):im.filepath=q
    return g
# ---- Moebel und Raum
HO=tex('holz','american_walnut_veneer',1.5,1.5,math.pi/2,.60,.80);platte('tisch',1.9,.86,.032,.012,HO,(0,0,-.032),bev=.0025)
WA=tex('wand','beige_wall_001',1.6,1.6,0,1.,.20);me=D.meshes.new('wand');me.from_pydata([(-4,0,-1),(4,0,-1),(4,0,3),(-4,0,3)],[],[(0,1,2,3)]);me.materials.append(WA);o=link(D.objects.new('wand',me));o.location=(0,1.15,0)
UM=tex('unterlage','leather_white',.55,.55,0,1.1,.055);platte('unterlage',.72,.34,.0032,.012,UM,(-.20,-.21,0),bev=.0010)
# ---- Monitor 27 Zoll
AL=fein(mat('alu','#8d9296',.34,1.),1400,.05);SW=fein(mat('schwarz','#0a0b0c',.42));mo=link(D.objects.new('monitor',None));mo.location=(-.16,.20,0);mo.rotation_euler=(0,0,math.radians(5))
platte('fuss',.24,.19,.006,.012,AL,(0,.03,0),mo,.0012);platte('saeule',.052,.016,.36,.007,AL,(0,.10,.004),mo,.0012);g=link(D.objects.new('schirm',None),mo);g.location=(0,.06,.315);g.rotation_euler=(math.radians(90-5),0,0)
platte('geh',.622,.362,.011,.007,SW,(0,0,-.011),g,.0012);platte('ruecken',.36,.22,.026,.03,SW,(0,0,-.036),g,.006)
kraft=lambda i:Image.fromarray((255*(np.asarray(i.convert('RGB')).astype('f4')/255)**1.45).astype('u1'))      # gegen das Ausbleichen heller Bildschirme
def webbild(n,z):
    im=kraft(Image.open(WEB+n));w=Image.new('RGB',(2560,1440),(16,20,26));q=im.resize((2560,round(2560*im.height/im.width)),Image.LANCZOS);w.paste(q.crop((0,0,2560,1440)) if q.height>1440 else q,(0,max(0,(1440-q.height)//2)));w.save(T+z);return T+z
WO=bild('web',.608,.342,webbild(C_['web'],W1.SZ+'_web.png'),g,(0,0,.0004),em=.95)
# ---- Tastatur, Maus
ta=link(D.objects.new('tast',None));ta.location=(-.27,-.20,.0032);ta.rotation_euler=(math.radians(2.5),0,math.radians(1.5));platte('tk',.365,.125,.0095,.010,AL,(0,0,.001),ta,.0018)
KA=fein(mat('kappe','#17191b',.46,spec=.4),2600,.10);rh=[[1]*14,[1.5]+[1]*12+[1.5],[1.75]+[1]*11+[2.25],[2.25]+[1]*10+[2.75],[1.25,1.25,1.25,6,1.25,1.25,1.25,1.5]]
for r_,ro in enumerate(rh):
    s=sum(ro);x=-.350/2;e=.350/s
    for k in ro:platte('k',k*e-.0030,.0190,.0046,.0026,KA,(x+k*e/2,.0465-r_*.0232,.0100),ta,.0012,3);x+=k*e
ma=link(D.objects.new('maus',None));ma.location=(.03,-.21,.0032);ma.rotation_euler=(0,0,math.radians(-8));bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1);o=bpy.context.object;o.parent=ma;o.scale=(.031,.056,.034);o.data.materials.append(SW)
for v in o.data.vertices:
    if v.co.z<0:v.co.z=0
    v.co.x*=1-.10*v.co.y
for p in o.data.polygons:p.use_smooth=True
rad=dreh('rad',[(0,-.0035),(.010,-.0035),(.0112,-.002),(.0112,.002),(.010,.0035),(0,.0035)],mat('gummi','#202225',.7),(0,.034,.0215),ma);rad.rotation_euler=(0,math.pi/2,0)
# ---- Handy im Staender
sr=WEB+C_['handy'];i=kraft(Image.open(sr));RV=i.height/i.width;m=Image.new('L',(i.width*2,i.height*2));ImageDraw.Draw(m).rounded_rectangle((0,0,i.width*2-1,i.height*2-1),int(i.width*.26),fill=255);i=i.convert('RGBA');i.putalpha(m.resize(i.size,Image.LANCZOS));i.save(T+W1.SZ+'_handy.png')
ha=link(D.objects.new('handy',None));ha.location=(.185,-.045,.012);ha.rotation_euler=(math.radians(66),0,math.radians(-6));PW,PQ=.0700,.0700*RV;TI=fein(mat('titan','#4b5156',.28,1.),1800,.04);GL=mat('glas','#020203',.06,coat=1)
platte('hr',PW+.0042,PQ+.0042,.0080,.0124,TI,(0,PQ/2,-.0040),ha,.0012);platte('hg',PW+.0026,PQ+.0026,.0004,.0116,GL,(0,PQ/2,.0040),ha,.0001);bild('hs',PW,PQ,T+W1.SZ+'_handy.png',ha,(0,PQ/2,.00455),em=.72,alpha=True)
platte('halter',.062,.060,.007,.008,AL,(.188,-.013,0),bev=.0015,rot=(0,0,math.radians(-6)));platte('hl',.05,.012,.012,.003,AL,(.185,-.049,.004),bev=.001,rot=(0,0,math.radians(-6)));platte('hs2',.045,.085,.004,.004,AL,(.190,.012,.005),bev=.001,rot=(math.radians(66),0,math.radians(-6)))
# ---- 3D-Projektor mit echter Miniatur (swisstopo)
PR=link(D.objects.new('projektor',None));PR.location=(.40,-.19,0);R=.150;HA,HB=.155,.105;BO=.013;AN=fein(mat('anthrazit','#121417',.30,.85),1700,.05);RI=mat('ring','#58dcef',.3,em=16)
platte('pk',.262,.162,.0150,.014,AN,(0,0,.001),PR,.0016);platte('lr',.2628,.1628,.0014,.0144,RI,(0,0,.0060),PR,.0003);platte('gl',.236,.136,.0006,.008,mat('gl','#030506',.05,coat=1),(0,0,.0158),PR,.0002);platte('sl',.214,.114,.0004,.006,RI,(0,0,.0162),PR,.0001);platte('gl2',.2115,.1115,.0005,.005,mat('gl3','#030506',.05,coat=1),(0,0,.0163),PR,.0001)
ORT='/home/claude/geo/'+dict(zuerich='zuerich',wind='windpark',see='lungern')[W1.SZ];ks=[tuple(map(int,os.path.basename(f)[4:-4].split('-'))) for f in glob.glob(ORT+'/dem_*.npy')];EC,NC,KM=W1.EC,W1.NC,W1.KM;e0=min(k[0] for k in ks);n1=max(k[1] for k in ks)+1;ne=max(k[0] for k in ks)-e0+1;nn=n1-min(k[1] for k in ks);G=np.zeros((nn*500,ne*500),'f4');OR=np.zeros((nn*500,ne*500,3),'u1')
for e,n in ks:
    h=np.load(f'{ORT}/dem_{e}-{n}.npy');s=f'{ORT}/dsm_{e}-{n}.npy'
    if os.path.exists(s):q=np.load(s)[::2,::2];h=np.where((q>h)&(q-h<60),q,h)
    a=(n1-1-n)*500;c=(e-e0)*500;G[a:a+500,c:c+500]=h;p=f'{ORT}/ortho_{e}-{n}.jpg'
    if os.path.exists(p):OR[a:a+500,c:c+500]=np.asarray(Image.open(p).resize((500,500),Image.LANCZOS))
gx=lambda e:(e-e0*1000)/2;gy=lambda n:(n1*1000-n)/2;ba=W1.BA;S_=R/KM;import cv2
WI=math.radians(25);UEB=dict(zuerich=2.4,wind=1.9,see=1.)[W1.SZ];UNT=.034-.021      # UEB: Ueberhoehung, solange die Kamera am Tisch ist
def mk(bx,by):return bx*math.cos(WI)+by*math.sin(WI),-bx*math.sin(WI)+by*math.cos(WI)      # Blockachsen (parallel zum Tisch) -> Karte
def probe(F,nx,ny,art):bx,by=np.meshgrid(np.linspace(-HA,HA,nx),np.linspace(HB,-HB,ny));mx,my=mk(bx,by);return mx,my,cv2.remap(F,gx(EC+mx/S_).astype('f4'),gy(NC+my/S_).astype('f4'),art)
Image.fromarray(probe(OR,3410,2310,cv2.INTER_CUBIC)[2]).save(T+W1.SZ+'_mini.png');nx,ny=1240,840;xx,yy,g_=probe(G,nx,ny,cv2.INTER_LINEAR);z1=np.clip(g_-ba,-80,2700)*S_;zz=z1+.034;zu=np.where(z1>0,z1*UEB,z1)+.034
ix=np.arange(nx*ny).reshape(ny,nx);q=np.stack([ix[:-1,:-1],ix[1:,:-1],ix[1:,1:],ix[:-1,1:]],-1).reshape(-1,4);v=np.stack([xx.ravel(),yy.ravel(),zz.ravel()],-1)
def formen(o,z):      # Formschluessel fuer die Ueberhoehung
    if UEB==1:return
    o.shape_key_add(name='B');k=o.shape_key_add(name='U');c=np.zeros(len(z)*3,'f4');o.data.vertices.foreach_get('co',c);c[2::3]=z;k.data.foreach_set('co',c);k.value=1;UK.append(k)
UK=[]
me=D.meshes.new('mini');me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel().astype('f4'));me.loops.add(q.size);me.loops.foreach_set('vertex_index',q.ravel().astype('i4'));me.polygons.add(len(q));me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype='i4'));me.update();uv=me.uv_layers.new();qr=q.ravel();uv.data.foreach_set('uv',np.stack([(qr%nx)/(nx-1),1-(qr//nx)/(ny-1)],-1).ravel().astype('f4'))
x=D.materials.new('mini');x.use_nodes=True;t=x.node_tree;b=t.nodes['Principled BSDF'];i=t.nodes.new('ShaderNodeTexImage');i.image=D.images.load(T+W1.SZ+'_mini.png');hs=t.nodes.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=1.18;hs.inputs['Hue'].default_value=.535 if W1.SZ=='zuerich' else .5;hs.inputs['Value'].default_value=1.12;t.links.new(i.outputs[0],hs.inputs['Color']);t.links.new(hs.outputs[0],b.inputs['Base Color']);t.links.new(hs.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.22;b.inputs['Roughness'].default_value=.75;me.materials.append(x);o=link(D.objects.new('mini',me),PR);o.location=(0,0,.012+W1.HUB);o.rotation_euler=(0,0,WI);MI=o;formen(o,zu.ravel())
# Schnittflaechen: Erdschichten, unten in Licht aufgeloest
um=np.concatenate([ix[-1,:-1],ix[::-1,-1][:-1],ix[0,::-1][:-1],ix[:-1,0]]);N_=len(um);oben=v[um];unt=oben.copy();unt[:,2]=UNT;vv=np.concatenate([oben,unt]);k2=(np.arange(N_)+1)%N_;fa=np.stack([np.arange(N_),N_+np.arange(N_),N_+k2,k2],-1);me=D.meshes.new('rand');me.from_pydata(vv.tolist(),[],fa.tolist());uv=me.uv_layers.new();l_=np.arange(N_)*(.52/N_);ti=(oben[:,2]-UNT);U_=np.concatenate([np.stack([l_,0*ti],-1),np.stack([l_,ti],-1)]);uv.data.foreach_set('uv',U_[fa.ravel()].ravel().astype('f4'))
x=D.materials.new('schnitt');x.use_nodes=True;t=x.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.88;N=t.nodes.new;L=t.links.new;uvn=N('ShaderNodeUVMap');sx=N('ShaderNodeSeparateXYZ');L(uvn.outputs[0],sx.inputs[0]);b.inputs['Base Color'].default_value=(*H('#23292e'),1);b.inputs['Roughness'].default_value=.38;b.inputs['Metallic'].default_value=.35
def re_(op,q_,w_=None,u_=None):
    m=N('ShaderNodeMath');m.operation=op;L(q_,m.inputs[0])
    for j,c_ in((1,w_),(2,u_)):
        if c_ is not None:(L(c_,m.inputs[j]) if hasattr(c_,'node') else setattr(m.inputs[j],'default_value',c_))
    return m.outputs[0]
ab=.0042 if W1.SZ!='see' else .0075;li=re_('LESS_THAN',re_('PINGPONG',sx.outputs[1],ab/2),.00016);ka=re_('LESS_THAN',sx.outputs[1],.0005);b.inputs['Emission Color'].default_value=(*H('#58dcef'),1);L(re_('ADD',re_('MULTIPLY',li,.55),re_('MULTIPLY',ka,1.6)),b.inputs['Emission Strength'])
tc=N('ShaderNodeTexCoord');so=N('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],so.inputs[0]);hz=N('ShaderNodeMapRange');hz.inputs[1].default_value=UNT;hz.inputs[2].default_value=UNT+.0085;hz.interpolation_type='SMOOTHSTEP';L(so.outputs[2],hz.inputs[0]);em=N('ShaderNodeEmission');em.inputs[0].default_value=(*H('#58dcef'),1);em.inputs[1].default_value=2.2;tr=N('ShaderNodeBsdfTransparent');m1=N('ShaderNodeMixShader');m1.inputs[0].default_value=.30;L(tr.outputs[0],m1.inputs[1]);L(em.outputs[0],m1.inputs[2]);m2=N('ShaderNodeMixShader');L(hz.outputs[0],m2.inputs[0]);L(m1.outputs[0],m2.inputs[1]);L(b.outputs[0],m2.inputs[2]);L(m2.outputs[0],[q_ for q_ in t.nodes if q_.type=='OUTPUT_MATERIAL'][0].inputs[0]);me.materials.append(x);o=link(D.objects.new('rand',me),MI);formen(o,np.concatenate([zu.ravel()[um],unt[:,2]]))
# Lichtschleier vom Sockel zum Block
zb=.012+W1.HUB+UNT+.004;zs=.0168;lo=[(-.106,-.056),(.106,-.056),(.106,.056),(-.106,.056)];up=[(-HA,-HB),(HA,-HB),(HA,HB),(-HA,HB)];me=D.meshes.new('licht');me.from_pydata([(*p_,zs) for p_ in lo]+[(*p_,zb) for p_ in up],[],[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]);x=D.materials.new('licht');x.use_nodes=True;t=x.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new;tc=N('ShaderNodeTexCoord');so=N('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],so.inputs[0]);hz=N('ShaderNodeMapRange');hz.inputs[1].default_value=zs;hz.inputs[2].default_value=zb;hz.inputs[3].default_value=.34;hz.inputs[4].default_value=.05;L(so.outputs[2],hz.inputs[0]);em=N('ShaderNodeEmission');em.inputs[0].default_value=(*H('#58dcef'),1);em.inputs[1].default_value=1.5;m1=N('ShaderNodeMixShader');L(hz.outputs[0],m1.inputs[0]);L(N('ShaderNodeBsdfTransparent').outputs[0],m1.inputs[1]);L(em.outputs[0],m1.inputs[2]);L(m1.outputs[0],N('ShaderNodeOutputMaterial').inputs[0]);me.materials.append(x);link(D.objects.new('licht',me),PR)
# Sperrzone nach der Karte
from pyproj import Transformer
me_,mn_=Transformer.from_crs(4326,2056,always_xy=True).transform(8.55337,47.46339);px=[(655,222),(672,218),(700,262),(745,300),(800,360),(840,410),(880,440),(870,465),(830,470),(840,500),(855,515),(850,545),(800,565),(770,560),(735,500),(715,450),(640,430),(645,405),(715,410),(700,385),(680,330),(643,270)]
po=[((me_+(a_-763)*1000/58-EC)*S_,(mn_-(b_-387)*1000/58-NC)*S_) for a_,b_ in px];po=po if W1.SZ=='zuerich' else [(9+i*.001,9+(i%2)*.001) for i in range(4)];k=len(po);zo=[(a_,b_,.0335) for a_,b_ in po]+[(a_,b_,.0476) for a_,b_ in po];x=D.materials.new('zone');x.use_nodes=True;t=x.node_tree;t.nodes.clear();ou=t.nodes.new('ShaderNodeOutputMaterial');mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.085;e_=t.nodes.new('ShaderNodeEmission');e_.inputs[0].default_value=(1,.004,.004,1);e_.inputs[1].default_value=1.;tz=t.nodes.new('ShaderNodeTexCoord');sz_=t.nodes.new('ShaderNodeSeparateXYZ');mz=t.nodes.new('ShaderNodeMapRange');mz.inputs[1].default_value=.0335;mz.inputs[2].default_value=.0476;mz.inputs[3].default_value=.62;mz.inputs[4].default_value=.10;t.links.new(tz.outputs['Object'],sz_.inputs[0]);t.links.new(sz_.outputs[2],mz.inputs[0]);t.links.new(mz.outputs[0],mx.inputs[0]);t.links.new(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]);t.links.new(e_.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],ou.inputs[0]);me=D.meshes.new('zone');me.from_pydata(zo,[],[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]);me.materials.append(x);link(D.objects.new('zone',me),MI)
if W1.SZ=='wind':
    import wka;WM=mat('wka','#e9ecee',.45,em=.5);gh=lambda a,b:(float(G[int(gy(b+NC)),int(gx(a+EC))]) if (lambda r_:abs(r_[0])<HA*.97 and abs(r_[1])<HB*.96)(((a*math.cos(WI)-b*math.sin(WI))*S_,(a*math.sin(WI)+b*math.cos(WI))*S_)) else None);WN=wka.bauen(W1,gh,S_,lambda p:Vector((p.x*S_,p.y*S_,(p.z-ba)*S_+.034)),MI,WM,None)
cu=D.curves.new('zk','CURVE');cu.dimensions='3D';cu.bevel_depth=.00042;sp=cu.splines.new('POLY');sp.points.add(k-1);[setattr(sp.points[i],'co',(*zo[k+i],1)) for i in range(k)];sp.use_cyclic_u=True;cu.materials.append(mat('zk','#ff0808',.4,em=.8));link(D.objects.new('zk',cu),MI)
WZ=[(n.parent,n.parent.location.z) for n,_ in WN] if W1.SZ=='wind' else []
# Drohne in klein
v0=set(D.objects);bpy.ops.import_scene.gltf(filepath='/home/claude/hoverpoint-social/werkstatt/kino3d/drohne-modell/hoverpoint-drohne.glb');neu=[o for o in D.objects if o not in v0];bpy.context.view_layer.update();pt=[o.matrix_world@Vector(c) for o in neu if o.type=='MESH' for c in o.bound_box];gr=max(max(p[i] for p in pt)-min(p[i] for p in pt) for i in range(2));g=link(D.objects.new('drohne',None))
for o in neu:
    if o.parent is None:o.parent=g
g.scale=((.040 if W1.SZ=='zuerich' else .062)/gr,)*3;MD=g;g.location=(.300,-.270,.078+W1.HUB+dict(zuerich=0,wind=.03,see=.085)[W1.SZ]);g.rotation_euler=(math.radians(-6),0,math.radians(-52))
# ---- Beiwerk
g=hole('desk_lamp_arm_01');g.location=(-.80,.22,0);g.rotation_euler=(0,0,math.radians(-140))
g=hole('potted_plant_04');g.location=(.56,.27,0);g.scale=(1.1,)*3
g=hole('binder_notebook',['binder_notebook_closed']);g.location=(-.80,-.20,0);g.rotation_euler=(0,0,math.radians(14))
g=hole('Camera_01');g.location=(-.62,.05,0);g.rotation_euler=(0,0,math.radians(-28))
# ---- Licht
def fl(n,loc,ziel,w,h,e,c):l=D.lights.new(n,'AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=e;l.color=H(c);o=link(D.objects.new(n,l));o.location=loc;o.rotation_euler=(Vector(ziel)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return l
fl('warm',(-.74,.02,.52),(-.50,-.10,0),.10,.10,5.5,'#ffbe7a');fl('fenster',(2.4,-.6,1.5),(0,0,.1),1.3,1.5,26,'#8fb4ff');fl('kante',(-1.6,1.0,1.4),(0,0,.2),.8,.5,12,'#ffb07a');fl('spot',(.40,-.35,1.0),(.40,-.19,0),.18,.18,2.6,'#fff0dc');fl('oben',(.3,-1.6,1.9),(0,0,0),1.6,.8,6,'#d8e2f0')
wo=D.worlds.new('w');sc.world=wo;wo.use_nodes=True;t=wo.node_tree;e_=t.nodes.new('ShaderNodeTexEnvironment');e_.image=D.images.load(PH+'dresden_station_night/dresden_station_night.hdr');t.links.new(e_.outputs[0],t.nodes['Background'].inputs[0]);t.nodes['Background'].inputs[1].default_value=.10
cam=D.cameras.new('c');CO=link(D.objects.new('c',cam));sc.camera=CO;CO.location=P;CO.rotation_euler=(Z-P).to_track_quat('-Z','Y').to_euler();cam.lens=FL;cam.clip_start=.005;cam.dof.use_dof=True;cam.dof.focus_distance=(FO-P).length;cam.dof.aperture_fstop=float(os.environ.get('BL','2.8'));cam.dof.aperture_blades=8
r=sc.render;r.engine='CYCLES';import karte,shutil;karte.an(sc);c=sc.cycles;c.samples=SPP;c.use_denoising=True;c.max_bounces=6;c.sample_clamp_indirect=6;r.resolution_x=BR;r.resolution_y=round(BR/2.39/2)*2;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=float(os.environ.get('EX','.6'));r.image_settings.file_format='PNG'
if not os.environ.get('SZ1'):
    r.filepath=AUS;t0=time.time();bpy.ops.render.render(write_still=True);print('BILD',round(time.time()-t0,1));sys.exit()
# ---- Szene 1 als Film: AUS = Ordner, SZ1 = Bilder "0:240", FPS
import weg1 as W1
FPS=float(os.environ.get('FPS','12'));os.makedirs(AUS,exist_ok=True)
from PIL import ImageFilter
def karte(n,file,par,b):
    i=Image.open(file).convert('RGB');m=Image.new('L',i.size);ImageDraw.Draw(m).rounded_rectangle((0,0,i.width-1,i.height-1),i.width//28,fill=255);w,h=i.size;p=w//14;g=Image.new('RGBA',(w+2*p,h+2*p),(0,0,0,0));sm=Image.new('L',g.size);sm.paste(m.point(lambda v:v*150//255),(p,p+p//4));g.putalpha(sm.filter(ImageFilter.GaussianBlur(p/3)));i=kraft(i).convert('RGBA');i.putalpha(m);g.alpha_composite(i,(p,p));g.save(T+n+'.png');q=b*g.width/w;o=bild(n,q,q*g.height/g.width,T+n+'.png',par,(0,0,0),em=.72,alpha=True);return o
K1=karte('k1',WEB+W1.SZ+'_k1.jpg',D.objects['schirm'],C_['b'][0]);K2=karte('k2',WEB+W1.SZ+'_k2.jpg',ha,C_['b'][1])
# Handy bewegt sich: wind = im Wetter-Check nach unten wischen, see = Blatt hochziehen. Zweites Bild ab Zeile S, dort Zeile y+k
WISCH=None
if W1.SZ!='zuerich':
    A_=kraft(Image.open(WEB+W1.SZ+'_handy.png'));B_=kraft(Image.open(WEB+W1.SZ+'_handy2.png'));HP=A_.height
    if W1.SZ=='wind':KO=275;Z_=Image.new('RGB',(A_.width,2*(HP-KO)));Z_.paste(A_.crop((0,KO,A_.width,HP)),(0,0));Z_.paste(B_.crop((0,KO,A_.width,HP)),(0,HP-KO))
    else:Z_=B_
    Z_.save(T+W1.SZ+'_wisch.png');t=D.materials['hs'].node_tree;N=t.nodes.new;L=t.links.new;b=t.nodes['Principled BSDF'];i1=[n for n in t.nodes if n.type=='TEX_IMAGE'][0]
    def ma(op,*v):
        m=N('ShaderNodeMath');m.operation=op
        for j,x_ in enumerate(v):(L(x_,m.inputs[j]) if hasattr(x_,'node') else setattr(m.inputs[j],'default_value',x_))
        return m
    uv=N('ShaderNodeUVMap');sp=N('ShaderNodeSeparateXYZ');L(uv.outputs[0],sp.inputs[0]);y_=ma('MULTIPLY',ma('SUBTRACT',1.,sp.outputs[1]).outputs[0],float(HP));VS=N('ShaderNodeValue');VK=N('ShaderNodeValue');v2=ma('SUBTRACT',1.,ma('DIVIDE',ma('ADD',y_.outputs[0],VK.outputs[0]).outputs[0],float(Z_.height)).outputs[0]);co=N('ShaderNodeCombineXYZ');L(sp.outputs[0],co.inputs[0]);L(v2.outputs[0],co.inputs[1]);i2=N('ShaderNodeTexImage');i2.image=D.images.load(T+W1.SZ+'_wisch.png');L(co.outputs[0],i2.inputs[0]);mi_=N('ShaderNodeMix');mi_.data_type='RGBA';L(ma('GREATER_THAN',y_.outputs[0],VS.outputs[0]).outputs[0],mi_.inputs[0]);L(i1.outputs[0],mi_.inputs[6]);L(i2.outputs[0],mi_.inputs[7]);L(mi_.outputs[2],b.inputs['Emission Color'])
    def WISCH(t):
        e=W1.ss(16.9+W1.DX,18.0+W1.DX,t)
        if W1.SZ=='wind':VS.outputs[0].default_value=KO;VK.outputs[0].default_value=-KO+e*(HP-KO)
        else:S__=1417+(478-1417)*e;VS.outputs[0].default_value=S__ if e>0 else 9999;VK.outputs[0].default_value=478-S__
ALT=[]
if C_['vor']:       # am Anfang noch die Bilder der vorigen Szene
    V_=dict(zuerich=('zuerich_web.jpg','zuerich_handy.png'),wind=('wind_web.jpg','wind_handy2.png'))[C_['vor']];ALT.append(bild('web0',.608,.342,webbild(V_[0],'alt_web.png'),D.objects['schirm'],(0,0,.0007),em=.95));i=kraft(Image.open(WEB+V_[1])).convert('RGBA');m=Image.new('L',i.size);ImageDraw.Draw(m).rounded_rectangle((0,0,i.width-1,i.height-1),int(i.width*.13),fill=255);i.putalpha(m);i.save(T+'alt_handy.png');ALT.append(bild('hs0',PW,PQ,T+'alt_handy.png',ha,(0,PQ/2,.0049),em=.72,alpha=True))
ss=W1.ss;feder=lambda t:0 if t<=0 else 1-math.exp(-6*t)*(math.cos(8*t)+.75*math.sin(8*t))
RL=RI.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];ZM=[q for q in D.materials['zone'].node_tree.nodes if q.type=='EMISSION'][0].inputs[1];r.use_motion_blur=True;r.motion_blur_shutter=.5;r.use_persistent_data=True;be=[CO,MD,K1,K2]
DX=W1.DX
def pose(t):
    c,z,d=W1.lage(t);p,q=W1.tisch(c),W1.tisch(z);CO.location=p;CO.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler();MD.location=(.300+.004*math.sin(t*1.1),-.270+.004*math.sin(t*.8+1),.078+W1.HUB+dict(zuerich=0,wind=.03,see=.085)[W1.SZ]+.002*math.sin(t*1.9))
    u=feder(t-13.4-DX)*(1-ss(15.5+DX,15.9+DX,t));K1.scale=(max(.001,u),)*3;xy=C_['xy'];K1.location=(-.19+xy[0]*u,.09-xy[1]*u,.004+.075*u);v=feder(t-18.3-DX);K2.scale=(max(.001,v),)*3;K2.location=(0-.038*v,.078+.004*v,.006+.040*v)
    return (q-p).length,d
Q_=os.environ['SZ1']
MON=int(os.environ.get('MON','0'))      # Flug rueckwaerts aus den Pixeln des Monitors: MON Bilder, danach geht es mit Bild MONZ weiter
if MON:
    cam.clip_start=.0004;bpy.context.view_layer.update();SM=D.objects['schirm'].matrix_world.copy();PU=dict(zuerich=(.045,-.01),wind=(-.083,.1057),see=(.1837,-.045))[W1.SZ];PM=SM@Vector((*PU,.0005));NM=(SM.to_3x3()@Vector((0,0,1))).normalized();TE=int(os.environ.get('MONZ','451'))/FPS
    t_=D.materials['web'].node_tree;N=t_.nodes.new;L=t_.links.new;im_=[n for n in t_.nodes if n.type=='TEX_IMAGE'][0];uv_=N('ShaderNodeUVMap');sp_=N('ShaderNodeSeparateXYZ');L(uv_.outputs[0],sp_.inputs[0])
    def mt(op,*v):
        q=N('ShaderNodeMath');q.operation=op
        for j,a_ in enumerate(v):(L(a_,q.inputs[j]) if hasattr(a_,'node') else setattr(q.inputs[j],'default_value',a_))
        return q.outputs[0]
    fx=mt('FRACT',mt('MULTIPLY',sp_.outputs[0],2560.));fy=mt('FRACT',mt('MULTIPLY',sp_.outputs[1],1440.));cc_=N('ShaderNodeCombineColor')
    for c_ in range(3):
        q=mt('ABSOLUTE',mt('SUBTRACT',fx,(c_+.5)/3));mr_=N('ShaderNodeMapRange');mr_.interpolation_type='SMOOTHSTEP';mr_.inputs[1].default_value=.155;mr_.inputs[2].default_value=.095;L(q,mr_.inputs[0]);L(mr_.outputs[0],cc_.inputs[c_])
    q=mt('ABSOLUTE',mt('SUBTRACT',fy,.5));mr_=N('ShaderNodeMapRange');mr_.interpolation_type='SMOOTHSTEP';mr_.inputs[1].default_value=.46;mr_.inputs[2].default_value=.38;L(q,mr_.inputs[0]);PV=N('ShaderNodeValue');mi_=N('ShaderNodeMix');mi_.data_type='RGBA';L(PV.outputs[0],mi_.inputs[0]);mi_.inputs[6].default_value=(.285,.285,.285,1);vm=N('ShaderNodeVectorMath');vm.operation='SCALE';L(cc_.outputs[0],vm.inputs[0]);L(mr_.outputs[0],vm.inputs['Scale']);L(vm.outputs[0],mi_.inputs[7]);v2_=N('ShaderNodeVectorMath');v2_.operation='MULTIPLY';L(im_.outputs[0],v2_.inputs[0]);L(mi_.outputs[2],v2_.inputs[1]);v3_=N('ShaderNodeVectorMath');v3_.operation='SCALE';v3_.inputs['Scale'].default_value=1/.285;L(v2_.outputs[0],v3_.inputs[0]);L(v3_.outputs[0],t_.nodes['Principled BSDF'].inputs['Emission Color'])
    def mpose(j):
        u=min(1.,max(0.,j/MON));e=1-(1-u)**2.1;t=TE-(MON-j)/FPS;c,z,_=W1.lage(max(W1.T_ZUR,t));p,q=W1.tisch(c),W1.tisch(z);V=p-PM;d=math.exp(math.log(.0032)*(1-e)+math.log(V.length)*e);r_=NM.lerp(V.normalized(),W1.ss(.35,1.,e)).normalized();o=PM+r_*d;f=(-NM).lerp((q-p).normalized(),W1.ss(.45,1.,e)).normalized();CO.location=o;CO.rotation_euler=f.to_track_quat('-Z','Y').to_euler();return d
    pose0=pose
    MODUS=os.environ.get('MODUS','mon')
    if MODUS!='mon':
        if MODUS=='blatt':
            W1.rad_waehlen([(W1.welt(MI.matrix_world@n.parent.location)+Vector((0,0,95))+Matrix.Rotation(n.parent.rotation_euler[2],3,'Z')@Vector((0,5.4,0)),n.parent.rotation_euler[2],p) for n,p in WN]);T0_=W1.T_RAUS+W1.BL_AN;JW=round(W1.BL_WI*FPS)
            def start(j):c,z,up,_=W1.blatt(T0_+j/FPS);return W1.tisch(c),(W1.tisch(z)-W1.tisch(c)).normalized()
            PM=W1.tisch(W1.RAD['o']-Vector((0,0,W1.BR_)))
        else:
            JW=0;PM=W1.tisch(Vector((-60,-250,688.4)));r0=Vector((.10,-.62,.62)).normalized();start=lambda j:(PM+r0*.0105,(PM+Vector((-.03,.10,.018))-(PM+r0*.0105)).normalized())
            me=D.meshes.new('ww');P4=[W1.tisch(Vector((x_,y_,688.9))) for x_,y_ in((-800,-1800),(1340,-1800),(1340,1690),(-800,1690))];me.from_pydata(P4,[],[(0,1,2,3)]);x=D.materials.new('ww');x.use_nodes=True;t=x.node_tree;N=t.nodes.new;L=t.links.new;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.006,.20,.23,1);b.inputs['Roughness'].default_value=.05;b.inputs['IOR'].default_value=1.33;b.inputs['Emission Color'].default_value=(.01,.30,.34,1);b.inputs['Emission Strength'].default_value=.35;g_=N('ShaderNodeNewGeometry');vs=N('ShaderNodeVectorMath');vs.operation='DISTANCE';vs.inputs[1].default_value=PM;L(g_.outputs['Position'],vs.inputs[0]);RT=N('ShaderNodeValue')
            def mt(op,*v):
                q=N('ShaderNodeMath');q.operation=op
                for j_,a_ in enumerate(v):(L(a_,q.inputs[j_]) if hasattr(a_,'node') else setattr(q.inputs[j_],'default_value',a_))
                return q.outputs[0]
            r_=vs.outputs['Value'];wv=mt('MULTIPLY',mt('SINE',mt('SUBTRACT',mt('MULTIPLY',r_,3100.),mt('MULTIPLY',RT.outputs[0],26.))),mt('MULTIPLY',mt('EXPONENT',mt('MULTIPLY',r_,-130.)),mt('LESS_THAN',r_,mt('MULTIPLY',RT.outputs[0],.034))));nz=N('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=900.;nz.inputs['Detail'].default_value=4;L(g_.outputs['Position'],nz.inputs['Vector']);bu=N('ShaderNodeBump');bu.inputs['Strength'].default_value=.55;bu.inputs['Distance'].default_value=.00022;L(mt('ADD',mt('MULTIPLY',wv,1.1),nz.outputs[0]),bu.inputs['Height']);L(bu.outputs[0],b.inputs['Normal']);me.materials.append(x);link(D.objects.new('ww',me))
            TR_=[];rg=np.random.default_rng(8);wm=mat('tropf','#dff6fa',.02,spec=.6);wm.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.9
            for i_ in range(46):bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=1);o=bpy.context.object;[setattr(p_,'use_smooth',True) for p_ in o.data.polygons];o.data.materials.append(wm);a_=rg.uniform(0,6.28);TR_.append((o,a_,rg.uniform(.006,.030),rg.uniform(.05,.145),rg.uniform(.00018,.00062)))
        def mpose(j):
            k=max(0,j-JW);u=min(1.,k/(MON-JW));e=1-(1-u)**2.3;t=TE-(MON-j)/FPS;c,z,_=W1.lage(max(W1.T_ZUR,t));p,q=W1.tisch(c),W1.tisch(z);p0,f0=start(min(j,JW));V=p-PM;d0=(p0-PM).length;d=math.exp(math.log(d0)*(1-e)+math.log(V.length)*e);o=PM+(p0-PM).normalized().lerp(V.normalized(),W1.ss(.10,1.,e)).normalized()*d;f=f0.lerp((PM-o).normalized(),.85*W1.ss(0,.45,e)*(1-W1.ss(.5,1,e))).normalized().lerp((q-p).normalized(),W1.ss(.45,1.,e)).normalized();CO.location=o;CO.rotation_euler=f.to_track_quat('-Z','Y').to_euler();return d
for f in (range(*map(int,Q_.split(':'))) if ':' in Q_ else map(int,Q_.split(','))):
    if MON:
        zi=f'{AUS}/{f:04d}.png';t=TE;sc.cycles.seed=f
        if os.path.exists(zi):continue
        for o in be:o.animation_data_clear()
        for k in(-1,1,0):
            pose0(TE);d=mpose(f+k)
            for o in be:
                for p in('location','rotation_euler','scale'):o.keyframe_insert(p,frame=10+k)
        K1.hide_render=K2.hide_render=True;MD.hide_render=False;[setattr(o,'hide_render',False) for o in MD.children_recursive]
        if W1.SZ!='zuerich':
            MI.scale=(1,1,1)
            for o in ALT:o.hide_render=True
        for k_ in UK:k_.value=W1.ss(11.7+DX,12.5+DX,t)
        for n_,z_ in WZ:n_.location.z=z_+max(0,z_-.034)*(UEB-1)
        if W1.SZ=='wind':wka.drehen(WN,t);[setattr(n.parent,'scale',(5.5,)*3) for n,_ in WN]
        if WISCH:WISCH(t)
        if MODUS=='blatt':
            e=W1.ss(.35,1.,max(0,f-JW)/(MON-JW));cam.clip_start=.00002
            for k_ in UK:k_.value=e
            for n_,z_ in WZ:n_.location.z=z_+max(0,z_-.034)*(UEB-1)*e
            for q in(-1,1,0):
                t_=T0_+(f+q)/FPS;wka.drehen(WN,W1.radzeit(t_)*(1-e)+(TE-(MON-f-q)/FPS)*e);[n.keyframe_insert('rotation_euler',frame=10+q) for n,_ in WN]
            [setattr(n.parent,'scale',(1+4.5*e,)*3) for n,_ in WN]
        if MODUS=='see':
            cam.clip_start=.0005;RT.outputs[0].default_value=f/FPS+.12
            for o,a_,r_s,v_,g_r in TR_:
                for q in(-1,1,0):
                    u=max(0,(f+q)/FPS);o.location=PM+Vector((math.cos(a_)*r_s*(.25+2.2*u),math.sin(a_)*r_s*(.25+2.2*u),.001+v_*u-.5*.42*u*u));o.scale=(g_r,g_r,g_r*1.2);o.keyframe_insert('location',frame=10+q)
                o.hide_render=o.location.z<PM.z
        PV.outputs[0].default_value=1-W1.ss(.008,.035,d)*(MODUS=='mon');cam.lens=25;cam.dof.use_dof=d>.25 or MODUS=='see';cam.dof.focus_distance=d;cam.dof.aperture_fstop=2.8 if d>.25 else 2.8+14*(1-d/.25);RL.default_value=16;ZM.default_value=.55;sc.frame_set(10);r.filepath=f'/tmp/mon_{W1.SZ}_{os.getpid()}.png';t0=time.time();bpy.ops.render.render(write_still=True);shutil.copyfile(r.filepath,zi+'.t');os.replace(zi+'.t',zi);print('BILD',f,round(time.time()-t0,1),flush=True);continue
    t=f/FPS;zi=f'{AUS}/{f:04d}.png';sc.cycles.seed=f
    if W1.anteil(t)>=1 or os.path.exists(zi):continue
    for o in be:o.animation_data_clear()
    for k in(-1,1,0):
        fo,d=pose(t+k/FPS)
        for o in be:
            for p in('location','rotation_euler','scale'):o.keyframe_insert(p,frame=10+k)
    if W1.SZ!='zuerich':
        u_=max(.0001,feder(t-.9)) if t<3 else 1.;MI.scale=(1,1,u_);MI.hide_render=t<.9
        for o in MI.children_recursive:o.hide_render=t<1.3
        for o in ALT:o.hide_render=t>4
    uw=(1-W1.ss(2.9,3.55,t) if t<9 else W1.ss(11.7+DX,12.5+DX,t))
    for k_ in UK:k_.value=uw
    for n_,z_ in WZ:n_.location.z=z_+max(0,z_-.034)*(UEB-1)*uw
    if W1.SZ=='wind':wka.drehen(WN,t);[setattr(n.parent,'scale',(5.5-4.5*W1.ss(2.9,3.55,t) if t<9 else 1+4.5*W1.ss(11.7+DX,12.5+DX,t),)*3) for n,_ in WN]
    MD.hide_render=False;[setattr(o,'hide_render',W1.lage(t)[2]<9000) for o in MD.children_recursive];K1.hide_render=t<13.4+DX or t>15.9+DX;K2.hide_render=t<18.3+DX
    if WISCH:WISCH(t)
    fz=(Vector((.36,-.24,.07))-CO.location).length if t<3.2 else fo if t>12.4+DX else 9.;cam.dof.use_dof=t<3.2 or t>12.4+DX;cam.dof.focus_distance=fz;cam.lens=25
    RL.default_value=16+70*math.exp(-max(0,t-2.75)*3.2)*(t>2.75)+(45*math.exp(-abs(t-1.)*4) if W1.SZ!='zuerich' else 0);ZM.default_value=.55*(1+.8*math.exp(-max(0,t-2.75)*3)*(t>2.75));sc.frame_set(10);r.filepath=f'/tmp/{W1.SZ}_{os.getpid()}.png';t0=time.time();bpy.ops.render.render(write_still=True);shutil.copyfile(r.filepath,zi+'.t');os.replace(zi+'.t',zi);print('BILD',f,round(time.time()-t0,1),flush=True)
