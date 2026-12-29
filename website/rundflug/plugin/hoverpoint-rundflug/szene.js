{
const $=s=>document.querySelector(s),T=window.THREE,ruhig=matchMedia('(prefers-reduced-motion:reduce)').matches;
const klemm=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),weich=v=>(v=klemm(v),v*v*(3-2*v)),fenster=(v,a,b,r)=>weich((v-a)/r)*weich((b-v)/r);
const TEILE=[
 ['Propeller','Wetter-Check: Wind, Böen, Regen und Sonnensturm für deinen Punkt.'],
 ['GPS','Geozonen-Karte: amtliche Zonen in 26 Ländern, mit Ampel und Auflagen.'],
 ['Gehäuse','Hangar und Tresor: Drohnen, Nachweise und Erlaubnisse an einem Ort.'],
 ['Hauptplatine','NOTAM in Klartext: kryptische Warnungen, verständlich übersetzt.'],
 ['Akku','Akku-Verwaltung: Zyklen, Flugzeit je Akku und Hinweise.'],
 ['Kamera','Kamera-Assistent: Sonnenstand und Licht für deine Aufnahme.']];
$('#labels').innerHTML=TEILE.map(t=>`<div class="teil"><h3>${t[0]}</h3><p>${t[1]}</p></div>`).join('');
const labels=[...document.querySelectorAll('.teil')];

/* Ohne WebGL bleibt die Seite als normale Textseite lesbar */
{const p=document.createElement('canvas');if(!T||!(p.getContext('webgl2')||p.getContext('webgl'))){document.body.classList.add('ohne');throw new Error('WebGL fehlt')}}
/* ---------- Renderer, Licht, Spiegelung ---------- */
const cv=$('#buehne'),r=new T.WebGLRenderer({canvas:cv,antialias:true,alpha:true});
r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
const sz=new T.Scene(),kam=new T.PerspectiveCamera(30,1,.1,120);
{const e=new T.Scene();e.background=new T.Color('#4a666e');
 for(const[x,y,z,b,h,s]of[[0,9,0,9,9,9],[-9,2,3,3,8,7],[9,3,-2,2,8,9],[0,1,10,8,2,3],[0,-9,0,14,14,.5]]){const m=new T.Mesh(new T.PlaneGeometry(b,h),new T.MeshBasicMaterial({color:new T.Color(s,s,s),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)}
 sz.environment=new T.PMREMGenerator(r).fromScene(e,.03).texture}
const sonne=new T.DirectionalLight('#fff4e2',2.6);sonne.position.set(-6,11,7);sonne.castShadow=true;sonne.shadow.mapSize.set(2048,2048);
Object.assign(sonne.shadow.camera,{left:-9,right:9,top:9,bottom:-9,near:1,far:32});sonne.shadow.bias=-.0006;sonne.shadow.normalBias=.03;sz.add(sonne);
const mat=(c,ro=.5,me=0,x={})=>new T.MeshStandardMaterial({color:c,roughness:ro,metalness:me,...x});
const M={huelle:mat('#2a343a',.36,.35,{side:2}),dunkel:mat('#141a1e',.45,.3),metall:mat('#aab6bb',.25,.95),tuerkis:mat('#08a5bb',.4,0,{envMapIntensity:.6}),blatt:mat('#0590a6',.42,0,{side:2,envMapIntensity:.55}),spitze:mat('#ffffff',.4,0,{side:2}),
 platine:mat('#0a5a4b',.6,.1),gold:mat('#d9a83f',.3,.9),keramik:mat('#e9e0cc',.6),akku:mat('#dfe6e8',.42,.1),glas:new T.MeshPhysicalMaterial({color:'#04161b',roughness:.04,metalness:.3,clearcoat:1})};
const netz=(g,m,p=[0,0,0],ro)=>{const n=new T.Mesh(g,m);n.position.set(...p);if(ro)n.rotation.set(...ro);n.castShadow=n.receiveShadow=true;return n};
const kasten=(b,h,t,rad=.05)=>{const s=new T.Shape(),x=b/2-rad,y=t/2-rad;s.absarc(x,y,rad,0,Math.PI/2);s.absarc(-x,y,rad,Math.PI/2,Math.PI);s.absarc(-x,-y,rad,Math.PI,1.5*Math.PI);s.absarc(x,-y,rad,1.5*Math.PI,2*Math.PI);
 const f=Math.min(.02,h*.2),g=new T.ExtrudeGeometry(s,{depth:h-2*f,bevelSize:f,bevelThickness:f,bevelSegments:3,curveSegments:8});g.translate(0,0,-(h-2*f)/2);g.rotateX(-Math.PI/2);return g};

/* ---------- Drohne: jedes Teil ist eine eigene Gruppe ---------- */
const drohne=new T.Group();sz.add(drohne);
const teil=(x=0,y=0,z=0)=>{const g=new T.Group();g.userData.heim=new T.Vector3(x,y,z);drohne.add(g);return g};
const schale=(oben)=>{const g=new T.SphereGeometry(1,72,24,0,2*Math.PI,oben?0:Math.PI/2,Math.PI/2),p=g.attributes.position,k=(v,e)=>Math.sign(v)*Math.abs(v)**e;
 for(let i=0;i<p.count;i++){const z=k(p.getZ(i),.62);p.setXYZ(i,k(p.getX(i),.62)*.56*(1-.16*z),k(p.getY(i),.7)*(oben?.27:.25),z*1.12)}g.computeVertexNormals();return netz(g,M.huelle)};
const rumpf=teil(),deckel=teil();rumpf.add(schale(false));deckel.add(schale(true));
{const c=document.createElement('canvas');c.width=512;c.height=128;const x=c.getContext('2d');x.fillStyle='#ffffff';x.font='800 88px Archivo,Arial,sans-serif';x.textAlign='center';x.fillText('Hoverpoint',256,84);
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;const d=netz(new T.PlaneGeometry(.78,.195),new T.MeshBasicMaterial({map:t,transparent:true,depthWrite:false}),[0,.292,.05],[-Math.PI/2,0,0]);d.castShadow=false;deckel.add(d)
 for(const s of[-1,1]){const l=netz(kasten(.035,.02,.62,.017),M.tuerkis,[s*.33,.262,-.1]);deckel.add(l)}}
for(const s of[-1,1])rumpf.add(netz(new T.SphereGeometry(.075,24,16),M.glas,[s*.24,-.02,1.06]),netz(new T.TorusGeometry(.078,.012,10,28),M.metall,[s*.24,-.02,1.075]));
const props=[];
{const blattG=(a,b)=>{const n=28,q=[],ix=[];for(let i=0;i<=n;i++){const u=a+(b-a)*i/n,ra=.05+u*.87,w=.15*Math.sin(Math.PI*klemm(.13+u*.84))**.6*(1-.35*u),v=.5-.36*u;for(const s of[-1,1])q.push(ra,s*w*.5*Math.sin(v)+.03*u,s*w*.5*Math.cos(v)+.05*Math.sin(u*2.4));if(i<n){const o=i*2;ix.push(o,o+1,o+2,o+1,o+3,o+2)}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(q,3));g.setIndex(ix);g.computeVertexNormals();return g};
 const g1=blattG(0,.86),g2=blattG(.86,1);
 for(const[sx,sz2]of[[-1,1],[1,1],[1,-1],[-1,-1]]){const mx=sx*1.32,mz=sz2*1.1;
  const kurve=new T.CatmullRomCurve3([new T.Vector3(sx*.34,-.02,sz2*.5),new T.Vector3(sx*.8,.05,sz2*.8),new T.Vector3(mx,.08,mz)]);
  const ag=new T.TubeGeometry(kurve,24,.085,14);rumpf.add(netz(ag,M.huelle));
  rumpf.add(netz(new T.CylinderGeometry(.125,.115,.2,32),M.dunkel,[mx,.1,mz]),netz(new T.CylinderGeometry(.129,.129,.035,32),M.tuerkis,[mx,.12,mz]),netz(new T.CylinderGeometry(.105,.12,.05,32),M.metall,[mx,.22,mz]));
  rumpf.add(netz(new T.CapsuleGeometry(.035,.32,6,12),M.dunkel,[mx,-.18,mz]));
  const p=teil(mx,.285,mz),dreh=new T.Group();for(const a of[0,Math.PI]){const b=new T.Group();b.rotation.y=a;b.add(netz(g1,M.blatt),netz(g2,M.spitze));dreh.add(b)}
  dreh.add(netz(new T.CylinderGeometry(.045,.06,.07,24),M.dunkel));
  const s=new T.Mesh(new T.CircleGeometry(.92,48),new T.MeshBasicMaterial({color:'#0db5cb',transparent:true,opacity:0,side:2,depthWrite:false}));s.rotation.x=-Math.PI/2;p.add(dreh,s);p.userData={...p.userData,dreh,s,r:sx*sz2};props.push(p)}}
const gps=teil(0,.08,.42);gps.add(netz(kasten(.36,.05,.36),M.platine),netz(kasten(.27,.07,.27,.02),M.keramik,[0,.06,0]),netz(new T.CylinderGeometry(.028,.028,.02,20),M.gold,[0,.1,0]));for(const s of[-1,1])gps.add(netz(new T.CylinderGeometry(.022,.022,.012,14),M.gold,[s*.15,.03,.15]),netz(new T.CylinderGeometry(.022,.022,.012,14),M.gold,[s*.15,.03,-.15]));
const platine=teil(0,.05,.1);platine.add(netz(kasten(.6,.035,1.05),M.platine));
for(const[x,z,b,t,m]of[[0,.12,.26,.26,'dunkel'],[-.17,-.24,.14,.2,'dunkel'],[.15,-.25,.18,.14,'metall'],[.2,.38,.1,.12,'dunkel'],[-.19,.38,.12,.12,'metall'],[0,-.44,.34,.07,'gold']])platine.add(netz(kasten(b,.05,t,.012),M[m],[x,.04,z]));
for(let i=0;i<22;i++)platine.add(netz(new T.BoxGeometry(.025,.025,.04),i%3?M.keramik:M.gold,[-.26+(i%2)*.52,.03,-.42+Math.floor(i/2)*.083]));
const akku=teil(0,-.04,-.42);akku.add(netz(kasten(.56,.24,.92,.07),M.akku),netz(kasten(.565,.06,.925,.07),M.tuerkis,[0,-.02,0]));for(let i=0;i<4;i++)akku.add(netz(new T.CylinderGeometry(.02,.02,.012,16),new T.MeshBasicMaterial({color:'#12d089'}),[-.105+i*.07,.125,-.3]));for(let i=0;i<4;i++)akku.add(netz(new T.BoxGeometry(.05,.05,.01),M.gold,[-.12+i*.08,.02,.47]));
const kamera=teil(0,-.24,.98);{const b=new T.Group();b.add(netz(kasten(.3,.26,.26,.06),M.dunkel),netz(new T.CylinderGeometry(.115,.12,.1,36),M.metall,[0,0,.16],[Math.PI/2,0,0]),netz(new T.CylinderGeometry(.095,.095,.11,36),M.dunkel,[0,0,.165],[Math.PI/2,0,0]),netz(new T.SphereGeometry(.088,28,18),M.glas,[0,0,.17]),netz(new T.TorusGeometry(.1,.009,10,36),M.tuerkis,[0,0,.222]));b.rotation.x=.12;
 kamera.add(b,netz(kasten(.05,.2,.12,.02),M.huelle,[-.19,.04,0]),netz(kasten(.05,.2,.12,.02),M.huelle,[.19,.04,0]),netz(kasten(.43,.05,.12,.02),M.huelle,[0,.15,0]))}

/* ---------- Landschaft ---------- */
const welt=new T.Group();sz.add(welt);const R=6.8,DORF=[-3,-1.4,1.9],NATUR=[2.7,-1.6,2.1],WIESE=[-.4,3.9,1.15];
let saat=7;const z01=()=>(saat=(saat*16807)%2147483647)/2147483647;
const PFAD=new T.CatmullRomCurve3([[-.4,3.9],[-2.6,1.9],[-.6,0],[-.3,-2.2],[.3,-4.6],[3.2,-4.7],[5.4,-2.6],[5.1,.6],[2.6,2.7],[-.4,3.9]].map(p=>new T.Vector3(p[0],1.25,p[1])),false,'centripetal');
{const c=document.createElement('canvas');c.width=c.height=1024;const x=c.getContext('2d'),P=(a)=>(a/R+1)*512;x.fillStyle='#8fb765';x.fillRect(0,0,1024,1024);
 const F=['#a9c46c','#d8c678','#7fa957','#c2b262','#93bd6a','#b9cf83'];for(let i=0;i<9;i++)for(let j=0;j<8;j++){x.fillStyle=F[Math.floor(z01()*6)];x.save();x.translate(i*128+(j%2)*50-20,j*136);x.rotate(.12);x.fillRect(0,0,122,130);x.strokeStyle='rgba(60,80,30,.13)';x.lineWidth=2;for(let k=6;k<122;k+=9){x.beginPath();x.moveTo(k,0);x.lineTo(k,130);x.stroke()}x.restore()}
 const kr=([a,b,q],f)=>{x.fillStyle=f;x.beginPath();x.arc(P(a),P(b),q/R*512,0,7);x.fill()};kr([DORF[0],DORF[1],1.75],'#a7b98a');kr([NATUR[0],NATUR[1],2],'#4f7f49');kr(WIESE,'#8ecb6b');
 const lin=(pts,b,f)=>{x.strokeStyle=f;x.lineWidth=b;x.lineCap='round';x.beginPath();x.moveTo(...pts[0].map(P));for(let i=1;i<pts.length-1;i++)x.quadraticCurveTo(...pts[i].map(P),P((pts[i][0]+pts[i+1][0])/2),P((pts[i][1]+pts[i+1][1])/2));x.lineTo(...pts.at(-1).map(P));x.stroke()};
 const fl=[[7,1.4],[4,1.9],[1.6,1],[.3,1.9],[-2.5,3.6],[-7,3.4]];lin(fl,40,'#cfd9a0');lin(fl,28,'#4aa9c4');const st=[[-7,-1.2],[-4,-1.2],[-2.2,-1.5],[-.4,-3],[1,-7]];lin(st,17,'#eceee9');lin(st,12,'#8b949a');lin([[-3.1,-3.4],[-3,-1.3],[-3.2,.6]],9,'#aab0b2');
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;
 const b=netz(new T.CircleGeometry(R,120),mat('#fff',.95,0,{map:t}),[0,0,0],[-Math.PI/2,0,0]);b.castShadow=false;b.material.envMapIntensity=.45;welt.add(b,netz(new T.CylinderGeometry(R,R*.93,.5,120,1,true),mat('#6d5a43',.95),[0,-.252,0]),netz(new T.CylinderGeometry(R*.93,R*.6,.55,120),mat('#4c4136',1),[0,-.77,0]));
 const viele=(g,m,l)=>{const n=new T.InstancedMesh(g,m,l.length),o=new T.Object3D();l.forEach((e,i)=>{o.position.set(e[0],e[1],e[2]);o.scale.set(e[3],e[4],e[5]);o.rotation.y=e[6]||0;o.updateMatrix();n.setMatrixAt(i,o.matrix);if(e[7])n.setColorAt(i,new T.Color(e[7]))});n.castShadow=n.receiveShadow=true;welt.add(n)};
 const haus=[],dach=[];for(let i=0;i<400&&haus.length<30;i++){const a=z01()*6.28,q=Math.sqrt(z01())*1.6,X=DORF[0]+Math.cos(a)*q,Z=DORF[1]+Math.sin(a)*q;if(Math.abs(Z+1.28)<.24||Math.abs(X+3.06)<.2||haus.some(h=>Math.hypot(h[0]-X,h[2]-Z)<.4))continue;const b=.22+z01()*.07,h=.17+z01()*.1,w=z01()<.5?0:Math.PI/2;haus.push([X,h/2,Z,b*1.3,h,b,w,['#fbf6ea','#f1e3cd','#ffffff','#e9d9c4'][i%4]]);dach.push([X,h,Z,b*1.45,.15,b*1.14,w,['#b9502f','#a5432a','#8d4a38','#c76642'][i%4]])}
 const dg=new T.BufferGeometry();{const a=[-.5,0,.5],b=[.5,0,.5],c2=[.5,0,-.5],d=[-.5,0,-.5],e=[-.5,1,0],f=[.5,1,0];dg.setAttribute('position',new T.Float32BufferAttribute([a,b,f,a,f,e,c2,d,e,c2,e,f,d,a,e,b,c2,f].flat(),3));dg.computeVertexNormals()}
 viele(new T.BoxGeometry(1,1,1),mat('#fff',.85),haus);viele(dg,mat('#fff',.8,0,{side:2}),dach);
 const nadel=[],laub=[],proben=PFAD.getPoints(60);for(let i=0;i<150;i++){const a=z01()*6.28,q=Math.sqrt(z01())*1.95,h=.4+z01()*.4;nadel.push([NATUR[0]+Math.cos(a)*q,h/2,NATUR[1]+Math.sin(a)*q,.15+h*.1,h,.15+h*.1,a,['#2f6b45','#3b7a4a','#25593c'][i%3]])}
 for(let i=0;i<900&&laub.length<75;i++){const a=z01()*6.28,q=Math.sqrt(z01())*6.4,X=Math.cos(a)*q,Z=Math.sin(a)*q;if(Math.hypot(X-DORF[0],Z-DORF[1])<1.8||Math.hypot(X-NATUR[0],Z-NATUR[1])<2.2||Math.hypot(X-WIESE[0],Z-WIESE[1])<1.4)continue;const u=Math.floor(P(X)),v=Math.floor(P(Z)),px=x.getImageData(u,v,1,1).data;if(px[2]>px[1]-18)continue;const s=.13+z01()*.12;laub.push([X,s*1.1,Z,s,s*1.15,s,a,['#5d9447','#6da352','#4c8340'][i%3]])}
 viele(new T.ConeGeometry(1,1,7),mat('#fff',.9),nadel);viele(new T.IcosahedronGeometry(1,1),mat('#fff',.9,0,{flatShading:true}),laub);
 for(const[z,h,f]of[[DORF,1,'#f0a92a'],[NATUR,1.3,'#ec4a42'],[WIESE,.35,'#48d683']]){const w=new T.Mesh(new T.CylinderGeometry(z[2],z[2],h,80,1,true),new T.MeshBasicMaterial({color:f,transparent:true,opacity:.24,side:2,depthWrite:false}));w.position.set(z[0],h/2,z[1]);welt.add(w);
  for(const y of[.02,h]){const o=new T.Mesh(new T.TorusGeometry(z[2],.022,8,100),new T.MeshBasicMaterial({color:f}));o.rotation.x=Math.PI/2;o.position.set(z[0],y,z[1]);welt.add(o)}}
 const punkte=PFAD.getSpacedPoints(90);viele(new T.SphereGeometry(.035,8,6),new T.MeshBasicMaterial({color:'#ffffff'}),punkte.map(p=>[p.x,p.y,p.z,1,1,1]));}
welt.traverse(o=>{if(o.material&&'envMapIntensity'in o.material)o.material.envMapIntensity=.28});
const kegel=new T.Mesh(new T.ConeGeometry(.62,1,48,1,true).translate(0,-.5,0),new T.MeshBasicMaterial({color:'#2fd9ee',transparent:true,opacity:.35,side:2,depthWrite:false}));welt.add(kegel);

/* ---------- Handy und Landeplatz ---------- */
const lade=new T.TextureLoader(),handy=new T.Group();sz.add(handy);
{const B=2.12,H=4.6,rf=(b,h,q)=>{const s=new T.Shape(),x=b/2-q,y=h/2-q;s.absarc(x,y,q,0,Math.PI/2);s.absarc(-x,y,q,Math.PI/2,Math.PI);s.absarc(-x,-y,q,Math.PI,1.5*Math.PI);s.absarc(x,-y,q,1.5*Math.PI,2*Math.PI);return s};
 const g=new T.ExtrudeGeometry(rf(B+.1,H+.1,.36),{depth:.16,bevelSize:.035,bevelThickness:.035,bevelSegments:5,curveSegments:20});g.translate(0,0,-.2);handy.add(netz(g,mat('#1b2429',.28,.85)));
 const f=new T.ShapeGeometry(rf(B,H,.32),20),p=f.attributes.position,u=f.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)/B+.5,p.getY(i)/H+.5);
 const t=lade.load('/wp-content/plugins/hoverpoint-rundflug/a/karte.webp',()=>{schmutzig=true});t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;const s=new T.Mesh(f,new T.MeshBasicMaterial({map:t,toneMapped:false}));s.position.z=.004;handy.add(s)}
const platz=new T.Group();sz.add(platz);
{const c=document.createElement('canvas');c.width=c.height=1024;const x=c.getContext('2d');x.fillStyle='#053d45';x.fillRect(0,0,1024,1024);x.strokeStyle='#fff';x.lineWidth=26;x.beginPath();x.arc(512,512,440,0,7);x.stroke();x.fillStyle='#fff';x.beginPath();x.arc(512,512,235,0,7);x.fill();
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;const i=new Image;i.onload=()=>{x.drawImage(i,512-160,512-160,320,320);t.needsUpdate=true;schmutzig=true};i.src='/wp-content/plugins/hoverpoint-rundflug/a/logo.png';
 platz.add(netz(new T.CircleGeometry(2.6,96),mat('#fff',.7,0,{map:t}),[0,.005,0],[-Math.PI/2,0,0]),netz(new T.CylinderGeometry(2.6,2.68,.16,96),mat('#0b5560',.6),[0,-.08,0]));platz.traverse(o=>{if(o.material)o.material.envMapIntensity=.3})}

/* ---------- Drehbuch: t = Abschnitt + Fortschritt darin ---------- */
const BUCH=[
 [0,{x:0,y:.25,z:0,rx:.42,ry:-.55,rz:.04,s:1,cy:1,cz:11,cx:0,ty:0,ex:0,w:0,fl:0,ph:0,pr:0,pl:0,an:1,ox:0,oy:0}],
 [.45,{y:.15,rx:.6,ry:.75}],
 [1,{y:0,rx:.15,ry:2.2,s:.95,ox:-.2,oy:.17}],
 [1.55,{rx:1.15,ry:4.4}],
 [2,{rx:.3,ry:6.283,rz:0,s:1,ox:0,oy:0}],
 [2.1,{}],[2.36,{ex:1,an:0}],[2.68,{}],[2.84,{ex:0}],
 [2.9,{an:1,w:0,cy:1}],
 [3.06,{w:1,fl:1,s:.3,rx:.1,cy:9,cx:-3.5,cz:14.5,ty:-1.3,ox:-.17,oy:-.03}],
 [3.45,{cx:2.5,cy:7.5}],
 [3.8,{cx:4.5,cy:8.5}],
 [4.04,{w:0,fl:0,ph:1,pr:0,s:.4,x:1.55,y:1.75,z:1,rx:.3,ry:5.6,cx:0,cy:.3,cz:11.5,ty:0,ox:0,oy:.12}],
 [4.62,{pr:1,x:1.35,y:1.6,ry:6.5}],
 [5,{ph:0,pl:1,x:0,y:1.7,z:0,s:.92,rx:.12,ry:6.0,cy:3.6,cz:11,ty:.1,oy:-.02}],
 [5.44,{y:-.42,rx:0,ry:5.75,an:0}],[6,{}]];
{let v={};for(const k of BUCH)k[1]=v={...v,...k[1]}}
const lage=t=>{let i=0;while(i<BUCH.length-2&&t>BUCH[i+1][0])i++;const[a,A]=BUCH[i],[b,B]=BUCH[i+1],q=weich((t-a)/(b-a)),o={};for(const k in A)o[k]=A[k]+(B[k]-A[k])*q;return o};

/* ---------- Ablauf ---------- */
const teileS=[...document.querySelectorAll('section')],zeilen=[...document.querySelectorAll('#app h2 span')],schritte=[...document.querySelectorAll('.schritt')];
$('#zonen').innerHTML=[['Wohngebiet','#a86a00'],['Naturschutzgebiet','#c62828'],['Startwiese','#1f7a45']].map(z=>`<div class="zone" style="background:${z[1]}">${z[0]}</div>`).join('');
const schilder=[...document.querySelectorAll('.zone')],zonenOrt=[[...DORF,1.35],[...NATUR,1.75],[...WIESE,.2]];
let W,H,hoch,jetzt=null,schmutzig=true,spin=0,vorher=0;
const mass=()=>{if(W===document.documentElement.clientWidth&&H===cv.clientHeight)return;W=document.documentElement.clientWidth;H=cv.clientHeight;hoch=W<960;document.body.classList.toggle('hoch',hoch);r.setPixelRatio(Math.min(devicePixelRatio||1,2));r.setSize(W,H,false);kam.aspect=W/H;schmutzig=true};
const ziel=()=>{const y=scrollY;for(let i=teileS.length-1;i>=0;i--){const e=teileS[i];if(y>=e.offsetTop-1)return i+klemm((y-e.offsetTop)/e.offsetHeight,0,.9999)}return 0};
const v=new T.Vector3(),v2=new T.Vector3(),qa=new T.Quaternion(),qb=new T.Quaternion(),eu=new T.Euler();
const aufBild=p=>{v.copy(p).project(kam);return[(v.x+1)/2*W,(1-v.y)/2*H]};
const gruppen=[...props.map((g,i)=>[g,0,.7,i]),[gps,1,2,0],[rumpf,2,.44,0],[deckel,2,.44,1],[platine,3,1.2,0],[akku,4,1.15,0],[kamera,5,1.9,0]];

function bild(zeit){
 requestAnimationFrame(bild);const dt=Math.min(.05,(zeit-vorher)/1000||0);vorher=zeit;
 const z=ziel(),alt=jetzt;if(jetzt===null||ruhig||Math.abs(z-jetzt)>1.5)jetzt=z;jetzt+=(z-jetzt)*(1-Math.exp(-dt*9));
 if(ruhig&&!schmutzig&&alt!==null&&Math.abs(alt-z)<1e-5)return;schmutzig=false;
 const t=jetzt,L=lage(t),schweb=ruhig?0:L.an*(1-L.ex);
 /* Kamera; schmale Schirme rücken weiter weg */
 const f=klemm(1.35/kam.aspect,1,2.35)*(1-L.w)+L.w*(hoch?klemm(1.3/kam.aspect,1.25,2.2):klemm(2.2/kam.aspect,1.25,1.6));kam.position.set(L.cx,L.cy,L.cz).sub(v2.set(0,L.ty,0)).multiplyScalar(f).add(v2);kam.lookAt(0,L.ty,0);
 const ox=hoch?0:L.ox,oy=hoch?L.oy+(t<1?.13*(1-weich((t-.5)*2)):0):(L.w>.02?0:t<1?.04:0);kam.setViewOffset(W,H,-ox*-1*W,-oy*-1*H,W,H);kam.updateMatrixWorld();
 /* Welt */
 welt.visible=L.w>.002;welt.position.y=-1.7-(1-L.w)*11;welt.scale.setScalar(.75+.25*L.w);welt.updateMatrixWorld();
 const u=klemm((t-3.07)/.71),pp=PFAD.getPointAt(weich(u)*.35+u*.65),tan=PFAD.getTangentAt(klemm(weich(u)*.35+u*.65,.001,.999));
 /* Drohne */
 const schw=schweb*Math.sin(zeit/900)*.07;
 drohne.position.set(L.x,L.y+schw,L.z);v2.copy(pp);welt.localToWorld(v2);drohne.position.lerp(v2,L.fl);
 qa.setFromEuler(eu.set(L.rx+schweb*Math.sin(zeit/1300)*.02,L.ry+(t<1&&!ruhig?Math.sin(zeit/2600)*.12*(1-t):0),L.rz+schweb*Math.sin(zeit/1100)*.025,'XYZ'));qb.setFromEuler(eu.set(.14,Math.atan2(tan.x,tan.z),0,'YXZ'));drohne.quaternion.slerpQuaternions(qa,qb,L.fl);drohne.scale.setScalar(L.s);
 kegel.visible=L.fl>.9;kegel.position.set(pp.x,pp.y-.05,pp.z);kegel.scale.setScalar(pp.y-.06);
 /* Propeller */
 const tempo=L.an*(1-L.ex);spin+=dt*tempo*(ruhig?0:26);
 props.forEach((p,i)=>{p.userData.dreh.rotation.y=(.6+i*.9)*(1-L.ex)+spin*p.userData.r;p.userData.s.material.opacity=ruhig?0:.2*tempo});
 /* Explosion: Teile reihen sich im Bild auf, breit nebeneinander, hoch untereinander */
 const dist=11*f,vh=2*Math.tan(Math.PI/12)*dist,vb=vh*kam.aspect;drohne.updateMatrixWorld();const inv=drohne.matrixWorld.clone().invert(),qInv=drohne.quaternion.clone().invert();
 for(const[g,slot,gr,n]of gruppen){const e=weich((L.ex*1.5-slot*.1));let X,Y,s=gr*(hoch?klemm(vh/10,.7,1.15):klemm(vb/10,.7,1.15));
  if(hoch){X=-vb*.33;Y=vh*(.275-slot*.137)}else{X=(slot-2.5)*vb*.158;Y=-vh*.02}
  if(slot===0)Y+=(hoch?.2:.62)*(1.5-n)*s*.8;if(g===deckel)Y+=(hoch?.42:.95)*s*1.4;if(g===rumpf)Y-=.1;
  v.set(X,Y+.95*0,0).applyMatrix4(inv);g.position.copy(g.userData.heim).lerp(v,e);if(e>0&&e<1)g.position.y+=Math.sin(e*Math.PI)*.5;
  const kipp=slot===5?.12:slot===0?.75:.85;qb.setFromEuler(eu.set(kipp,slot===5?-.5:.5+(ruhig?0:Math.sin(zeit/1800+slot)*.18),0)).premultiply(qInv);qa.identity();g.quaternion.slerpQuaternions(qa,qb,e);g.scale.setScalar(1+(s/L.s-1)*e)}
 const la=weich((L.ex-.75)*4);labels.forEach((d,i)=>{if(la<=0){d.style.opacity=0;return}v2.set(hoch?-vb*.33:(i-2.5)*vb*.158,hoch?vh*(.275-i*.137):-vh*.2,0);const[x,y]=aufBild(v2);d.style.opacity=la;d.style.transform=hoch?`translate(${Math.round(W*.36)}px,${Math.round(y-32)}px)`:`translate(${Math.round(klemm(x-(W>1240?93:75),8,W-d.offsetWidth-8))}px,${Math.round(y+(1-la)*20)}px)`;if(!hoch)d.style.width=Math.min(186,W*.148)+'px'});
 /* Texte */
 const a=klemm((t-1)/.56);zeilen.forEach((e,i)=>e.style.transform=ruhig?'':`translateX(${(i?-1:1)*(a-.5)*-9}vw)`);
 const sf=[fenster(t,2.97,3.195,.018),fenster(t,3.195,3.395,.018),fenster(t,3.395,3.9,.018)];schritte.forEach((e,i)=>{e.style.opacity=sf[i];e.style.transform=ruhig?'':`translateY(${(1-sf[i])*18}px)`});
 const k=fenster(t,3.0,3.86,.05);$('#karte').style.opacity=k;
 if(L.w>.5){const d=([X,Z,q])=>Math.hypot(pp.x-X,pp.z-Z)-q,dd=d(DORF),dn=d(NATUR),n=dd<dn;$('#nah').textContent=(n?'Wohngebiet, ':'Naturschutzgebiet, ')+Math.round(Math.min(dd,dn)*8)*10+' m';$('#hoehe').textContent=Math.round(56+4*Math.sin(u*9))+' m'}
 schilder.forEach((e,i)=>{e.style.opacity=k;if(k>0){v2.set(zonenOrt[i][0],zonenOrt[i][3],zonenOrt[i][1]);welt.localToWorld(v2);const[x,y]=aufBild(v2);e.style.transform=`translate(${Math.round(x)}px,${Math.round(y)}px) translate(-50%,-100%)`}});
 /* Handy und Landeplatz */
 handy.visible=L.ph>.002;handy.position.set(0,-(1-L.ph)*8+(hoch?.1:0),0);handy.rotation.set(-.04,-.62+L.pr*1.05,.03);handy.scale.setScalar(hoch?1.12:1);
 platz.visible=L.pl>.002;platz.position.set(0,-.78-(1-L.pl)*9,0);
 const mitte=scrollY+34,s=teileS.find(e=>mitte<e.offsetTop+e.offsetHeight);$('#nav').className=(s&&s.id==='flug'?'dunkel':'')+(t>4.9?' ende':'');
 r.render(sz,kam)}
addEventListener('resize',mass);mass();document.fonts?.ready.then(()=>schmutzig=true);requestAnimationFrame(bild);
}
