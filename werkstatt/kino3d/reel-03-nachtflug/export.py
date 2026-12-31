import bpy,math
from mathutils import Matrix
bpy.ops.wm.open_mainfile(filepath='/home/claude/hoverpoint-social/werkstatt/signal3d/meter/pilot.blend');D=bpy.data
F={'p_haut':(.42,.26,.19,.55),'p_haar':(.02,.014,.01,.8),'p_jacke':(.012,.07,.095,.62),'p_jd':(.008,.03,.04,.6),'p_hose':(.018,.02,.025,.85),'p_kappe':(.012,.014,.018,.75),'p_ruck':(.02,.024,.03,.7),'p_gurt':(.012,.014,.017,.6),'p_schuh':(.03,.032,.035,.6),'p_sohle':(.2,.2,.2,.8),'p_zip':(.3,.32,.33,.35),'p_fb':(.02,.022,.025,.45),'p_fbd':(.01,.01,.012,.4),'p_metall':(.5,.5,.5,.25),'p_auge':(.6,.6,.6,.1),'p_auge.001':(.6,.6,.6,.1),'p_screen':(.02,.02,.02,.1)}
for m in D.materials:
  r=F.get(m.name,(.03,.03,.03,.6));m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();b=nt.nodes.new('ShaderNodeBsdfPrincipled');o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(b.outputs[0],o.inputs[0]);b.inputs['Base Color'].default_value=(*r[:3],1);b.inputs['Roughness'].default_value=r[3]
# Kopf leicht anheben: nur Formschluessel zuruecksetzen
for o in D.objects:
  sk=getattr(o.data,'shape_keys',None) if o.data else None
  if sk:
    print(o.name,[(k.name,k.value) for k in sk.key_blocks][:6])
    for k in sk.key_blocks:
      if k.name=='kopf':k.value=KOPF if 'KOPF' in globals() else 0
  for md in o.modifiers:
    if md.type=='SUBSURF':md.levels=1;md.render_levels=1
bpy.ops.object.select_all(action='DESELECT')
dg=bpy.context.evaluated_depsgraph_get();out=[]
for o in list(D.objects):
  if o.type in('MESH','CURVE') and not o.hide_render:
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
    if len(me.polygons)==0:continue
    n=bpy.data.objects.new('x_'+o.name,me);n.matrix_world=o.matrix_world.copy();out.append(n)
for o in out:bpy.context.scene.collection.objects.link(o);o.select_set(True)
bpy.ops.export_scene.gltf(filepath='pilot.glb',use_selection=True,export_format='GLB',export_apply=False)
