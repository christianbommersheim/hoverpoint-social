# baut film5.js / world5.js / sky5.js: Huegel mit Burgruine
exec(open('nacht.py').read().split("f=open('film2.js')")[0])
w=open('world4.js').read()
w=r(w,"export const H=(x,z)=>{","export const BURG=[-600,345];const HB=(x,z)=>{const d=Math.hypot(x-BURG[0],(z-BURG[1])*1.12),k=1-ss(14,150,d);return 40*k*k*(1.15-.15*k)+(fbm(x/26,z/26,3)-.5)*5*ss(18,60,d)*(1-ss(90,170,d))};export const H=(x,z)=>H0(x,z)+HB(x,z);const H0=(x,z)=>{")
w=r(w,"export const forest=(x,z)=>{","export const forest=(x,z)=>{{const d=Math.hypot(x-BURG[0],z-BURG[1]);if(d<175)return d<62?0:vn(x*.045+3,z*.045)>.72?.5:0;}")
i=w.index('export const GSH=`{')+len('export const GSH=`');j=w.index('`',i);w=w[:j]+'{float bd=length(P.xz-vec2(-600.,345.));float bq=smoothstep(172.,128.,bd+(texture(nt,P.xz*.013).r-.5)*50.);if(bq>0.){float g1=texture(nt,P.xz*.021).r,g2=texture(nt,P.xz*.17).g,g3=texture(nt,P.xz*.9).b;vec3 gr=mix(vec3(.105,.135,.036),vec3(.235,.215,.085),smoothstep(.35,.70,g1*.6+g2*.4))*(.62+.75*g3);gr=mix(gr,vec3(.27,.22,.155)*(.7+.6*g3),smoothstep(.56,.70,g2*.55+g1*.25+.32*smoothstep(48.,12.,bd)));a=mix(a,gr,bq);}}'+w[j:]
open('world5.js','w').write(w);open('sky5.js','w').write(open('sky4.js').read().replace('world4','world5'))
f=open('film2.js').read().replace('./world2.js','./world5.js').replace('./sky2.js','./sky5.js').replace("import {U,V,","import {BURG,U,V,")
f="import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';\n"+f
i=f.index("window.start=async");f=f[:i]+open('f.js').read()+"\n"+f[i:]
f=f.replace('F=films[id]()','await ladeN();F=films[id]()');open('film5.js','w').write(f)
