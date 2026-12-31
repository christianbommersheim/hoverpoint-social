# Hoverpoint-Drohne: eigenes Modell einer klappbaren Kameradrohne (kein Nachbau eines Herstellermodells). Breite rund 1, Nase nach +y
from welt import *
def extr(name,qs,mt,par,sub=2,bev=0):
    "Koerper aus Querschnitten: qs=[(y,halbe Breite,z unten,z oben,Rundung)]"
    n=40;v=[];f=[]
    for y,w,zu,zo,e in qs:
        zc,zh=(zu+zo)/2,(zo-zu)/2
        for j in range(n):
            p=2*math.pi*j/n;c,s=math.cos(p),math.sin(p);v.append((w*math.copysign(abs(c)**e,c),y,zc+zh*math.copysign(abs(s)**e,s)))
    for i in range(len(qs)-1):
        for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    f+=[tuple(range(n)),tuple((len(qs)-1)*n+j for j in range(n))[::-1]]
    o=mesh(name,v,f,mt,True,par=par);m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=sub;return o
def korn(M,sc,st,dist=.002):
    "feine Spritzguss-Struktur und leicht wechselnde Rauheit"
    t=M.node_tree;b=t.nodes['Principled BSDF'];n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=3;co=t.nodes.new('ShaderNodeTexCoord');u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=st;u.inputs['Distance'].default_value=dist
    n2=t.nodes.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=9;n2.inputs['Detail'].default_value=6;mr=t.nodes.new('ShaderNodeMapRange');r=b.inputs['Roughness'].default_value
    for i,v in enumerate((.35,.65,r*.82,min(1,r*1.22))):mr.inputs[i+1].default_value=v
    for a,c in((co.outputs['Object'],n.inputs['Vector']),(n.outputs[0],u.inputs['Height']),(u.outputs[0],b.inputs['Normal']),(co.outputs['Object'],n2.inputs['Vector']),(n2.outputs[0],mr.inputs[0]),(mr.outputs[0],b.inputs['Roughness'])):t.links.new(a,c)
    return M
def drohne(par=None):
    g=empty('drohne',par)
    G=korn(mat('graphit','#7d878b',.40,**{'Coat Weight':.12,'Coat Roughness':.3}),420,.10);G2=korn(mat('graphit2','#2c3336',.5),420,.14);K=korn(mat('schwarz','#0b0d0e',.5),300,.1);FU=mat('fuge','#020303',.9)
    AL=mat('alu','#a9b2b6',.24,1);AD=mat('aludunkel','#4a5256',.28,1);T=mat('tuerkis','#0DB5CB',.32);GL=mat('glas','#020406',.02,**{'Coat Weight':1.,'Coat Roughness':.02});VI=mat('verguet','#1a0f3a',.05,.6)
    # Rumpf: Keilform mit flacher Nase, Oberschale, Fuge, Unterschale
    extr('unten',[(-.235,.052,-.030,.010,.75),(-.225,.070,-.040,.012,.7),(-.12,.083,-.050,.012,.62),(.04,.080,-.050,.012,.62),(.15,.066,-.040,.012,.62),(.205,.052,-.020,.012,.7),(.214,.040,-.010,.009,.8),(.2155,.020,-.004,.006,.9),(.2156,.002,.0005,.0015,1)],G2,g)
    extr('fuge',[(-.232,.066,.006,.018,.7),(-.12,.0815,.006,.018,.62),(.04,.0785,.006,.018,.62),(.15,.0645,.006,.018,.62),(.206,.046,.006,.018,.7)],FU,g)
    extr('oben',[(-.238,.050,.016,.050,.75),(-.226,.070,.014,.064,.7),(-.12,.0835,.014,.074,.6),(-.02,.081,.014,.072,.6),(.08,.074,.014,.058,.62),(.17,.060,.014,.040,.66),(.212,.046,.014,.028,.72),(.2165,.034,.0165,.0255,.8),(.2172,.004,.0205,.0215,1)],G,g)
    # Akku mit Fuge, Taste, Leuchtpunkten
    extr('akkuF',[(-.246,.046,.020,.064,.7),(-.13,.058,.022,.0785,.55),(-.040,.056,.022,.0765,.6)],FU,g);extr('akku',[(-.252,.043,.022,.062,.72),(-.236,.052,.022,.074,.62),(-.13,.0555,.022,.0815,.52),(-.048,.0535,.022,.0790,.58)],G2,g)
    kn=lathe('taste',[(.0085,0),(.0085,.0018),(.0065,.0022)],AL,32,g);kn.location=(0,-.150,.0810)
    for i in range(4):
        a=lathe('ld',[(.0022,0),(.0022,.0009)],mat('ldm',em='#bff8ff',es=9),12,g);a.location=(-.0135+i*.009,-.125,.0812)
    for s in(-1,1):
        box('zier',.0022,.090,.0045,(s*.0800,-.020,.040),T,g,.001).rotation_euler=(0,-s*.12,0)
        for i in range(7):box('luft',.004,.0045,.018,(s*.0815,-.090+i*.0092,-.018),FU,g,.001)
        for y in(-.19,.12):
            q=lathe('schr',[(.0040,0),(.0040,.0012),(.0024,.0012),(.0024,-.001)],AD,20,g);q.location=(s*.045,y,-.0485 if y<0 else -.0405);q.rotation_euler[0]=math.pi
    for i in range(9):box('rippe',.066-.002*i,.0022,.0035,(0,.030+i*.0095,.0675-.00028*i*i-.0012*i),FU,g,.0006)
    # Sensoren vorn, hinten, unten
    for x in(-.034,.034):
        for y,r in((.2095,-1),(-.2475,1)):
            z=.024 if r<0 else .036;x2=x*(1 if r<0 else .55);h=lathe('sr',[(.0105,-.004),(.0105,.0022),(.0085,.0030),(.0080,.0012)],K,32,g);h.location=(x2,y,z);h.rotation_euler[0]=r*math.pi/2;l=lathe('sl',[(.0080,.0012),(.0066,.0026),(.0030,.0034),(.0004,.0036)],GL,32,h)
    for x,y in((-.026,-.07),(.026,-.07),(-.026,-.02),(.026,-.02)):
        h=lathe('su',[(.0095,0),(.0095,.003),(.004,.005)],GL,24,g);h.location=(x,y,-.050);h.rotation_euler[0]=math.pi
    # Arme mit Gelenk, Verjuengung, Motor
    props=[]
    for sx in(-1,1):
        for sy in(-1,1):
            p=Vector((sx*(.335 if sy>0 else .325),.255 if sy>0 else -.235,.030 if sy>0 else .006));q=Vector((sx*.076,.120 if sy>0 else -.105,.018 if sy>0 else -.014))
            ge=lathe('gelenk',[(.018,-.024),(.0215,-.021),(.0215,.021),(.019,.0245),(.010,.0245),(.0095,.0235)],G2,48,g);ge.location=q;dk=lathe('gd',[(.0092,.0238),(.0092,.0252),(.0045,.0252),(.0040,.0236)],AL,32,ge)
            lathe('gf',[(.0218,-.0012),(.0218,.0012)],FU,48,ge)
            d=p-q;L=d.length;n=30;v=[];f=[]
            for i in range(15):
                u=i/14;w=.0185*(1-u)+.0115*u+.007*math.exp(-((u-1)/.08)**2);h=.0165*(1-u)+.0115*u+.004*math.exp(-((u-1)/.08)**2);bo=.010*math.sin(math.pi*u)
                for j in range(n):
                    a=2*math.pi*j/n;c,s=math.cos(a),math.sin(a);v.append((w*math.copysign(abs(c)**.7,c),L*u,h*math.copysign(abs(s)**.7,s)+bo))
            for i in range(14):
                for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
            ar=mesh('arm',v,f,G,True,par=g);ar.location=q;ar.rotation_euler=d.to_track_quat('Y','Z').to_euler()
            box('azier',.0225,.004,.0215,(0,L*.80,.006),T,ar,.003)
            mo=empty('mo',g);mo.location=p
            lathe('halter',[(.017,-.026),(.0235,-.021),(.0250,-.004),(.0250,.006),(.0235,.0075)],G2,56,mo);lathe('stator',[(.0205,.0075),(.0205,.0115)],mat('kupfer','#8a4a22',.35,1),56,mo)
            e=empty('prop',mo);e.location=(0,0,.0115);lathe('glocke',[(.0232,0),(.0240,.0012),(.0240,.0125),(.0222,.0155),(.0150,.0170),(.0075,.0172),(.0070,.0215),(.0055,.0225)],AD,64,e)
            for i in range(9):
                a=2*math.pi*i/9;s=box('schlitz',.0062,.0030,.0010,(.0178*math.cos(a),.0178*math.sin(a),.0163),FU,e,.0006,a);s.rotation_euler=(0,.35,a) if False else (0,0,a)
            # Klappblaetter: Profil mit Schraenkung und hochgezogener, heller Spitze
            for k in(0,1):
                st=26;m=10;v=[];f=[]
                for i in range(st):
                    u=i/(st-1);r=.010+.172*u;ch=.0085+.0215*math.sin(min(1,u*2.1)*math.pi/2)*(1-.62*u**1.8)
                    if u>.93:ch*=math.sqrt(max(.03,1-((u-.93)/.07)**2))
                    tw=math.radians(24*(1-u)+7);sw=.010*u*u-.004*u;lift=.0055+.006*u**2
                    for j in range(m):
                        a=2*math.pi*j/m;x=ch*.5*math.cos(a);z=ch*.055*math.sin(a)+.05*ch*(1-(2*x/ch)**2);v.append((r,sw+x*math.cos(tw),.018+lift+z+x*math.sin(tw)*(1 if sx*sy>0 else -1)))
                for i in range(st-1):
                    for j in range(m):f.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
                bl=mesh('blatt',v,f,K,True,par=e);bl.rotation_euler[2]=math.pi*k+.0;me=bl.data;me.materials.append(mat('spitze','#c9d3d6',.4))
                for pi,po in enumerate(me.polygons):po.material_index=1 if pi//m>=st-4 else 0
                kl=lathe('klapp',[(.0062,.014),(.0066,.0155),(.0066,.0245),(.0050,.0262)],K,28,e);kl.location=(.0105*(1 if k==0 else -1),0,0);lathe('ks',[(.0030,.0262),(.0030,.0268)],AL,20,kl)
            props.append((e,sx*sy))
            fu=lathe('fuss',[(.0040,-.066),(.0068,-.063),(.0085,-.030),(.0110,-.022)] if sy>0 else [(.0045,-.044),(.0070,-.041),(.0090,-.026),(.0110,-.020)],G2,28,mo);lathe('gummi',[(.0030,-.0685 if sy>0 else -.0465),(.0052,-.066 if sy>0 else -.044),(.0052,-.062 if sy>0 else -.041)],K,24,mo)
            le=lathe('led',[(.0130,-.0275),(.0120,-.0300),(.0050,-.0315)],mat('led',em='#35ff8a' if sy<0 else '#eaf6ff',es=26 if sy<0 else 34),28,mo)
    # 3-Achs-Gimbal: Daempferplatte, Giergelenk, Rollarm, Nickarm, Kamera
    gi=empty('gimbal',g);gi.location=(0,.196,-.020)
    box('platte',.062,.034,.0035,(0,-.014,.006),G2,gi,.0015)
    for x in(-.024,.024):
        for y in(-.026,-.003):d=lathe('daempf',[(.0040,-.001),(.0055,.0025),(.0040,.0055)],K,20,gi);d.location=(x,y,.0065)
    ya=lathe('gier',[(.0125,-.014),(.0140,-.012),(.0140,.004)],AD,40,gi);ya.location=(0,-.010,0)
    box('ra1',.011,.030,.010,(0,-.022,-.018),G,gi,.003);ro=lathe('roll',[(.0145,0),(.0155,.0015),(.0155,.011),(.0135,.013)],AD,48,gi);ro.location=(0,-.026,-.030);ro.rotation_euler[0]=-math.pi/2
    box('arm1',.074,.008,.012,(0,-.010,-.030),G,gi,.003)
    for s in(-1,1):
        box('arm2',.006,.034,.013,(s*.037,.005,-.030),G,gi,.0028);n=lathe('nick',[(.0125,0),(.0135,.0012),(.0135,.0065),(.0110,.0080)],AD if s>0 else G2,44,gi);n.location=(s*.0395,.018,-.030);n.rotation_euler[1]=s*math.pi/2
    ka=empty('kamera',gi);ka.location=(0,.018,-.030);box('kopf',.056,.036,.040,(0,.000,0),G2,ka,.0075);box('front',.050,.004,.034,(0,.0185,0),K,ka,.006)
    ob=empty('ob',ka);ob.location=(-.004,.0195,0);ob.rotation_euler[0]=-math.pi/2
    lathe('tubus',[(.0155,0),(.0155,.0065),(.0148,.0078),(.0132,.0078),(.0122,.0050),(.0112,.0045),(.0108,.0020)],K,64,ob);lathe('zierr',[(.0157,.0022),(.0157,.0032)],T,64,ob);lathe('ring',[(.0133,.0079),(.0136,.0081),(.0140,.0081),(.0143,.0079)],AL,64,ob)
    lathe('linse',[(.0110,.0040),(.0095,.0058),(.0065,.0070),(.0030,.0075),(.0002,.0076)],GL,56,ob)
    z=lathe('tele',[(.0050,0),(.0050,.0022),(.0038,.0024)],K,32,ka);z.location=(.0175,.0195,.009);z.rotation_euler[0]=-math.pi/2;lathe('tl',[(.0037,.0012),(.0022,.0022),(.0002,.0025)],GL,28,z)
    z=lathe('laser',[(.0032,0),(.0032,.0016)],VI,24,ka);z.location=(.0175,.0195,-.008);z.rotation_euler[0]=-math.pi/2
    return g,props,gi
if __name__=='__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;wo=D.worlds.new('w');sc.world=wo;wo.use_nodes=True;wo.node_tree.nodes['Background'].inputs[0].default_value=(.02,.028,.034,1)
    g,pr,gi=drohne();[setattr(e,'rotation_euler',(0,0,.7*i+.4)) for i,(e,s) in enumerate(pr)];mesh('b',[(-4,-4,-.075),(4,-4,-.075),(4,4,-.075),(-4,4,-.075)],[(0,1,2,3)],mat('bo','#1a2023',.35))
    def fl(loc,w,h,e,c):
        l=D.lights.new('l','AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=e;l.color=lin(c);o=D.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    fl((-1.6,-1.0,1.2),.5,1.6,26,'#ffd9b0');fl((1.6,.6,.9),.3,1.6,22,'#7fdcff');fl((0,.8,1.8),1.4,.5,16,'#ffffff')
    c=D.cameras.new('c');co=D.objects.new('c',c);bpy.context.collection.objects.link(co);sc.camera=co;c.lens=60;c.dof.use_dof=True
    r=sc.render;r.engine='CYCLES';sc.cycles.samples=64;sc.cycles.use_denoising=True;r.resolution_x=1000;r.resolution_y=560;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.6
    for i,(l,z) in enumerate([((.75,1.35,.42),(0,.02,0)),((.17,.62,.0),(0,.15,-.03)),((-.9,-1.2,.75),(0,0,0))]):
        co.location=l;co.rotation_euler=(Vector(z)-Vector(l)).to_track_quat('-Z','Y').to_euler();c.dof.focus_distance=(Vector(l)-Vector((0,.2,-.03) if i<2 else (0,0,0))).length;c.dof.aperture_fstop=5.6 if i!=1 else 7;r.filepath=sys.argv[1]+f'/dr{i}.png';bpy.ops.render.render(write_still=True)
