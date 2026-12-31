import os,sys;from heli import *
def start(rot=-60,ex=-.45,sp=96,B=720,H=1280):
    bpy.ops.wm.read_factory_settings(use_empty=True);so=himmel(rot);s=bildner(B,H,sp,ex);bpy.context.scene.frame_set(1);bpy.context.scene.render.motion_blur_shutter=.5
    l=bpy.data.lights.new('so','SUN');l.energy=2.6;l.color=(1,.72,.42);l.angle=math.radians(1.5);o=bpy.data.objects.new('so',l);bpy.context.collection.objects.link(o);o.rotation_euler=(-so).to_track_quat('-Z','Y').to_euler();return s,so
def props(neu,om=1.1):
    for o in neu:
        if o.name.startswith('propeller'):
            o.rotation_mode='XYZ';z=o.rotation_euler[2]
            for k in(-1,0,1,2):o.rotation_euler[2]=z+om*k*(1 if ('vorn_l' in o.name or 'hinten_r' in o.name) else -1);o.keyframe_insert('rotation_euler',frame=1+k)
            for l in o.animation_data.action.layers:
                for st in l.strips:
                    for b in st.channelbags:
                        for c in b.fcurves:
                            for p in c.keyframe_points:p.interpolation='LINEAR'
def asset(n):
    with bpy.data.libraries.load(f'/home/claude/ph/{n}/{n}.blend') as (a,b):b.objects=a.objects
    return [o for o in b.objects if o and o.type=='MESH']
def wiese(bereich,n,frei=None,seed=1,gr=(.8,1.35),blumen=60):
    import random;rr=random.Random(seed);X=[o for o in asset('grass_medium_01') if o.name.endswith('LOD0') and 'geonodes' not in o.name and any(k in o.name for k in('mid','small','large','tall_c'))]+[o for o in asset('grass_medium_02') if o.name[-2:] in('_a','_b')];Bl=[o for o in asset('dandelion_01') if o.name.endswith('LOD0')];0 and print('gras',[(o.name,[round(d,2) for d in o.dimensions]) for o in X],[(o.name,[round(d,2) for d in o.dimensions]) for o in Bl])
    x0,x1,y0,y1=bereich
    for i in range(n+blumen):
        x,y=rr.uniform(x0,x1),rr.uniform(y0,y1)
        if frei and frei(x,y):continue
        q=rr.choice(X if i<n else Bl);o=bpy.data.objects.new('g',q.data);bpy.context.collection.objects.link(o);s=rr.uniform(*gr);o.scale=(s,s,s*rr.uniform(.9,1.2));o.location=(x,y,-.01);o.rotation_euler=(rr.uniform(-.1,.1),rr.uniform(-.1,.1),rr.random()*6.28)
    er=mat('erde',(.045,.05,.018),.95);ob=obj('boden',[(-3,-5.5,-.01),(3,-5.5,-.01),(3,3,-.01),(-3,3,-.01)],[(0,1,2,3)],er)
def stoff():
    # Jacke gedeckter: dunkles Petrolgrau statt Tuerkis
    for n,sa,va in(('p_jacke',.42,.50),('p_jd',.40,.62)):
        m=bpy.data.materials[n];p=pr(m);i=p.inputs['Base Color'];h=N(m,'ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sa;h.inputs['Value'].default_value=va
        if i.is_linked:q=i.links[0].from_socket;L(m,q,h.inputs['Color'])
        else:h.inputs['Color'].default_value=i.default_value
        L(m,h.outputs[0],i)
def ohnekopf(G):
    for n in('Kappe','Schirm','Augel','Auger','Brauen','Haar','Sphere'):
        if n in G:G[n].hide_render=True
BI=os.environ.get('BI','/home/claude/hoverpoint-social/werkstatt/teilbare-reels/img/uhr/flug_laeuft.png');SP=int(os.environ.get('SP',96));W_=int(os.environ.get('W',720));HH=W_*16//9
def bild(k,aus):
    s,so=start(sp=SP,B=W_,H=HH);G=None;0
    if k in'BCDEG':
        G=pilot('/tmp/fern.png')
        if k!='B' and k!='G':ohnekopf(G)
        stoff()
        U=uhr({'D':'schirm/meldung.png','E':'schirm/verkehr_2300.png'}.get(k,'schirm/flug.png'),hell=float(os.environ.get('HELL',2.4)));x,y,n,c=anlegen(U,G);z=U.matrix_world.translation+n*.009
        if k in'CDE':haare(G,U)
    if k=='A':
        D,L_=drohne();props(L_);D.location=(0,-1.05,2.02);D.rotation_euler=(-.05,.06,.62);s(aus,(.05,.12,1.90),(-.01,-1.05,2.09),58,2.8,mb=True,fok=(.05,-.93,2.0))
    if k=='B':
        D,L_=drohne();props(L_);D.location=(-.62,-7,2.75);D.rotation_euler=(-.06,.04,-2.5);s(aus,(.42,1.25,1.60),(.02,-.4,1.60),44,2.8,mb=True,fok=(0,0,1.5))
    if k=='C':
        s(aus,(.02,-.215,1.63),(.088,-.335,1.10),38,4,oben=(0,-1,0),fok=(.05,-.36,1.13))
    if k=='D':
        s(aus,z+n*.25-y*.13-x*.01,z+x*.014-y*.002,62,4,oben=y+x*.10,fok=z)
    if k=='E':
        s(aus,z+n*.140-y*.052+x*.010,z+x*.003-y*.001,52,5.6,oben=y,fok=z)
    if k=='F':
        H,rt,tr=heli(.4);drehen(rt,tr);H.location=(-1.5,-95,15.5);H.rotation_euler=(-.12,.10,.28);s(aus,(0,0,1.7),(0,-95,14),72,5.6,mb=True)
    if k=='G':
        H,rt,tr=heli(.9);drehen(rt,tr);H.location=(-2.5,-34,18.5);H.rotation_euler=(-.10,.20,.55);s(aus,(.52,1.35,1.18),(.0,-1.2,1.86),34,3.5,mb=True,fok=(0,0,1.5))
    if k=='H':
        wiese((-1.7,1.7,-6.2,.1),6200,frei=lambda x,y:math.hypot(x,y+1.55)<.47 or math.hypot(x-.12,y+.2)<.42,gr=(.55,.95));pa=mat('pad',(.75,.13,.02),.7);pw=mat('padw',(.75,.75,.72),.7);dreh('p1',[(0,.012),(.39,.012),(.40,.006),(.40,.0)],pa,None,96);dreh('p2',[(.30,.0125),(.33,.0125)],pw,None,96)
        for q in('p1','p2'):bpy.data.objects[q].location=(0,-1.55,0)
        D,L_=drohne();D.rotation_euler=(0,0,.55);D.location=(0,-1.55,0);D.location.z=.0127+.0180;[setattr(o.location,'z',o.location.z+.0068/D.scale[0]) for o in L_ if o.name=='netz_gimbal'];H,rt,tr=heli(.2);drehen(rt,tr);H.location=(6,-85,24);H.rotation_euler=(-.10,-.10,.95);s(aus,(.12,-.28,.27),(.0,-1.55,.36),40,3.5,mb=True,fok=(0,-1.45,.1))
if __name__=='__main__':
    for k in sys.argv[1]:bild(k,f'/tmp/s_{k}.png')
