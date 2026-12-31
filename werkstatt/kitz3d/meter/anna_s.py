import bpy,sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='anna.blend');D=bpy.data;S=bpy.context.scene
exec(open('pilot.py').read().split('# Ansicht\n')[1].split("if __name__")[0])
def bew(k,d):
  for o in D.objects:
    sk=getattr(o.data,'shape_keys',None) if o.data else None
    if sk:
      for b in sk.key_blocks:
        if b.name=='kopf':b.value=k
        if False and b.name.startswith('daumen'):b.value=d
    if o.name.startswith('KNUEPPEL'):from mathutils import Matrix;o.rotation_euler=Matrix.Rotation(o['wi']*d,3,Vector(o['ax'])).to_euler()
for n_ in D.materials['p_screen'].node_tree.nodes:
  if n_.name=='BILD':n_.image=D.images.load('/home/claude/b3/tex/kz_anna.png')
bew(0,0);bild('/tmp/l/sa',[((.85,-1.25,1.45),(0,-.05,1.38)),((.35,-.72,1.62),(0,-.08,1.62))])
bew(1,1);bild('/tmp/l/sb',[((.85,-1.25,1.45),(0,-.05,1.38)),((-1.0,.95,1.6),(0,0,1.3))])
from PIL import Image
c=Image.new('RGB',(1920,720));[c.paste(Image.open(p).convert('RGB'),(i*480,0)) for i,p in enumerate(['/tmp/l/sa0.png','/tmp/l/sa1.png','/tmp/l/sb0.png','/tmp/l/sb1.png'])];c.save('/tmp/l/sc.jpg')
