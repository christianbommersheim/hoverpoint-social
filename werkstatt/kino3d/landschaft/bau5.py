import re
W='/home/claude/w/v4/'
s=open(W+'film_alt.js').read()
i=s.index('films.c=');j=s.index('films.d=');old=s[i:j]
def cut(a,b):x=old.index(a);return old[x:old.index(b,x)]
RS=cut(' const rs=',' ex(rs(SW+8');TB=cut(' const tb=',' const TL=');LW=cut('{const lw=',' const du=')
new=open(W+'c2.js').read().replace('__RS__',RS.rstrip()).replace('__TB__',TB.rstrip()).replace('__LAWN__',LW.rstrip())
s=s[:i]+new+s[j:]
s=s.replace("import {bakeSky,skyMesh","import {get3,bakeSky,skyMesh").replace("rp,vn,groundMat}","rp,vn,groundMat,GSH}")
for a0,b0,f in(('films.a=','// ======== B','a2.js'),('films.b=','// ======== C (F','b2.js'),('films.d=','window.start=async','d2.js')):
    x=s.index(a0);y=s.index(b0,x);s=s[:x]+open(W+f).read()+s[y:]
s=s.replace("'./world.js'","'./world2.js'").replace("'./sky.js'","'./sky2.js'")
assert '<.6)continue;fl.push' in s;s=s.replace('<.6)continue;fl.push','<3.3)continue;fl.push')
a=s.index("function mood(m");s=s[:a]+open(W+'vol2.js').read()+s[a:]
# Bildschleife
s=s.replace("OUT=new T.WebGLRenderTarget(W,HH,{type:T.HalfFloatType});","OUT=new T.WebGLRenderTarget(W,HH,{type:T.HalfFloatType});window.MX=new T.WebGLRenderTarget(W,HH,o);window.M2=new T.WebGLRenderTarget(W,HH,o);SR=new T.WebGLRenderTarget(W*.75|0,HH*.75|0,{type:T.HalfFloatType,depthBuffer:false});VR=new T.WebGLRenderTarget(W/2,HH/2,{type:T.HalfFloatType,depthBuffer:false});VU.n3.value=get3();U.seaT.value=SR.texture;U.res.value.set(W,HH);",1)
k="c.setViewOffset(W,h,hal(i+1,2)"
assert k in s
s=s.replace(k,"if(!i){c.updateMatrixWorld();volCam(c);VU.fr.value=(t*24)%61;U.sea.value=VOL.sea;U.rb.value=VOL.rb;if(VOL.sea){VU.sl.value.set(-95,-330,1,1);VU.hol.value.set(0,0,-2,-1);VU.dd.value=0;pass(seaM,SR)}}"+k,1)
k=" dofM.uniforms.t.value=AC.texture;"
assert k in s
s=s.replace(k," let SC=AC;if(VOL.tal){VU.t.value=AC.texture;VU.sl.value.set(VOL.talA[0],VOL.talA[1],.30,3.2);VU.hol.value.set(...VOL.hol);VU.dd.value=1;pass(seaM,VR);mixM.uniforms.t.value=AC.texture;mixM.uniforms.v.value=VR.texture;mixM.uniforms.px.value.set(2/W,2/h);pass(mixM,M2);SC=M2}if(VOL.pf||VOL.hz||VOL.dust.w>0){VU.t.value=SC.texture;VU.ds.value=VOL.ds;VU.gy.value=VOL.gy;VU.pfa.value=VOL.pf;VU.hz.value=VOL.hz;VU.dust.value.copy(VOL.dust);pass(volM,VR);mixM.uniforms.t.value=SC.texture;mixM.uniforms.v.value=VR.texture;mixM.uniforms.px.value.set(2/W,2/h);pass(mixM,MX);SC=MX}\n dofM.uniforms.t.value=SC.texture;",1)
s=s.replace("cmpM.uniforms.t.value=AC.texture;","cmpM.uniforms.t.value=SC.texture;",1)
# LABEL
k="return[cvs.toDataURL('image/jpeg',.96),{}]";assert k in s
s=s.replace(k,"let me={};if(f0.lab!=null){const c=new T.PerspectiveCamera(f0.fov,W/h,1,9000);c.position.copy(f0.cam);c.lookAt(f0.at);c.updateMatrixWorld();if(typeof f0.lab=='number')me.lab=f0.lab;else me.lab=f0.lab.map(q=>{const v=V(...q).project(c);return[(v.x+1)/2,(1-v.y)/2]})}return[cvs.toDataURL('image/jpeg',.96),me]",1)
open(W+'film2.js','w').write(s)
w=open(W+'../v3/world.js').read()
w=w.replace("E:{value:1}};","E:{value:1},nite:{value:0},sea:{value:0},seaT:{value:null},res:{value:new T.Vector2(720,1280)},rb:{value:0}};",1).replace("uniform float zt,E;","uniform float zt,E,nite;",1).replace("const GSH=","export const GSH=",1)
k="ro=mix(1.,.06,gl*(1.-bar));";assert k in w
w=w.replace(k,k+"wl=gl*(1.-bar)*nite*step(.22,h1(vec2(ci*3.+D.w*31.,fl+D.w*7.)))*mix(vec3(1.,.27,.035),vec3(1.,.45,.12),h1(vec2(D.w*9.,ci)))*E*(11.+6.*rn1);",1)
w=w.replace("fs:`a=tc;vec2 fw","fs:`vec3 wl=vec3(0.);a=tc;vec2 fw",1);k="a*=.8+.35*h1(vec2(floor(u.x*5.+.5*mod(r,2.)),r));}`";assert k in w
w=w.replace(k,k[:-1]+"e+=wl;`",1)
open(W+'world2.js','w').write(w)
y=open(W+'../v3/sky.js').read()
y=y.replace("export function bakeSky","export const get3=()=>n3=n3||mk3();\nexport function bakeSky",1).replace("uniform vec2 low;uniform vec3 sunC;","uniform vec2 low,res;uniform vec3 sunC;uniform float sea,rb;uniform vec3 sun;uniform sampler2D seaT;",1).replace("O=vec4(c,6000.);}`","if(rb>0.){float an=degrees(acos(clamp(dot(r,-sun),-1.,1.)));float k=(an-40.2)/2.4,k2=(52.6-an)/3.2;vec3 A=vec3(exp(-pow((k-.86)*3.6,2.))+.25*exp(-pow((k-.02)*6.,2.)),exp(-pow((k-.50)*3.6,2.)),exp(-pow((k-.16)*3.8,2.)));vec3 B=vec3(exp(-pow((k2-.86)*3.6,2.)),exp(-pow((k2-.5)*3.6,2.)),exp(-pow((k2-.16)*3.8,2.)));float g=smoothstep(-.02,.10,r.y);c+=(A*1.0+B*.22+vec3(.10)*smoothstep(41.,34.,an))*rb*g;}if(sea>.5){vec4 v=texture(seaT,gl_FragCoord.xy/res);c=c*v.a+v.rgb;}O=vec4(c,6000.);}`",1)
open(W+'sky2.js','w').write(y.replace("'./world.js'","'./world2.js'"))

open(W+'index2.html','w').write(open(W+'index.html').read().replace('film.js','film2.js'));open(W+'go2.py','w').write(open(W+'go.py').read().replace('index.html','index2.html'))
