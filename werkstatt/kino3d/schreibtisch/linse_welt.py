# Bausteine fuer "Drehteller": Gelaende, Baeume, Drohne, Zonen, Materialien (Blender/Cycles, pip install bpy)
import bpy,math,random,numpy as np
from mathutils import Vector
D=bpy.data
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return[(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4) for x in c]
def ss(a,b,x):
    x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
_r=np.random.RandomState(7).rand(256,256)
def vn(x,y):
    i=np.floor(x).astype(int);j=np.floor(y).astype(int);f=x-i;g=y-j;u=f*f*f*(f*(f*6-15)+10);v=g*g*g*(g*(g*6-15)+10)
    a=_r[i%256,j%256];b=_r[(i+1)%256,j%256];c=_r[i%256,(j+1)%256];d=_r[(i+1)%256,(j+1)%256]
    return (a*(1-u)+b*u)*(1-v)+(c*(1-u)+d*u)*v
def fbm(x,y,o=6,rid=False):
    s=0;a=.5
    for k in range(o):
        n=vn(x,y);n=1-abs(2*n-1) if rid else n
        s=s+a*(n*n if rid else n);x,y=(x*1.6+y*1.2)+17.3,(y*1.6-x*1.2)+9.1;a*=.5
    return s
def mat(name,col='#888888',r=.6,m=0,em=None,es=0,**k):
    M=D.materials.new(name);M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*lin(col),1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    if em:b.inputs['Emission Color'].default_value=(*lin(em),1);b.inputs['Emission Strength'].default_value=es
    for a,v in k.items():b.inputs[a].default_value=v
    return M
def vcol(name,r=.85,bump=.0,scale=60):
    M=mat(name,r=r);t=M.node_tree;b=t.nodes['Principled BSDF'];a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='Col'
    t.links.new(a.outputs['Color'],b.inputs['Base Color'])
    if bump:
        n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=5;co=t.nodes.new('ShaderNodeTexCoord')
        u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.01
        t.links.new(co.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal'])
    return M
def mesh(name,v,f,mt=None,smooth=True,col=None,par=None):
    me=D.meshes.new(name);me.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(map(int,q)) for q in f]);me.update()
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if col is not None:
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT');c=np.ones((len(v),4),'f');c[:,:3]=col;a.data.foreach_set('color',c.ravel())
    o=D.objects.new(name,me);bpy.context.collection.objects.link(o)
    if mt:me.materials.append(mt)
    if par:o.parent=par
    return o
def empty(n,par=None):
    o=D.objects.new(n,None);bpy.context.collection.objects.link(o);o.parent=par;return o
def lathe(name,pr,mt,n=96,par=None,smooth=True):
    v=[];f=[]
    for r,z in pr:
        for i in range(n):a=2*math.pi*i/n;v.append((r*math.cos(a),r*math.sin(a),z))
    for k in range(len(pr)-1):
        for i in range(n):j=(i+1)%n;f.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    f.append(tuple(range(n))[::-1]);f.append(tuple((len(pr)-1)*n+i for i in range(n)))
    o=mesh(name,v,f,mt,smooth,par=par)
    if smooth:
        m=o.modifiers.new('e','EDGE_SPLIT');m.split_angle=math.radians(35)
    return o
def box(name,w,d,h,loc,mt,par=None,bev=.01,rot=0):
    v=[(x*w/2,y*d/2,z*h/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(name,v,f,mt,False,par=par);o.location=loc;o.rotation_euler[2]=rot
    if bev:
        m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=3
    return o
def scheibe(name,hf,cf,mt,par,n=260,R=1.,boden=-.10,seite='#2a2019'):
    "Gelaende als runde Scheibe mit Rand: Polarraster"
    nr,na=n,n*2;r=np.linspace(0,1,nr)**.8*R;a=np.linspace(0,2*np.pi,na,endpoint=False)
    X=np.outer(r,np.cos(a));Y=np.outer(r,np.sin(a));Z=hf(X,Y)
    g=1e-3;nx=(hf(X+g,Y)-hf(X-g,Y))/(2*g);ny=(hf(X,Y+g)-hf(X,Y-g))/(2*g);sl=1/np.sqrt(1+nx*nx+ny*ny)
    C=cf(X,Y,Z,sl);V=np.stack([X,Y,Z],-1).reshape(-1,3);C=C.reshape(-1,3)
    f=[(k*na+i,(k+1)*na+i,(k+1)*na+(i+1)%na,k*na+(i+1)%na) for k in range(nr-1) for i in range(na)]
    b=len(V);o=(nr-1)*na;V=np.vstack([V,V[o:],np.c_[V[o:,:2],np.full(na,boden)]]);C=np.vstack([C,np.tile(lin(seite),(2*na,1))])
    f+=[(b+i,b+na+i,b+na+(i+1)%na,b+(i+1)%na) for i in range(na)]
    return mesh(name,V,f,mt,True,C,par)
def mischen(c,h,k):return c*(1-k[...,None])+np.array(lin(h))*k[...,None]
def baum(kind,seed=0):
    "Fichte aus gezackten Kragen oder Laubbaum aus verrauschter Kugel, Hoehe 1"
    rn=random.Random(seed);v=[];f=[];c=[]
    if kind=='f':
        L=9
        for k in range(L):
            z=.12+.80*k/L;r=.24*(1-k/L)**.85+.02;n=14;b=len(v);v.append((0,0,z+.19));c.append(np.array(lin('#3c5a34'))*.9)
            for i in range(n):
                a=2*math.pi*i/n+k*.7;q=r*(1 if i%2 else .55)*rn.uniform(.8,1.15);v.append((q*math.cos(a),q*math.sin(a),z-(.05 if i%2 else 0)*rn.uniform(.6,1.3)));c.append(np.array(lin('#2c4a2c' if i%2 else '#14261a')))
            for i in range(n):f.append((b,b+1+i,b+1+(i+1)%n))
    else:
        n=14
        for q in range(5):
            cx,cy,cz,R=rn.uniform(-.16,.16),rn.uniform(-.16,.16),rn.uniform(.48,.74),rn.uniform(.18,.28);b=len(v)
            for i in range(n+1):
                for j in range(n):
                    t=math.pi*i/n;p=2*math.pi*j/n;d=R*rn.uniform(.8,1.18);v.append((cx+d*math.sin(t)*math.cos(p),cy+d*math.sin(t)*math.sin(p),cz+d*.9*math.cos(t)));c.append(np.array(lin('#54702c'))*rn.uniform(.45,1.15))
            for i in range(n):
                for j in range(n):f.append((b+i*n+j,b+(i+1)*n+j,b+(i+1)*n+(j+1)%n,b+i*n+(j+1)%n))
    b=len(v)
    for z,r in((-.05,.025),(.4,.016)):
        for i in range(6):v.append((r*math.cos(i*1.047),r*math.sin(i*1.047),z));c.append(np.array(lin('#4a3626')))
    f+=[(b+i,b+(i+1)%6,b+6+(i+1)%6,b+6+i) for i in range(6)]
    me=D.meshes.new('baum');me.from_pydata([tuple(p) for p in v],[],f);a=me.color_attributes.new('Col','FLOAT_COLOR','POINT');q=np.ones((len(v),4),'f');q[:,:3]=np.array(c);a.data.foreach_set('color',q.ravel());return me
def streu(name,mes,pts,par,mt):
    for m in mes:
        if not m.materials:m.materials.append(mt)
    for i,(x,y,z,s) in enumerate(pts):
        o=D.objects.new(name,mes[i%len(mes)]);bpy.context.collection.objects.link(o);o.parent=par;o.location=(x,y,z);o.scale=(s,s,s*random.uniform(.85,1.2));o.rotation_euler[2]=random.uniform(0,6.28)
def zone(name,pts,h0,h1,col,par,st=2.2,innen=False):
    "Luftraum als leuchtende Glaswand in freier Form"
    n=len(pts);M=D.materials.new(name);M.use_nodes=True;t=M.node_tree;t.nodes.clear();N=t.nodes.new;K=t.links.new
    o=N('ShaderNodeOutputMaterial');mx=N('ShaderNodeMixShader');tr=N('ShaderNodeBsdfTransparent');e=N('ShaderNodeEmission');e.inputs[0].default_value=(*lin(col),1);e.inputs[1].default_value=st
    lw=N('ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;co=N('ShaderNodeTexCoord');sp=N('ShaderNodeSeparateXYZ');mr=N('ShaderNodeMapRange');mr.inputs[1].default_value=h0;mr.inputs[2].default_value=h1;mr.inputs[3].default_value=.20;mr.inputs[4].default_value=.02
    ma=N('ShaderNodeMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=.16
    if innen:mr.inputs[3].default_value=.13;mr.inputs[4].default_value=.03;ma.inputs[1].default_value=.12
    K(co.outputs['Object'],sp.inputs[0]);K(sp.outputs[2],mr.inputs[0]);K(lw.outputs['Facing'],ma.inputs[0]);K(mr.outputs[0],ma.inputs[2]);K(ma.outputs[0],mx.inputs[0]);K(tr.outputs[0],mx.inputs[1]);K(e.outputs[0],mx.inputs[2]);K(mx.outputs[0],o.inputs[0])
    v=[(x,y,h0) for x,y in pts]+[(x,y,h1) for x,y in pts];w=mesh(name,v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],M,True,par=par)
    E=mat(name+'L',em=col,es=st*3)
    for h,r in((h1,.0022 if innen else .006),(h0+.004,.0011 if innen else .004)):
        cu=D.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;s=cu.splines.new('POLY');s.points.add(n-1);s.use_cyclic_u=True
        for i,(x,y) in enumerate(pts):s.points[i].co=(x,y,h,1)
        ob=D.objects.new(name,cu);bpy.context.collection.objects.link(ob);cu.materials.append(E);ob.parent=par
    return w
def form(cx,cy,rx,ry,seed,n=90,un=.18):
    return[(cx+rx*(1+un*math.sin(2*a+seed)+un*.6*math.sin(3*a+seed*2.1))*math.cos(a),cy+ry*(1+un*math.sin(2*a+seed)+un*.6*math.sin(3*a+seed*2.1))*math.sin(a)) for a in(2*math.pi*i/n for i in range(n))]
def drohne(par=None):
    "Eigenes Modell, Breite rund 1"
    g=empty('drohne',par);W=mat('weiss','#e9edee',.32,**{'Coat Weight':.5});K=mat('dunkel','#14181b',.45);T=mat('tuerkis','#0DB5CB',.3);GL=mat('glas','#05080a',.04);S=mat('metall','#8a9499',.25,1)
    n,m=28,40;v=[];f=[]
    for i in range(n+1):
        for j in range(m):
            t=math.pi*i/n;p=2*math.pi*j/m;pw=lambda x,e:math.copysign(abs(x)**e,x);y=-math.cos(t);r=abs(math.sin(t))**.55
            tap=.86+.14*y;v.append((.115*tap*r*pw(math.cos(p),.62),.215*pw(y,.9),.055*r*pw(math.sin(p),.62)*(1.05-.12*y)))
    for i in range(n):
        for j in range(m):f.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
    mesh('rumpf',v,f,W,par=g)
    box('akku',.13,.20,.05,(0,-.075,.045),mat('akku','#c9d0d3',.4),g,.018);box('streif',.135,.012,.052,(0,-.03,.045),T,g,.004)
    disc=D.materials.new('prop');disc.use_nodes=True;t=disc.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.20;a=t.nodes.new('ShaderNodeBsdfTransparent');b=t.nodes.new('ShaderNodeBsdfGlossy');b.inputs[0].default_value=(.10,.12,.13,1);b.inputs[1].default_value=.35
    t.links.new(a.outputs[0],mx.inputs[1]);t.links.new(b.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0])
    props=[]
    for sx in(-1,1):
        for sy in(-1,1):
            p=Vector((sx*.36,sy*.29+.0,.035));q=Vector((sx*.085,sy*.12,.012));d=p-q;ar=lathe('arm',[(.024,0),(.028,.1),(.019,d.length)],W,20,g);ar.location=q;ar.rotation_euler=d.to_track_quat('Z','Y').to_euler();ar.scale=(1,.75,1)
            mo=lathe('motor',[(.030,-.045),(.036,-.035),(.036,.012),(.030,.022),(.012,.028),(.010,.036)],K,32,g);mo.location=p;lathe('ring',[(.0365,.0),(.0365,.006)],S,32,mo)
            e=empty('prop',mo);e.location=(0,0,.032);props.append((e,sx*sy))
            pd=lathe('scheibe',[(.205,0),(.205,.0012)],disc,64,e)
            for k in(0,1):
                bl=[(0,-.010,0),(.06,-.020,.003),(.15,-.015,.002),(.205,-.004,0),(.205,.004,0),(.15,.012,-.002),(.06,.012,-.003),(0,.008,0)];z=mesh('blatt',[(-x if k else x,-y if k else y,h) for x,y,h in bl],[tuple(range(8))],K,False,par=e)
            le=lathe('led',[(.012,-.052),(.012,-.045)],mat('led',em='#39ff8c' if sy<0 else '#ffffff',es=22),16,mo)
    gi=empty('gimbal',g);gi.location=(0,.205,-.030);box('gk',.066,.052,.058,(0,.012,-.012),K,gi,.014)
    ob=lathe('objektiv',[(.026,0),(.026,.018),(.021,.022)],S,40,gi);ob.location=(0,.036,-.012);ob.rotation_euler[0]=-math.pi/2;li=lathe('linse',[(.020,.0),(.018,.0235),(.008,.026)],GL,40,ob)
    for x in(-.055,.055):
        s=lathe('sensor',[(.016,0),(.014,.008)],GL,24,g);s.location=(x,.196,.018);s.rotation_euler[0]=-math.pi/2
    return g,props,gi
