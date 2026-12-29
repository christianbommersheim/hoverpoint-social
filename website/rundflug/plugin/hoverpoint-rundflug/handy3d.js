/* Startseite: 3D-Handy zwischen Free und Pro. Lädt three.js erst, wenn der Preisbereich in die Nähe kommt. */
(()=>{
const start=()=>{
 const plaene=document.querySelector('#preise .plans');if(!plaene||plaene.children.length<2||plaene.querySelector('.hp3d'))return;
 if(navigator.connection?.saveData)return;
 {const c=document.createElement('canvas'),g=c.getContext('webgl2');if(!g)return;g.getExtension('WEBGL_lose_context')?.loseContext()}
 const U='/wp-content/plugins/hoverpoint-rundflug/',ruhig=matchMedia('(prefers-reduced-motion:reduce)').matches,spr=(document.documentElement.lang||'de').slice(0,2);
 const stil=document.createElement('style');
 stil.textContent=`#preise .hp3d{position:relative;grid-column:1/-1;order:-1;height:430px;pointer-events:none}
#preise .hp3d canvas{position:absolute;left:50%;top:-50px;width:min(100vw,760px);height:calc(100% + 100px);transform:translateX(-50%);opacity:0;transition:opacity .7s}
#preise .hp3d.da canvas{opacity:1}
@media(min-width:1180px){#preise .plans{grid-template-columns:minmax(0,1fr) 270px minmax(0,1fr)}#preise .hp3d{grid-column:auto;order:0;height:auto;min-height:480px;z-index:2}#preise .hp3d canvas{width:520px}}
@media(max-width:700px){#preise .hp3d{height:380px}}`;
 document.head.append(stil);
 const kasten=document.createElement('div');kasten.className='hp3d';kasten.setAttribute('aria-hidden','true');const cv=document.createElement('canvas');kasten.append(cv);plaene.insertBefore(kasten,plaene.children[1]);
 const lade=u=>new Promise((ok,nein)=>{const s=document.createElement('script');s.src=U+u;s.onload=ok;s.onerror=nein;document.head.append(s)});
 const weg=()=>{kasten.remove();stil.remove()};
 const io=new IntersectionObserver(e=>{if(!e.some(x=>x.isIntersecting))return;io.disconnect();
  (window.THREE?Promise.resolve():lade('a/three-0.160.0.min.js')).then(()=>lade('bausteine.js?v=0.2.0')).then(los).catch(weg)},{rootMargin:'900px 0px'});
 io.observe(kasten);

 function los(){
  const T=window.THREE,{klemm,umgebung,drohneBauen,handyBauen}=window.HP3D();
  const r=new T.WebGLRenderer({canvas:cv,antialias:true,alpha:true});r.toneMapping=T.ACESFilmicToneMapping;
  const sz=new T.Scene(),kam=new T.PerspectiveCamera(28,1,.1,60);umgebung(r,sz);
  const sonne=new T.DirectionalLight('#fff4e2',2.4);sonne.position.set(-5,8,8);sz.add(sonne);
  const handy=handyBauen(`${U}a/karte-${['de','en','fr','nl'].includes(spr)?spr:'en'}.webp`,()=>{fertig=true;kasten.classList.add('da');if(ruhig)bild(0)});sz.add(handy);
  /* Logo auf der Rückseite, sichtbar bei der Drehung */
  {const t=new T.TextureLoader().load(U+'a/icon.png');t.colorSpace=T.SRGBColorSpace;const l=new T.Mesh(new T.CircleGeometry(.42,48),new T.MeshBasicMaterial({map:t,toneMapped:false}));l.position.set(0,.75,-.242);l.rotation.y=Math.PI;handy.add(l)}
  const{drohne,props}=drohneBauen();drohne.scale.setScalar(.38);sz.add(drohne);
  let fertig=false,sicht=false,W=0,H=0,laeuft=false,vorher=0,zeit=0,dreh=0,drehZiel=0,neig=0;
  const mass=()=>{const w=cv.clientWidth,h=cv.clientHeight;if(!w||!h||(w===W&&h===H))return;W=w;H=h;r.setPixelRatio(Math.min(devicePixelRatio||1,2));r.setSize(W,H,false);kam.aspect=W/H;
   /* Handy (4,7 hoch) und Flugbahn (rund 4,4 breit) sollen beide ins Bild passen */
   const k=2*Math.tan(14*Math.PI/180);kam.position.set(0,.5,Math.max(6.1/k,4.7/k/kam.aspect)+1);kam.lookAt(0,0,0);kam.updateProjectionMatrix();if(ruhig&&fertig)bild(0)};
  function bild(jetzt){
   const dt=vorher?Math.min(.05,(jetzt-vorher)/1000):0;vorher=jetzt;if(!ruhig)zeit+=dt;
   const b=cv.getBoundingClientRect(),lauf=klemm(1-(b.top+b.height/2)/innerHeight,-.2,1.2);
   neig+=((lauf-.5)*1.15-neig)*(ruhig?1:1-Math.exp(-dt*6));dreh+=(drehZiel-dreh)*(1-Math.exp(-dt*3.6));
   handy.rotation.set(-.03,neig+dreh,.03);handy.position.y=ruhig?0:Math.sin(zeit*.9)*.05;
   /* Die Drohne kreist vor und hinter dem Handy */
   const a=ruhig?.75:zeit*.55+.6,x=Math.sin(a)*(kasten.clientWidth<300?1.3:1.72),z=Math.cos(a)*1.45;
   drohne.position.set(x,1.25+Math.sin(a*2)*.35,z);drohne.rotation.set(.55,a+Math.PI/2,-.1,'XYZ');
   for(const p of props){if(!ruhig)p.userData.dreh.rotation.y+=dt*28*p.userData.r;p.userData.s.material.opacity=ruhig?0:.22}
   r.render(sz,kam);
   if(sicht&&!ruhig)requestAnimationFrame(bild);else{laeuft=false;vorher=0}}
  new ResizeObserver(mass).observe(cv);mass();
  new IntersectionObserver(e=>{sicht=e[e.length-1].isIntersecting;if(sicht&&!laeuft&&!ruhig){laeuft=true;requestAnimationFrame(bild)}}).observe(cv);
  /* Umschalten zwischen Monat und Jahr: einmal um die eigene Achse */
  if(!ruhig)document.querySelectorAll('#preise .seg input').forEach(i=>i.addEventListener('change',()=>{drehZiel+=Math.PI*2}));
 }
};
document.readyState==='loading'?addEventListener('DOMContentLoaded',start):start();
})();
