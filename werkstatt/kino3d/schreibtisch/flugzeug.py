# Verkehrsflugzeug, eigene neutrale Form ohne Fluggesellschaft. bauen(ort) setzt Exemplare auf die Abstellplaetze aus dem Luftbild (Heck, Nase in LV95)
import math,numpy as np
try:import bpy
except ImportError:pass
from mathutils import Vector
def pl(e0,top,s,L):return [((e0+a*s,top-b*s),(e0+c*s,top-d*s)) for a,b,c,d in L]
STELL=pl(2683300,1256550,.46667,[(515,878,640,930),(575,728,697,785),(695,485,760,512),(948,1036,898,1021),(898,1243,845,1224),(870,1308,822,1288),(838,1424,782,1418),(1138,1204,1176,1218),(1045,1270,1078,1246),(925,1335,952,1312),(965,1310,990,1288)])+\
 pl(2684150,1256850,.53333,[(112,266,112,195),(198,270,197,198),(322,280,325,210),(688,312,690,240),(768,322,770,250),(847,328,850,252),(170,492,165,575),(260,497,258,592),(341,494,338,590),(420,507,418,585),(499,523,497,600),(597,542,594,622),(279,772,278,705),(352,765,352,702),(427,790,428,715),(500,803,503,728),(578,783,580,715),(693,822,693,752),(354,1020,350,1100),(432,1033,430,1108),(512,1045,505,1130),(694,1045,692,1140),(770,1080,766,1155),(580,1458,585,1345),(62,635,88,706),(110,993,140,1066)])+\
 pl(2684400,1256000,.53333,[(440,215,560,150),(515,315,620,275),(650,600,755,565),(342,658,400,625),(378,730,453,680),(482,965,550,910),(520,1025,588,985),(1020,530,1050,590),(1330,1120,1300,1075),(1075,1240,1130,1270),(455,1450,520,1415)])+\
 pl(2683700,1257850,.53333,[(297,780,342,905),(456,785,445,905),(594,785,582,910),(748,795,738,932),(886,808,873,945),(1021,815,1008,957),(1156,840,1145,958),(1290,858,1278,978),(1478,960,1365,955),(520,1185,530,1070),(655,1203,665,1085),(790,1223,802,1085),(927,1237,938,1095),(1060,1238,1072,1120),(1217,1263,1227,1128),(1355,1252,1363,1135),(312,995,380,958),(350,1070,410,1035),(390,1140,452,1105),(378,588,385,520),(460,603,465,528)])
def modell(farbe,mats,breit=False):
    "Laenge 37.6 m, Nase bei x=0, Heck bei x=-37.6, Raeder bei z=0"
    V=[];F=[];M=[]
    def loft(ringe,m,zu=True,glatt=True):
        o=len(V);k=len(ringe[0]);[V.extend(r) for r in ringe]
        for a in range(len(ringe)-1):
            for i in range(k):F.append((o+a*k+i,o+a*k+(i+1)%k,o+(a+1)*k+(i+1)%k,o+(a+1)*k+i));M.append(m)
        if zu:F.append(tuple(o+i for i in range(k))[::-1]);M.append(m);F.append(tuple(o+(len(ringe)-1)*k+i for i in range(k)));M.append(m)
    k=28;R=1.98;zc=3.65
    P=[(0,.05,-.55),(-.35,.55,-.50),(-1.0,1.02,-.38),(-2.0,1.48,-.22),(-3.3,1.80,-.08),(-4.8,1.95,0),(-6.2,R,0),(-24.5,R,0),(-27.5,1.88,.10),(-30.5,1.56,.38),(-33.5,1.08,.80),(-36,.58,1.18),(-37.6,.16,1.42)]
    loft([[(x,r*math.cos(2*math.pi*i/k),zc+dz+r*1.03*math.sin(2*math.pi*i/k)) for i in range(k)] for x,r,dz in P],0)
    def fluegel(st,m,dicke,sp=1,hoch=False):
        for s in((1,-1) if not hoch else (1,)):
            rs=[]
            for y,xv,t,z in st:
                c=xv-t;pr=[(xv,0),(xv-.06*t,.45),(xv-.25*t,.85),(xv-.45*t,.80),(xv-.75*t,.42),(t,0),(xv-.75*t,-.18),(xv-.45*t,-.42),(xv-.25*t,-.48),(xv-.06*t,-.30)];q=[]
                pr=[(xv-f*t,h*dicke*t) for f,h in((0,0),(.05,.42),(.22,.60),(.42,.58),(.72,.30),(1,0),(.72,-.16),(.42,-.36),(.22,-.42),(.05,-.30))]
                q=[(x,s*y,z+h) if not hoch else (x,h,z+y) for x,h in pr];rs.append(q if s>0 else q[::-1])
            loft(rs,m)
    # (Spannweitenort, Vorderkante x, Tiefe, Hoehe)
    fluegel([(1.2,-11.6,7.2,2.75),(6.0,-14.2,4.7,3.05),(16.4,-19.6,1.65,3.95),(17.1,-20.1,1.45,4.25),(17.5,-20.9,.95,5.4),(17.6,-21.6,.5,6.2)],1,.10)
    fluegel([(.5,-31.8,3.6,4.75),(6.2,-35.0,1.5,5.25)],1,.08)
    fluegel([(5.1,-29.0,7.0,0),(6.4,-30.4,5.4,0),(11.7,-34.6,2.2,0)],2,.09,hoch=True)
    for s in(1,-1):          # Triebwerke, Fahrwerk
        y=5.75*s;kk=24;loft([[(x,y+r*math.cos(2*math.pi*i/kk),1.62+r*math.sin(2*math.pi*i/kk)) for i in range(kk)] for x,r in((-10.35,.98),(-10.15,1.10),(-10.6,1.20),(-12.4,1.18),(-13.9,.92),(-14.0,.60),(-15.0,.32))],3,False)
        loft([[(-10.6,y+.96*math.cos(2*math.pi*i/kk),1.62+.96*math.sin(2*math.pi*i/kk)) for i in range(kk)],[(-10.75,y+.02*math.cos(2*math.pi*i/kk),1.62+.02*math.sin(2*math.pi*i/kk)) for i in range(kk)]],4)
        loft([[(-11.6,y-.12,2.4),(-11.6,y+.12,2.4),(-16.2,y+.1,2.9),(-16.2,y-.1,2.9)],[(-12.4,y-.12,3.0),(-12.4,y+.12,3.0),(-16.2,y+.1,3.3),(-16.2,y-.1,3.3)]],1)
        rad(loft,-17.6,3.8*s,.58,.9,4);loft([[(-17.6+a,3.5*s+b,.5) for a,b in((-.1,-.1),(.1,-.1),(.1,.1),(-.1,.1))],[(-17.6+a,3.2*s+b,2.9) for a,b in((-.14,-.14),(.14,-.14),(.14,.14),(-.14,.14))]],3)
    rad(loft,-5.1,0,.38,.5,4);loft([[(-5.1+a,b,.4) for a,b in((-.08,-.08),(.08,-.08),(.08,.08),(-.08,.08))],[(-5.1+a,b,2.1) for a,b in((-.1,-.1),(.1,-.1),(.1,.1),(-.1,.1))]],3)
    me=bpy.data.meshes.new('flugzeug');me.from_pydata(V,[],F);[me.materials.append(m) for m in (mats['rumpf'],mats['fluegel'],farbe,mats['metall'],mats['dunkel'])];me.polygons.foreach_set('material_index',M);me.polygons.foreach_set('use_smooth',[len(f)==4 for f in F]);me.update()
    import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();return me
def rad(loft,x,y,r,br,m):loft([[(x+q*math.cos(2*math.pi*i/16),y+t,r+q*math.sin(2*math.pi*i/16)) for i in range(16)] for t,q in((-br/2,r*.85),(-br/2+.08,r),(br/2-.08,r),(br/2,r*.85))],m)
def stoff(n,c,r,m=0.,coat=0.):
    x=bpy.data.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;b.inputs['Coat Weight'].default_value=coat;return x
def rumpf():
    "Weiss, Fensterband, Cockpit, Bauch grau"
    x=stoff('fz_rumpf',(.72,.73,.74),.28,0,.4);t=x.node_tree;b=t.nodes['Principled BSDF'];N=t.nodes.new;L=t.links.new;tc=N('ShaderNodeTexCoord');s=N('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],s.inputs[0])
    def f(op,a,c=None):
        m=N('ShaderNodeMath');m.operation=op
        for i,v in enumerate((a,c)):
            if v is not None:(L(v,m.inputs[i]) if hasattr(v,'node') else setattr(m.inputs[i],'default_value',v))
        return m.outputs[0]
    X,Y,Z=s.outputs[0],s.outputs[1],s.outputs[2];nah=lambda v,c,h:f('LESS_THAN',f('ABSOLUTE',f('SUBTRACT',v,c)),h);un=lambda a,c:f('MULTIPLY',a,c)
    fe=un(un(nah(Z,4.25,.19),nah(f('FRACT',f('DIVIDE',X,.53)),.5,.24)),un(f('LESS_THAN',X,-6.),f('GREATER_THAN',X,-30.)));co=un(un(nah(Z,4.18,.30),f('LESS_THAN',X,-1.55)),f('GREATER_THAN',X,-3.1));tu=un(un(nah(X,-5.2,.42),nah(Z,3.95,.95)),1.);tr=un(un(nah(X,-5.2,.36),nah(Z,3.95,.89)),1.);du=f('MAXIMUM',fe,co);m1=N('ShaderNodeMix');m1.data_type='RGBA';L(f('SUBTRACT',tu,tr),m1.inputs[0]);m1.inputs[6].default_value=(.72,.73,.74,1);m1.inputs[7].default_value=(.35,.36,.38,1);m2=N('ShaderNodeMix');m2.data_type='RGBA';L(f('LESS_THAN',Z,2.75),m2.inputs[0]);L(m1.outputs[2],m2.inputs[6]);m2.inputs[7].default_value=(.40,.42,.44,1);m3=N('ShaderNodeMix');m3.data_type='RGBA';L(du,m3.inputs[0]);L(m2.outputs[2],m3.inputs[6]);m3.inputs[7].default_value=(.015,.02,.03,1);L(m3.outputs[2],b.inputs['Base Color']);return x
def bauen(EC,NC,hoehe,dunst):
    ms=dict(rumpf=rumpf(),fluegel=stoff('fz_fluegel',(.50,.52,.54),.32,.15),metall=stoff('fz_metall',(.55,.56,.58),.25,.6),dunkel=stoff('fz_dunkel',(.02,.02,.022),.5));fb=[stoff(f'fz_f{i}',c,.25,0,.5) for i,c in enumerate([(.02,.09,.16),(.30,.33,.36),(.03,.20,.22),(.72,.73,.74),(.13,.16,.20),(.05,.12,.10)])]
    for m in list(ms.values())+fb:dunst(m)
    mo=[modell(c,ms) for c in fb];r=np.random.default_rng(7);n=0
    for (hx,hy),(nx,ny) in STELL:
        a=Vector((nx-hx,ny-hy));l=a.length;s=l/37.6;h=hoehe(nx-EC-a.x/2,ny-NC-a.y/2)
        if h is None:continue
        o=bpy.data.objects.new('fz',mo[int(r.integers(len(mo)))]);bpy.context.collection.objects.link(o);sw=.94 if l>50 else 1.;o.scale=(s,s*(1.02 if l>50 else 1.),s*sw);o.location=(nx-EC,ny-NC,h+.02);o.rotation_euler=(0,0,math.atan2(a.y,a.x));n+=1
    print('Flugzeuge BILDTEIL',n)
