# Hund im Galopp (eigenes Modell): weiche Vereinigung von Kapseln -> Marching Cubes -> GLB. x = vorn, y = hoch, z = Seite; 1 Einheit = 1 m
import numpy as np,bpy
from skimage import measure
D=.0085;lo=np.array([-.86,-.12,-.26]);hi=np.array([.80,.98,.26]);n=((hi-lo)/D).astype(int);G=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*D for i in range(3)],indexing='ij'),-1).astype(np.float32)
def kap(a,b,ra,rb,fl=1):  # Kegelkapsel, fl = seitlich flacher
    a,b=np.array(a,'f'),np.array(b,'f');P=G*np.array([1,1,1/fl],'f');a=a*[1,1,1/fl];b=b*[1,1,1/fl];d=b-a;h=np.clip(((P-a)@d)/(d@d),0,1);return (np.linalg.norm(P-a-h[...,None]*d,axis=-1)-(ra+(rb-ra)*h)).astype('f')
def su(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
S=None
def add(d,k=.035):
    global S;S=d if S is None else su(S,d,k)
# Rumpf: tiefe Brust, eingezogene Taille
add(kap((.20,.60,0),(.02,.60,0),.150,.140,.74));add(kap((.02,.605,0),(-.26,.635,0),.132,.112,.76),.06);add(kap((-.26,.635,0),(-.36,.62,0),.118,.098,.80),.06);add(kap((.24,.55,0),(.30,.62,0),.112,.10,.8),.06)
add(kap((.27,.67,0),(.44,.80,0),.098,.072,.82),.07)                         # Hals
add(kap((.47,.845,0),(.52,.84,0),.076,.066,.92),.05);add(kap((.55,.825,0),(.675,.795,0),.046,.033,.95),.035);add(kap((.55,.80,0),(.655,.765,0),.030,.022,.95),.02);add(kap((.683,.806,0),(.690,.804,0),.017,.015),.008)
for s in(-1,1):
    for i,(a,b,r1,r2) in enumerate((((.445,.885,.060),(.40,.845,.094),.026,.030),((.40,.845,.094),(.372,.775,.100),.030,.020))):add(kap(tuple(np.array(a)*[1,1,s]),tuple(np.array(b)*[1,1,s]),r1,r2),.012)
B=lambda pts,rs,k=.03:[add(kap(pts[i],pts[i+1],rs[i],rs[i+1]),k if i==0 else .018) for i in range(len(pts)-1)]
B([(.24,.56,.075),(.36,.44,.082),(.52,.40,.080),(.63,.33,.078),(.68,.315,.078)],[.068,.044,.030,.024,.026],.055);B([(.22,.55,-.075),(.31,.40,-.082),(.44,.29,-.080),(.55,.25,-.078),(.60,.245,-.078)],[.068,.044,.030,.024,.026],.055)
B([(-.32,.61,.070),(-.40,.44,.085),(-.56,.42,.085),(-.70,.30,.082),(-.755,.275,.082)],[.090,.056,.034,.023,.026],.07);B([(-.31,.60,-.070),(-.33,.42,-.085),(-.48,.36,-.085),(-.60,.22,-.082),(-.655,.20,-.082)],[.090,.056,.034,.023,.026],.07)
B([(-.42,.67,0),(-.54,.75,.01),(-.67,.82,.02),(-.79,.85,.03)],[.036,.034,.040,.014],.03)
# Fell: gerichtete Struehnen als feine Verschiebung
rg=np.random.default_rng(3);from scipy.ndimage import gaussian_filter as gf
f=gf(rg.standard_normal(S.shape),(3.2,1.3,1.3));f/=f.std();f2=gf(rg.standard_normal(S.shape),(7,3,3));f2/=f2.std();kopf=np.clip((G[...,0]-.42)/.1,0,1);S=S-(f*.0030+f2*.0042)*(1-.75*kopf)
v,t,nn,_=measure.marching_cubes(S,0,spacing=(D,)*3);v+=lo
me=bpy.data.meshes.new('hund');me.from_pydata([(p[0],-p[2],p[1]) for p in v],[],t[:,::-1].tolist());me.update()
bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('hund');me.from_pydata([(float(p[0]),float(-p[2]),float(p[1])) for p in v],[],t[:,::-1].tolist());o=bpy.data.objects.new('hund',me);bpy.context.scene.collection.objects.link(o)
for p in me.polygons:p.use_smooth=True
m=bpy.data.materials.new('fell');m.use_nodes=True;me.materials.append(m)
def kugel(n,p,r,c,ro):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=(p[0],-p[2],p[1]),segments=24,ring_count=16);q=bpy.context.object;q.name=n;k=bpy.data.materials.new(n);k.use_nodes=True;b=k.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=ro;q.data.materials.append(k);return q
for s in(-1,1):kugel('auge',(.552,.862,.0475*s),.0135,(.02,.01,.006),.05)
q=kugel('nase',(.703,.806,0),.0175,(.01,.01,.012),.25);q.scale=(.8,1.1,.8)
q=kugel('zunge',(.640,.742,.004),.026,(.55,.12,.13),.35);q.scale=(1.15,.62,.32);q.rotation_euler=(0,.55,0)
bpy.ops.export_scene.gltf(filepath='hund.glb',export_format='GLB');print(len(v),len(t))
