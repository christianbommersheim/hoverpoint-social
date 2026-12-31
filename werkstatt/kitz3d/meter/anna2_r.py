import bpy,sys,math
from mathutils import Vector
from PIL import Image
bpy.ops.wm.open_mainfile(filepath='/home/claude/mh/anna_neu.blend');D=bpy.data;S=bpy.context.scene
for n_ in D.materials['p_screen'].node_tree.nodes:
  if n_.name=='BILD':n_.image=D.images.load('/home/claude/b3/tex/scr_anna.png')
r=S.render;r.engine='CYCLES';S.cycles.samples=int(sys.argv[1]) if len(sys.argv)>1 else 24;S.cycles.use_denoising=True;r.resolution_x=640;r.resolution_y=900;S.view_settings.view_transform='AgX'
S.world=S.world or D.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.42,.50,.62,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.8
l=D.lights.new('s','SUN');l.energy=4;l.angle=.03;l.color=(1,.82,.62);o=D.objects.new('s',l);S.collection.objects.link(o);o.rotation_euler=(math.radians(62),0,math.radians(-58))
cd=D.cameras.new('c');cam=D.objects.new('c',cd);S.collection.objects.link(cam);S.camera=cam
V=[((-.75,2.0,1.45),(0,0,1.25),50),((.55,1.25,1.62),(0,-.02,1.48),60),((.10,-.95,1.42),(0,-.32,1.2),70)] if 0 else [((-.75,2.0,1.45),(0,0,1.25),50),((.55,1.25,1.62),(0,-.02,1.48),60),((.10,-.95,1.42),(0,-.32,1.2),70)]
#V=[((.62,-2.15,1.42),(.0,-.08,1.28),50),((.42,-1.05,1.54),(0,-.07,1.60),75),((-.9,-.7,1.62),(0,-.05,1.58),70)]
if len(sys.argv)>2:V=[V[int(i)] for i in sys.argv[2]]
c=Image.new('RGB',(640*len(V),900))
for i,(a,b,f) in enumerate(V):
  cam.location=a;cd.lens=f;cam.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('-Z','Y').to_euler();r.filepath=f'/tmp/l/as{i}.png';bpy.ops.render.render(write_still=True);c.paste(Image.open(r.filepath).convert('RGB'),(i*640,0))
c.save('/tmp/l/as.jpg',quality=93)
