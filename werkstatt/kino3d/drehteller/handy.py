# App-Momente: Handy mit echten Bildschirmen, dazu herausgeloeste Karten. Durchsichtiger Hintergrund.
# python handy.py p1|p2|p3|p4 BREITE SAMPLES ORDNER bilder
import sys,os,time;HIER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HIER)
from welt import *
from PIL import Image,ImageDraw,ImageFilter
FPS=24;B=60/116.2;DAUER=12*B;W0,H0=1280,2856;S=lambda a,c,x:float(ss(a,c,x))
def feder(t,f=9.,d=6.):return 0 if t<=0 else 1-math.exp(-d*t)*(math.cos(f*t)+d/f*math.sin(f*t))
def schuss(n):
    i=Image.open(f'{HIER}/app/{n}').convert('RGB');d=ImageDraw.Draw(i);px=i.getpixel((1180,72));d.rectangle((1225,40,1279,110),fill=i.getpixel((1200,90)));return i
KA={'p1':[('de-02-briefing.png',(30,905,1250,1414),(-.02,.12),1.12,2.55)],
    'p2':[('de-04-wetter.png',(59,1095,1221,1473),(-.03,.24),1.12,1.25),('de-04-wetter.png',(59,1992,1221,2654),(-.03,-.26),.92,3.0)],
    'p3':[('de-05-regeln.png',(50,389,1226,558),(-.03,.32),1.10,1.0),('de-05-regeln.png',(40,1700,1240,1905),(-.03,.07),1.10,2.3),('de-05-regeln.png',(56,2318,1256,2494),(-.03,-.18),1.10,3.4)],'p4':[]}
def rund(i,r):
    m=Image.new('L',(i.width*2,i.height*2));ImageDraw.Draw(m).rounded_rectangle((0,0,i.width*2-1,i.height*2-1),r*2,fill=255);i=i.convert('RGBA');i.putalpha(m.resize(i.size,Image.LANCZOS));return i
if __name__=='__main__':
    MODE,BR,SPP,OUT,WAS=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]),sys.argv[5];N=round(DAUER*FPS)
    bl=list(range(*map(int,WAS.split(':')))) if ':' in WAS else[int(x) for x in WAS.split(',')];os.makedirs(OUT,exist_ok=True);bl=[f for f in bl if f<=N and not os.path.exists(f'{OUT}/{MODE}_{f:04d}.png')]
    if not bl:sys.exit()
    T=f'/tmp/handy_{MODE}';os.makedirs(T,exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;wo=D.worlds.new('w');sc.world=wo;wo.use_nodes=True;wo.node_tree.nodes['Background'].inputs[0].default_value=(.10,.12,.14,1)
    def bildmat(n,file,alpha=False,glas=False):
        M=D.materials.new(n);M.use_nodes=True;t=M.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');i=t.nodes.new('ShaderNodeTexImage');i.image=D.images.load(file);i.extension='EXTEND';e=t.nodes.new('ShaderNodeEmission');t.links.new(i.outputs[0],e.inputs[0]);src=e.outputs[0]
        if glas:g=t.nodes.new('ShaderNodeBsdfGlossy');g.inputs[1].default_value=.06;g.inputs[0].default_value=(.35,.35,.35,1);f=t.nodes.new('ShaderNodeFresnel');f.inputs[0].default_value=1.35;m=t.nodes.new('ShaderNodeMixShader');t.links.new(f.outputs[0],m.inputs[0]);t.links.new(src,m.inputs[1]);t.links.new(g.outputs[0],m.inputs[2]);src=m.outputs[0]
        if alpha:tr=t.nodes.new('ShaderNodeBsdfTransparent');m=t.nodes.new('ShaderNodeMixShader');t.links.new(i.outputs[1],m.inputs[0]);t.links.new(tr.outputs[0],m.inputs[1]);t.links.new(src,m.inputs[2]);src=m.outputs[0]
        t.links.new(src,o.inputs[0]);return M,i,e
    def flaeche(n,w,h,mt,par,z=0):
        o=mesh(n,[(-w/2,-h/2,z),(w/2,-h/2,z),(w/2,h/2,z),(-w/2,h/2,z)],[(0,1,2,3)],mt,False,par=par);u=o.data.uv_layers.new();[setattr(u.data[i],'uv',q) for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)])];return o
    TI=mat('titan','#6b757a',.24,1.);DU=mat('dunkel','#040506',.12);PW,PH=.72,.72*H0/W0
    def handy(file):
        g=empty('handy');box('rahmen',PW+.046,PH+.046,.060,(0,0,-.032),TI,g,.055);k=box('glas',PW+.030,PH+.030,.060,(0,0,-.0305),DU,g,.050)
        for o in g.children:
            m=o.modifiers['b'];m.segments=8;m.width=.029 if o.name.startswith('rahmen') else .028
        # Ecken des Umrisses runden
        for o,r in((g.children[0],.105),(k,.098)):
            w_=(PW+(.046 if o.name.startswith('rahmen') else .030))/2;h_=(PH+(.046 if o.name.startswith('rahmen') else .030))/2;v=[];n=14
            for z in(-.030,.030):
                for cx,cy,a0 in((w_-r,h_-r,0),(-w_+r,h_-r,90),(-w_+r,-h_+r,180),(w_-r,-h_+r,270)):
                    for q in range(n+1):a=math.radians(a0+90*q/n);v.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
            c=len(v)//2;f=[tuple(range(c))[::-1],tuple(range(c,2*c))]+[(i,(i+1)%c,c+(i+1)%c,c+i) for i in range(c)];me=D.meshes.new('u');me.from_pydata(v,[],f);me.materials.append(o.data.materials[0]);o.data=me;m=o.modifiers['b'];m.width=.010;m.segments=4;m.limit_method='ANGLE';m.angle_limit=math.radians(40);[setattr(p,'use_smooth',False) for p in me.polygons]
        M,i,e=bildmat('schirm',file,True,True);flaeche('schirm',PW,PH,M,g,.0012);box('taste',.010,.16,.022,(PW/2+.025,.26,-.032),TI,g,.004);return g,i
    def speichern(im,p):rund(im,118).save(p,compress_level=1)
    def fl(loc,w,h,e,c):l=D.lights.new('l','AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=e;l.color=lin(c);o=D.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    fl((-2.6,1.8,2.2),.6,2.4,70,'#ffe2c0');fl((2.8,.6,1.2),.5,2.6,60,'#9fe4ff');fl((0,3,1.5),3,.6,40,'#ffffff')
    karten=[]
    for k,(n,b_,pos,br,t0) in enumerate(KA[MODE]):
        i=schuss(n).crop(b_)
        if MODE=='p3':q_=Image.new('RGB',(i.width+70,i.height+56),i.getpixel((i.width-4,4)));q_.paste(i,(35,28));i=q_
        p=f'{T}/karte{k}.png';rund(i,46).save(p);h=br*i.height/i.width;g=empty('karte');M,_,e=bildmat('karte',p,True);flaeche('k',br,h,M,g)
        # weicher Schatten als eigene Flaeche
        pw,ph=int(500*(br+.4)),int(500*(h+.4));sh=Image.new('L',(pw,ph));ImageDraw.Draw(sh).rounded_rectangle((100,100,pw-100,ph-100),24,fill=150);sh=sh.filter(ImageFilter.GaussianBlur(34));a=Image.new('RGBA',(pw,ph),(0,8,10,255));a.putalpha(sh);q=f'{T}/schatten{k}.png';a.save(q);M2,_,_2=bildmat('schatten',q,True);flaeche('s',br+.4,h+.4,M2,g,-.03);karten.append((g,pos,t0,h))
    if MODE!='p4':
        base={'p1':'de-01-karte.png','p2':'de-04-wetter.png','p3':'de-05-regeln.png'}[MODE];A=schuss(base);C2=schuss('de-02-briefing.png') if MODE=='p1' else None;speichern(A,f'{T}/s.png');HA=[handy(f'{T}/s.png')]
    else:
        HA=[]
        for k,n in enumerate(('de-08-erlaubnisse.png','de-04-wetter.png','de-03-start.png','de-01-karte.png','de-05-regeln.png')):
            i=schuss(n);
            speichern(i,f'{T}/s{k}.png');HA.append(handy(f'{T}/s{k}.png'))
    cam=D.cameras.new('c');CO=D.objects.new('c',cam);bpy.context.collection.objects.link(CO);sc.camera=CO;cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.angle=math.radians(24)
    def pose(t):
        aus=S(DAUER-.42,DAUER-.02,t)**1.6
        if MODE!='p4':
            e=feder(t-.05,6.,5.2);g=HA[0][0];hub={'p1':.10*S(1.7,2.7,t)-.0,'p2':.0+.20*S(2.7,3.5,t),'p3':.0+.30*S(2.1,2.9,t)}[MODE]
            g.location=(.83+1.5*(1-e)+1.8*aus,-.27+hub-.25*(1-e)+.012*math.sin(t*1.3),.0);g.rotation_euler=(-.04+.02*math.sin(t*.9),-.22-1.25*(1-e)+.10*S(0,DAUER,t)+.9*aus,.035+.02*math.sin(t*.7)+.25*(1-e))
            for g,p,t0,h in karten:
                q=feder(t-t0,8.,6.5);s=max(.001,q*(1-aus));g.scale=(s,)*3;g.location=(p[0]+(.62-p[0])*(1-min(1,max(0,q)))+1.2*aus,p[1]+(-.05-p[1])*.4*(1-min(1,max(0,q)))+.006*math.sin(t*1.6+t0),.20+.10*q);g.rotation_euler=(0,.10-.25*(1-min(1,max(0,q)))+.02*math.sin(t*.8),0)
            CO.location=(.03*math.sin(t*.5),.02,2.98-.10*S(0,DAUER,t))
        else:
            for k,(g,_) in enumerate(HA):
                d=k-2;e=feder(t-.05-.12*abs(d),6.,5.4);g.location=(d*.80*e,-.10-.05*abs(d)-1.9*(1-e)+.014*math.sin(t*1.2+k),-.24*abs(d)-.02);g.rotation_euler=(-.03,-d*.26*e,-d*.03)
            CO.location=(.10*math.sin(t*.35),.0,4.75-.22*S(0,DAUER,t))
        CO.rotation_euler=(0,0,0)
    def bildschirm(t):
        if MODE!='p1':return
        im=A.copy();u=S(1.55,2.15,t);TX,TY=520,1385
        if t>.95 and u<1:
            r=int(40+150*S(1.0,1.5,t));a=1-S(1.15,1.6,t);la=Image.new('L',im.size);d=ImageDraw.Draw(la);d.ellipse((TX-r,TY-r,TX+r,TY+r),fill=int(150*a));d.ellipse((TX-34,TY-34,TX+34,TY+34),fill=int(235*S(.95,1.05,t)*a));im.paste((13,181,203),(0,0),la)
        if u>0:
            yk=708;y=int(H0-(H0-yk)*u);d2=Image.blend(im,Image.new('RGB',im.size,(40,38,40)),.50*u);bl_=C2.crop((0,yk,W0,H0));m=Image.new('L',bl_.size);ImageDraw.Draw(m).rounded_rectangle((0,0,W0,H0),90,fill=255);d2.paste(bl_.crop((0,0,W0,H0-y)),(0,y),m.crop((0,0,W0,H0-y)));im=d2 if u<1 else C2
        speichern(im,f'{T}/s.png');HA[0][1].image.reload()
    r=sc.render;r.engine='CYCLES';c=sc.cycles;c.samples=SPP;c.use_denoising=False;c.max_bounces=3;c.transparent_max_bounces=12;r.film_transparent=True;r.resolution_x=BR;r.resolution_y=round(BR/2.39/2)*2;r.use_motion_blur=True;r.motion_blur_shutter=.5;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.color_depth='8';sc.view_settings.view_transform='Standard'
    be=[CO,*[g for g,_ in HA],*[k[0] for k in karten]]
    for f in bl:
        t0=time.time();t=f/FPS;bildschirm(t)
        for o in be:o.animation_data_clear()
        for k in(-1,1,0):
            pose(t+k/FPS)
            for o in be:
                for p in('location','rotation_euler','scale'):o.keyframe_insert(p,frame=10+k)
        for g,p,t1,h in karten:
            for o in g.children:o.hide_render=t<t1-.02
        sc.frame_set(10);r.filepath=f'{OUT}/_{MODE}.png';bpy.ops.render.render(write_still=True);os.rename(r.filepath,f'{OUT}/{MODE}_{f:04d}.png');print('BILD',f,round(time.time()-t0,1),flush=True)
