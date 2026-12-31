# Windraeder an den amtlichen Standorten (BFE), Massstab m (1 = Meter)
import bpy,json,math
from mathutils import Vector
def bauen(W,hoehe,m,ort,par,mat,glut):
    "hoehe(x,y)->Gelaende in Metern; ort(Vector Welt)->Vector Szene"
    D=bpy.data;N=[]
    def mesh(n,v,f):me=D.meshes.new(n);me.from_pydata([[c*m for c in p] for p in v],[],f);me.materials.append(mat);[setattr(p,'use_smooth',True) for p in me.polygons];return me
    def rohr(n,pr,k=24):
        v=[(r*math.cos(2*math.pi*i/k),r*math.sin(2*math.pi*i/k),z) for r,z in pr for i in range(k)];return mesh(n,v,[(a*k+i,a*k+(i+1)%k,(a+1)*k+(i+1)%k,(a+1)*k+i) for a in range(len(pr)-1) for i in range(k)]+[tuple((len(pr)-1)*k+i for i in range(k))])
    turm=rohr('turm',[(2.1,-6),(2.0,20),(1.7,60),(1.25,93.5)]);g=rohr('gondel',[(0.01,-5.2),(1.75,-4.8),(1.95,-1),(1.9,2.6),(1.3,4.6),(.05,6.0)])
    v=[];f=[];Q=[(1.0,1.6,.8),(2.6,1.9,.55),(8,3.4,.42),(16,2.9,.34),(28,2.0,.24),(38,1.25,.15),(44,.55,.07),(45,.12,.03)]
    for z,c,d in Q:
        tw=math.radians(16*(1-z/45));P=[(-.3*c,0),(.05*c,d),(.45*c,d*.5),(.7*c,0),(.45*c,-d*.35),(.05*c,-d*.8)]
        for x,y in P:v.append((x*math.cos(tw)-y*math.sin(tw),x*math.sin(tw)+y*math.cos(tw),z))
    k=6;f=[(a*k+i,a*k+(i+1)%k,(a+1)*k+(i+1)%k,(a+1)*k+i) for a in range(len(Q)-1) for i in range(k)];bl=mesh('blatt',v,f);az=math.radians(235)
    for j,x in enumerate(json.load(open('/home/claude/geo/wka.json'))):
        a,b=x['geometry']['x']-W.EC,x['geometry']['y']-W.NC;h=hoehe(a,b)
        if h is None:continue
        w=D.objects.new('wka',None);bpy.context.collection.objects.link(w);w.parent=par;w.location=ort(Vector((a,b,h)));w.rotation_euler=(0,0,-az)
        def o(n,me,p,l,r=(0,0,0)):q=D.objects.new(n,me);bpy.context.collection.objects.link(q);q.parent=p;q.location=[c*m for c in l];q.rotation_euler=r;return q
        o('t',turm,w,(0,0,0));o('g',g,w,(0,1.0,95),(-math.pi/2,0,0));n=o('nabe',None,w,(0,5.4,95));[o('b',bl,n,(0,0,0),(0,q*2*math.pi/3,0)) for q in range(3)];N.append((n,j*1.3))
    return N
def drehen(N,t):
    for n,p in N:n.rotation_euler=(0,p+t*1.55,0)
