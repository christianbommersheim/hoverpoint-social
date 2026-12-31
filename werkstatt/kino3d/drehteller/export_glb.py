# Drohne als GLB fuer three.js/Simulator: python export_glb.py ziel.glb   (1 Einheit = 1 Modellbreite; Nase zeigt in Blender nach +y, in three.js nach -z)
import sys;from drohne import *
bpy.ops.wm.read_factory_settings(use_empty=True)
g,pr,gi=drohne();g.name='drohne';gi.name='gimbal'
for (e,s),n in zip(pr,('hinten_links','vorn_links','hinten_rechts','vorn_rechts')):e.name='propeller_'+n;e['drehsinn']=s
def eltern(o):
    while o.parent and o not in [e for e,_ in pr]+[gi]:o=o.parent
    return o
# je Bewegungsgruppe und Material zu einem Netz verschmelzen, damit der Simulator wenige Zeichenaufrufe hat
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();import bmesh;GR={}
for o in list(D.objects):
    if o.type!='MESH':continue
    w=eltern(o);ev=o.evaluated_get(dg);me=D.meshes.new_from_object(ev);me.transform(w.matrix_world.inverted()@o.matrix_world);GR.setdefault(w.name,[]).append((me,[m for m in o.data.materials]))
for o in [o for o in D.objects if o.type=='MESH']:D.objects.remove(o)
for w,l in GR.items():
    os_=[]
    for me,ms in l:
        if len(me.materials)==0:[me.materials.append(m) for m in ms]
        o=D.objects.new('netz_'+w,me);bpy.context.collection.objects.link(o);os_.append(o)
    with bpy.context.temp_override(active_object=os_[0],selected_editable_objects=os_,selected_objects=os_,object=os_[0]):bpy.ops.object.join()
    os_[0].parent=D.objects[w];os_[0].name='netz_'+w
# gleiche Materialien zusammenlegen
for o in D.objects:
    if o.type=='MESH':
        for s in o.material_slots:
            b=s.material.name.split('.')[0]
            if s.material.name!=b and b in D.materials and b!='led':s.material=D.materials[b]
        if len(o.data.vertices)>4000:
            m=o.modifiers.new('d','DECIMATE');m.ratio=.45
for m in D.materials:
    if m.use_nodes:
        q=m.node_tree.nodes.get('Principled BSDF')
        if q:
            for k in('Normal','Roughness'):
                for l in list(q.inputs[k].links):m.node_tree.links.remove(l)
for o in [o for o in D.objects if o.type=='EMPTY' and not o.children]:D.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=sys.argv[1],export_format='GLB',export_apply=True,export_extras=True,export_yup=True)
dg=bpy.context.evaluated_depsgraph_get();print('Dreiecke',sum(sum(len(p.vertices)-2 for p in o.evaluated_get(dg).data.polygons) for o in D.objects if o.type=='MESH'));print([o.name for o in D.objects])
