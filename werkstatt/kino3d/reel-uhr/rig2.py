# Skelett und weiche Gewichte aus den Flaechengruppen -> /home/claude/uhr/arm_rig.blend (linker Arm, CC0 Blender Studio)
import bpy,numpy as np
from mathutils import Vector
from scipy.sparse import coo_matrix,diags
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load('/home/claude/hand/arm1.blend') as (a,b):b.objects=a.objects
o=b.objects[0];o.name='ARM';bpy.context.collection.objects.link(o);me=o.data;n=len(me.vertices);v=np.array([x.co for x in me.vertices])
fs=np.array([x.value for x in me.attributes['.sculpt_face_set'].data]);lv=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',lv);lt=np.array([p.loop_total for p in me.polygons]);fl=np.repeat(fs,lt)
S={int(k):np.unique(lv[fl==k]) for k in np.unique(fs)};print({k:len(x) for k,x in S.items()})
gr=lambda a,b:v[np.intersect1d(S[a],S[b])].mean(0)
F={'kl':(64,65,66,67),'ri':(68,69,70,71),'mi':(72,73,74,75),'ze':(76,77,78,79)};B={}
hg=np.array((.3745,-.0615,.886));el=np.array((.262,.004,1.14))   # Handgelenk, Richtung Ellbogen
mk={f:gr(9,F[f][0]) for f in F}
for f,(a,b_,c,d) in F.items():
    g=mk[f]+(hg-mk[f])/np.linalg.norm(hg-mk[f])*.016+np.array((.003,0,0));t=v[S[c]];spitze=t[t[:,2].argmin()]
    B[f+'1']=(g,gr(a,b_));B[f+'2']=(gr(a,b_),gr(b_,c));B[f+'3']=(gr(b_,c),spitze)
d0=gr(9,80) if len(np.intersect1d(S[9],S[80])) else v[S[80]].mean(0);d1=gr(80,81);d2=gr(81,82);t=v[S[82]];B['da1']=(d0*.55+hg*.45,d1);B['da2']=(d1,d2);B['da3']=(d2,t[t[:,1].argmin()])
B['hand']=(hg,mk['mi']);B['arm']=(el,hg)
for k,(a,b_) in B.items():print(k,a.round(4),b_.round(4),round(float(np.linalg.norm(b_-a))*1000))
K=list(B);W=np.zeros((n,len(K)));W[:,K.index('hand')]=1
for f,(a,b_,c,d) in list(F.items())+[('da',(80,81,82,83))]:
    for j,s in enumerate((a,b_,c)):W[S[s]]=0;W[S[s],K.index(f+str(j+1))]=1
    W[S[d]]=0;W[S[d],K.index(f+'3')]=1
x=(v-hg)@((hg-el)/np.linalg.norm(hg-el));A=x<0;keine=W[:,K.index('hand')]==1;q=A&keine;W[q]=0;W[q,K.index('arm')]=1
e=np.empty(len(me.edges)*2,int);me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);M=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();M=diags(1/np.asarray(M.sum(1)).ravel())@M
iA=K.index('arm');G=W.copy()
for _ in range(70):W=.5*W+.5*(M@W)
# Handgelenk und Daumenballen weicher
H=G.copy()
for _ in range(900):H=.5*H+.5*(M@H)
nah=np.clip(1-abs(x)/.045,0,1)[:,None];W=W*(1-nah)+H*nah;da=np.zeros(n);da[S[80]]=1
for _ in range(500):da=.5*da+.5*(M@da)
da=np.clip(da*1.6,0,1)[:,None];W=W*(1-da)+H*da
for f in(67,71,75,79,83):pass
W/=W.sum(1,keepdims=True)
ar=bpy.data.armatures.new('SK');ao=bpy.data.objects.new('SK',ar);bpy.context.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao;ao.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for k,(a,b_) in B.items():
    x_=ar.edit_bones.new(k);x_.head=a;x_.tail=b_;x_.use_connect=False
    x_.align_roll(Vector((1,0,0)) if not k.startswith('da') else Vector((.55,.55,-.6)))
for k in B:
    p={'1':'hand','2':k[:2]+'1','3':k[:2]+'2'}.get(k[-1]);p='arm' if k=='hand' else p
    if k!='arm':ar.edit_bones[k].parent=ar.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
for i,k in enumerate(K):
    g=o.vertex_groups.new(name=k)
    for j in np.where(W[:,i]>.004)[0]:g.add([int(j)],float(W[j,i]),'REPLACE')
m=o.modifiers.new('a','ARMATURE');m.object=ao;m.use_deform_preserve_volume=True
# Nagel-Maske und Gelenk-Roetung als Punktwerte
na=np.zeros(n)
for s in(67,71,75,79,83):na[S[s]]=1
a_=me.attributes.new('nagel','FLOAT','POINT');a_.data.foreach_set('value',na.astype('f'))
rt=np.zeros(n)
for k,(a,b_) in B.items():
    if k[-1] in'123':rt=np.maximum(rt,np.exp(-(np.linalg.norm(v-a,axis=1)/.010)**2)*(.8 if k[-1]!='1' else 1))
    if k[-1]=='3':rt=np.maximum(rt,np.exp(-(np.linalg.norm(v-b_,axis=1)/.011)**2)*.9)
a_=me.attributes.new('rot','FLOAT','POINT');a_.data.foreach_set('value',rt.astype('f'));o.parent=ao
bpy.data.libraries.write('/home/claude/uhr/arm_rig.blend',{o,ao},compress=True)
