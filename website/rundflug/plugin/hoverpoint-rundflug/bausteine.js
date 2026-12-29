/* Gemeinsame 3D-Bausteine für Rundflug (szene.js) und Preisbereich der Startseite (handy3d.js). Erwartet window.THREE. */
window.HP3D=()=>{
const T=window.THREE;
const klemm=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
/* Lichtkästen, die sich im Lack spiegeln */
const umgebung=(r,sz)=>{const e=new T.Scene();e.background=new T.Color('#4a666e');
 for(const[x,y,z,b,h,s]of[[0,9,0,9,9,9],[-9,2,3,3,8,7],[9,3,-2,2,8,9],[0,1,10,8,2,3],[0,-9,0,14,14,.5]]){const m=new T.Mesh(new T.PlaneGeometry(b,h),new T.MeshBasicMaterial({color:new T.Color(s,s,s),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)}
 sz.environment=new T.PMREMGenerator(r).fromScene(e,.03).texture};
const mat=(c,ro=.5,me=0,x={})=>new T.MeshStandardMaterial({color:c,roughness:ro,metalness:me,...x});
const M={huelle:mat('#2a343a',.36,.35,{side:2}),dunkel:mat('#141a1e',.45,.3),metall:mat('#aab6bb',.25,.95),tuerkis:mat('#08a5bb',.4,0,{envMapIntensity:.6}),blatt:mat('#0590a6',.42,0,{side:2,envMapIntensity:.55}),spitze:mat('#ffffff',.4,0,{side:2}),
 platine:mat('#0a5a4b',.6,.1),gold:mat('#d9a83f',.3,.9),keramik:mat('#e9e0cc',.6),akku:mat('#dfe6e8',.42,.1),glas:new T.MeshPhysicalMaterial({color:'#04161b',roughness:.04,metalness:.3,clearcoat:1})};
const netz=(g,m,p=[0,0,0],ro)=>{const n=new T.Mesh(g,m);n.position.set(...p);if(ro)n.rotation.set(...ro);n.castShadow=n.receiveShadow=true;return n};
const kasten=(b,h,t,rad=.05)=>{const s=new T.Shape(),x=b/2-rad,y=t/2-rad;s.absarc(x,y,rad,0,Math.PI/2);s.absarc(-x,y,rad,Math.PI/2,Math.PI);s.absarc(-x,-y,rad,Math.PI,1.5*Math.PI);s.absarc(x,-y,rad,1.5*Math.PI,2*Math.PI);
 const f=Math.min(.02,h*.2),g=new T.ExtrudeGeometry(s,{depth:h-2*f,bevelSize:f,bevelThickness:f,bevelSegments:3,curveSegments:8});g.translate(0,0,-(h-2*f)/2);g.rotateX(-Math.PI/2);return g};

const drohneBauen=()=>{
/* ---------- Drohne: jedes Teil ist eine eigene Gruppe ---------- */
const drohne=new T.Group();
const teil=(x=0,y=0,z=0)=>{const g=new T.Group();g.userData.heim=new T.Vector3(x,y,z);g.position.set(x,y,z);drohne.add(g);return g};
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
return{drohne,rumpf,deckel,props,gps,platine,akku,kamera}};
const handyBauen=(url,fertig)=>{const handy=new T.Group();
{const B=2.12,H=4.6,rf=(b,h,q)=>{const s=new T.Shape(),x=b/2-q,y=h/2-q;s.absarc(x,y,q,0,Math.PI/2);s.absarc(-x,y,q,Math.PI/2,Math.PI);s.absarc(-x,-y,q,Math.PI,1.5*Math.PI);s.absarc(x,-y,q,1.5*Math.PI,2*Math.PI);return s};
 const g=new T.ExtrudeGeometry(rf(B+.1,H+.1,.36),{depth:.16,bevelSize:.035,bevelThickness:.035,bevelSegments:5,curveSegments:20});g.translate(0,0,-.2);handy.add(netz(g,mat('#1b2429',.28,.85)));
 const f=new T.ShapeGeometry(rf(B,H,.32),20),p=f.attributes.position,u=f.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)/B+.5,p.getY(i)/H+.5);
 const t=new T.TextureLoader().load(url,fertig);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;const s=new T.Mesh(f,new T.MeshBasicMaterial({map:t,toneMapped:false}));s.position.z=.004;handy.add(s)}
return handy};
return{klemm,mat,netz,kasten,M,umgebung,drohneBauen,handyBauen}};
