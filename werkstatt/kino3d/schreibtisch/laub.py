# Laubbaeume aus undurchsichtigen Blaettern: schnell auf der Grafikkarte, keine schwarzen Kronen. bauen() -> [(mesh, hoehe)]
import bpy,math,numpy as np
def bauen(dunst,n=4,blatt=15000):
    D=bpy.data;m=D.materials.new('laub');m.use_nodes=True;t=m.node_tree;N=t.nodes.new;L=t.links.new;t.nodes.clear();o=N('ShaderNodeOutputMaterial');oi=N('ShaderNodeObjectInfo');at=N('ShaderNodeVertexColor');at.layer_name='c';cr=N('ShaderNodeValToRGB');L(oi.outputs['Random'],cr.inputs[0]);e=cr.color_ramp.elements;e[0].color=(.070,.175,.026,1);e[1].color=(.150,.270,.045,1);q=e.new(.5);q.color=(.098,.215,.030,1);q=e.new(.85);q.color=(.060,.140,.030,1);mu=N('ShaderNodeMix');mu.data_type='RGBA';mu.blend_type='MULTIPLY';mu.inputs[0].default_value=1;L(cr.outputs[0],mu.inputs[6]);L(at.outputs[0],mu.inputs[7]);d=N('ShaderNodeBsdfDiffuse');tr=N('ShaderNodeBsdfTranslucent');L(mu.outputs[2],d.inputs[0]);hs=N('ShaderNodeHueSaturation');hs.inputs['Value'].default_value=1.7;hs.inputs['Hue'].default_value=.485;L(mu.outputs[2],hs.inputs['Color']);L(hs.outputs[0],tr.inputs[0]);x=N('ShaderNodeMixShader');x.inputs[0].default_value=.40;L(d.outputs[0],x.inputs[1]);L(tr.outputs[0],x.inputs[2]);L(x.outputs[0],o.inputs[0]);dunst(m)
    h=D.materials.new('rinde');h.use_nodes=True;b=h.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.075,.058,.042,1);b.inputs['Roughness'].default_value=.9;dunst(h);R=[]
    for s in range(n):
        rg=np.random.default_rng(20+s);k=int(rg.integers(20,28));br=rg.uniform(.30,.40);c=[];r=[]
        for i in range(k):
            z=rg.uniform(.17,.87);ma=br*math.sqrt(max(.05,1-((z-.50)/.50)**2));a=rg.uniform(0,6.28);q=ma*math.sqrt(rg.uniform(.05,1))*.78;c.append((q*math.cos(a),q*math.sin(a),z));r.append(rg.uniform(.10,.18))
        c=np.array(c);r=np.array(r);i=rg.choice(k,blatt,p=r**2/(r**2).sum());v=rg.normal(size=(blatt,3));v/=np.linalg.norm(v,axis=1,keepdims=True);f=1-.42*rg.random(blatt)**1.7;P=c[i]+v*(r[i]*f)[:,None]*np.array([1,1,.82]);P+=rg.normal(0,.006,P.shape);no=v*.9+rg.normal(0,.55,v.shape)+np.array([0,0,.35]);no/=np.linalg.norm(no,axis=1,keepdims=True);u=np.cross(no,rg.normal(size=no.shape));u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.cross(no,u);g=rg.uniform(.0075,.0145,blatt)[:,None]
        V=np.stack([P-u*g*1.25,P-w*g*.62,P+u*g*1.25,P+w*g*.62],1).reshape(-1,3);ao=np.clip(.42+.62*(f-.58)/.42,.35,1.05)*np.clip(.62+.55*(P[:,2]-.3)/.6,.55,1.15)*rg.uniform(.82,1.15,blatt);VC=np.repeat(ao,4)
        sv=[];sf=[]
        def ast(a,b,ra,rb,kk=7):
            a,b=np.array(a),np.array(b);d_=(b-a)/np.linalg.norm(b-a);p=np.cross(d_,[.3,.9,.1]);p/=np.linalg.norm(p);q=np.cross(d_,p);o_=len(sv)
            for z,rr in((a,ra),(b,rb)):
                for j in range(kk):an=2*math.pi*j/kk;sv.append(z+(p*math.cos(an)+q*math.sin(an))*rr)
            sf.extend([(o_+j,o_+(j+1)%kk,o_+kk+(j+1)%kk,o_+kk+j) for j in range(kk)])
        ast((0,0,-.03),(.01,.0,.42),.021,.013);ast((.01,0,.40),(0,.02,.74),.013,.005)
        for j in range(8):ast((.006,0,.26+.045*j),c[j%k],.008,.003,5)
        nv=len(V);me=D.meshes.new(f'laub{s}');F=np.arange(nv).reshape(-1,4).tolist()+[[nv+x_ for x_ in q] for q in sf];me.from_pydata(V.tolist()+[list(x_) for x_ in sv],[],F);me.materials.append(m);me.materials.append(h);mi=np.zeros(len(F),'i4');mi[blatt:]=1;me.polygons.foreach_set('material_index',mi);ca=me.color_attributes.new('c','FLOAT_COLOR','POINT');al=np.ones((nv+len(sv),4),'f4');al[:nv,:3]=VC[:,None];ca.data.foreach_set('color',al.ravel());me.update();R.append((me,1.0))
    return R
