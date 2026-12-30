// Kern: Renderer, Filmlook, Drohnie, Helfer
import * as THREE from 'three';
export {THREE};
export const W=1080,H=1920,q=new URLSearchParams(location.search),SC=+(q.get('sc')||.6);
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),pr=(t,a,d)=>cl((t-a)/d),mix=(a,b,k)=>a+(b-a)*k,eo=k=>1-(1-k)**3,ei=k=>k*k*k,eio=k=>k<.5?4*k**3:1-(-2*k+2)**3/2,
 back=k=>{const c=1.9;return 1+(c+1)*(k-1)**3+c*(k-1)**2},sm=k=>k*k*(3-2*k);
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const hash=n=>{const x=Math.sin(n*127.1)*43758.5453;return x-Math.floor(x)};
export const noise=t=>{const i=Math.floor(t),f=sm(t-i);return mix(hash(i),hash(i+1),f)*2-1};
export const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});
R.setPixelRatio(1);R.setSize(W,H,false);document.body.appendChild(R.domElement);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;
const w=Math.round(W*SC),h=Math.round(H*SC);
const RT=new THREE.WebGLRenderTarget(w,h,{samples:4,type:THREE.HalfFloatType}),B1=new THREE.WebGLRenderTarget(w>>2,h>>2,{type:THREE.HalfFloatType}),B2=B1.clone(),B3=new THREE.WebGLRenderTarget(w>>4,h>>4,{type:THREE.HalfFloatType}),B4=B3.clone();
export const ov=document.createElement('canvas');ov.width=W;ov.height=H;export const g=ov.getContext('2d');
const OT=new THREE.CanvasTexture(ov);OT.colorSpace=THREE.NoColorSpace;OT.generateMipmaps=false;OT.minFilter=THREE.LinearFilter;
const quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2)),qs=new THREE.Scene(),qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);qs.add(quad);
const VS='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
const blur=new THREE.ShaderMaterial({uniforms:{t:{value:null},d:{value:new THREE.Vector2},th:{value:0}},vertexShader:VS,fragmentShader:`varying vec2 u;uniform sampler2D t;uniform vec2 d;uniform float th;void main(){vec3 s=vec3(0.);float n=0.;for(int i=-4;i<=4;i++){float k=exp(-float(i*i)/8.);vec3 c=texture2D(t,u+d*float(i)).rgb;c=max(c-th,0.);s+=min(c,vec3(3.))*k;n+=k;}gl_FragColor=vec4(s/n,1.);}`});
export const U={t:{value:RT.texture},b:{value:B1.texture},b3:{value:B3.texture},o:{value:OT},T:{value:0},look:{value:0},bl:{value:.6},ex:{value:1},fl:{value:0},glitch:{value:0},pause:{value:0},fade:{value:1},rew:{value:0}};
const post=new THREE.ShaderMaterial({uniforms:U,vertexShader:VS,fragmentShader:`
varying vec2 u;uniform sampler2D t,b,b3,o;uniform float T,look,bl,ex,fl,glitch,pause,fade,rew;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n1(float x){float i=floor(x),f=fract(x);return mix(h(vec2(i,3.)),h(vec2(i+1.,3.)),f*f*(3.-2.*f));}
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
vec3 sc(vec2 p,float ca){vec3 c;c.r=texture2D(t,p+vec2(ca,0.)).r;c.g=texture2D(t,p).g;c.b=texture2D(t,p-vec2(ca,0.)).b;return c;}
vec4 ot(vec2 p){return texture2D(o,p);}
void main(){vec2 p=u;float fr=floor(T*24.);
 bool v=look<.5;bool bw=look>1.5;
 if(v){float ln=n1(p.y*90.+fr*7.)-.5;p.x+=ln*.0012+glitch*(n1(p.y*14.+fr*3.)-.5)*.14*step(.45,n1(p.y*5.+fr));
  float tr=smoothstep(.05,.0,abs(p.y-fract(.13+T*.11)))*.004;p.x+=tr*(h(vec2(floor(p.y*600.),fr))-.5);
  if(pause>.5){float bd=step(.04,abs(p.y-.17))*step(.03,abs(p.y-.83));p.x+=(1.-bd)*(h(vec2(floor(p.y*260.),fr))-.5)*.10;}
  if(rew>.5){p.x+=(h(vec2(floor(p.y*120.),fr))-.5)*.05*step(.72,fract(p.y*3.+T*2.));}}
 if(bw){p+=vec2(n1(fr*1.7)-.5,n1(fr*2.3+9.)-.5)*.0022;}
 vec3 c=sc(p,v?.0016+glitch*.012:.0003);vec3 b1=texture2D(b,p).rgb,b2=texture2D(b3,p).rgb;
 c+=b1*bl*.55+b2*bl*.85;c*=ex;c=aces(c);c=pow(c,vec3(1./2.2));
 float d=distance(u,vec2(.5));if(v){vec3 st=vec3(0.);for(int i=-9;i<=9;i++){vec3 q=texture2D(b,vec2(p.x+float(i)*.035,p.y)).rgb;st+=max(q-.55,0.)*exp(-float(i*i)/26.);}c+=st*vec3(.10,.16,.30)*.42;}
 if(v){float L=dot(c,vec3(.3,.59,.11));c=mix(vec3(L),c,1.12);c=mix(c*vec3(.86,1.0,1.16)+vec3(.0,.012,.026),c*vec3(1.13,1.0,.80),smoothstep(.12,.62,L));c=pow(c,vec3(1.08));}
 else if(!bw){c=pow(c,vec3(.94));c*=vec3(1.07,1.0,.88);c=mix(vec3(.05,.03,.035),vec3(1.,.985,.94),c);}
 vec4 a=v?vec4(ot(p+vec2(.0009,0.)).r,ot(p).g,ot(p-vec2(.0009,0.)).b,ot(p).a):ot(p);
 c=c*(1.-a.a)+a.rgb;
 if(v){c*=.965+.035*sin(u.y*1920.*3.14159/2.);c+=(h(floor(u*vec2(270.,480.))+fr)-.5)*.035;c*=1.-.55*smoothstep(.42,.8,d);
  c+=glitch*.12*h(vec2(floor(p.y*300.),fr));if(pause+rew>.5){float bd=1.-step(.03,abs(p.y-.17))*step(.022,abs(p.y-.83));c+=bd*.35*step(.6,h(vec2(floor(p.x*90.),floor(p.y*400.)+fr)));}}
 else if(!bw){c+=(h(floor(u*vec2(405.,720.))+fr)-.5)*.022;c*=1.-.45*smoothstep(.45,.85,d);}
 else{float l=dot(c,vec3(.34,.5,.16));l=smoothstep(-.04,1.03,l);l*=.955+.045*n1(fr*.9);l+=(h(floor(u*vec2(360.,640.))+fr)-.5)*.055;
  float sx=h(vec2(floor(fr/5.),1.));float s1=smoothstep(.0011,.0,abs(u.x-sx))*step(.62,h(vec2(floor(fr/5.),2.)));l+=s1*.16;
  vec2 dp=vec2(h(vec2(fr,5.)),h(vec2(fr,6.)));float du=smoothstep(.006,.003,distance(u*vec2(1.,1.78),dp*vec2(1.,1.78)))*step(.75,h(vec2(fr,7.)));l=mix(l,.1,du*.7);
  l*=1.-.8*smoothstep(.40,.74,d);c=vec3(l)*vec3(1.,.985,.955);}
 c=mix(c,vec3(1.),fl);c*=fade;gl_FragColor=vec4(c,1.);}`});
const pass=(m,tg)=>{quad.material=m;R.setRenderTarget(tg);R.render(qs,qc)};
export function present(sc,cam){R.setRenderTarget(RT);R.toneMapping=THREE.NoToneMapping;R.outputColorSpace=THREE.LinearSRGBColorSpace;R.render(sc,cam);
 blur.uniforms.t.value=RT.texture;blur.uniforms.th.value=.75;blur.uniforms.d.value.set(1.4/(w>>2),0);pass(blur,B2);blur.uniforms.th.value=0;blur.uniforms.t.value=B2.texture;blur.uniforms.d.value.set(0,1.4/(h>>2));pass(blur,B1);
 blur.uniforms.t.value=B1.texture;blur.uniforms.d.value.set(1.3/(w>>4),0);pass(blur,B4);blur.uniforms.t.value=B4.texture;blur.uniforms.d.value.set(0,1.3/(h>>4));pass(blur,B3);
 OT.needsUpdate=true;pass(post,null)}
// Texturen
const TL=new THREE.TextureLoader();export const wait=[];
export const tex=(u,srgb=true)=>{const t=TL.load(u);wait.push(new Promise(r=>{const c=()=>t.image&&t.image.complete&&t.image.width?r():setTimeout(c,30);c()}));if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t};
export function ctex(w,h,f,o={}){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');f(x,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;if(o.rep){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(...o.rep)}t.cv=c;t.cx=x;return t}
export const col=c=>new THREE.Color(c);
export const mat=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.7,metalness:0,...o});
export const glow=(c,k=2,o={})=>new THREE.MeshBasicMaterial({color:col(c).multiplyScalar(k),...o});
export function box(p,w,h,d,m,x=0,y=0,z=0,o={}){const e=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);e.position.set(x,y,z);e.castShadow=o.c!==0;e.receiveShadow=true;p.add(e);return e}
export function cyl(p,r1,r2,h,m,x=0,y=0,z=0,s=24){const e=new THREE.Mesh(new THREE.CylinderGeometry(r1,r2,h,s),m);e.position.set(x,y,z);e.castShadow=e.receiveShadow=true;p.add(e);return e}
export function sph(p,r,m,x=0,y=0,z=0){const e=new THREE.Mesh(new THREE.SphereGeometry(r,24,16),m);e.position.set(x,y,z);e.castShadow=true;p.add(e);return e}
export const softdot=ctex(128,128,(x)=>{const r=x.createRadialGradient(64,64,0,64,64,64);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.35,'rgba(255,255,255,.45)');r.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=r;x.fillRect(0,0,128,128)});
export function spr(p,c,s,x,y,z,k=1){const e=new THREE.Sprite(new THREE.SpriteMaterial({map:softdot,color:col(c).multiplyScalar(k),blending:THREE.AdditiveBlending,depthWrite:false,transparent:true}));e.scale.set(s,s,1);e.position.set(x,y,z);p.add(e);return e}
// Drohnie: Original-Posen als Aufsteller im Raum, Mundbewegung über zwei Posen
const P={cool:[1908,1214,1],schlaf:[1890,1068,1.2],herz:[1635,988,1],froh:[667,436,1],daumen:[1917,1076,1.03],griff:[2008,1347,.97],lacht:[1849,1147,1],traurig:[560,341,1],zwinkert:[1837,1174,1],winkt:[1979,1395,1.3],schreck:[560,356,1],held:[900,541,1.55,'webp'],karte:[700,496,1.08,'webp'],skeptisch:[695,429,1.05,'webp']};
const PT={};for(const k in P)PT[k]=tex(`img/${k}.${P[k][3]||'png'}`);
const disc=ctex(256,256,(x)=>{x.translate(128,128);const r=x.createRadialGradient(0,0,10,0,0,126);r.addColorStop(0,'rgba(40,48,58,.75)');r.addColorStop(.82,'rgba(60,70,82,.42)');r.addColorStop(.9,'rgba(30,140,230,.6)');r.addColorStop(1,'rgba(60,70,82,0)');x.fillStyle=r;x.beginPath();x.arc(0,0,127,0,7);x.fill();x.globalCompositeOperation='destination-out';for(let i=0;i<4;i++){x.rotate(Math.PI/2);x.fillStyle='rgba(0,0,0,.35)';x.beginPath();x.moveTo(0,0);x.arc(0,0,127,0,.5);x.fill()}});
export class Drohnie{constructor(p,s=1,o={}){this.g=new THREE.Group;this.s=s;this.m={};this.inner=new THREE.Group;this.g.add(this.inner);p.add(this.g);
  for(const k in P){const [w,h,f]=P[k],a=f*s,m=new THREE.MeshStandardMaterial({map:PT[k],emissiveMap:PT[k],emissive:col(0xffffff),emissiveIntensity:o.em??.35,transparent:true,alphaTest:.35,roughness:.6,side:2}),e=new THREE.Mesh(new THREE.PlaneGeometry(a,a*h/w),m);e.castShadow=true;e.customDepthMaterial=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,map:PT[k],alphaTest:.4});e.visible=false;e.renderOrder=5;this.inner.add(e);this.m[k]=e}
  this.d=[-1,1].map(i=>{const e=new THREE.Mesh(new THREE.PlaneGeometry(.36*s,.13*s),new THREE.MeshBasicMaterial({map:disc,transparent:true,depthWrite:false}));e.position.set(i*.40*s,.262*s,.012*s);e.renderOrder=6;this.inner.add(e);return e});
  const f=new THREE.Group;f.position.set(0,-.235*s,.03*s);const bm=mat(o.fliege||0x16161c,{roughness:.35});for(const i of[-1,1]){const c=new THREE.Mesh(new THREE.ConeGeometry(.062*s,.12*s,4),bm);c.rotation.z=i*Math.PI/2;c.position.x=i*.06*s;c.scale.z=.35;c.renderOrder=7;f.add(c)}const k=new THREE.Mesh(new THREE.BoxGeometry(.034*s,.05*s,.03*s),bm);f.add(k);this.f=f;f.visible=false;this.inner.add(f);this.set('froh')}
 set(k){for(const n in this.m)this.m[n].visible=n==k;this.k=k;const b=['cool','herz','froh','lacht','traurig','zwinkert','schreck','daumen'].includes(k);this.d.forEach(e=>e.visible=b&&this.spin!==0);if(k=='daumen')this.d.forEach((e,i)=>e.position.x=(i?.27:-.43)*this.s);else this.d.forEach((e,i)=>e.position.x=(i?.4:-.4)*this.s)}
 // pose, Sprechlautstärke, Zeit
 up(k,a,t,o={}){let n=k;if(a>.05&&['froh','lacht','zwinkert','daumen'].includes(k)&&!o.fix)n=a>.12?'lacht':'froh';this.spin=o.spin??1;this.set(n);this.inner.scale.set(1+a*.05,1+a*.12,1);this.inner.position.y=(o.still?0:Math.sin(t*2.6)*.028*this.s);this.inner.rotation.z=(o.tilt||0)+(o.still?0:Math.sin(t*1.7)*.03);this.d.forEach((e,i)=>{e.scale.x=.9+.16*Math.abs(Math.sin(t*47+i*2));e.scale.y=.8+.4*Math.abs(Math.cos(t*39+i))});this.f.visible=!!o.fliege}
 at(x,y,z,ry=0){this.g.position.set(x,y,z);this.g.rotation.y=ry}
 face(cam,k=1){const d=cam.position.clone().sub(this.g.position);this.g.rotation.y=Math.atan2(d.x,d.z)*k}}
export function look(c,x,y,z,a,b,d,f,r=0){c.position.set(x,y,z);c.up.set(Math.sin(r),Math.cos(r),0);c.lookAt(a,b,d);if(c.fov!=f){c.fov=f;c.updateProjectionMatrix()}}
export const cam=()=>new THREE.PerspectiveCamera(40,W/H,.1,2500);
