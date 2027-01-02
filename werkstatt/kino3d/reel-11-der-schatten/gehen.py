# Zweite Person mit Skelett: geht ohne rutschende Fuesse, Arme haengen, hebt die Hand. Dunkle Kleidung ohne Abzeichen, schwarze Stiefel.
import sys;sys.path[:0]=['/home/claude/hecke']
from h10 import *
SCH=os.environ.get('SCH','/home/claude/schatten/')
HUE,KNI,KNO=Vector((.105,-.01,.93)),Vector((.145,-.025,.50)),Vector((.155,.0,.09))      # Huefte, Knie, Knoechel (links, +x)
SCHU,ELL,HGL=Vector((.235,-.012,1.425)),Vector((.285,-.035,1.125)),Vector((.155,-.27,1.10))
def sm(a,b,x):k=np.clip((x-a)/(b-a),0,1);return k*k*(3-2*k)
def leder():
    m=mat('leder',(.012,.011,.011),.36);p=pr(m);co=N(m,'ShaderNodeTexCoord').outputs['Object'];L(m,rng(m,noi(m,co,22,5,.6),.3,.72,.26,.58),p.inputs['Roughness']);b=N(m,'ShaderNodeBump');b.inputs['Distance'].default_value=.0016;b.inputs['Strength'].default_value=.5;L(m,noi(m,co,55,5,.65),b.inputs['Height']);c=N(m,'ShaderNodeBump');c.inputs['Distance'].default_value=.0003;c.inputs['Strength'].default_value=.45;L(m,noi(m,co,900,3),c.inputs['Height']);L(m,b.outputs[0],c.inputs['Normal']);L(m,c.outputs[0],p.inputs['Normal'])
    L(m,mixf(m,rng(m,noi(m,co,9,6,.7),.52,.74,0,.5),(.012,.011,.011),(.075,.058,.040)),p.inputs['Base Color']);return m     # trockener Staub vom Feldweg
class Pruefer:
    def __init__(s,x=0,y=0,dreh=0,stiefel=True,hut=False):
        s.e,G=nachbar((x,y,0),dreh,hut=0);s.e.scale=(1,1,1);s.G=G;s.dreh=dreh
        for o in G.values():
            n=o.name.replace('P1_','').split('.')[0]
            if n in('Kappe','Schirm','Sphere','KragenKante'):o.hide_render=False
            if n in('Saum','TaL','TaZ','TaG','Zip','Leiste','KrL','BrL','BrZ'):pass
        F=dict(p_jacke=(.020,.027,.040),p_jd=(.014,.018,.027),p_hose=(.017,.020,.028),p_kappe=(.014,.018,.027))
        for m in {q.material for o in G.values() if o.type=='MESH' for q in o.material_slots if q.material}:
            k=m.name.replace('P1_','').split('.')[0]
            if k in F:
                i=pr(m).inputs['Base Color']
                for l in list(i.links):m.node_tree.links.remove(l)
                co=N(m,'ShaderNodeTexCoord').outputs['Object'];f=F[k];L(m,mixf(m,rng(m,noi(m,co,7,5),.3,.7,0,1),tuple(.75*c for c in f),tuple(1.3*c for c in f)),i);pr(m).inputs['Roughness'].default_value=.85
        for m in {q.material for o in G.values() if o.type=='MESH' for q in o.material_slots if q.material and 'p_haut' in q.material.name}:
            for n in m.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED':
                    i=n.inputs['Subsurface Weight']
                    for l in list(i.links):m.node_tree.links.remove(l)
                    print('Haut',i.default_value,n.inputs['Subsurface Scale'].default_value,flush=True);i.default_value=.12;n.inputs['Subsurface Scale'].default_value=.004
        a=bpy.data.armatures.new('skelett');r=s.r=ob('SKELETT',a,s.e);bpy.context.view_layer.objects.active=r;r.select_set(True);bpy.ops.object.mode_set(mode='EDIT');E=a.edit_bones;sp=lambda v,q:Vector((v.x*q,v.y,v.z))
        def kn(n,h,t,par=None):
            b=E.new(n);b.head=h;b.tail=t;b.roll=0
            if par:b.parent=E[par]
        kn('rumpf',Vector((0,0,.93)),Vector((0,0,1.5)))
        for q,c in((1,'L'),(-1,'R')):
            kn('ob'+c,sp(HUE,q),sp(KNI,q),'rumpf');kn('us'+c,sp(KNI,q),sp(KNO,q),'ob'+c);kn('fu'+c,sp(KNO,q),sp(KNO,q)+Vector((0,-.1,-.04)),'us'+c)
            kn('oa'+c,sp(SCHU,q),sp(ELL,q),'rumpf');kn('ua'+c,sp(ELL,q),sp(HGL,q),'oa'+c)
        bpy.ops.object.mode_set(mode='OBJECT')
        for b in r.pose.bones:b.rotation_mode='QUATERNION'
        s.ruhe={b.name:b.matrix_local.to_3x3() for b in a.bones}
        bpy.context.view_layer.update();inv=s.e.matrix_world.inverted()
        if stiefel:s.stiefel()
        for o in list(G.values()):
            n=o.name.replace('P1_','').split('.')[0]
            if o.type!='MESH' or o.hide_render:continue
            if n in('Jacke','Koerper','Hose','Beinb1','Beinb-1','BundL','BundR','Schuh'):s.haut(o,inv,n)
            else:s.fest(o,'rumpf')
        for o in s.sch:s.fest(o,'fuL' if o['q']>0 else 'fuR')
    def leer(s,o):                                                                       # alte Gewichtsreste aus der Vorlage entfernen
        import bmesh;bm=bmesh.new();bm.from_mesh(o.data);l=bm.verts.layers.deform
        while len(l):l.remove(l[0])
        bm.to_mesh(o.data);bm.free();o.vertex_groups.clear()
    def mod(s,o):
        m=o.modifiers.new('sk','ARMATURE');m.object=s.r;o.modifiers.move(len(o.modifiers)-1,0)
    def fest(s,o,n):o.data=o.data.copy();s.leer(o);g=o.vertex_groups.new(name=n);g.add(list(range(len(o.data.vertices))),1,'REPLACE');s.mod(o)
    def haut(s,o,inv,n):
        o.data=o.data.copy();s.leer(o);M=inv@o.matrix_world;k=len(o.data.vertices);v=np.empty(k*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3)@np.array(M.to_3x3()).T+np.array(M.translation);W_={}
        if n in('Hose','Beinb1','Beinb-1') and s.sch:                                    # Hosenbein weiter, faellt ueber den Stiefelschaft
            for q in(1,-1):
                j=(v[:,0]*q>0)&(v[:,2]<.48);t=1-sm(.10,.48,v[j,2]);cx,cy=q*.150,-.005;v[j,0]=cx+(v[j,0]-cx)*(1+.34*t);v[j,1]=cy+(v[j,1]-cy)*(1+.34*t);v[j,2]-=.012*t
            q_=(v-np.array(M.translation))@np.linalg.inv(np.array(M.to_3x3()).T);o.data.vertices.foreach_set('co',q_.astype('f4').ravel())
        if n=='Koerper':                                                                  # unter der Kleidung weglassen
            import bmesh;bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();weg=(v[:,2]<1.455)&(v[:,1]>-.235);bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in np.where(weg)[0]],context='VERTS');bm.to_mesh(o.data);bm.free();v=v[~weg];k=len(v)
        x,y,z=v.T;rest=np.ones(k)
        for q,c in((1,'L'),(-1,'R')):
            X=x*q
            # Arm
            if n in('Jacke','Koerper','BundL','BundR'):
                P_=np.c_[X,y,z];ab=lambda a,b:np.linalg.norm(P_-(np.array(a)+np.clip(((P_-np.array(a))@np.array(b-a))/(b-a).length_squared,0,1)[:,None]*np.array(b-a)),axis=1)
                nah=(ab(SCHU,ELL)<.074)|(ab(ELL,HGL+(HGL-ELL)*.5)<.066)|((y<-.185)&(z<1.2))|((np.abs(X)/.178)**3+(np.abs(y+.028)/.14)**3>1.35);arm=np.where(z>1.34,sm(.165,.255,X+(1.43-np.minimum(z,1.43))*.35),nah*1.);arm=np.where((z<1.0)|(z>1.56)|(X<0),0,arm)
                if n.startswith('Bund'):arm=(X>0)*1.
                E_=np.array(ELL);u=np.array((ELL-SCHU).normalized());f=np.array((HGL-ELL).normalized());nn=(u+f)/np.linalg.norm(u+f);d=(np.c_[X,y,z]-E_)@nn;w=sm(-.055,.055,d);W_['oa'+c]=arm*(1-w);W_['ua'+c]=arm*w;rest-=arm
            if n in('Hose','Koerper','Beinb1','Beinb-1','Schuh'):
                se=sm(-.012,.012,X) if n!='Schuh' else (X>0)*1.;b=(1-sm(.80,.97,z))*se;kn=1-sm(.44,.56,z);fu=1-sm(.075,.115,z) if n in('Koerper','Schuh') else 0*z
                W_['ob'+c]=b*(1-kn);W_['us'+c]=b*kn*(1-fu);W_['fu'+c]=b*kn*fu;rest-=b
        W_['rumpf']=np.clip(rest,0,1)
        for g,w in W_.items():
            vg=o.vertex_groups.new(name=g);w=np.round(w,2)
            for a in np.unique(w):
                if a>0:vg.add([int(i) for i in np.where(w==a)[0]],float(a),'REPLACE')
        s.mod(o)
    sch=()
    def stiefel(s):
        # gescannter Stiefel, Schaft gekuerzt, schwarzes Leder mit Schnuerung
        with bpy.data.libraries.load(f'{PH}rubber_boots/rubber_boots.blend') as(a,b):b.objects=a.objects
        le=bpy.data.materials.get('leder') or leder();gu=bpy.data.materials.get('sohle') or mat('sohle',(.013,.012,.011),.8);s.sch=[]
        for o in[o for o in b.objects if o and o.type=='MESH']:
            if o.name not in('rubber_boots_r_LOD0','rubber_boots_dirty_l_LOD0'):continue
            import bmesh
            bpy.context.collection.objects.link(o);bpy.context.view_layer.update();M=o.matrix_world.copy();bpy.context.collection.objects.unlink(o)
            for q in(1,-1):
                me=o.data.copy();me.transform(M);bm=bmesh.new();bm.from_mesh(me);xs=sorted(w.co.x for w in bm.verts);mi=(xs[0]+xs[-1])/2
                if xs[-1]-xs[0]>.17:bmesh.ops.delete(bm,geom=[w for w in bm.verts if (w.co.x-mi)*q<0],context='VERTS')
                elif (mi*q)<0:bm.free();continue
                bmesh.ops.delete(bm,geom=[w for w in bm.verts if w.co.z>.165],context='VERTS');bm.to_mesh(me);bm.free()
                if not me.vertices:continue
                v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);lo,hi=v.min(0),v.max(0);v[:,0]+=q*.157-(lo[0]+hi[0])/2;v[:,1]*=.305/(hi[1]-lo[1]);v[:,1]+=.085-v[:,1].max();v[:,2]-=lo[2]+.002;me.vertices.foreach_set('co',v.ravel())
                c=v[me.polygons[0].vertices[0]];me.materials.clear();me.materials.append(le);me.materials.append(gu)
                fz=np.empty(len(me.polygons)*3,'f4');me.polygons.foreach_get('center',fz);me.polygons.foreach_set('material_index',(fz.reshape(-1,3)[:,2]<.026).astype('i4'));p=ob('STIEFEL',me,s.e);p['q']=q;s.sch.append(p);s.fl=v
                # Schnuerung auf dem Spann
                for i in range(5):
                    yy=-.085+.021*i;j=(abs(v[:,1]-yy)<.010)&(abs(v[:,0]-q*.157)<.02);top=v[j,2].max() if j.any() else .1;cu=bpy.data.curves.new('sl','CURVE');cu.dimensions='3D';cu.bevel_depth=.0019;sp=cu.splines.new('BEZIER');sp.bezier_points.add(2)
                    for bp,(a_,h) in zip(sp.bezier_points,((-.026,-.008),(0,.0025),(.026,-.008))):bp.co=(q*.157+a_,yy+(.006 if a_>0 else -.006),top+h);bp.handle_left_type=bp.handle_right_type='AUTO'
                    cu.materials.append(gu);so=ob('sl',cu);me2=bpy.data.meshes.new_from_object(so.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(so);p=ob('SENKEL',me2,s.e);p['q']=q;s.sch.append(p)
        for o in s.G.values():
            if o.name.replace('P1_','').split('.')[0]=='Schuh':o.hide_render=True
    def pose(s,n,R_,fr,elter=None):
        # R_: Drehung im Koerperraum; Kette ueber elter (Drehung des Elternknochens)
        q=s.ruhe[n];l=(elter.transposed()@R_) if elter else R_;b=s.r.pose.bones[n];k=(q.transposed()@l@q).to_quaternion();alt=s.alt.get(n) if hasattr(s,'alt') else None
        if not hasattr(s,'alt'):s.alt={}
        if alt:k.make_compatible(alt)
        s.alt[n]=k;b.rotation_quaternion=k;b.keyframe_insert('rotation_quaternion',frame=fr)
    def setz(s,p0,ri,weg,S,fr,gruss=0,wink=0,LS=.60,t=0):
        """p0 Start, ri Gehrichtung (Winkel wie dreh), weg bisher gegangen, S Gesamtweg (Fuesse schliessen), gruss 0..1 rechte Hand"""
        X_=Matrix.Rotation(ri,3,'Z');vor=X_@Vector((0,-1,0));g=max(0,min(1,min(weg/.35,(S-weg)/.35)));B=[]
        st={}
        LM=(KNI-HUE).length*0+math.hypot(KNI.y-HUE.y,KNI.z-HUE.z)+math.hypot(KNO.y-KNI.y,KNO.z-KNI.z)-.0015;H0=HUE.z-KNO.z;rol=lambda dv:(.30*max(0,-dv-.12) if dv<0 else .07*max(0,dv-.10));tief=0
        for c,par in(('L',0),('R',1)):
            # letzter Abdruck a, naechster b; Ferse rollt hinten ab, vorn setzt sie zuerst auf
            i=math.floor((weg/LS-.6-par)/2)*2+par if weg/LS-.6-par>=0 else par-2
            a=min(max(i*LS,0),S);b=min(max((i+2)*LS,0),S);w0=(i+.6)*LS;w1=min((i+1.4)*LS,S);u=1 if b<=a or w1<=w0 else min(1,max(0,(weg-w0)/(w1-w0)))
            if b<=a:f,he,fw,dv=a,0,0,a-weg;he=rol(dv);fw=he/.15 if dv<0 else -he/.10
            else:
                f=a+(b-a)*u*u*(3-2*u);dv=f-weg;r0,r1=rol(a-w0),rol(b-w1);p_=0 if u in(0,1) else 1
                if u==0:r=rol(a-weg);he,fw=r,(r/.15 if a<weg else -r/.10)
                elif u==1:r=rol(b-weg);he,fw=r,(r/.15 if b<weg else -r/.10)
                else:he=.075*math.sin(math.pi*u)*min(1,(b-a)/LS)+r0*(1-u)**2+r1*u*u;fw=(r0/.15)*(1-u)**2+.35*math.sin(math.pi*min(1,u*1.6))*(u<.625)*min(1,(b-a)/LS)-(r1/.10)*u*u
            st[c]=(dv,he,fw,u)
            if u in(0,1):tief=max(tief,H0-he-math.sqrt(max(.01,LM*LM-(KNO.y-dv-HUE.y)**2)))
        runter=max(.014,min(.10,tief+.004));s.e.rotation_mode='XYZ';s.e.rotation_euler=(0,0,ri);s.e.location=Vector((p0[0],p0[1],-runter))+vor*weg+Vector((.0004*t,0,0));kf(s.e,fr,'location','rotation_euler')
        tw=.10*g*math.sin(math.pi*weg/LS);RU=Matrix.Rotation(-.02-.03*g,3,'X').transposed()@Matrix.Rotation(0,3,'Z');RU=Matrix.Rotation(.03*g,3,'X');s.pose('rumpf',RU,fr)
        for c,q in(('L',1),('R',-1)):
            dv,he,fw,u=st[c];ty=-dv+KNO.y;tz=KNO.z+runter+he
            hy,hz=HUE.y,HUE.z;l1=math.hypot(KNI.y-hy,KNI.z-hz);l2=math.hypot(KNO.y-KNI.y,KNO.z-KNI.z);d=min(l1+l2-.0015,math.hypot(ty-hy,tz-hz));al=math.atan2(ty-hy,-(tz-hz));ca=(l1*l1+d*d-l2*l2)/(2*l1*d);w1=al-math.acos(max(-1,min(1,ca)))     # Knie nach vorn (-y)
            ky,kz=hy+l1*math.sin(w1),hz-l1*math.cos(w1);w2=math.atan2(ty-ky,-(tz-kz));r1=math.atan2(KNI.y-hy,-(KNI.z-hz));r2=math.atan2(KNO.y-KNI.y,-(KNO.z-KNI.z))
            O=Matrix.Rotation(w1-r1,3,'X');Us=Matrix.Rotation(w2-r2,3,'X');s.pose('ob'+c,O,fr,RU);s.pose('us'+c,Us,fr,O);s.pose('fu'+c,Matrix.Rotation(fw,3,'X'),fr,Us)
            # Arm: Unterarm haengt, leichtes Pendeln gegen das Bein
            pe=.30*g*math.sin(math.pi*weg/LS)*(-q)+.02*math.sin(t*1.1+q);lo=Matrix.Rotation(.08*q,3,'Y')@Matrix.Rotation(pe,3,'X');u0=(ELL-SCHU).normalized();f0=(HGL-ELL).normalized();u0.x*=q;f0.x*=q
            zu=Vector((.02*q,-.22-.15*max(0,-pe),-1)).normalized();hae=f0.rotation_difference(zu).to_matrix();OA,UA=lo,lo@hae
            if c=='R' and gruss>0:
                zo=Vector((-.93,-.10,.02+.30*gruss)).normalized();zf=Vector((-.10+.16*wink,-.08,1)).normalized();A1=u0.rotation_difference(zo).to_matrix();A2=f0.rotation_difference(zf).to_matrix();OA=lo.to_quaternion().slerp(A1.to_quaternion(),gruss).to_matrix();UA=(lo@hae).to_quaternion().slerp(A2.to_quaternion(),gruss).to_matrix()
            s.pose('oa'+c,OA,fr,RU);s.pose('ua'+c,UA,fr,OA)
