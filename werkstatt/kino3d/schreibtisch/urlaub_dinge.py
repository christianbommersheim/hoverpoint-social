# Steg, Ruderboote, Wasserfall, 120-m-Netz fuer urlaub.py
import bpy,math,numpy as np
from mathutils import Vector
D=bpy.data
def link(o,p=None):bpy.context.collection.objects.link(o);o.parent=p;return o
def mat(n,c,r=.6,m=0.):x=D.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return x
def holz(n,c1,c2,sc=(1,14,14),r=.6):
    x=mat(n,c1,r);t=x.node_tree;N=t.nodes.new;L=t.links.new;b=t.nodes['Principled BSDF'];tc=N('ShaderNodeTexCoord');mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=sc;L(tc.outputs['Object'],mp.inputs[0]);nz=N('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.2;nz.inputs['Detail'].default_value=9;L(mp.outputs[0],nz.inputs['Vector']);cr=N('ShaderNodeValToRGB');L(nz.outputs[0],cr.inputs[0]);e=cr.color_ramp.elements;e[0].position=.33;e[0].color=(*c2,1);e[1].position=.68;e[1].color=(*c1,1);L(cr.outputs[0],b.inputs['Base Color']);bu=N('ShaderNodeBump');bu.inputs['Strength'].default_value=.4;bu.inputs['Distance'].default_value=.006;L(nz.outputs[0],bu.inputs['Height']);L(bu.outputs[0],b.inputs['Normal']);return x
def kasten(w,d,h,mt,loc,par,bev=.008,rot=(0,0,0)):
    me=D.meshes.new('k');x,y,z=w/2,d/2,h/2;me.from_pydata([(a*x,b*y,c*z) for c in(-1,1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.materials.append(mt);o=link(D.objects.new('k',me),par);o.location=loc;o.rotation_euler=rot;m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=2;return o
def boot(par,aussen,innen,leiste):
    "Ruderboot 4,6 m, Spanten von Heck (y=-2.2) bis Bug"
    S=[(-2.2,.50,.34,.0,.50),(-1.6,.62,.44,-.03,.50),(-.8,.72,.52,-.05,.49),(0,.76,.54,-.05,.50),(.8,.70,.46,-.04,.54),(1.5,.50,.28,.0,.62),(2.0,.24,.10,.10,.71),(2.35,.02,.005,.34,.80)];k=9
    def ring(y,b,bo,z0,z1,o):
        P=[]
        for i in range(k):
            u=i/(k-1)*2-1;a=abs(u);x=(bo*a/.45 if a<.45 else bo+(b-bo)*((a-.45)/.55)**.75);z=z0+(0 if a<.45 else (z1-z0)*((a-.45)/.55)**1.25);P.append((math.copysign(max(0,x-o),u),y,z+o*(a<.45)))
        return P
    def schale(n,o,mt,um):
        v=[p for s in S for p in ring(*s,o)];f=[(a*k+i,a*k+i+1,(a+1)*k+i+1,(a+1)*k+i) for a in range(len(S)-1) for i in range(k-1)];f=[q[::-1] for q in f] if um else f;f.append(tuple(range(k)) if not um else tuple(range(k))[::-1]);me=D.meshes.new(n);me.from_pydata(v,[],f);me.materials.append(mt);[setattr(p,'use_smooth',True) for p in me.polygons];q=link(D.objects.new(n,me),par);q.modifiers.new('s','SUBSURF').render_levels=2;q.modifiers['s'].levels=2;return q
    schale('a',0,aussen,False);schale('i',.035,innen,True)
    for s in(-1,1):
        cu=D.curves.new('l','CURVE');cu.dimensions='3D';cu.bevel_depth=.028;sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(S)-1)
        for p,q in zip(sp.bezier_points,S):p.co=(s*q[1],q[0],q[4]);p.handle_left_type=p.handle_right_type='AUTO'
        cu.materials.append(leiste);link(D.objects.new('l',cu),par)
    bo_=[(s_*(q[2]+(q[1]-q[2])*.34),q[0],.150) for s_ in(-1,1) for q in S[:-1]];n_=len(S)-1;me=D.meshes.new('bo');me.from_pydata(bo_,[],[(i,i+1,n_+i+1,n_+i) for i in range(n_-1)]);me.materials.append(innen);link(D.objects.new('bo',me),par)      # Bodenbretter
    for y,b in((-1.55,1.10),(-.35,1.38),(.95,1.16)):kasten(b,.26,.035,leiste,(0,y,.36),par)
    for s in(-1,1):
        bpy.ops.mesh.primitive_cylinder_add(radius=.022,depth=2.3,vertices=16);o=bpy.context.object;o.parent=par;o.location=(s*.33,-.1,.43);o.rotation_euler=(math.pi/2+.03,0,s*.05);o.data.materials.append(leiste);kasten(.13,.52,.018,leiste,(s*.27,1.25,.46),par,rot=(.03,0,s*.05))
def bauen(S,U,dunst,grund):
    TUN=[]
    if S=='b':
        gr=holz('steg',(.30,.25,.19),(.13,.105,.08),(14,1.2,1));pf=holz('pfahl',(.20,.16,.12),(.07,.055,.04),(6,6,1));G=link(D.objects.new('steg',None));G.location=U.STEG+Vector((0,0,0));G.rotation_euler[2]=math.radians(8);rg=np.random.default_rng(3)
        for i in range(62):kasten(.135,1.5+rg.uniform(-.03,.03),.035,gr,(-6.2+i*.15,rg.uniform(-.015,.015),.48+rg.uniform(-.006,.006)),G,.006,(0,rg.uniform(-.006,.006),rg.uniform(-.012,.012)))
        for y in(-.55,.55):kasten(9.4,.10,.14,pf,(-1.6,y,.38),G)
        for x in(-5.4,-2.6,.2,2.9):
            for y in(-.82,.82):bpy.ops.mesh.primitive_cylinder_add(radius=.085,depth=3.,vertices=24);o=bpy.context.object;o.parent=G;o.location=(x,y,-.45+rg.uniform(-.05,.12));o.data.materials.append(pf)
        NU=holz('nuss',(.33,.15,.055),(.15,.06,.02),(9,.8,9),.38);LE=holz('leiste',(.52,.33,.15),(.33,.19,.08),(9,1,9),.42)
        for i,(x,y,w,f) in enumerate(((-.9,-1.95,176,(.010,.16,.20)),(1.5,2.05,4,(.62,.60,.55)),(4.6,-1.5,118,(.30,.035,.02)),(1.0,-7.5,150,(.60,.58,.52)),(7.5,-15.5,205,(.012,.15,.19)),(4.2,-26.,172,(.34,.04,.02)))):
            h=link(D.objects.new('boot',None),G);h.location=(x,y,-.10);h.rotation_euler[2]=math.radians(w);boot(h,mat('rumpf',f,.28),NU,LE);TUN.append((h,i*1.7))
        def neu(t):
            for h,p in TUN:h.location.z=-.10+.025*math.sin(1.5*t+p);h.rotation_euler[0]=.018*math.sin(1.2*t+p);h.rotation_euler[1]=.030*math.sin(1.7*t+p*1.3)
        return neu
    if S=='c':
        B=link(D.objects.new('segler',None));B.scale=(1.35,)*3;NU=holz('nuss',(.36,.17,.065),(.17,.07,.025),(9,.8,9),.3);LE=holz('leiste',(.56,.37,.18),(.36,.21,.09),(9,1,9),.35);boot(B,mat('rumpf',(.78,.79,.78),.22),NU,LE)
        for o in [o for o in B.children if o.type=='MESH' and len(o.data.vertices)>40 and o.dimensions.z<.2 and o.dimensions.y>2]:o.hide_render=True
        kasten(1.02,1.35,.05,NU,(0,1.25,.47),B,.02);al=mat('mast',(.75,.76,.77),.3,.9);tu=mat('tuch',(.86,.87,.86),.75);tb=tu.node_tree.nodes['Principled BSDF'];tb.inputs['Transmission Weight'].default_value=.0;tr=mat('tuch2',(.05,.45,.52),.7)
        def rohr(a,b,r):
            a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=(b-a).length,vertices=20);o=bpy.context.object;o.parent=B;o.location=(a+b)/2;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.data.materials.append(al)
        MA=(0,.55,0);rohr((0,.55,.2),(0,.50,5.9),.035);w_=math.radians(28);EN=(math.sin(w_)*2.5,.55-math.cos(w_)*2.5,1.0);rohr((0,.55,.95),EN,.028);rohr((0,2.3,.8),(0,.5,5.5),.006)
        def segel(a,b,c,bauch,mt):      # Dreieck Vorliek unten a, oben c, Schothorn b, gewoelbt
            a,b,c=map(Vector,(a,b,c));n=(b-a).cross(c-a).normalized();k=18;v=[];f=[]
            for i in range(k+1):
                for j in range(k+1):
                    h=i/k;s=j/k;p=a.lerp(c,h)*(1)+(b-a)*(s*(1-h))+(c-a)*(0);rund=.16*math.sin(math.pi*h)*s;p=p+(b-a).normalized()*rund+n*(bauch*math.sin(math.pi*min(1,s*1.05))**.8*(1-h)**.7*(.4+1.2*min(h*3,1)*.6));v.append(p)
            f=[(i*(k+1)+j,i*(k+1)+j+1,(i+1)*(k+1)+j+1,(i+1)*(k+1)+j) for i in range(k) for j in range(k)];me=D.meshes.new('se');me.from_pydata(v,[],f);me.materials.append(mt);[setattr(p_,'use_smooth',True) for p_ in me.polygons];link(D.objects.new('se',me),B)
        segel((0,.52,1.02),(EN[0]*.97,.55+(EN[1]-.55)*.97,1.05),(0,.50,5.75),.34,tu);segel((0,2.25,.85),(.72,.62,.95),(0,.55,5.0),.26,tr)
        # Kielwasser: Schaumspur
        me=D.meshes.new('kw');V=[];F_=[];UV=[];n_=70
        for i in range(n_+1):
            y=-2.0-i*.55;b=.55+.20*(i*.55)**.86
            for k in range(13):r=k/12*2-1;V.append((r*b,y,.035));UV.append((r,i*.55))
        F_=[(a*13+i,(a+1)*13+i,(a+1)*13+i+1,a*13+i+1) for a in range(n_) for i in range(12)];me.from_pydata(V,[],F_);u=me.uv_layers.new();[setattr(u.data[li],'uv',UV[vi]) for li,vi in enumerate([x for p_ in F_ for x in p_])];x=mat('schaum',(.80,.90,.92),.6);t=x.node_tree;N=t.nodes.new;L=t.links.new;b=t.nodes['Principled BSDF'];un=N('ShaderNodeUVMap');sp=N('ShaderNodeSeparateXYZ');L(un.outputs[0],sp.inputs[0])
        def m(op,*w):
            o=N('ShaderNodeMath');o.operation=op
            for j,a in enumerate(w):(L(a,o.inputs[j]) if hasattr(a,'node') else setattr(o.inputs[j],'default_value',a))
            return o.outputs[0]
        nz=N('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.6;nz.inputs['Detail'].default_value=9;g=N('ShaderNodeNewGeometry');L(g.outputs['Position'],nz.inputs['Vector']);ar=m('ABSOLUTE',sp.outputs[0]);rand=m('EXPONENT',m('MULTIPLY',-1.,m('POWER',m('DIVIDE',m('SUBTRACT',ar,.86),.10),2.)));mitte=m('EXPONENT',m('MULTIPLY',-1.,m('POWER',m('DIVIDE',ar,.30),2.)));ab=m('EXPONENT',m('DIVIDE',sp.outputs[1],-9.));mr=N('ShaderNodeMapRange');mr.inputs[1].default_value=.46;mr.inputs[2].default_value=.66;L(nz.outputs[0],mr.inputs[0]);L(m('MULTIPLY',m('MULTIPLY',mr.outputs[0],ab),m('ADD',m('MULTIPLY',rand,.9),m('MULTIPLY',mitte,.8))),b.inputs['Alpha']);me.materials.append(x);o=link(D.objects.new('kw',me),B);o.visible_shadow=False
        def neu(t):p=U.SEGEL(t);B.location=p+Vector((0,0,-.10));B.rotation_euler=(.01*math.sin(1.6*t),-.16+.02*math.sin(1.3*t),-math.radians(222))
        return neu
    if S in('d','e'):
        # Netz auf 120 m ueber dem See, hell rund um die Drohne
        R=260.;me=D.meshes.new('netz');me.from_pydata([(-R,-R,0),(R,-R,0),(R,R,0),(-R,R,0)],[],[(0,1,2,3)]);x=D.materials.new('netz');x.use_nodes=True;t=x.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new
        def m(op,*w):
            o=N('ShaderNodeMath');o.operation=op
            for j,a in enumerate(w):(L(a,o.inputs[j]) if hasattr(a,'node') else setattr(o.inputs[j],'default_value',a))
            return o.outputs[0]
        tc=N('ShaderNodeTexCoord');sp=N('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],sp.inputs[0]);X,Y=sp.outputs[0],sp.outputs[1];r=m('SQRT',m('ADD',m('MULTIPLY',X,X),m('MULTIPLY',Y,Y)));KR=N('ShaderNodeValue');AN=N('ShaderNodeValue')
        def linien(a,b):dx,dy=m('PINGPONG',X,a/2),m('PINGPONG',Y,a/2);w=m('ADD',b,m('MULTIPLY',r,.0011));return m('MAXIMUM',m('SUBTRACT',1.,m('SMOOTH_MIN',1.,m('DIVIDE',dx,w),.3)),m('SUBTRACT',1.,m('SMOOTH_MIN',1.,m('DIVIDE',dy,w),.3)))
        gi=m('ADD',m('MULTIPLY',linien(2.,.012),.55),m('MULTIPLY',linien(10.,.035),.9));ab=m('EXPONENT',m('DIVIDE',r,-46.));nah=m('EXPONENT',m('DIVIDE',r,-3.2));ring=m('EXPONENT',m('MULTIPLY',-1.,m('POWER',m('DIVIDE',m('SUBTRACT',r,KR.outputs[0]),.55),2.)))
        st=m('MULTIPLY',AN.outputs[0],m('ADD',m('MULTIPLY',gi,m('ADD',ab,nah)),m('ADD',m('MULTIPLY',nah,.16),m('MULTIPLY',ring,m('MULTIPLY',.6,m('EXPONENT',m('DIVIDE',KR.outputs[0],-5.)))))));mx=N('ShaderNodeMixShader');L(m('MINIMUM',.92,st),mx.inputs[0]);L(N('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]);em=N('ShaderNodeEmission');cm=N('ShaderNodeMix');cm.data_type='RGBA';cm.inputs[6].default_value=(.07,.72,.86,1);cm.inputs[7].default_value=(1.,.20,.015,1);RO=cm.inputs[0];L(cm.outputs[2],em.inputs[0]);em.inputs[1].default_value=1.5;L(em.outputs[0],mx.inputs[2]);L(mx.outputs[0],N('ShaderNodeOutputMaterial').inputs[0]);me.materials.append(x);o=link(D.objects.new('netz',me));o.location=(U.ORTE['d'].x,U.ORTE['d'].y,U.DECKE);o.rotation_euler[2]=math.radians(20);o.visible_shadow=False;o.visible_diffuse=False
        def neu(t):
            u=t-U.ZEIT['d'][0];AN.outputs[0].default_value=U.ss(.35,1.3,u)*(1-.9*U.ss(3.5,4.1,u));T0=2.25;k=max(0,u-T0);KR.outputs[0].default_value=.2+((k%.85)*13 if k>0 else 99.);m_=U.ss(T0-.2,T0+.15,u);cm.inputs[0].default_value=m_*(.9 if k<99 else 0)
        return neu
    return lambda t:None
