# Arm aus arm.blend: Inseln weg, Gelenke aus der Mittelachse der Finger, Skelett mit Gewichten -> armrig.blend
import bpy,bmesh,numpy as np,heapq,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load('/home/claude/hand/arm.blend') as (a,b):b.objects=a.objects
o=b.objects[0];bpy.context.collection.objects.link(o);me=o.data
def adj(me):
    n=len(me.vertices);e=np.empty(len(me.edges)*2,int);me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);return n,e
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components,dijkstra
n,e=adj(me);L=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False)[1];g=np.bincount(L).argmax()
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.where(L!=g)[0]],context='VERTS');bm.to_mesh(me);bm.free()
n,e=adj(me);v=np.array([x.co for x in me.vertices]);w=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1);M=coo_matrix((w,(e[:,0],e[:,1])),(n,n)).tocsr()
print('verts',n,'attr',[a.name for a in me.attributes])
oben=np.where(v[:,2]>v[:,2].max()-.004)[0];D=dijkstra(M,False,oben,min_only=True)
# Fingerspitzen: nacheinander die entferntesten Punkte
tips=[];DD=D.copy()
for _ in range(5):
    i=int(np.argmax(np.where(DD>0,DD,-1)));tips.append(i);d=dijkstra(M,False,i);DD[d<(.075 if len(tips)<5 else .05)]=-1
for i in tips:print('tip',v[i].round(4),round(D[i],3))
tips.sort(key=lambda i:v[i][1]);np.save('/tmp/tips.npy',v[tips])
ax={}
for k,i in enumerate(tips):
    d=dijkstra(M,False,i);P=[]
    for s in np.arange(.004,.075,.004):
        m=abs(d-s)<.002
        if m.sum()<8:break
        q=v[m];P.append((s,*q.mean(0),np.linalg.norm(q-q.mean(0),axis=1).mean()*2))
    ax[k]=np.array(P);print('Finger',k,[(round(p[0]*1000),round(p[4]*1000,1)) for p in P])
np.save('/tmp/ax.npy',ax,allow_pickle=True)
for z in np.arange(.84,1.12,.02):
    k=v[abs(v[:,2]-z)<.004];print('z',round(z,2),k.mean(0).round(4),(k.max(0)-k.min(0)).round(3))
bpy.data.libraries.write('/home/claude/hand/arm1.blend',{o},compress=True)
