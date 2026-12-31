# Wärmebild der Drohne: Kitz als warmer Fleck im kühlen Gras. python3 kitz_waerme.py prev 11 | film
import bpy,math,random,sys,os,numpy as np
from mathutils import Vector
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter,zoom
FPS=24;A,B=round(4*1.96721*24)+1,0;F0,F1=round(10.3*24)+1,round(12.8*24)
bpy.ops.wm.open_mainfile(filepath='/home/claude/mh/kitz2.blend');S=bpy.context.scene;D=bpy.data
for o in list(D.objects):
  if o.type not in('MESH','EMPTY') or o.name.startswith(('Plane','plane','boden')):D.objects.remove(o)
def em(n,v):
  m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(v,v,v,1);t.links.new(e.outputs[0],o.inputs[0]);return m
warm=em('w',.93);ohr=em('o',.62)
for o in D.objects:
  if o.type=='MESH':
    kalt=o.name.startswith(('ohr','huf','nase'));o.data.materials.clear();o.data.materials.append(ohr if kalt else warm)
cd=D.cameras.new('c');cam=D.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.lens=230
S.world=S.world or D.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
r=S.render;r.engine='CYCLES';S.cycles.samples=8;S.cycles.use_denoising=False;r.resolution_x=360;r.resolution_y=640;r.resolution_percentage=100;S.view_settings.view_transform='Raw';r.image_settings.file_format='PNG';r.film_transparent=False
rg=np.random.default_rng(7);G=rg.standard_normal((2600,1700));halm=sum(a*gaussian_filter(G,(sy,sx)) *k for a,sy,sx,k in((1,1.6,.7,2.2),(1,.8,1.9,2.2),(1,9,7,16),(1,40,30,60)));halm=(halm-halm.mean())/halm.std();bod=gaussian_filter(rg.standard_normal((2600,1700)),70);bod/=bod.std()
IR=np.array([(0,(4,2,26)),(.18,(34,6,92)),(.36,(98,10,130)),(.52,(170,30,110)),(.66,(222,78,48)),(.80,(250,150,24)),(.92,(255,226,96)),(1,(255,255,236))],dtype=object);xs=np.array([a for a,_ in IR],float);cs=np.array([c for _,c in IR],float)
F_=ImageFont.truetype('/home/claude/b3/tex/plex.ttf',30)
def weich(x):x=max(0,min(1,x));return x*x*(3-2*x)
def bild(f,ziel):
  t=(f-1)/FPS;u=weich((t-10.2)/1.75);x=-1.75+1.77*u+.012*math.sin(t*2.3);y=-2.55+2.55*u+.012*math.sin(t*1.7);zf=weich((t-11.75)/.9);H=30-11*zf
  cam.location=(x,y,H);cam.rotation_euler=(0,0,.12+.01*math.sin(t));S.frame_set(f);r.filepath='/tmp/l/wb.png';bpy.ops.render.render(write_still=True)
  k=np.asarray(Image.open('/tmp/l/wb.png').convert('L'),float)/255
  m=H*36/230/640;pp=.0060     # Meter je Bildpunkt / Meter je Gras-Punkt
  yy,xx=np.mgrid[0:640,0:360];gx=(x+(xx-180)*m)/pp+850;gy=(-y+(yy-320)*m)/pp+1300
  from scipy.ndimage import map_coordinates as mc
  g=mc(halm,[gy,gx],order=1,mode='wrap');b=mc(bod,[gy,gx],order=1,mode='wrap')
  abd=np.clip(g*.5+.35,0,1)*.38     # Halme decken das Tier teilweise ab
  gl=gaussian_filter(k,9)*.20
  v=.20+.050*g+.045*b+gl;kk=gaussian_filter(k,1.3);v=v*(1-kk)+(kk*(.97-abd*.55))*kk+v*0
  v=gaussian_filter(v,.9)+np.random.default_rng(f).normal(0,.012,v.shape);v+=np.random.default_rng(3).normal(0,.006,(1,360))
  v=np.clip(v,0,1);im=np.stack([np.interp(v,xs,cs[:,c]) for c in range(3)],-1).astype(np.uint8)
  im=Image.fromarray(im).resize((1080,1920),Image.BICUBIC).filter(ImageFilter.UnsharpMask(3,60,2));d=ImageDraw.Draw(im,'RGBA');w_=(255,255,255,215)
  for X,Y,sx,sy in((70,640,1,1),(1010,640,-1,1),(70,1500,1,-1),(1010,1500,-1,-1)):d.line((X,Y,X+70*sx,Y),fill=w_,width=4);d.line((X,Y,X,Y+70*sy),fill=w_,width=4)
  cx,cy=540,960
  for a in((cx-60,cy,cx-22,cy),(cx+22,cy,cx+60,cy),(cx,cy-60,cx,cy-22),(cx,cy+22,cx,cy+60)):d.line(a,fill=w_,width=3)
  e=weich((t-11.95)/.35)
  if e>0:
    s_=int(330+120*(1-e));al=int(255*e)
    for X,Y,sx,sy in((cx-s_,cy-s_*.72,1,1),(cx+s_,cy-s_*.72,-1,1),(cx-s_,cy+s_*.72,1,-1),(cx+s_,cy+s_*.72,-1,-1)):d.line((X,Y,X+80*sx,Y),fill=(255,214,90,al),width=6);d.line((X,Y,X,Y+80*sy),fill=(255,214,90,al),width=6)
  gr=np.linspace(1,0,430)[:,None];leg=np.stack([np.interp(gr[:,0],xs,cs[:,c]) for c in range(3)],-1).astype(np.uint8);im.paste(Image.fromarray(np.repeat(leg[:,None],14,1)),(996,855))
  im.save(ziel,quality=95)
if sys.argv[1]=='prev':
  for t in sys.argv[2].split(','):bild(round(float(t)*24)+1,f'/tmp/l/b_{t}.jpg')
else:
  os.makedirs('outkm_j',exist_ok=True)
  for f in range(F0,F1+1):bild(f,f'outkm_j/f{f:04d}.jpg')
  print('WAERME',F0,F1)
