import bpy,math,numpy as np
from mathutils import Matrix,Vector
bpy.ops.wm.open_mainfile(filepath='pilot1.blend');D=bpy.data
H=[o for o in D.objects if o.type=='MESH' and len(o.data.vertices)>10000][0];A=[o for o in D.objects if o.type=='ARMATURE'][0]
e=H.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();R=np.array(Matrix.Rotation(math.pi,3,'Z')@Matrix.Rotation(.5,3,'X'));RC=np.array((0,-.36,1.12))
for s in 'LR':
  g={v.name:v.index for v in H.vertex_groups};gi=g['finger1-3.'+s];ids=[v.index for v in H.data.vertices if v.index<13380 and any(q.group==gi and q.weight>.5 for q in v.groups)]
  P=np.array([list(H.matrix_world@me.vertices[i].co) for i in ids]);Q=(P-RC)@R;t=np.array((A.matrix_world@A.pose.bones['finger1-3.'+s].tail)[:]);t=(t-RC)@R
  x=-.0765 if s=='L' else .0765;st=np.array((x,.012,.0338));k=np.linalg.norm(Q-st,axis=1).argmin();print(s,'Knochenende',t.round(4),'Daumen min/max',Q.min(0).round(4),Q.max(0).round(4),'nächster',Q[k].round(4),'Abstand mm',round(1000*np.linalg.norm(Q[k]-st),1))
