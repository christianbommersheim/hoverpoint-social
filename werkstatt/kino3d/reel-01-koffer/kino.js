// kino.js – Filmbild für jede three.js-Szene (Standardmaterialien, Figuren, Innenräume).
// Ein Filmbild = S Teilbilder, gemittelt. Dadurch entstehen auf einmal und physikalisch richtig:
// Kantenglättung, Bewegungsunschärfe, Tiefenschärfe und weiche Schatten.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
const hal=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r};
const VS='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
// Kiste mit gebrochenen Kanten statt BoxGeometry: Kanten fangen Licht, nichts wirkt mehr wie Pappe
export const kiste=(w,h,d,r=.03)=>new RoundedBoxGeometry(w,h,d,4,Math.min(r,Math.min(w,h,d)*.45));
// Umgebungslicht mit Reflexen. staerke .25 (Nacht) bis .8 (Tag)
export function umgebung(R,scene,staerke=.45,eigene){const p=new THREE.PMREMGenerator(R);scene.environment=p.fromScene(eigene||new RoomEnvironment(),.04).texture;scene.environmentIntensity=staerke}
export function kino(R,W,H){
 const o={type:THREE.HalfFloatType,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter,depthBuffer:false};
 const AC=new THREE.WebGLRenderTarget(W,H,o),SUB=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,depthTexture:new THREE.DepthTexture(W,H,THREE.FloatType)});
 const q=new THREE.Mesh(new THREE.PlaneGeometry(2,2)),qs=new THREE.Scene(),qc=new THREE.Camera();qs.add(q);q.frustumCulled=false;
 const add=new THREE.ShaderMaterial({depthTest:false,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,uniforms:{t:{value:SUB.texture},k:{value:1}},vertexShader:VS,fragmentShader:'varying vec2 u;uniform sampler2D t;uniform float k;void main(){gl_FragColor=vec4(min(texture2D(t,u).rgb,vec3(11.))*k,k);}'});
 const fin=new THREE.ShaderMaterial({depthTest:false,uniforms:{t:{value:AC.texture},ex:{value:1},sat:{value:1.12},fr:{value:0},vg:{value:.7},bl:{value:.10},korn:{value:.03},tief:{value:new THREE.Vector3(-.012,.004,.020)},hell:{value:new THREE.Vector3(.026,.006,-.034)},tint:{value:new THREE.Vector3(1,1,1)}},vertexShader:VS,fragmentShader:`varying vec2 u;uniform sampler2D t;uniform float ex,sat,fr,vg,bl,korn;uniform vec3 tief,hell,tint;
vec3 agx(vec3 v){const mat3 A=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104);v=A*v;v=clamp((log2(max(v,1e-10))+12.47393)/16.5,0.,1.);vec3 x=v,x2=x*x,x4=x2*x2;return 15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232;}
vec3 agxE(vec3 v){const mat3 B=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116);return B*v;}
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){vec2 d=u-.5;vec3 c=vec3(texture2D(t,u+d*.0012).r,texture2D(t,u).g,texture2D(t,u-d*.0012).b);
 vec3 b=texture2D(t,u,2.5).rgb*.4+texture2D(t,u,4.5).rgb*.35+texture2D(t,u,6.3).rgb*.25;c=mix(c,b,bl);c+=max(texture2D(t,u,4.5).rgb-1.2/ex,0.)*.10;
 c*=ex*tint*(1.-vg*dot(d,d)*1.25);c=agx(c);c=pow(max(c,0.),vec3(1.32));float l=dot(c,vec3(.2126,.7152,.0722));c=l+(c-l)*sat;c=max(agxE(c)*1.15-.018,0.);l=dot(c,vec3(.2126,.7152,.0722));
 c+=tief*(1.-smoothstep(0.,.45,l))+hell*smoothstep(.45,.95,l);c+=(h(gl_FragCoord.xy+fr*17.)-.5)*korn*(1.-l*.7);gl_FragColor=vec4(clamp(c,0.,1.),1.);}`});
 const pass=(m,rt)=>{q.material=m;R.setRenderTarget(rt);R.render(qs,qc)};
 // f: {scene,cam,t, update(t), S=16, blende=0 (Linsenradius in Szenen-Einheiten), fokus=THREE.Vector3, verschluss=.5, lichter:[{l,r}], kuppel:{l:DirectionalLight,ziel,d} = weiche Umgebungsschatten, fps=24, ex}
 function bild(f){const S=f.S||16,v=new THREE.Vector3(),rt=new THREE.Vector3(),up=new THREE.Vector3(),fw=new THREE.Vector3();
  R.toneMapping=THREE.NoToneMapping;R.outputColorSpace=THREE.LinearSRGBColorSpace;R.autoClear=true;R.setRenderTarget(AC);R.setClearColor(0,0);R.clear();const L0=(f.lichter||[]).map(x=>x.l.position.clone());
  for(let i=0;i<S;i++){f.update&&f.update(f.t+(f.verschluss??.5)/(f.fps||24)*((i+hal(i+1,5))/S));
   (f.lichter||[]).forEach((x,j)=>{const a=(i*2.39996+j),r=x.r*Math.sqrt((i+.5)/S);x.l.position.copy(L0[j]).add(v.set(Math.cos(a)*r,Math.sin(a*1.7)*r*.6,Math.sin(a)*r))});
   const c=f.cam.clone();c.position.copy(f.cam.position);c.quaternion.copy(f.cam.quaternion);c.updateMatrixWorld();
   if(f.blende&&f.fokus){c.matrixWorld.extractBasis(rt,up,fw);const D=v.copy(f.fokus).sub(c.position).dot(fw.negate()),a=i*2.39996,r=f.blende*Math.sqrt((i+.5)/S),x=Math.cos(a)*r,y=Math.sin(a)*r;c.position.addScaledVector(rt,x).addScaledVector(up,y);c.updateMatrixWorld();c.updateProjectionMatrix();
    c.setViewOffset(W,H,hal(i+1,2)-.5-x/D*H/(2*Math.tan(c.fov*Math.PI/360)),hal(i+1,3)-.5+y/D*H/(2*Math.tan(c.fov*Math.PI/360)),W,H)}
   else c.setViewOffset(W,H,hal(i+1,2)-.5,hal(i+1,3)-.5,W,H);
   if(f.kuppel){const a=i*2.39996,h=.12+.88*((i+.5)/S),r=Math.sqrt(1-h*h);f.kuppel.l.position.set(f.kuppel.ziel.x+Math.cos(a)*r*f.kuppel.d,f.kuppel.ziel.y+h*f.kuppel.d,f.kuppel.ziel.z+Math.sin(a)*r*f.kuppel.d);f.kuppel.l.target.position.copy(f.kuppel.ziel);f.kuppel.l.target.updateMatrixWorld()}R.shadowMap.needsUpdate=true;R.autoClear=true;R.setRenderTarget(SUB);R.setClearColor(0,1);R.clear();R.render(f.scene,c);add.uniforms.k.value=1/S;R.autoClear=false;pass(add,AC);R.autoClear=true}
  (f.lichter||[]).forEach((x,j)=>x.l.position.copy(L0[j]));fin.uniforms.ex.value=f.ex||1;fin.uniforms.fr.value=(f.t*24)%97;pass(fin,null)}
 return{bild,look:fin.uniforms}}
