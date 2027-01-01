# Neue Einstellungen mit dem neuen Arm: python3 szene2.py RTKQHE   (R Blick auf die Uhr, T Tippen, K Haende an der Fernsteuerung, Q Nachweis, H Hubschrauber, E Flugbuch)
import json;from szene import *;from arm import *;from look import ent
def jackenstoff():
    m=mat('jst',(.022,.036,.040),.82,0,Sheen_Weight=.25);c=N(m,'ShaderNodeTexCoord').outputs['Object'];w=N(m,'ShaderNodeTexWave');w.inputs['Scale'].default_value=900;w.bands_direction='DIAGONAL';L(m,c,w.inputs['Vector']);n=N(m,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=60;L(m,c,n.inputs['Vector']);b=bump(m,w.outputs[0],.00018,.5);bump(m,n.outputs[0],.0016,.35,b);return m
def lage(pos,x,z):
    z=Vector(z).normalized();x=Vector(x);x=(x-z*x.dot(z)).normalized();return Matrix.Translation(pos)@Matrix((x,z.cross(x),z)).transposed().to_4x4()
def links(bild_,M,P=FAUST,hell=2.2,sl=True):
    a=Arm('LINKS');U=uhr_an(a,bild_,hell);a.pose(P);a.lage(M);haare2(a)
    if sl:aermel(a,jackenstoff())
    bpy.context.view_layer.update();return a,U
def tippt(a,ziel,x=(-.10,.93,-.34),z=(-.10,.34,.93),hoch=.0060):
    # rechte Hand: Zeigefinger auf Punkt im Uhrrahmen (m)
    r=Arm('RECHTS',True);r.pose(ZEIGEN);haare2(r,900,5);aermel(r,bpy.data.materials['jst'],seed=7);Ml=a.w.matrix_world;R_=Ml.to_3x3();M=lage((0,0,0),R_@Vector(x),R_@Vector(z));r.lage(M);bpy.context.view_layer.update();t=r.w.matrix_world@r.T@r.r.pose.bones['ze3'].tail;q=Ml@Vector((ziel[0],ziel[1],.0098+hoch));M=Matrix.Translation(q-t)@M;r.lage(M);bpy.context.view_layer.update();return r
BL=lambda M:(lambda x,y,z:M@Vector((x,y,z)))
def armweg(G):
    import bmesh
    for n in('BundL','BundR'):G[n].hide_render=True
    o=G['Jacke'];b=bmesh.new();b.from_mesh(o.data);weg=[]
    for v in b.verts:
        w=o.matrix_world@v.co;q=Vector((abs(w.x),w.y,w.z));d=q-C0;t=d.dot(A)
        if t>-.215 and (d-A*t).length<.12 and q.y<-.03:weg.append(v)
    bmesh.ops.delete(b,geom=weg,context='VERTS');b.to_mesh(o.data);b.free()
def bild2(k,aus):
    s,so=start(sp=SP,B=W_,H=HH,ex=-.35)
    if k=='R':
        M=lage((.02,-.36,1.27),(-1,.10,.06),(.05,.52,.85));a,U=links('schirm/n_start.png',M,LOCKER);p=BL(M);s(aus,p(-.012,-.075,.27),p(.012,-.002,0),44,3.5,oben=M.to_3x3()@Vector((.06,1,0)),fok=p(0,0,.008))
    if k=='T':
        M=lage((.02,-.36,1.27),(-1,.10,.06),(.05,.52,.85));a,U=links('schirm/n_check3.png',M,FAUST);r=tippt(a,(.0098,-.0056));p=BL(M);s(aus,p(-.025,-.070,.27),p(.014,-.022,.004),46,4.5,oben=M.to_3x3()@Vector((.05,1,0)),fok=p(0,0,.010))
    if k in'KL':
        G=pilot('/home/claude/uhr/live.png');ohnekopf(G);stoff();ohnearme(G);g=json.load(open('/home/claude/uhr/griff.json'));M=Matrix(g['M']);a,U=links('schirm/n_flug9.png',M,g['w'],1.8);armweg(G)
        r=Arm('RECHTS',True);r.pose(g['w']);S_=Matrix.Diagonal((-1,1,1,1));MR=S_@M@Matrix.Diagonal((1,-1,1,1));r.lage(MR);haare2(r,900,5);aermel(r,bpy.data.materials['jst'],seed=7);p=BL(M)
        if k=='L':s(aus,p(-.120,.035,.185),p(.055,-.004,-.002),38,4,oben=(0,0,1),fok=p(0,0,.008))
        else:s(aus,(.06,-.12,1.60),(.105,-.305,1.10),36,4,oben=(0,-1,0),fok=(.06,-.35,1.13))
    if k in'QH':
        M=lage((.01,-.46,1.50),(-1,.05,.10),(.02,.94,.34));a,U=links('schirm/n_nachweis.png' if k=='Q' else 'schirm/verkehr_1700.png',M,FAUST,1.5 if k=='Q' else 2.2);p=BL(M)
        if k=='H':H,rt,tr=heli(.9);drehen(rt,tr);H.location=(-7,-70,23);H.rotation_euler=(-.10,.14,.9)
        s(aus,p(.0,-.01,.25) if k=='Q' else (.0,-.17,1.535),p(.006,.018,0) if k=='Q' else (.012,-.46,1.555),48 if k=='Q' else 42,4 if k=='Q' else 5.6,oben=(0,0,1),fok=p(0,0,.008),mb=k=='H')
    if k=='E':
        wiese((-1.5,1.5,-3.6,-.5),4200,frei=lambda x,y:math.hypot(x-.05,y+1.75)<.47,gr=(.55,.95));dreh('p1',[(0,.012),(.39,.012),(.40,.006),(.40,.0)],mat('pad',(.75,.13,.02),.7),None,96).location=(.05,-1.75,0);dreh('p2',[(.30,.0125),(.33,.0125)],mat('padw',(.75,.75,.72),.7),None,96).location=(.05,-1.75,0);D,L_=drohne();D.location=(.05,-1.75,.0307);D.rotation_euler=(0,0,.5)
        for o in L_:
            if o.name=='netz_gimbal':o.location.z+=.0068/D.scale[0]
        M=lage((.0,-.42,1.27),(-1,.06,.04),(.03,.70,.72));a,U=links('schirm/n_ende.png',M,LOCKER);p=BL(M);s(aus,(.01,-.17,1.47),(.03,-.46,1.285),40,3.2,oben=(0,0,1),fok=p(0,0,.008))
if __name__=='__main__':
    for k in sys.argv[1]:bild2(k,f'/tmp/s_{k}.png');ent(f'/tmp/s_{k}.png',f'/tmp/f_{k}.jpg',W=1080)
