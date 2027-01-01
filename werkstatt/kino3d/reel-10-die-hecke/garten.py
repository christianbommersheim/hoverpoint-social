# Ort fuer Reel 10: Hecke (Hainbuche), Nachbargarten mit Pool, Haus, Lattenzaun, Haustuer. Masse in Metern, Blick nach -y, +x liegt im Bild links.
import sys,os;sys.path[:0]=['/home/claude/runden','/home/claude/klartext','/home/claude/tueren','/home/claude/nacht']
import n9,ort,t8,k7,film6;from n9 import *
HE=os.environ.get('HE','/home/claude/hecke/')
HY,HD_,HH=-5.0,.78,2.02                          # Hecke: Mitte, Tiefe, Hoehe
ZX0,ZX1=3.4,8.2                                  # Abschnitt mit Lattenzaun statt Hecke
PX,PY,PB,PL=-1.15,-11.0,3.1,6.4                  # Pool: Mitte, Breite, Laenge
HAUS=(-3.6,-21.0,11.5,8.0)                       # Haus: Mitte x, Gartenfront y, Breite, Tiefe
def tex(n,d,mass=1.,tint=(1,1,1),r=(.5,.95),no=1.,uv=None,sat=1.):
    # gescannte Oberflaeche, von allen Seiten aufgelegt (oder ueber UV)
    m=mat(n,(.5,.5,.5),.8);p=pr(m);q=PH+d+'/';F=lambda k:q+next(x for x in os.listdir(q) if x.startswith(k))
    if uv:v=N(m,'ShaderNodeUVMap').outputs[0]
    else:v=N(m,'ShaderNodeNewGeometry').outputs['Position']
    mp=N(m,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/mass,)*3;L(m,v,mp.inputs[0]);v=mp.outputs[0]
    def b(k,f=False):
        o=bild(m,F(k),v,f)
        if not uv:o.node.projection='BOX';o.node.projection_blend=.15
        return o
    c=mixf(m,1.,b('Diff',True),tint,'MULTIPLY')
    if sat!=1:h=N(m,'ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;L(m,c,h.inputs['Color']);c=h.outputs[0]
    L(m,c,p.inputs['Base Color']);L(m,rng(m,b('Rough'),0,1,*r),p.inputs['Roughness'])
    if uv:n_=N(m,'ShaderNodeNormalMap');n_.inputs['Strength'].default_value=no;L(m,b('nor_gl'),n_.inputs['Color']);L(m,n_.outputs[0],p.inputs['Normal'])
    else:bw=N(m,'ShaderNodeRGBToBW');L(m,b('Diff',True),bw.inputs[0]);u=N(m,'ShaderNodeBump');u.inputs['Distance'].default_value=.006*no;u.inputs['Strength'].default_value=.7;L(m,bw.outputs[0],u.inputs['Height']);L(m,u.outputs[0],p.inputs['Normal'])
    return m
def uvnetz(n,Q,m):
    # Q: Liste (4 Ecken, 4 uv)
    me=bpy.data.meshes.new(n);V=[v for p,_ in Q for v in p];me.from_pydata(V,[],[tuple(range(i*4,i*4+4)) for i in range(len(Q))]);u=me.uv_layers.new(name='UVMap')
    for i,(_,t) in enumerate(Q):
        for j in range(4):u.data[i*4+j].uv=t[j]
    me.materials.append(m);return ob(n,me)
def tab(p0,p1,m,rot=0):
    c=[(a+b)/2 for a,b in zip(p0,p1)];return kast(c,[abs(b-a) for a,b in zip(p0,p1)],m,None,.004,rot)
# ---------- Hecke: Blaetter einzeln, sechs Stuecke zu 1 m
def blattm(n='hblatt',hell=1.):
    m=mat(n,(.06,.11,.02),.42);p=pr(m);uv=N(m,'ShaderNodeUVMap');sp=N(m,'ShaderNodeSeparateXYZ');L(m,uv.outputs[0],sp.inputs[0]);u,v=sp.outputs[0],sp.outputs[1];at=N(m,'ShaderNodeVertexColor');at.layer_name='z';sc=N(m,'ShaderNodeSeparateColor');L(m,at.outputs[0],sc.inputs[0]);z,w,tief=sc.outputs
    s=math_(m,'ABSOLUTE',math_(m,'SUBTRACT',u,.5));ad=math_(m,'ABSOLUTE',math_(m,'SUBTRACT',math_(m,'FRACT',math_(m,'MULTIPLY',math_(m,'SUBTRACT',v,math_(m,'MULTIPLY',s,.62)),9)),.5));ri=rng(m,ad,0,.13,1,0);mi=rng(m,s,.0,.035,1,0);ad=math_(m,'MAXIMUM',ri,mi)
    f=mixf(m,z,tuple(hell*c for c in(.024,.072,.016)),tuple(hell*c for c in(.062,.128,.026)));f=mixf(m,rng(m,w,.94,1,0,.5),f,(.15,.14,.03));f=mixf(m,math_(m,'MULTIPLY',ad,.40),f,(.16,.22,.06));f=mixf(m,tief,mixf(m,1.,f,(.22,.24,.22),'MULTIPLY'),f);L(m,f,p.inputs['Base Color'])
    b=N(m,'ShaderNodeBump');b.invert=True;b.inputs['Distance'].default_value=.0006;b.inputs['Strength'].default_value=.7;L(m,ad,b.inputs['Height']);L(m,b.outputs[0],p.inputs['Normal']);tr=N(m,'ShaderNodeBsdfTranslucent');L(m,mixf(m,1.,f,(1.3,2.1,.8),'MULTIPLY'),tr.inputs[0]);mx=N(m,'ShaderNodeMixShader');mx.inputs[0].default_value=.38;L(m,p.outputs[0],mx.inputs[1]);L(m,tr.outputs[0],mx.inputs[2]);o=next(x for x in m.node_tree.nodes if x.type=='OUTPUT_MATERIAL');L(m,mx.outputs[0],o.inputs[0]);return m
def blaetter(P,Nn,gr,g,m,tief):
    # P Orte, Nn Richtung der Blattflaeche, gr Laenge; Blatt: 3 x 6 Punkte, gefaltet und gebogen
    t=np.array([0,.14,.36,.62,.84,1.]);br=np.array([.04,.24,.34,.29,.15,.005]);k=len(P);up=np.array([0,0,-1.])+g.normal(0,.55,(k,3));nn=Nn/np.linalg.norm(Nn,axis=1)[:,None];a=up-nn*(up*nn).sum(1)[:,None];a/=np.linalg.norm(a,axis=1)[:,None];q=np.cross(nn,a);V=np.empty((k,18,3),'f4');U=np.empty((18,2),'f4');bg=g.uniform(.05,.35,k);fa=g.uniform(.10,.40,k)
    for i in range(6):
        for j,s in enumerate((-1,0,1)):
            V[:,i*3+j]=P+(a*t[i]+q*(s*br[i]))*gr[:,None]+nn*((abs(s)*br[i]*fa-bg*(t[i]-.3)**2+.02*math.sin(i*2.1+s))*gr)[:,None];U[i*3+j]=(.5+s*br[i]/.72,t[i])
    f=np.array([(i*3+j,i*3+j+1,i*3+j+4,i*3+j+3) for i in range(5) for j in range(2)]);F=(f[None]+18*np.arange(k)[:,None,None]).reshape(-1,4);me=bpy.data.meshes.new('hecke');me.vertices.add(k*18);me.vertices.foreach_set('co',V.ravel());me.loops.add(len(F)*4);me.loops.foreach_set('vertex_index',F.astype('i4').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,'i4'));me.polygons.foreach_set('loop_total',np.full(len(F),4,'i4'));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.tile(U[f].reshape(-1,2),(k,1)).astype('f4').ravel())
    z=np.repeat(np.c_[g.random(k),g.random(k),tief,np.ones(k)],18,0).astype('f4');me.color_attributes.new('z','FLOAT_COLOR','POINT').data.foreach_set('color',z.ravel());me.materials.append(m);me.update();return me
def heckestueck(sd,m,h=HH,d=HD_,n=15000):
    g=R(100+sd);A=np.array([h,h*.55,d*1.5]);wo=g.choice(3,n,p=A/A.sum());x=g.uniform(-.56,.56,n);u=g.random(n);ti=g.random(n)**1.7;w=.014*np.sin(x*9+sd)+.018*np.sin(u*13+sd*2)+.012*np.sin(x*23+u*17);y=np.empty(n);z=np.empty(n);No=np.zeros((n,3))
    for k,s in((0,1),(1,-1)):
        q=wo==k;z[q]=.03+u[q]**.9*(h-.04);y[q]=s*(d/2*(1-.10*(z[q]/h))+w[q]-.20*ti[q]);No[q]=(0,s,.35)
    q=wo==2;y[q]=(u[q]-.5)*d*.93;z[q]=h+.5*w[q]-.16*ti[q]-.10*np.abs(2*u[q]-1)**5;No[q]=(0,.15,1);No+=g.normal(0,.42,(n,3));gr=g.uniform(.045,.082,n)
    # einzelne Triebe, die ueber den Schnitt hinauswachsen
    j=g.choice(np.where((wo==2)&(ti<.25))[0],60);z[j]+=g.uniform(.02,.10,60);return blaetter(np.c_[x,y,z],No,gr,g,m,1-ti**.8*.95)
def hecke(x0,x1,y=HY,dreh=0,h=HH,mm=None):
    m=mm or bpy.data.materials.get('hblatt') or blattm();M=[me for me in bpy.data.meshes if me.name.startswith('hecke') and me.get('h')==h]
    if not M:
        for i in range(5):q=heckestueck(i,m,h,n=int(7400*h));q['h']=h;M.append(q)
    g=R(int(abs(x0*7+y*3))+1);k=int(round(x1-x0))
    for i in range(k):
        o=ob('HE',M[g.integers(len(M))]);c=x0+i+.5
        if dreh:o.location=(y,c,0);o.rotation_euler=(0,0,math.pi/2+math.pi*g.integers(2))
        else:o.location=(c,y,0);o.rotation_euler=(0,0,math.pi*g.integers(2) if abs(y-HY)>1 else 0)
        o.scale=(1,1,g.uniform(.985,1.015))
    ke=bpy.data.materials.get('kern') or mat('kern',(.010,.012,.005),1);a=((x0+.05,y-.13,0),(x1-.05,y+.13,h-.24));tab(*(a if not dreh else ((a[0][1],a[0][0],0),(a[1][1],a[1][0],h-.24))),ke);ho=bpy.data.materials.get('ast') or mat('ast',(.07,.055,.04),.9)
    for i in range(int(k*3.3)):
        c=x0+(i+.5)/3.3+g.uniform(-.1,.1);p=(c,y+g.uniform(-.2,.28),.3) if not dreh else (y+g.uniform(-.28,.28),c,.3);zyl(g.uniform(.010,.022),.9,ho,None,p,(g.normal()*.15,g.normal()*.15,0))
# ---------- Pool
def pool():
    st=tex('rand','rough_concrete',1.6,(1.55,1.45,1.28),(.5,.9),.5);x0,x1,y0,y1=PX-PB/2,PX+PB/2,PY-PL/2,PY+PL/2;r=.42;g=R(3)
    for i in range(int((PL+2*r)/.6)):
        for s in(-1,1):a=y0-r+i*(PL+2*r)/int((PL+2*r)/.6);tab((PX+s*PB/2,a+.003,-.02),(PX+s*(PB/2+r),a+(PL+2*r)/int((PL+2*r)/.6)-.003,.045+g.normal()*.0008),st)
    for i in range(5):
        for s in(-1,1):a=x0+i*PB/5;tab((a+.003,PY+s*PL/2,-.02),(a+PB/5-.003,PY+s*(PL/2+r),.045+g.normal()*.0008),st)
    # Becken: Mosaik mit bewegten Lichtlinien
    m=mat('becken',(.10,.42,.48),.35);p=pr(m);po=N(m,'ShaderNodeNewGeometry').outputs['Position'];vm=N(m,'ShaderNodeVectorMath');vm.operation='SCALE';vm.inputs['Scale'].default_value=1/.05;L(m,po,vm.inputs[0]);fl=N(m,'ShaderNodeVectorMath');fl.operation='FLOOR';L(m,vm.outputs[0],fl.inputs[0]);wn=N(m,'ShaderNodeTexWhiteNoise');L(m,fl.outputs[0],wn.inputs['Vector']);f=mixf(m,wn.outputs[0],(.03,.24,.32),(.09,.42,.48))
    ze=N(m,'ShaderNodeValue');ca=[]
    for sc,v_ in((2.1,1.),(3.3,-.8)):
        vo=N(m,'ShaderNodeTexVoronoi');vo.voronoi_dimensions='4D';vo.feature='DISTANCE_TO_EDGE';vo.inputs['Scale'].default_value=sc;no=N(m,'ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.3;L(m,po,no.inputs['Vector']);ad=N(m,'ShaderNodeVectorMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=(.5,)*3;L(m,no.outputs[1],ad.inputs[0]);L(m,po,ad.inputs[2]);L(m,ad.outputs[0],vo.inputs['Vector']);L(m,math_(m,'MULTIPLY',ze.outputs[0],v_*.7),vo.inputs['W']);ca.append(math_(m,'EXPONENT',math_(m,'MULTIPLY',vo.outputs['Distance'],-16.)))
    k=math_(m,'MULTIPLY',math_(m,'MULTIPLY',*ca),3.0);L(m,f,p.inputs['Base Color']);L(m,mixf(m,1.,f,(.9,1,.8),'MULTIPLY'),p.inputs['Emission Color']);L(m,math_(m,'ADD',math_(m,'MULTIPLY',k,.9),.10),p.inputs['Emission Strength']);MA['caust']=(ze,p)
    V=[(x,y,z) for z in(-1.35,.0) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))];netz('becken',V,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)
    w=bpy.data.materials.new('wasser');t=nodes(w);t.nodes.clear();tr=N(w,'ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.62,.90,.92,1);gl=N(w,'ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.02;fr=N(w,'ShaderNodeFresnel');fr.inputs['IOR'].default_value=1.33;po=N(w,'ShaderNodeNewGeometry').outputs['Position'];zw=N(w,'ShaderNodeValue');h=None
    for sc,a in((1.5,1.),(5.,.28),(13,.07)):
        no=N(w,'ShaderNodeTexNoise');no.noise_dimensions='4D';no.inputs['Scale'].default_value=sc;no.inputs['Detail'].default_value=2;L(w,po,no.inputs['Vector']);L(w,math_(w,'MULTIPLY',zw.outputs[0],.55*sc**.4),no.inputs['W']);q=math_(w,'MULTIPLY',no.outputs[0],a);h=q if h is None else math_(w,'ADD',h,q)
    b=N(w,'ShaderNodeBump');b.inputs['Distance'].default_value=.055;b.inputs['Strength'].default_value=.8;L(w,h,b.inputs['Height']);L(w,b.outputs[0],gl.inputs['Normal']);L(w,b.outputs[0],fr.inputs['Normal']);mx=N(w,'ShaderNodeMixShader');L(w,fr.outputs[0],mx.inputs[0]);L(w,tr.outputs[0],mx.inputs[1]);L(w,gl.outputs[0],mx.inputs[2]);o=N(w,'ShaderNodeOutputMaterial');L(w,mx.outputs[0],o.inputs[0]);netz('wasser',[(x0,y0,-.10),(x1,y0,-.10),(x1,y1,-.10),(x0,y1,-.10)],[(0,1,2,3)],w);MA['zeit']=[(ze,),(zw,)]
    # Leiter
    al=mat('stahl',(.62,.63,.64),.18,1)
    for s in(-.24,.24):
        c=bpy.data.curves.new('l','CURVE');c.dimensions='3D';c.bevel_depth=.019;c.bevel_resolution=5;sp=c.splines.new('BEZIER');P=[(x1+.26,.0),(x1+.24,.62),(x1-.02,.72),(x1-.12,.35),(x1-.12,-.9)];sp.bezier_points.add(len(P)-1)
        for bp,(x,z) in zip(sp.bezier_points,P):bp.co=(x,y1-1.2+s,z);bp.handle_left_type=bp.handle_right_type='AUTO'
        c.materials.append(al);ob('leiter',c)
def zeit(t,fr):
    e=MA['ente'];e.location=(PX+.45-.10*t+.05*math.sin(t),PY+.9+.05*t,-.16+.008*math.sin(t*2.1));e.rotation_euler=(.03*math.sin(t*1.7),.03*math.sin(t*2.1),2.3+.16*t);kf(e,fr,'location','rotation_euler')
    for (v,) in MA['zeit']:v.outputs[0].default_value=t;v.outputs[0].keyframe_insert('default_value',frame=fr)
# ---------- Liegestuhl, Sonnenschirm, Tisch
def stoff(n,a,b,br=.055,achse='u'):
    m=mat(n,a,.9);p=pr(m);uv=N(m,'ShaderNodeUVMap');sp=N(m,'ShaderNodeSeparateXYZ');L(m,uv.outputs[0],sp.inputs[0]);k=math_(m,'GREATER_THAN',math_(m,'FRACT',math_(m,'DIVIDE',sp.outputs[0],br*2)),.5);f=mixf(m,k,a,b);co=N(m,'ShaderNodeTexCoord');f=mixf(m,rng(m,noi(m,co.outputs['Object'],6),.35,.7,0,.25),f,tuple(c*.6 for c in a));L(m,f,p.inputs['Base Color']);bu=N(m,'ShaderNodeBump');bu.inputs['Distance'].default_value=.0006;bu.inputs['Strength'].default_value=.5;L(m,noi(m,co.outputs['Object'],700,2),bu.inputs['Height']);L(m,bu.outputs[0],p.inputs['Normal']);tr=N(m,'ShaderNodeBsdfTranslucent');L(m,f,tr.inputs[0]);mx=N(m,'ShaderNodeMixShader');mx.inputs[0].default_value=.35;L(m,p.outputs[0],mx.inputs[1]);L(m,tr.outputs[0],mx.inputs[2]);L(m,mx.outputs[0],next(x for x in m.node_tree.nodes if x.type=='OUTPUT_MATERIAL').inputs[0]);return m
def holz(n='teak',tint=(1.25,.86,.56)):
    m=mat(n,(.3,.2,.1),.5);p=pr(m);d=PH+'oak_veneer_01/';F=lambda k:d+next(x for x in os.listdir(d) if x.startswith(k));uv=N(m,'ShaderNodeUVMap').outputs[0];L(m,mixf(m,1.,bild(m,F('Diff'),uv,True),tint,'MULTIPLY'),p.inputs['Base Color']);b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.0008;b.inputs['Strength'].default_value=.5;bw=N(m,'ShaderNodeRGBToBW');L(m,bild(m,F('Diff'),uv,True),bw.inputs[0]);L(m,bw.outputs[0],b.inputs['Height']);L(m,b.outputs[0],p.inputs['Normal']);return m
def leiste(a,b,br,m,par):
    a,b=Vector(a),Vector(b);o=kast((0,0,0),(br[0],br[1],(b-a).length),m,par,.003);o.location=(a+b)/2;o.rotation_euler=(b-a).to_track_quat('Z','X').to_euler();return o
def liege(ort,dreh,sm,hm):
    # klassischer Liegestuhl: zwei gekreuzte Rahmen, dazwischen haengender Stoff; Blick des Sitzenden nach +y
    e=ob('LIEGE',None);e.location=(*ort,0);e.rotation_euler=(0,0,dreh);w=.29
    for x in(-w,w):leiste((x,.62,.02),(x,-.50,.98),(.022,.042),hm,e)
    for x in(-w+.035,w-.035):leiste((x,.50,.36),(x,-.58,.02),(.022,.042),hm,e);leiste((x+(.012 if x<0 else -.012),-.05,.60),(x,-.42,.07),(.018,.03),hm,e)
    for p in((.50,.36),(-.50,.98),(.62,.03),(-.58,.03),(-.42,.09)):zyl(.014,2*w+.03,hm,e,(0,*p),(0,math.pi/2,0),.001)
    n=40;V=[];U=[];F=[]
    for i in range(n+1):
        t=i/n;y=mix(.50,-.50,t);z=mix(.36,.98,t)-.335*math.sin(math.pi*t**.80)
        for j in range(9):s=j/8*2-1;V.append((s*(w-.045),y,z-.030*(1-s*s)*math.sin(math.pi*t)));U.append((s*(w-.045)+.5,t))
    for i in range(n):
        for j in range(8):q=i*9+j;F.append((q,q+1,q+10,q+9))
    me=bpy.data.meshes.new('tuch');me.from_pydata(V,[],F);u=me.uv_layers.new(name='UVMap')
    for l in me.loops:u.data[l.index].uv=U[l.vertex_index]
    me.materials.append(sm);me.polygons.foreach_set('use_smooth',[True]*len(F));o=ob('tuch',me,e);s_=o.modifiers.new('s','SOLIDIFY');s_.thickness=.0025;return e
def schirm(ort,h=2.75,r=1.45,hm=None,sm=None,kipp=.10):
    e=ob('SCHIRM',None);e.location=(*ort,0);e.rotation_euler=(kipp,0,.3);zyl(.022,h,hm,e,(0,0,h/2),(0,0,0));n=8;k=10;V=[];U=[];F=[]
    for a in range(n*6+1):
        w=a/(n*6)*2*math.pi;f=abs(math.sin(w*n/2))
        for j in range(k+1):q=j/k;rr=r*q*(1-.055*f*q);z=h-.05-.50*q**1.35-.045*f*q*math.sin(math.pi*min(1,q*1.05));V.append((rr*math.cos(w),rr*math.sin(w),z));U.append((a/6*1.,q))
        V.append((r*.945*math.cos(w)*(1+.0*f),r*.945*math.sin(w),h-.05-.50-.16-.02*math.sin(w*24)));U.append((a/6,1.1))
    c=k+2
    for a in range(n*6):
        for j in range(k+1):q=a*c+j;F.append((q,q+1,q+c+1,q+c))
    me=bpy.data.meshes.new('sch');me.from_pydata(V,[],F);u=me.uv_layers.new(name='UVMap')
    for l in me.loops:u.data[l.index].uv=U[l.vertex_index]
    me.materials.append(sm);me.polygons.foreach_set('use_smooth',[True]*len(F));ob('sch',me,e)
    for i in range(n):w=i*2*math.pi/n;leiste((0,0,h-.07),(r*.99*math.cos(w),r*.99*math.sin(w),h-.56),(.010,.014),hm,e)
    zyl(.24,.09,bpy.data.materials.get('rand') or hm,e,(0,0,.05),(0,0,0),.01);return e
# ---------- Haus (Gartenseite)
def haus():
    X,Y,B,T=HAUS;ho=2.95;fi=ho+T/2*.86;pu=tex('putz','white_stucco_02',2.2,(1.10,1.03,.90),(.8,1),1.);zi=tex('ziegel','clay_roof_tiles_02',1.,(.44,.33,.27),(.55,.95),1.2,1,1.);we=mat('weiss',(.72,.70,.66),.45);gl=mat('scheibe',(.012,.016,.020),.04);pr(gl).inputs['Specular IOR Level'].default_value=.8;wa=mat('warm',(.02,.02,.02),.05);pr(wa).inputs['Emission Color'].default_value=(1,.60,.27,1);pr(wa).inputs['Emission Strength'].default_value=.06;dk=mat('holzdach',(.10,.065,.04),.7)
    x0,x1=X-B/2,X+B/2;V=[(x0,Y,0),(x1,Y,0),(x1,Y,ho),(x0,Y,ho),(x0,Y-T,0),(x1,Y-T,0),(x1,Y-T,ho),(x0,Y-T,ho),(x0,Y-T/2,fi),(x1,Y-T/2,fi)];netz('haus',V,[(1,0,3,2),(4,5,6,7),(0,4,7,8,3),(5,1,2,9,6)],pu)
    ue,uo=.55,.45;sl=math.hypot(T/2+ue,(T/2+ue)*.86);z0=ho-ue*.86+.14;z1=fi+.14
    for s in(1,-1):
        ya=Y+ue if s>0 else Y-T-ue;ym=Y-T/2;P=[(x1+uo,ya,z0),(x0-uo,ya,z0),(x0-uo,ym,z1),(x1+uo,ym,z1)];P=P if s>0 else P[::-1];W_=B+2*uo;u=[(0,0),(W_,0),(W_,sl),(0,sl)];u=u if s>0 else u[::-1];q=uvnetz('dach',[(P,[(a/1.9,b/1.9) for a,b in u])],zi);m=q.modifiers.new('s','SOLIDIFY');m.thickness=.10
    for x in(x0-uo,x1+uo):
        for s in(1,-1):leiste((x,Y-T/2+s*(T/2+ue),z0-.10),(x,Y-T/2,z1-.10),(.03,.18),dk,None)
    zyl(.065,B+2*uo,mat('rinne',(.24,.13,.08),.4,1),None,((x0+x1)/2,Y+ue+.05,z0-.03),(0,math.pi/2,0));zyl(.045,z0,bpy.data.materials['rinne'],None,(x1-.12,Y+.07,z0/2),(0,0,0))
    tab((X+1.7,Y-T/2+.5,fi-.9),(X+2.4,Y-T/2+1.1,fi+.9),tex('kamin','rough_concrete',1.,(.50,.30,.24)))
    def fen(cx,z,b,h,g_,t=1):
        tab((cx-b/2-.10,Y-.02,z-.10),(cx+b/2+.10,Y+.035,z+h+.10),we);n=max(1,round(b/.85));e=b/n
        for i in range(n):
            a=cx-b/2+i*e;tab((a+.05,Y+.0,z+.05),(a+e-.05,Y+.043,z+h-.05),g_)
            for q in((a,a+.055),(a+e-.055,a+e)):tab((q[0],Y+.03,z),(q[1],Y+.062,z+h),we)
            for q in((z,z+.06),(z+h-.06,z+h)):tab((a,Y+.03,q[0]),(a+e,Y+.062,q[1]),we)
        if t:tab((cx-b/2-.14,Y,z-.16),(cx+b/2+.14,Y+.16,z-.10),we)
    fen(X+.9,.10,3.4,2.15,wa,0);fen(X+4.2,.95,1.5,1.25,gl);fen(X-3.5,.95,1.5,1.25,gl)
    # Gaube
    gx=X-.9;gy=Y-1.1;gz=ho+.45;tab((gx-1.15,gy-2.6,gz),(gx+1.15,gy,gz+1.35),pu);Y_=Y;V=gy
    tab((gx-1.35,gy-2.9,gz+1.35),(gx+1.35,gy+.22,gz+1.47),dk)
    for a in(-.5,.5):tab((gx+a-.43,gy,gz+.25),(gx+a+.43,gy+.04,gz+1.18),we);tab((gx+a-.36,gy+.02,gz+.32),(gx+a+.36,gy+.05,gz+1.11),wa if a>0 else gl)
    # Terrasse
    te=tex('terr','patio_tiles',2.4,(1.15,1.05,.92));tab((x0+2.2,Y,-.06),(x1-1.8,Y+3.1,.05),te);return we
def streifen(x0,x1,y0,y1,d=.45,seed=5):
    # Blumenrabatte aus gescanntem Immergruen
    I=ort.holen('periwinkle_plant',lambda x:x.endswith('LOD1'));g=R(seed);P=[[] for _ in I]
    for _ in range(int((x1-x0)*(y1-y0)/d**2*6)):P[g.integers(len(I))].append((g.uniform(x0,x1),g.uniform(y0,y1),0,g.uniform(.8,1.5),g.random()*6.3))
    for o,p in zip(I,P):
        v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);v[:,:2]-=(v[:,:2].min(0)+v[:,:2].max(0))/2;o.data.vertices.foreach_set('co',v.ravel())
        if p:ort.streu(o.data,p)
def zaun(x0,x1,y=HY):
    m=t8.lack('zaunlack',(.60,.57,.50));g=R(8);n=int((x1-x0)/.125)
    for z in(.30,.84):tab((x0,y-.055,z-.035),(x1,y-.022,z+.035),m,1)
    for i in range(n):
        c=x0+(i+.5)*(x1-x0)/n;h=1.10+g.normal()*.004;b=.044;V=[(s*b,t_*.010,z) for t_ in(-1,1) for s,z in((-1,.06),(1,.06),(1,h-.05),(0,h),(-1,h-.05))];me=bpy.data.meshes.new('latte');me.from_pydata(V,[],[(0,1,2,3,4),(9,8,7,6,5)]+[(i_,i_+5,(i_+1)%5+5,(i_+1)%5) for i_ in range(5)]);u=me.uv_layers.new(name='UVMap');r=g.random(2)
        for l in me.loops:v=me.vertices[l.vertex_index].co;u.data[l.index].uv=(v.x+r[0],v.z/1.1+r[1])
        me.materials.append(m);o=ob('latte',me);o.location=(c,y,0);o.rotation_euler=(g.normal()*.006,g.normal()*.006,0);q=o.modifiers.new('b','BEVEL');q.width=.003;q.segments=2
    for x in(x0-.02,x1+.02,(x0+x1)/2):tab((x-.045,y-.15,0),(x+.045,y-.06,1.16),m)
def boden(loch=()):
    er=bpy.data.materials['erde'];pr(er).inputs['Base Color'].default_value=(.026,.040,.013,1)
    for o in [o for o in bpy.data.objects if o.name.startswith('boden')]:bpy.data.objects.remove(o)
    a,b,c,d=PX-PB/2-.1,PX+PB/2+.1,PY-PL/2-.1,PY+PL/2+.1;X=[-120,a,b,120];Y=[-46.3,c,d,220];V=[(x,y,-.03) for y in Y for x in X];F=[(j*4+i,j*4+i+1,j*4+i+5,j*4+i+4) for j in range(3) for i in range(3) if (i,j)!=(1,1)];netz('boden',V,F,er)
def garten(setz,TS,frei=(),cx=-1.,nah=True,vorn=1):
    # eigene Wiese vorn, Hecke und Zaun, dahinter Rasen, Pool, Haus, hintere Hecken
    MA['br'],MA['st']=t8.bronze(),t8.steinm();X,Y,B,T=HAUS
    weg=[(PX,PY,PB/2+.20,PL/2+.20),(X+.2,Y+1.55,B/2-2.0,1.45),(X,Y-T/2,B/2,T/2)]
    rasen(-13,13,-4.5,3.2,[(-1,HY+.1,15,.28),*frei],None,.42,360);k=.4
    if nah:
        w=[(-1,HY+.1,15,.28),*frei];wiese(cx-3.2,cx+3.2,-4.4,2.6,gr=k,n=40,nah=(-4.4,2.6,40),hoch=.42,frei=lambda x,y:any(abs(x-a)<b+k*.5 and abs(y-c)<d+k*.5 for a,c,b,d in w) or abs(x)>40)
    wiese(ZX0,ZX1,-5.5,-4.3,gr=.3,n=26,hoch=.40)
    k7.GRAS=1.9;rasen(-13,13,-33,-5.4,weg,None,.26,520);k7.wiese(-46,46,-47,-33.4,n=300,hoch=.5);boden()
    if vorn:hecke(ZX0-15,ZX0);hecke(ZX1,ZX1+5);zaun(ZX0,ZX1)
    for o in(1,):hecke(-13,13,-32.6,0,1.7)
    hecke(-32,-6,12.4,1,1.7);hecke(-32,-6,-12.6,1,1.7)
    pool();we=haus();hm=holz();sa=stoff('streif',(.80,.76,.66),(.03,.20,.25),.045);sb=stoff('streif2',(.80,.76,.66),(.60,.20,.05),.045);liege((1.35,-9.3),1.95,sa,hm);liege((1.45,-10.8),1.72,sb,hm);schirm((1.75,-12.6),hm=hm,sm=stoff('schirmtuch',(.78,.74,.64),(.62,.24,.06),.5))
    MA['ente'],_=vorlage('rubber_duck_toy',(PX+.35,PY+.9,-.16),2.3,2.3);MA['ente'].rotation_mode='XYZ'
    vorlage('potted_plant_01',(X+3.3,Y+.6,.05),.4,1.1);vorlage('potted_plant_02',(X-1.4,Y+.6,.05),1.4,1.2);streifen(-10,ZX0-.2,-6.0,-5.55);streifen(X-5,X-2.3,Y+.15,Y+.7,seed=6);streifen(ZX1,12,-6.1,-5.55,seed=7)
    for p,s,r in(((8.4,-17.5),1.9,2.2),((-8.6,-14.0),1.7,.4),((10.4,-25),2.2,1.2)):b=ob('baum',TS[0].data);b.location=(*p,-.1);b.scale=(s,)*3;b.rotation_euler=(0,0,r)
# ---------- Grenze aus Licht ueber der Hecke
def grenze(farbe=(1,.36,.05),y=HY,x0=-14,x1=13,h=7,HH=HH):
    m=bpy.data.materials.new('grenze');t=nodes(m);t.nodes.clear();ou=N(m,'ShaderNodeOutputMaterial');tr=N(m,'ShaderNodeBsdfTransparent');em=N(m,'ShaderNodeEmission');s=N(m,'ShaderNodeSeparateXYZ');po=N(m,'ShaderNodeNewGeometry').outputs['Position'];L(m,po,s.inputs[0]);x,_,z=s.outputs;k=N(m,'ShaderNodeValue');ho=N(m,'ShaderNodeValue');ho.outputs[0].default_value=1
    li=lambda v,n,b:math_(m,'LESS_THAN',math_(m,'ABSOLUTE',math_(m,'SUBTRACT',math_(m,'FRACT',math_(m,'MULTIPLY',v,n)),.5)),b)
    a=math_(m,'MAXIMUM',li(x,2.,.009),li(z,2.,.009));fu=math_(m,'EXPONENT',math_(m,'MULTIPLY',math_(m,'SUBTRACT',z,HH-.05),-5.5));fa=math_(m,'EXPONENT',math_(m,'MULTIPLY',math_(m,'SUBTRACT',z,HH),-.55));q=math_(m,'ADD',math_(m,'MULTIPLY',fu,.55),math_(m,'MULTIPLY',fa,math_(m,'ADD',math_(m,'MULTIPLY',a,.55),math_(m,'MULTIPLY',rng(m,noi(m,po,.5,4),.35,.7,.3,1.3),.10))));q=math_(m,'MULTIPLY',q,math_(m,'GREATER_THAN',z,HH-.10));L(m,math_(m,'MULTIPLY',q,k.outputs[0]),em.inputs[1]);em.inputs[0].default_value=(*farbe,1);ad=N(m,'ShaderNodeAddShader');L(m,tr.outputs[0],ad.inputs[0]);L(m,em.outputs[0],ad.inputs[1]);L(m,ad.outputs[0],ou.inputs[0])
    o=netz('grenze',[(x0,y,HH-.3),(x1,y,HH-.3),(x1,y,h+2),(x0,y,h+2)],[(0,1,2,3)],m);o.visible_shadow=False
    def setz(v,fr):k.outputs[0].default_value=v;k.outputs[0].keyframe_insert('default_value',frame=fr)
    return setz
# ---------- Haustuer von der Strasse
def haustuer(Y=-3.2):
    MA['br'],MA['st']=t8.bronze(),t8.steinm();pu=tex('putz','white_stucco_02',1.7,(1.02,.96,.86),(.8,1),1.);we=mat('weiss',(.70,.68,.64),.42);rauschen(we,40,.36,.5);B,H=1.06,2.16;W_,HO=8,4.2;T_=.20
    Q=[[(W_,Y,-.3),(B/2+.07,Y,-.3),(B/2+.07,Y,HO),(W_,Y,HO)],[(-B/2-.07,Y,-.3),(-W_,Y,-.3),(-W_,Y,HO),(-B/2-.07,Y,HO)],[(B/2+.07,Y,H+.19),(-B/2-.07,Y,H+.19),(-B/2-.07,Y,HO),(B/2+.07,Y,HO)],[(B/2+.07,Y,-.3),(B/2+.07,Y-T_,-.3),(B/2+.07,Y-T_,H+.19),(B/2+.07,Y,H+.19)],[(-B/2-.07,Y-T_,-.3),(-B/2-.07,Y,-.3),(-B/2-.07,Y,H+.19),(-B/2-.07,Y-T_,H+.19)],[(B/2+.07,Y,H+.19),(B/2+.07,Y-T_,H+.19),(-B/2-.07,Y-T_,H+.19),(-B/2-.07,Y,H+.19)]];V=[v for q in Q for v in q];netz('wand',V,[tuple(range(i*4,i*4+4)) for i in range(len(Q))],pu)
    yt=Y-T_+.07;Z=.12                         # Tuerebene, Schwelle
    for s in(1,-1):tab((s*B/2,yt-.08,Z),(s*(B/2+.07),yt+.01,Z+H),we)
    tab((-B/2-.07,yt-.08,Z+H),(B/2+.07,yt+.01,Z+H+.07),we)
    e=ob('BLATT',None);e.location=(B/2,yt,Z);X=lambda x:x-B/2;la=t8.lack('tuerlack',(.028,.075,.080));fs=.20;h=H-.01                                  # Scharnier links im Bild, oeffnet nach innen
    for a,b in((-B/2+.003,-fs),(fs,B/2-.003)):kast((X((a+b)/2),-.03,h/2),(b-a,.06,h),la,e,.004)
    for a,b in((0,.34),(h-.22,h)):kast((X(0),-.03,(a+b)/2),(2*fs,.06,b-a),la,e,.004,1)
    for s in(1,-1):kast((X(s*(fs-.012)),-.022,h/2+.06),(.024,.066,h-.52),la,e,.004)
    g=bpy.data.materials.new('milch');t=nodes(g);t.nodes.clear();rf=N(g,'ShaderNodeBsdfRefraction');rf.inputs['IOR'].default_value=1.12;rf.inputs['Roughness'].default_value=.52;rf.inputs['Color'].default_value=(.95,.93,.88,1);gl=N(g,'ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.12;mx=N(g,'ShaderNodeMixShader');mx.inputs[0].default_value=.06;L(g,rf.outputs[0],mx.inputs[1]);L(g,gl.outputs[0],mx.inputs[2]);o=N(g,'ShaderNodeOutputMaterial');L(g,mx.outputs[0],o.inputs[0]);me=bpy.data.meshes.new('gl');a,b=.33,h-.21;me.from_pydata([(X(fs),-.03,a),(X(-fs),-.03,a),(X(-fs),-.03,b),(X(fs),-.03,b)],[],[(0,1,2,3)]);me.materials.append(g);ob('glas',me,e)
    st=mat('edel',(.60,.60,.59),.24,1);rauschen(st,200,.18,.34);zyl(.016,1.15,st,e,(X(-.37),.062,1.12),(0,0,0))
    for z in(.72,1.52):zyl(.010,.06,st,e,(X(-.37),.03,z))
    # Flur
    fl=mat('flur',(.62,.50,.36),.9);bo=tex('flurboden','laminate_floor_02',1.6,(1.,.85,.7));yb=yt-5.2;netz('flur',[(1.15,yt-.09,0),(1.15,yb,0),(1.15,yb,2.55),(1.15,yt-.09,2.55),(-1.15,yt-.09,0),(-1.15,yb,0),(-1.15,yb,2.55),(-1.15,yt-.09,2.55)],[(0,1,2,3),(5,4,7,6),(1,5,6,2),(3,2,6,7)],fl);tab((-1.15,yb,-.02),(1.15,yt-.08,Z),bo)
    for x in(.62,-.62):tab((x if x<0 else B/2+.06,yt-.10,0),(-B/2-.06 if x<0 else 1.16,yt-.085,2.55),fl)
    bi=mat('bild',(.12,.20,.19),.6);tab((-1.14,yt-2.6,1.15),(-1.12,yt-1.8,1.85),we);tab((-1.13,yt-2.54,1.21),(-1.115,yt-1.86,1.79),bi);tab((.15,yb,.12),(.95,yb+.04,2.1),we)
    la_=mat('kugel',(1,.9,.7),.5);pr(la_).inputs['Emission Color'].default_value=(1,.66,.34,1);pr(la_).inputs['Emission Strength'].default_value=9;bpy.ops.mesh.primitive_uv_sphere_add(radius=.14,location=(0,yt-2.5,2.16));bpy.context.object.data.materials.append(la_);bpy.context.object.data.polygons.foreach_set('use_smooth',[True]*len(bpy.context.object.data.polygons))
    l=licht((0,yt-3.6,1.55),(0,0,.5),60,(1.2,1.7),(1,.66,.36),2.4);l.visible_camera=False;licht((0,yt-2.5,2.0),(0,yt-2.4,0),16,.3,(1,.68,.40))
    # Stufe, Matte, Pflaster, Lampe, Klingel, Hausnummer, Toepfe
    kast((0,Y+.30,.02),(1.75,.95,.20),MA['st'],None,.012);pf=tex('pflaster','concrete_pavers_03',2.,(.88,.84,.78));netz('weg',[(-9,Y+.0,-.02),(9,Y+.0,-.02),(9,9,-.02),(-9,9,-.02)],[(0,1,2,3)],pf)
    ma=mat('fuss',(.13,.085,.045),1);p=pr(ma);co=N(ma,'ShaderNodeTexCoord').outputs['Object'];b=N(ma,'ShaderNodeBump');b.inputs['Distance'].default_value=.006;L(ma,noi(ma,co,380,2),b.inputs['Height']);L(ma,b.outputs[0],p.inputs['Normal']);kast((0,Y+.36,.130),(.80,.48,.022),ma,None,.006)
    w,_=vorlage('industrial_wall_sconce',(0,0,0),math.pi,1.0);w.location=(-1.02,Y+.0,1.86);wl=licht((-1.02,Y+.22,1.88),(-1.02,Y+.22,0),9,.10,(1,.68,.38),2.6)
    tab((-.80,Y-.0,1.18),(-.72,Y+.014,1.36),st);rg=mat('knopf_',(.9,.9,.9),.3);pr(rg).inputs['Emission Color'].default_value=(1,.75,.45,1);pr(rg).inputs['Emission Strength'].default_value=2.5;zyl(.014,.012,rg,None,(-.76,Y+.016,1.25));MA['klingel']=pr(rg)
    c=bpy.data.curves.new('nr','FONT');c.font=bpy.data.fonts.load(KL+'ArchivoBlack-Regular.ttf');c.body='7';c.size=.24;c.extrude=.008;c.bevel_depth=.002;o=ob('nr',c);o.location=(-.70,Y+.012,1.58);o.rotation_euler=(math.pi/2,0,math.pi);c.materials.append(st)
    vorlage('potted_plant_01',(1.06,Y+.42,-.02),.8,1.0);vorlage('potted_plant_02',(-1.25,Y+.38,-.02),2.0,1.0);vorlage('wooden_lantern_01',(.74,Y+.50,.12),.3,.9);return e,l,yt
