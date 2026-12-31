import numpy as np,bpy
from skimage import measure
S=np.load('sdf.npy');D=.0055*2;v,t,_,_=measure.marching_cubes(S[::2,::2,::2],0,spacing=(D,)*3);v+=np.array([-.92,-.02,-.24])
bpy.ops.wm.read_factory_settings(use_empty=True);m=bpy.data.meshes.new('hund');m.from_pydata([(float(p[0]),float(-p[2]),float(p[1])) for p in v],[],t[:,::-1].tolist());o=bpy.data.objects.new('hund',m);bpy.context.scene.collection.objects.link(o);k=bpy.data.materials.new('fell');k.use_nodes=True;m.materials.append(k)
for p in m.polygons:p.use_smooth=True
bpy.ops.export_scene.gltf(filepath='hund.glb',export_format='GLB')
