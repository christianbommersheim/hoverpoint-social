# Flug durch das Objektiv: Ring, Linsen, Blende, Platine, Sensor. Hintergrund bleibt durchsichtig, dort setzt schnitt.py die Innenwelt ein.
# python linse.py BREITE SAMPLES ORDNER bilder
import sys,os,time,shutil;HIER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HIER)
from linse_welt import *
FPS=float(os.environ.get('FPS','24'));A0,A1=0.,45/24;SENS=15.;SW,SH=1.25,1.25/2.39;FOV=62.
def weg(t):
    u=min(1.06,max(0,(t-A0)/(A1-A0)));return -3.3+(SENS+3.3)*(.62*u+.38*u*u*u*(u*(u*6-15)+10)) if u<1 else SENS+(u-1)*20
if __name__=='__main__':
    BR,SPP,OUT,WAS=int(sys.argv[1]),int(sys.argv[2]),os.path.abspath(sys.argv[3]),sys.argv[4]
    bl=list(range(*map(int,WAS.split(':')))) if ':' in WAS else[int(x) for x in WAS.split(',')];bl=[f for f in bl if A0<=f/FPS<A1 and not os.path.exists(f'{OUT}/linse_{f:04d}.png')]
    if not bl:sys.exit()
    os.makedirs(OUT,exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;rn=random.Random(5);wo=D.worlds.new('w');sc.world=wo;wo.use_nodes=True;wo.node_tree.nodes['Background'].inputs[0].default_value=(.004,.007,.009,1)
    W=empty('achse');W.rotation_euler[0]=-math.pi/2   # lokale z-Achse zeigt nach +y
    AN=mat('eloxal','#14191c',.30,1.);AN2=mat('eloxal2','#2c3539',.22,1.);MS=mat('messing','#c08a3a',.22,1.);TU=mat('tk',em='#12c8e0',es=9);AM=mat('am',em='#ffae4a',es=10)
    def rohr(pr,m,n=160):return lathe('r',pr,m,n,W)
    def ring(r0,r1,z0,z1,m,n=160):
        o=[];v=[];f=[];pr=[(r0,z0),(r1,z0),(r1,z1),(r0,z1)];b0=.012
        pr=[(r0+b0,z0),(r1-b0,z0),(r1,z0+b0),(r1,z1-b0),(r1-b0,z1),(r0+b0,z1),(r0,z1-b0),(r0,z0+b0)]
        for r,z in pr:
            for i in range(n):a=2*math.pi*i/n;v.append((r*math.cos(a),r*math.sin(a),z))
        k=len(pr)
        for p in range(k):
            for i in range(n):j=(i+1)%n;f.append((p*n+i,((p+1)%k)*n+i,((p+1)%k)*n+j,p*n+j))
        q=mesh('ring',v,f,m,True,par=W);q.modifiers.new('e','EDGE_SPLIT').split_angle=math.radians(35);return q
    ring(1.32,1.75,-.25,.35,AN2);ring(1.24,1.33,-.10,.6,AN);ring(1.30,1.325,-.27,-.10,mat('ta','#0DB5CB',.25,.6))
    fo=D.fonts.load('/home/claude/fett.ttf');tx='HOVERPOINT   ·   24 MM   ·   1:1.8   ·   HOVERPOINT   ·   24 MM   ·   1:1.8   ·   '
    for i,ch in enumerate(tx):
        if ch==' ':continue
        a=-2*math.pi*i/len(tx);c=D.curves.new('t','FONT');c.body=ch;c.font=fo;c.size=.20;c.align_x='CENTER';c.extrude=.004;o=D.objects.new('t',c);bpy.context.collection.objects.link(o);c.materials.append(mat('gravur','#eef4f5',.5,em='#dff6fa',es=.7) if i==0 else D.materials['gravur']);o.location=(1.47*math.sin(-a),-.262,1.47*math.cos(-a));o.rotation_euler=(math.pi/2,-a,0) if False else (math.pi/2,0,0);o.rotation_euler=(__import__('mathutils').Euler((math.pi/2,0,0)).to_matrix().to_4x4()).to_euler();o.rotation_mode='XYZ';o.matrix_world=__import__('mathutils').Matrix.Translation((1.47*math.sin(-a),-.262,1.47*math.cos(-a)))@__import__('mathutils').Matrix.Rotation(-a,4,'Y')@__import__('mathutils').Matrix.Rotation(math.pi/2,4,'X')
    # Tubus mit Gewinde, Blendringen und Lichtfugen
    y=.6
    while y<12.6:
        r=1.24+.10*math.sin(y*.55);ring(r,1.6,y,y+.10,AN);ring(r+.09,1.6,y+.10,y+.22,AN2 if int(y*5)%4 else MS)
        y+=.22
    for i,z in enumerate((1.7,3.1,4.9,7.3,8.2,9.2,10.6,11.7)):ring(1.205,1.24,z,z+(.030 if i%3 else .05),TU if i%2 else AM,96)
    def glas(z,R,wo_,c,al):
        M=D.materials.new('glas');M.use_nodes=True;t=M.node_tree;t.nodes.clear();n=t.nodes.new;o=n('ShaderNodeOutputMaterial');mx=n('ShaderNodeMixShader');tr=n('ShaderNodeBsdfTransparent');gl=n('ShaderNodeBsdfGlossy');gl.inputs[0].default_value=(*lin(c),1);gl.inputs[1].default_value=.03;lw=n('ShaderNodeLayerWeight');lw.inputs[0].default_value=.45;m=n('ShaderNodeMath');m.operation='MULTIPLY_ADD';m.inputs[1].default_value=al;m.inputs[2].default_value=.035
        t.links.new(lw.outputs['Facing'],m.inputs[0]);t.links.new(m.outputs[0],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(gl.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0])
        v=[];f=[];nr,na=24,120
        for i in range(nr+1):
            for j in range(na):q=R*i/nr;a=2*math.pi*j/na;v.append((q*math.cos(a),q*math.sin(a),z-wo_*(1-(q/R)**2)))
        f=[(i*na+j,(i+1)*na+j,(i+1)*na+(j+1)%na,i*na+(j+1)%na) for i in range(nr) for j in range(na)];return mesh('glas',v,f,M,True,par=W)
    for z,w,c,al in((1.1,.55,'#b48cff',.55),(2.4,-.35,'#7dffd0',.45),(4.4,.40,'#ff9ad0',.50),(8.6,-.45,'#8fd8ff',.45),(9.7,.35,'#ffd27a',.40)):glas(z,1.3,w,c,al);ring(1.17,1.5,z-.05,z+.05,AN2)
    # Blende: neun Lamellen
    LAM=[];lm=mat('lamelle','#2a3135',.26,1.)
    for i in range(9):
        h=empty('h',W);h.location=(0,0,6.);h.rotation_euler[2]=2*math.pi*i/9;v=[];f=[];n=20
        for k in range(n+1):
            u=k/n*2-1
            for q in(0,1):v.append((u*1.35,q*1.25+(.10*u*u if q==0 else 0),(u*.055)))
        f=[(2*k,2*k+1,2*k+3,2*k+2) for k in range(n)];o=mesh('lam',v,f,lm,True,par=h);m=o.modifiers.new('s','SOLIDIFY');m.thickness=.012;LAM.append(o)
    ring(1.22,1.7,5.80,5.92,MS);ring(1.22,1.7,6.10,6.2,AN2)
    # Platine mit Sensorfenster
    PCB=mat('platine','#06323a',.35);v=[(-6,-6,13.6),(6,-6,13.6),(6,6,13.6),(-6,6,13.6),(-SW*1.5,-SH*1.9,13.6),(SW*1.5,-SH*1.9,13.6),(SW*1.5,SH*1.9,13.6),(-SW*1.5,SH*1.9,13.6)];mesh('pcb',v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],PCB,False,par=W)
    GO=mat('gold','#e8b04a',.18,1.);CH=mat('chip','#0a0c0d',.32);SI=mat('silber','#c4ced2',.2,1.)
    for i in range(330):
        a=rn.random()*6.28;q=rn.uniform(.8,4.5);x,y_=q*math.cos(a),q*math.sin(a)
        if abs(x)<SW*1.62 and abs(y_)<SH*2.1:continue
        w,h_=rn.choice([(.10,.05),(.16,.09),(.34,.26),(.05,.10)]);hh_=rn.uniform(.05,.16);box('c',w,h_,hh_,(x,y_,13.6-hh_/2),CH if w>.12 else SI,W,.006)
        if w>.3:
            for k in range(6):
                for s in(-1,1):box('p',.018,.05,.02,(x-.13+k*.052,y_+s*.15,13.58),GO,W,0)
    TR=mat('leiter','#2a8a86',.25,.8);LE=mat('puls',em='#25e6ff',es=8)
    for i in range(150):
        x,y_=rn.uniform(-3.5,3.5),rn.uniform(-2.4,2.4);l=rn.uniform(.3,1.6);hz=rn.random()<.5
        if abs(x)<SW*1.6+l/2*hz and abs(y_)<SH*2.05+l/2*(not hz):continue
        box('t',l if hz else .014,.014 if hz else l,.006,(x,y_,13.594),LE if rn.random()<.16 else TR,W,0)
    for s in(-1,1):
        box('rx',SW*2+.30,.12,.35,(0,s*(SH+.09),SENS-.1),AN2,W,.02);box('ry',.12,SH*2+.30,.35,(s*(SW+.09),0,SENS-.1),AN2,W,.02);box('lx',SW*2+.04,.012,.02,(0,s*(SH+.022),SENS-.27),TU,W,0);box('ly',.012,SH*2+.04,.02,(s*(SW+.022),0,SENS-.27),TU,W,0)
        for k in range(38):box('k',.030,.11,.03,(-SW+.03+k*(2*SW-.06)/37,s*(SH+.22),SENS-.30),GO,W,.003)
    # Schacht zwischen Platine und Sensor
    sv=[(sx*SW*1.5,sy*SH*1.9,13.6) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]+[(sx*(SW+.13),sy*(SH+.13),SENS) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))];mesh('schacht',sv,[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],AN,False,par=W)
    def li(loc,e,c,s=.4):l=D.lights.new('l','POINT');l.energy=e;l.color=lin(c);l.shadow_soft_size=s;o=D.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=loc;return o
    for y,c,e in((1.8,'#ffb060',26),(3.4,'#3fd8ff',30),(5.2,'#ff9a50',30),(7.2,'#ffd9a8',24),(10.2,'#3fd8ff',34),(12.6,'#ffc080',70)):li((.95*math.cos(y*2),y,.95*math.sin(y*2)),e*4.5,c,.10)
    li((-2.6,-2.6,2.2),900,'#ffdcb4',.7);li((2.8,-2.2,-.9),600,'#5fd0ff',.5);li((0,11.8,1.0),500,'#ffe0b8',.3);li((-1.,12.2,-.8),420,'#50d8ff',.3);MIT=li((0,0,0),40,'#ffffff',.25)
    cam=D.cameras.new('c');CO=D.objects.new('c',cam);bpy.context.collection.objects.link(CO);sc.camera=CO;cam.sensor_fit='HORIZONTAL';cam.angle=math.radians(FOV);cam.clip_start=.01;cam.dof.use_dof=False
    def pose(t):
        y=weg(t);u=(t-A0)/(A1-A0);CO.location=(.10*math.sin(y*.55)*(1-S(.7,.95,u)),y,.07*math.cos(y*.7)*(1-S(.7,.95,u)));CO.rotation_euler=(math.pi/2,.55*(1-S(.05,.9,u))-.0,0);MIT.location=(CO.location[0]+.3,y-.2,CO.location[2]+.3)
        # Blende springt auf, kurz bevor die Kamera ankommt
        of=.16+1.02*S(2.6,5.0,y)
        for o in LAM:o.location=(0,of,0);o.rotation_euler[2]=.45-.35*S(2.6,5.,y)
    S=lambda a,c,x:float(ss(a,c,x));r=sc.render;r.engine='CYCLES';c=sc.cycles;c.samples=SPP;c.use_denoising=True;c.max_bounces=5;c.transparent_max_bounces=14;c.sample_clamp_indirect=3;r.film_transparent=True;r.resolution_x=BR;r.resolution_y=round(BR/2.39/2)*2;r.use_motion_blur=True;import karte;karte.an(sc);r.motion_blur_shutter=.5;r.use_persistent_data=True;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.color_depth='16';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.55
    be=[CO,MIT,*LAM]
    for f in bl:
        t0=time.time()
        for o in be:o.animation_data_clear()
        for k in(-1,1,0):
            pose((f+k)/FPS)
            for o in be:
                for p in('location','rotation_euler'):o.keyframe_insert(p,frame=10+k)
        sc.frame_set(10);r.filepath=f'/tmp/linse_{os.getpid()}.png';bpy.ops.render.render(write_still=True);shutil.copyfile(r.filepath,f'{OUT}/linse_{f:04d}.t');os.replace(f'{OUT}/linse_{f:04d}.t',f'{OUT}/linse_{f:04d}.png');print('BILD',f,round(time.time()-t0,1),flush=True)
