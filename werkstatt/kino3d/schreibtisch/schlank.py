import bpy,sys
D=bpy.data;D.orphans_purge()
f,c,z=sys.argv[1:4]
with D.libraries.load(f'/home/claude/ph/{f}/{f}.blend',link=True) as (x,y):y.collections=[c]
o=[k for k in y.collections[0].all_objects if k.type=='MESH'];ne=[]
for k in o:
    me=k.data.copy();me.make_local() if me.library else None
    for i,m in enumerate(me.materials):
        if m:
            n=D.materials.get(m.name+'_s') or m.copy();n.name=m.name+'_s';me.materials[i]=n
            for q in n.node_tree.nodes:
                if q.type=='TEX_IMAGE' and q.image and q.image.library:q.image=q.image.copy()
    ne.append(me)
for im in D.images:
    if im.library is None and im.filepath:im.filepath='//../ph/'+f+'/textures/'+im.filepath.replace('\\','/').split('/')[-1]
D.libraries.write(z,set(ne),path_remap='NONE');print('OK',[(m.name,len(m.polygons)) for m in ne])
