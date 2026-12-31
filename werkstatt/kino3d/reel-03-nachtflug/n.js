// ======== N: Nachtflug. Die Nacht gehoert dir. Mit Licht.   Schnitte auf 116,2 BPM
let GD,GP;const ladeN=async()=>{const l=new GLTFLoader();GD=(await l.loadAsync('hoverpoint-drohne.glb')).scene;GP=(await l.loadAsync('pilot.glb')).scene};
const BT=60/116.2,NC=[0,8,20,30,40,50,58].map(b=>b*BT);
const blk=t=>{const x=((t/BT)%2+2)%2*BT;return x<.02?x/.02:x<.13?1:Math.exp(-(x-.13)*16)};   // ein Blitz alle zwei Schlaege
const vonGLB=(sc,skip=()=>0)=>{const g=new T.Group();sc.updateMatrixWorld(true);const by=new Map();sc.traverse(e=>{if(!e.isMesh||skip(e))return;const k=e.material.name;if(!by.has(k))by.set(k,[]);const q=e.geometry.clone().applyMatrix4(e.matrixWorld);by.get(k).push([q,e.material])});
 for(const[k,l]of by){for(const[q,m]of l){const c=m.color,o=mk({fs:`a=vec3(${c.r.toFixed(4)},${c.g.toFixed(4)},${c.b.toFixed(4)});ro=${Math.max(.05,m.roughness).toFixed(2)};`});const e=new T.Mesh(q,o);e.frustumCulled=false;e.userData.mat=k;g.add(e)}}return g};
// leuchtende Punkte: Lampen, ferne Orte, Blinklicht. w: Einschaltschwelle
function lichter(list){const n=list.length,g=new T.InstancedBufferGeometry(),q=new T.PlaneGeometry(1,1);g.index=q.index;for(const k of['position','uv','normal'])g.attributes[k]=q.attributes[k];const a=new Float32Array(n*4),b=new Float32Array(n*4);list.forEach((l,i)=>{a.set([l.x,l.y,l.z,l.s],i*4);b.set([...l.c,l.w??0],i*4)});g.setAttribute('iR',new T.InstancedBufferAttribute(a,4));g.setAttribute('iC',new T.InstancedBufferAttribute(b,4));g.instanceCount=n;const an={value:1},st={value:1};
 const m=glow(`float r=length(u-.5)*2.;float co=exp(-r*r*190.)*22.+exp(-r*13.)*2.2+exp(-r*4.5)*.13*smoothstep(1.,.5,r);O=vec4(cc.rgb*E*co*st,on);`,{an,st},'',{h:'uniform float st;in vec4 cc;in float on;'});
 m.vertexShader=m.vertexShader.replace('out vec3 P,N;','out vec3 P,N;in vec4 iR,iC;out vec4 cc;out float on;uniform float an;').replace('P=(modelMatrix*vec4(position,1.)).xyz;',`cc=iC;on=smoothstep(0.,.04,an-iC.w);vec3 c0=(modelMatrix*vec4(iR.xyz,1.)).xyz;vec3 v=normalize(c0-cameraPosition);float L=length(c0-cameraPosition);vec3 rt=normalize(cross(v,vec3(0,1,0))),up=cross(rt,v);float s=max(iR.w,L*.0125);P=c0+(rt*position.x+up*position.y)*s;`);
 const e=G(g,m,10);e.userData.an=an;e.userData.st=st;return e}
films.n=()=>{const s=set(),C=NC;s.d.visible=false;scene.remove(s.d);const K=.42;
 const dg=new T.Group(),di=vonGLB(GD,e=>/propeller|blatt/.test(e.name+(e.parent?.name||''))||['led','led.001','led.002','led.003','leucht'].includes(e.material.name));di.scale.setScalar(K);dg.add(di);add(dg);
 const led=(x,y,z,c,r)=>{const e=new T.Mesh(new T.SphereGeometry(r,14,10),new T.MeshBasicMaterial({color:C3(c)}));e.position.set(x*K,y*K,z*K);e.userData.nosh=1;dg.add(e);return e};function C3(c){return new T.Color(...c)}
 const gr=[led(-.335,-.03,.248,[0,0,0],.0065),led(.335,-.03,.248,[0,0,0],.0065),led(0,-.056,.052,[0,0,0],.007)];led(-.345,.0,-.268,[5,5.6,6],.0055);led(.345,.0,-.268,[5,5.6,6],.0055);
 const disc=[];for(const[x,y,z]of[[-.335,.06,.248],[.335,.06,.248],[-.345,.087,-.268],[.345,.087,-.268]]){const d=G(new T.CircleGeometry(.20*K,48).rotateX(-Math.PI/2),glow(`float r=length(u-.5)*2.;float a=atan(u.y-.5,u.x-.5);O=vec4(vec3(.05,.06,.07)*E,smoothstep(1.,.96,r)*smoothstep(.08,.2,r)*(.16+.10*pow(.5+.5*sin(a*2.+time*41.),3.)));`,{},'',{add:false}),9);d.position.set(x*K,y*K,z*K);dg.add(d);disc.push(d)}
 const halo=add(lichter([{x:0,y:0,z:0,s:1,c:[.05,1,.24]}]));
 const pil=add(vonGLB(GP));for(const e of pil.children){const q=e.geometry.attributes.position,W=-.36;for(let i=0;i<q.count;i++){const y=q.getY(i),z=q.getZ(i),k=ss(1.47,1.57,y)*W,Y=y-1.50,Z=z+.02;if(!k)continue;q.setY(i,1.50+Y*Math.cos(k)-Z*Math.sin(k));q.setZ(i,-.02+Y*Math.sin(k)+Z*Math.cos(k))}e.geometry.computeVertexNormals()}pil.userData.nosh=0;
 // Lampen an den Strassen und ferne Orte
 sd(51);const L=[];for(const p of rp.slice(0,6))for(let k=2;k<p.length;k+=6){const q=p[k],r=Math.hypot(q.x,q.z);if(r>225)continue;const n=p[Math.min(k+1,p.length-1)],a=Math.atan2(n.x-q.x,n.z-q.z),x=q.x+Math.cos(a)*4.6,z=q.z-Math.sin(a)*4.6;L.push({x,y:H(x,z)+6.2,z,s:7.5,c:[7,3.3,1.0],w:.12+.5*R()})}
 for(let k=0;k<70;k++){const a=R()*6.283,r=rr(1000,4200),cx=Math.cos(a)*r,cz=Math.sin(a)*r,n=20+R()*70|0,sp=rr(70,210);for(let i=0;i<n;i++){const x=cx+(R()+R()+R()-1.5)*sp*1.5,z=cz+(R()+R()+R()-1.5)*sp,w=R();L.push({x,y:H(x,z)+rr(4,9),z,s:3,c:w<.75?[2.6,1.25,.40]:w<.93?[2.2,2.1,1.7]:[1.3,1.8,2.4],w:.05+.6*R()})}}
 const lam=add(lichter(L));s.hide.push(dg,halo,lam,pil);
 const nb=(o)=>nachtHimmel(rn,{glow:o.glow||vF.clone(),mond:o.mond||sunDir(-.5,.75,.62),gc:[.30,.155,.075],zen:[.012,.026,.075],hor:[.060,.115,.200],k:1,cl:o.cl||0});
 const M={b:nb({cl:.55}),sc:'#a9c6ff',sunE:.95,ex:.40,fog:.9,low:.0013,lowH:16,cs:0,wind:.16,E:.42,gr:0,sat:1.10,tint:[1,1,1.02]};let cur=-1;
 const nase=(P,y,p=0,r=0)=>{dg.position.copy(P);dg.rotation.set(p,y,r,'YXZ')};
 const blitz=(t,st=1)=>{const b=blk(t)*st;gr.forEach(e=>e.material.color.setRGB(.05+.5*b,.25+26*b,.10+6*b));dg.updateMatrixWorld();const p=V(0,-.03,.12).multiplyScalar(K*1.1).applyMatrix4(dg.matrixWorld);U.bli.value.set(p.x,p.y-.05,p.z,.30*b);halo.position.copy(p);halo.userData.st.value=.02+.42*b;return b};
 return{t:t=>{moveCars(t);const[i,l,u]=cut(C,t);if(cur<0){cur=0;mood(M);statics(s.hide)}
  U.stern.value=1;U.nite.value=1;lam.userData.an.value=1;U.schein.value.w=0;VOL.sea=0;VOL.pf=0;VOL.hz=0;VOL.tal=0;VOL.rb=0;VOL.dust.set(0,0,0,0);U.wash.value.set(MEADOW[0],MEADOW[1],0);s.du.visible=false;s.bird(0,0,false);s.show(true,true);pil.visible=false;dg.visible=halo.visible=true;let P,f;
  if(i==1){ // steigt am Ortsrand, Lichter gehen nacheinander an
   const e=ss(-.05,1.02,u);U.nite.value=mix(.0,1,ss(.02,.92,u));lam.userData.an.value=mix(.0,.75,ss(.0,.95,u));P=rel(s.M,mix(3,9,e),mix(-.5,-1.5,e),mix(1.7,34,Math.pow(e,1.25)));nase(P.clone().add(hand(t*1.3,.03)),YV+mix(.45,.15,e),-.09,.03*Math.sin(t*1.7));blitz(t);
   const c=rel(P,mix(-1.25,-1.75,e),mix(.10,.42,e),mix(-.20,.66,e)).add(hand(t,.02));f=base({cam:c,at:rel(P,6,mix(-.1,-.75,e),mix(1.35,-.55,e)),fov:54,near:.2,K:.9,fd:c.distanceTo(P),S:8})}
  else if(i==3){ // Pilot als Silhouette
   pil.visible=true;const p0=rel(s.M,-1.1,.55,0);p0.y=H(p0.x,p0.z)+.0;pil.position.copy(p0);pil.rotation.y=Math.atan2(vF.x,vF.z)+.32;P=rel(s.M,24,mix(-9.5,-6.5,u),mix(8.2,10.2,u));nase(P,YV+1.2+u,-.10,.12);blitz(t,1.0);halo.userData.st.value=.28+halo.userData.st.value*7.;U.schein.value.set(p0.x+vF.x*.42,p0.y+1.24,p0.z+vF.z*.42,.030);
   const c=rel(p0,mix(-3.3,-2.9,u),mix(.75,.35,u),1.12).add(hand(t,.012));f=base({cam:c,at:rel(p0,3,mix(-.75,-.65,u),mix(2.05,2.2,u)),fov:46,near:.1,K:3.2,fd:c.distanceTo(p0.clone().add(V(0,1.1,0))),S:8})}
  else if(i==5){ // Totale
   const e=ss(0,1,u);P=rel(s.M,mix(-6,-14,u),mix(-4,-10,u),mix(56,62,u));nase(P,YV+Math.PI+.4,-.08,0);blitz(t);halo.userData.st.value=.7+halo.userData.st.value*16.;const c=rel(s.M,mix(-34,-66,e),mix(-10,-18,e),mix(44,52,e)).add(hand(t,.2));f=base({cam:c,at:rel(s.M,130,mix(4,0,e),mix(66,70,e)),fov:58,near:1,K:0,fd:90,S:8})}
  else{P=rel(s.M,0,0,1.6);nase(P,YV,0,0);dg.visible=halo.visible=false;U.bli.value.w=0;const c=rel(s.M,0,2,1.15);f=base({cam:c.add(hand(t,.002)),at:rel(s.M,14,3,1.9),fov:38,near:.1,K:0,S:8})}
  f.dr=dg;f.dsz=0;return f}}};
