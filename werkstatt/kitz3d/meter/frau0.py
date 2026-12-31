exec(open('/home/claude/mh/mensch0.py').read())
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
try:mpfb.register()
except Exception as e:print('REG',e)
from mpfb.services.humanservice import HumanService
from mpfb.services.targetservice import TargetService
d=TargetService.get_default_macro_info_dict();print('DICT',d)
d.update(gender=.06,age=.50,muscle=.50,weight=.46,height=.55,proportions=.62,cupsize=.42,firmness=.6);d['race']=dict(asian=.0,caucasian=1.0,african=.0)
h=HumanService.create_human(mask_helpers=True,detailed_helpers=True,extra_vertex_groups=True,feet_on_ground=True,scale=.1,macro_detail_dict=d)
r=HumanService.add_builtin_rig(h,'default',import_weights=True)
bpy.context.view_layer.update();me=h.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();z=[ (h.matrix_world@v.co).z for v in me.vertices[:13380]];print('HOEHE',min(z),max(z),h.name,r.name)
k=1.79/(max(z)-min(z))
print('FAKTOR',k)
r.scale=[s*k for s in r.scale] if r else 1
if h.parent is not r:h.scale=[s*k for s in h.scale]
bpy.context.view_layer.update();bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=r;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
co=lambda b:(r.matrix_world@r.pose.bones[b].head)
for b in('upperarm01.L','wrist.L','head','neck01','upperleg01.L','spine01'):print(b,[round(x,3) for x in co(b)])
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/mh/frau.blend')
