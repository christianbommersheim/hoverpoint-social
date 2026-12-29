import bpy,sys,math,random
from mathutils import Vector
era=sys.argv[1];pc=int(sys.argv[2]);sm=int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection;R=S.render
P=lambda px,py,y=0:((px-540)/100,y,(960-py)/100)
def mat(n,c=(.5,.5,.5),r=.4,m=0,img=None,sc=1,em=None,es=0,coat=0,proj='gen'):
    M=bpy.data.materials.new(n);M.use_nodes=True;t=M.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;b.inputs['Coat Weight'].default_value=coat
    if em:b.inputs['Emission Color'].default_value=(*em,1);b.inputs['Emission Strength'].default_value=es
    if img:
        i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f'/home/claude/w/{img}');co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');s=sc if isinstance(sc,tuple) else (sc,sc,sc);mp.inputs['Scale'].default_value=s;mp.inputs['Rotation'].default_value=(math.pi/2,0,0) if proj=='obj' else (0,0,0);t.links.new(co.outputs['Object' if proj=='obj' else 'UV'],mp.inputs[0]);t.links.new(mp.outputs[0],i.inputs[0]);t.links.new(i.outputs[0],b.inputs['Base Color'])
        if img.endswith('logo1.png') or img.endswith('logo0.png'):t.links.new(i.outputs[1],b.inputs['Alpha'])
    return M
def link(o,m):
    o.data.materials.append(m);
    if o.name not in C.objects:C.objects.link(o)
    return o
def box(x0,x1,z0,z1,y0,y1,m,bev=.06):  # Pixelmaße
    a=P(x0,z1);b=P(x1,z0);bpy.ops.mesh.primitive_cube_add(size=1,location=((a[0]+b[0])/2,(y0+y1)/2,(a[2]+b[2])/2));o=bpy.context.object;o.scale=(b[0]-a[0],abs(y1-y0),b[2]-a[2]);bpy.ops.object.transform_apply(location=False,scale=True);
    if bev:
        q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=4
    o.data.materials.append(m);return o
def rrect(w,h,r,n=14):
    p=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):a=math.radians(a0+90*i/n);p.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return p
def rahmen(cx,cy,w,h,r,hole,y,ext,bev,m):  # alles in Pixeln; hole=(cx,cy,w,h,r)
    c=bpy.data.curves.new('r','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=5
    for (x,yy,ww,hh,rr) in[(cx,cy,w,h,r)]+([hole] if hole else []):
        s=c.splines.new('POLY');pts=rrect(ww/100,hh/100,rr/100);s.points.add(len(pts)-1)
        for i,q in enumerate(pts):s.points[i].co=(q[0]+(x-cx)/100,q[1]-(yy-cy)/100,0,1)
        s.use_cyclic_u=True
    o=bpy.data.objects.new('r',c);o.location=P(cx,cy,y);o.rotation_euler=(math.pi/2,0,0);return link(o,m)
def cyl(px,py,r,y0,y1,m,bev=.03,v=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r/100,depth=abs(y1-y0),vertices=v,location=P(px,py,(y0+y1)/2),rotation=(math.pi/2,0,0));o=bpy.context.object;bpy.ops.object.shade_smooth()
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=3;q.limit_method='ANGLE'
    o.data.materials.append(m);return o
def kug(px,py,y,r,m):bpy.ops.mesh.primitive_uv_sphere_add(radius=r/100,location=P(px,py,y),segments=40,ring_count=24);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(m);return o
def stab(a,b,r,m):
    a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m);return o
def txt(s,px,py,sz,y,m,f,al='CENTER',ext=.012):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=bpy.data.fonts.load(f'/home/claude/w/tv/{f}.ttf');c.size=sz/100;c.align_x=al;c.align_y='CENTER';c.extrude=ext;o=bpy.data.objects.new('t',c);o.location=P(px,py,y);o.rotation_euler=(math.pi/2,0,0);return link(o,m)
def bild(img,px,py,w,h,y):
    bpy.ops.mesh.primitive_plane_add(size=1,location=P(px,py,y),rotation=(math.pi/2,0,0));o=bpy.context.object;o.scale=(w/100,h/100,1);o.data.materials.append(mat('i',r=.5,img=img));return o
def flaeche(z0,z1,y,m):  # Wand
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,y,(960-(z0+z1)/2)/100),rotation=(math.pi/2,0,0));o=bpy.context.object;o.scale=(16,(z1-z0)/100,1);o.data.materials.append(m);return o
def licht(px,py,y,sz,e,c,ziel=(540,800,0)):
    l=bpy.data.lights.new('l','AREA');l.size=sz;l.energy=e*3.9;l.color=c;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=P(px,py,y);d=Vector(P(*ziel))-o.location;o.rotation_euler=d.to_track_quat('-Z','Y').to_euler();return o
chrom=mat('chrom',(.8,.8,.82),.16,1);schw=mat('schw',(.012,.012,.014),.32);gold=mat('gold',(.83,.58,.24),.2,1);glas=mat('glas',(.006,.007,.008),.06,coat=1)
SCR=(540,802,920,1175,70)
# Bildröhre: leicht gewölbte Glasscheibe
bpy.ops.mesh.primitive_uv_sphere_add(radius=30,location=(0,30.02,(960-802)/100),segments=512,ring_count=256);kg=bpy.context.object;bpy.ops.object.shade_smooth();kg.data.materials.append(glas)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.object.mode_set(mode='OBJECT')
import bmesh
bm=bmesh.new();bm.from_mesh(kg.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y>0 or abs(v.co.x)>4.95 or abs(v.co.z)>6.3],context='VERTS');bm.to_mesh(kg.data);bm.free()
warm=(1,.72,.42)
if era=='80':
    wd=mat('wd',r=.38,img='tv/holz80.png',sc=(.09,.22,.1),proj='obj',coat=.25);an=mat('an',(.022,.022,.025),.42);sil=mat('sil',(.42,.42,.44),.35,.85)
    flaeche(-200,2100,7,mat('w',r=.9,img='tv/tap80.png',sc=(5,5.4,1)))
    rahmen(540,880,1052,1470,34,(540,880,1000,1418,20),-.1,1.6,.05,wd)                       # Holzkorpus
    rahmen(540,880,1004,1422,22,(SCR[0],SCR[1],952,1207,88),-.05,.35,.06,an)
    rahmen(SCR[0],SCR[1],962,1217,92,SCR,-.12,.14,.07,schw)
    box(60,1020,1420,1424,-.52,-.4,sil,.01)
    lam=mat('lam',(.008,.008,.009),.5)
    txt('HOVERPOINT',118,1457,31,-.49,mat('ws',(.9,.9,.9),.3,em=(1,1,1),es=.25),'mich','LEFT');bild('img/logo1.png',86,1457,46,38,-.5);box(66,560,1486,1574,-.44,-.3,lam,.02);[box(78+i*24,90+i*24,1494,1566,-.52,-.4,an,.02) for i in range(20)]   # Lautsprecher
    box(596,1012,1440,1572,-.45,-.3,sil,.03)
    box(612,716,1454,1530,-.49,-.4,schw,.02);led=mat('led',(.1,0,0),.5,em=(1,.03,.01),es=9);txt('3',664,1492,74,-.5,led,'vt')
    kn=mat('kn',(.03,.03,.033),.35)
    for i in range(6):box(736+i*44,772+i*44,1456,1486,-.55,-.4,kn if i!=2 else mat('ro',(.55,.03,.02),.35),.03);txt(str(i+1),754+i*44,1501,15,-.455,schw,'inter')
    for i in range(3):box(740,996,1518+i*18,1522+i*18,-.46,-.4,schw,.005);box(790+[90,30,130][i],814+[90,30,130][i],1511+i*18,1529+i*18,-.53,-.4,chrom,.02)
    txt('KANAL',664,1551,17,-.46,schw,'inter')
    # Zimmerantenne
    cyl(540,140,74,-1.0,1.0,schw).rotation_euler=(0,0,0);bpy.context.object.location=(0,.9,(960-138)/100);bpy.context.object.scale=(1,1,.18)
    stab((-.15,.9,8.3),(-4.6,1.2,13),.035,chrom);stab((.15,.9,8.3),(4.0,1.2,13.5),.035,chrom)
    # Videorekorder und Schrank
    mb=mat('mb',r=.45,img='tv/moebel.png',sc=(.09,.2,.1),proj='obj',coat=.2);box(-300,1400,1822,2100,-3.2,6,mb,.05)
    box(96,984,1640,1816,-1.5,2.2,sil,.05);box(110,970,1652,1690,-1.56,-1.4,schw,.02);box(140,520,1660,1682,-1.6,-1.5,mat('kl',(.02,.02,.022),.2),.02);box(560,810,1702,1770,-1.55,-1.4,schw,.02);gr=mat('gr',(0,.1,.06),.5,em=(.05,1,.55),es=6);txt('12:00',685,1738,70,-1.57,gr,'vt')
    for i in range(5):box(130+i*76,192+i*76,1718,1756,-1.6,-1.4,kn,.04)
    for i in range(2):cyl(866+i*66,1738,24,-1.62,-1.4,schw)
    txt('VHS',900,1671,24,-1.57,sil,'inter')
    licht(-500,-150,-9,5,620,warm);licht(1500,500,-10,4,130,(1,.45,.75));bg=.10
if era=='90':
    pl=mat('pl',(.035,.037,.042),.46);pd=mat('pd',(.015,.016,.018),.5);
    flaeche(-200,2100,7,mat('w',r=.95,img='tv/tap90.png',sc=(4.4,4.7,1)))
    rahmen(540,884,1056,1476,96,(540,820,980,1240,96),1.02,1.3,.26,pl);rahmen(SCR[0],SCR[1]+3,994,1252,100,SCR,-.32,.16,.12,pd)
    box(90,990,1452,1590,-.6,-.2,pl,.12)
    for s in(0,1):
        for i in range(11):
            for j in range(6):cyl((112 if s==0 else 798)+i*17,1476+j*17,4.6,-.63,-.55,schw,0,12)
    txt('STEREO',382,1478,17,-.61,chrom,'inter');txt('Hoverpoint',566,1521,46,-.61,chrom,'mont');bild('img/logo1.png',408,1521,58,48,-.625)
    cyl(540,1572,9,-.66,-.5,mat('ro',(.2,0,0),.3,em=(1,.05,.02),es=8),.02)
    for i in range(4):cyl(640+i*30,1572,8,-.65,-.55,pd,.02)
    # Tannengrün mit Lichtern auf dem Gerät
    random.seed(4);gn=[mat('g%d'%i,(.02+.012*i,.09+.03*i,.035),.8) for i in range(3)]
    for q in range(3):
        c=bpy.data.curves.new('n','CURVE');c.dimensions='3D';c.bevel_depth=.02;c.bevel_resolution=1
        for i in range(700):
            x=random.uniform(-10,1090);zz=146-math.sin(x/1080*math.pi*5)*7+random.uniform(-22,16);a=P(x,zz,-.9+random.uniform(-.5,.7));l=random.uniform(.25,.6);e=(a[0]+random.uniform(-l,l),a[1]+random.uniform(-l,l),a[2]+random.uniform(-.22,.42))
            sp=c.splines.new('POLY');sp.points.add(1);sp.points[0].co=(*a,1);sp.points[1].co=(*e,1)
        link(bpy.data.objects.new('n',c),gn[q])
    LC=[(1,.08,.04),(.08,1,.2),(1,.62,.06),(.1,.35,1)]
    for i in range(13):kug(40+i*83,140-(i%2)*18,-1.55,13,mat('l%d'%i,LC[i%4],.3,em=LC[i%4],es=7))
    for i,x in enumerate((130,420,700,960)):kug(x,168,-1.6,27,mat('k%d'%i,[(.6,.02,.02),(.75,.5,.12)][i%2],.12,.6))
    mb=mat('mb',r=.42,img='tv/moebel90.png',sc=(.09,.2,.1),proj='obj',coat=.2);box(-300,1400,1822,2100,-3.2,6,mb,.05)
    box(70,700,1682,1816,-1.5,2.2,pl,.08);box(96,520,1700,1742,-1.56,-1.4,pd,.03);gr=mat('gr',(0,.05,.1),.5,em=(.1,.8,1),es=6);box(544,676,1700,1742,-1.55,-1.4,schw,.02);txt('20:15',610,1721,42,-1.57,gr,'vt')
    for i in range(6):box(110+i*66,160+i*66,1766,1790,-1.58,-1.4,pd,.04)
    # Kassettenstapel mit eigenen Titeln
    for i,(t,c,x) in enumerate((('WINTERPAUSE 1990',(.55,.05,.04),0),('ERSTFLUG',(.06,.25,.13),14),('DROHNIE',(.08,.14,.4),-6))):box(752+x,1010+x,1774-i*46,1816-i*46,-1.4,1.0,schw,.03);box(764+x,998+x,1781-i*46,1809-i*46,-1.43,-1.3,mat('e%d'%i,(.86,.83,.74),.7),.01);box(764+x,782+x,1781-i*46,1809-i*46,-1.44,-1.3,mat('f%d'%i,c,.6),.01);txt(t,890+x,1795-i*46,17,-1.45,schw,'inter')
    licht(-500,-150,-9,5,640,(1,.8,.58));licht(1500,300,-10,4,170,(1,.6,.4));bg=.14
if era=='60':
    wd=mat('wd',r=.26,img='tv/holz60.png',sc=(.08,.2,.1),proj='obj',coat=.8);cr=mat('cr',(.80,.72,.52),.32,coat=.4)
    flaeche(-200,2100,7,mat('w',r=.9,img='tv/tap60.png',sc=(4,4.4,1)))
    rahmen(540,884,1056,1476,48,(540,814,964,1222,96),0,1.7,.12,wd)
    rahmen(SCR[0],SCR[1]+4,1002,1258,118,(SCR[0],SCR[1]+2,948,1204,92),-1.84,.05,.05,gold);rahmen(SCR[0],SCR[1],958,1214,96,SCR,-.9,.85,.08,cr)
    st=mat('st',r=.95,img='tv/stoff.png',sc=(8,3,1));rahmen(414,1522,700,150,26,(414,1522,676,126,18),-1.80,.05,.04,gold);bpy.ops.mesh.primitive_plane_add(size=1,location=P(414,1522,-1.84),rotation=(math.pi/2,0,0));o=bpy.context.object;o.scale=(6.8,1.3,1);o.data.materials.append(st)
    for x in(844,964):
        cyl(x,1514,50,-1.95,-1.6,gold,.05);cyl(x,1514,40,-2.35,-1.7,cr,.1);k=box(x-5,x+5,1478,1514,-2.42,-2.3,gold,.02)
        for i in range(11):
            a=math.radians(-130+i*26);kug(x+60*math.sin(a),1514-60*math.cos(a),-1.8,3.4,gold)
    txt('Hoverpoint',410,1524,100,-1.90,cr,'yel',ext=.03);bild('img/logo1.png',150,1522,72,60,-1.90)
    # Spitzendeckchen, Vase, Antenne
    sp=mat('sp',(.86,.84,.77),.9);bpy.ops.mesh.primitive_cylinder_add(radius=2.0,depth=.03,vertices=48,location=(0,0,(960-141)/100));bpy.context.object.data.materials.append(sp)
    va=mat('va',(.12,.32,.42),.12,coat=1);
    for z,rr in((118,38),(92,50),(64,40),(42,22)):o=kug(300,z,-.3,rr,va);o.scale=(1,1,.62)
    for i in range(6):a=-.9+i*.36;stab((-2.4,-.3,9.1),(-2.4+math.sin(a)*2.1,-.3,10.6+math.cos(a)*.9),.025,mat('gs',(.08,.2,.07),.8));kug(300+math.sin(a)*170,960-(10.6+math.cos(a)*.9)*100,-.3,26,mat('bl%d'%i,(.75,.12,.10) if i%2 else (.85,.62,.2),.7))
    stab((1.6,.6,8.2),(-1.2,.8,13),.03,gold);stab((1.7,.6,8.2),(5.2,.8,12.6),.03,gold);kug(705,138,.6,40,wd)
    # Beine, Boden
    for x,s in((150,-1),(930,1)):stab(P(x,1610,0),P(x+s*44,1915,0),.24,wd);cy=bpy.context.object
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,1.5,(960-1880)/100));o=bpy.context.object;o.scale=(16,14,1);o.data.materials.append(mat('mb',r=.35,img='tv/moebel.png',sc=(3,3,1),coat=.3))
    bpy.ops.mesh.primitive_cylinder_add(radius=6.6,depth=.08,vertices=96,location=(0,-1,(960-1874)/100));bpy.context.object.data.materials.append(mat('tep',(.35,.07,.05),1))
    licht(-500,-150,-9,5,760,(1,.74,.46));licht(1500,300,-10,4,150,(1,.6,.35));bg=.12
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;B=W.node_tree.nodes.get('Background') or next(n for n in W.node_tree.nodes if n.type=='BACKGROUND');B.inputs[0].default_value=(1,.85,.7,1);B.inputs[1].default_value=bg
cd=bpy.data.cameras.new('c');D=52;cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.lens=24*D/19.2;cd.clip_end=500;co=bpy.data.objects.new('c',cd);C.objects.link(co);co.location=(0,-D,0);co.rotation_euler=(math.pi/2,0,0);S.camera=co
R.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=sm;S.cycles.use_denoising=True;S.cycles.max_bounces=5;R.resolution_x=1080;R.resolution_y=1920;R.resolution_percentage=pc;S.view_settings.view_transform='Standard';R.image_settings.file_format='PNG'
R.filepath=f'/home/claude/w/tv/{era}_a.png';bpy.ops.render.render(write_still=True)
# Schein des Bildschirms: nur die Röhre leuchtet
for o in list(C.all_objects):
    if o.type=='LIGHT':o.hide_render=True
B.inputs[1].default_value=0
for M in bpy.data.materials:
    for n in M.node_tree.nodes if M.node_tree else []:
        if n.type=='BSDF_PRINCIPLED':n.inputs['Emission Strength'].default_value=0;n.inputs['Emission Color'].default_value=(0,0,0,1)
g=glas.node_tree;b=next(x for x in g.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Emission Color'].default_value=(1,1,1,1);b.inputs['Emission Strength'].default_value=2.2
R.filepath=f'/home/claude/w/tv/{era}_b.png';bpy.ops.render.render(write_still=True)
