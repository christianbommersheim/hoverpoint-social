import bpy,sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);D=bpy.data;S=bpy.context.scene
exec(open('/home/claude/mh/pilot.py').read().split('# Ansicht\n')[1].split("if __name__")[0])
for i_ in D.materials['p_screen'].node_tree.nodes:
  if i_.name=='BILD':i_.image=D.images.load('/home/claude/b3/tex/scr_kein.png')
bild('/tmp/l/ha',[((0,-.95,1.32),(0,-.30,1.12)),((.0,-.13,1.62),(0,-.36,1.10)),((.55,-.70,1.25),(0.03,-.28,1.12)),((.9,-3.2,1.5),(0,0,.92))])
from PIL import Image
c=Image.new('RGB',(1920,720));[c.paste(Image.open(f'/tmp/l/ha{i}.png').convert('RGB'),(i*480,0)) for i in range(4)];c.save('/tmp/l/ha.jpg')
