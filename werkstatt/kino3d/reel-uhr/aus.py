# Linker Unterarm mit Hand aus dem CC0-Maennerkoerper (Blender Studio) in voller Feinstufe ausschneiden
import bpy,bmesh,numpy as np
bpy.ops.wm.open_mainfile(filepath='/home/claude/hand/x/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend',use_scripts=False)
o=bpy.data.objects['GEO-body_male_realistic']
S=bpy.data.scenes.new('n');S.collection.objects.link(o) if o.name not in S.collection.objects else 0
o.hide_viewport=False;o.hide_render=False
for m in o.modifiers:m.levels=m.render_levels=3;m.show_viewport=True
bpy.context.window.scene=S
dg=S.view_layers[0].depsgraph;dg.update();e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e)
print('fein',len(me.vertices))
v=np.array([x.co for x in me.vertices]);weg=~((v[:,0]>.19)&(v[:,2]<1.16)&(v[:,2]>.6))
b=bmesh.new();b.from_mesh(me);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for i in np.where(weg)[0]],context='VERTS');n=bpy.data.meshes.new('ARM');b.to_mesh(n)
n.polygons.foreach_set('use_smooth',[True]*len(n.polygons))
q=bpy.data.objects.new('ARM',n);print('arm',len(n.vertices),n.uv_layers.keys())
bpy.data.libraries.write('/home/claude/hand/arm.blend',{q},compress=True)
