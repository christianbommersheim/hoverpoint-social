# Echte Gebaeude (swissBUILDINGS3D 3.0) mit Luftbild-Daechern und gebauten Fassaden
import bpy,numpy as np
def bauen(datei,EC,NC,kacheln,dunst):
    "kacheln: {(e,n): Material des Gelaendes}, UV wie dort"
    d=np.load(datei);v,t,wa,bn=d['v'],d['t'],d['wand'],d['b'];p=v[t];c=p.mean(1);ke=np.floor((c[:,0]+EC)/1000).astype(int);kn=np.floor((c[:,1]+NC)/1000).astype(int);nb=bn.max()+1
    mi=np.full((nb,3),1e9);ma=-mi
    for i in range(3):np.minimum.at(mi,bn,p[:,i]);np.maximum.at(ma,bn,p[:,i])
    gr=np.hypot(*(ma-mi)[:,:2].T);ks=sorted(set(zip(ke,kn))&set(kacheln));mats=[kacheln[k] for k in ks]+[wand('glas',True,dunst),wand('haus',False,dunst)];idx=np.full(len(t),len(ks)+1,'i4')
    for i,k in enumerate(ks):idx[(ke==k[0])&(kn==k[1])]=i
    g=wa&(gr[bn]>75);idx[wa]=len(ks)+1;idx[g]=len(ks);n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);l=np.hypot(n[:,0],n[:,1])+1e-9;ta=np.stack([-n[:,1]/l,n[:,0]/l],-1)
    uv=np.empty((len(t),3,2),'f4');uv[...,0]=np.where(wa[:,None],(p[...,:2]*ta[:,None]).sum(-1),(p[...,0]+EC)-ke[:,None]*1000);uv[...,1]=np.where(wa[:,None],p[...,2]-mi[bn,2][:,None],(p[...,1]+NC)-kn[:,None]*1000);uv[~wa]/=1000
    ok=np.isin(idx,range(len(ks)+2))&(~(~wa&(idx>=len(ks))));t,uv,idx,bn=t[ok],uv[ok],idx[ok],bn[ok]
    me=bpy.data.meshes.new('gebaeude');me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(t.size);me.loops.foreach_set('vertex_index',t.ravel().astype('i4'));me.polygons.add(len(t));me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype='i4'));me.update();u=me.uv_layers.new();u.data.foreach_set('uv',uv.ravel());[me.materials.append(m) for m in mats];me.polygons.foreach_set('material_index',idx.astype('i4'))
    a=me.attributes.new('ton','FLOAT','FACE');a.data.foreach_set('value',np.random.default_rng(3).random(nb)[bn].astype('f4'));o=bpy.data.objects.new('gebaeude',me);bpy.context.collection.objects.link(o);print('Gebaeude',nb,len(t),'Kacheln',len(ks),flush=True)
def wand(n,gross,dunst):
    "UV in Metern: Fensterbaender (gross) oder einzelne Fenster (Haus)"
    x=bpy.data.materials.new(n);x.use_nodes=True;t=x.node_tree;b=t.nodes['Principled BSDF'];N=t.nodes.new;L=t.links.new;uv=N('ShaderNodeUVMap');s=N('ShaderNodeSeparateXYZ');L(uv.outputs[0],s.inputs[0]);at=N('ShaderNodeAttribute');at.attribute_name='ton'
    def f(op,a,c=None):
        m=N('ShaderNodeMath');m.operation=op
        for i,q in enumerate((a,c)):
            if q is not None:(L(q,m.inputs[i]) if hasattr(q,'node') else setattr(m.inputs[i],'default_value',q))
        return m.outputs[0]
    wd=lambda v,m,a,c:f('MULTIPLY',f('GREATER_THAN',f('FLOORED_MODULO',v,m),a),f('LESS_THAN',f('FLOORED_MODULO',v,m),c))
    X,Y=s.outputs[0],s.outputs[1];fe=f('MULTIPLY',wd(Y,3.9,.75,3.35),wd(X,1.8,.07,1.73)) if gross else f('MULTIPLY',wd(Y,2.9,.9,2.25),wd(X,3.1,.8,2.2))
    cr=N('ShaderNodeValToRGB');L(at.outputs['Fac'],cr.inputs[0]);cr.color_ramp.interpolation='CONSTANT';el=cr.color_ramp.elements;F=[(.42,.43,.44),(.30,.32,.34),(.50,.49,.46),(.22,.24,.26),(.55,.55,.55)] if gross else [(.55,.52,.46),(.48,.47,.45),(.60,.57,.50),(.42,.36,.30),(.58,.58,.57)];el[0].color=(*F[0],1);el[1].position=.2;el[1].color=(*F[1],1)
    for i in(2,3,4):e=el.new(i*.2);e.color=(*F[i],1)
    # jede Scheibe etwas anders hell
    wn=N('ShaderNodeTexWhiteNoise');wn.noise_dimensions='2D';co=N('ShaderNodeCombineXYZ');L(f('FLOOR',f('DIVIDE',X,1.8 if gross else 3.1)),co.inputs[0]);L(f('FLOOR',f('DIVIDE',Y,3.9 if gross else 2.9)),co.inputs[1]);L(co.outputs[0],wn.inputs[0]);gl=N('ShaderNodeMix');gl.data_type='RGBA';L(wn.outputs[0],gl.inputs[0]);gl.inputs[6].default_value=(.012,.02,.028,1);gl.inputs[7].default_value=(.05,.075,.095,1);m=N('ShaderNodeMix');m.data_type='RGBA';L(fe,m.inputs[0]);L(cr.outputs[0],m.inputs[6]);L(gl.outputs[2],m.inputs[7]);L(m.outputs[2],b.inputs['Base Color']);r=N('ShaderNodeMix');L(fe,r.inputs[0]);r.inputs[2].default_value=.7;r.inputs[3].default_value=.10;L(r.outputs[0],b.inputs['Roughness']);dunst(x);return x
