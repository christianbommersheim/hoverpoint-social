# baut film6.js: Die letzte Minute (Wiese, Zeit friert ein)
exec(open('nacht.py').read().split("f=open('film2.js')")[0])
f=open('film2.js').read().replace('./world2.js','./world4.js').replace('./sky2.js','./sky4.js')
f="import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {biene,fell,strae} from './biene.js';\n"+f
i=f.index("window.start=async");f=f[:i]+open('m.js').read()+"\n"+f[i:]
f=f.replace('F=films[id]()','await ladeN();F=films[id]()');assert 'U.time.value=tt;' in f
f=f.replace('U.time.value=tt;','U.time.value=f.zeit??tt;');
# Dunst der Sonne liegt vor nahen Motiven schwaecher (nd), sonst werden Auge und Nase des Hundes grau
def r(a,b):
    global f;assert f.count(a)==1,(f.count(a),a);f=f.replace(a,b)
r('uniform float ex,sat,fr,vg,gr,asp,fade;','uniform float ex,sat,fr,vg,gr,asp,fade,nd;');r('fade:{value:1}},vertexShader:VS','fade:{value:1},nd:{value:0}},vertexShader:VS')
r('if(sp.z>0.){vec2 s=sp.xy;','vec3 c0=c;if(sp.z>0.){vec2 s=sp.xy;')
r('c*=ex*tint*(1.-vg*','c=mix(c,c0,nd*(1.-smoothstep(4.,16.,textureLod(t,u,0.).a)));c*=ex*tint*(1.-vg*')
open('film6.js','w').write(f)
