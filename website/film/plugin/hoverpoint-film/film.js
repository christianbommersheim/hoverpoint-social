/* Hoverpoint Film: stumme Schleife laden, wenn das Band in die Nähe kommt; ganzer Film erst nach Klick. */
(()=>{
const s=document.getElementById('film');if(!s)return;
const a=s.dataset.a,bg=s.querySelector('.hpfilm-bild video'),pa=s.querySelector('.hpfilm-pause'),k=s.querySelector('dialog'),f=k.querySelector('video');
const schmal=matchMedia('(max-width:760px)'),spar=navigator.connection&&navigator.connection.saveData,ruhig=matchMedia('(prefers-reduced-motion:reduce)').matches;
let sicht=false,halt=false;
const lauf=()=>{if(sicht&&!halt&&!k.open){const p=bg.play();if(p)p.catch(()=>{})}else bg.pause()};
if(!spar&&!ruhig){
 bg.muted=true;
 bg.addEventListener('playing',()=>{s.classList.add('da');pa.hidden=false},{once:true});
 const nah=new IntersectionObserver(e=>{if(!e.some(x=>x.isIntersecting))return;nah.disconnect();bg.src=a+(schmal.matches?'hoverpoint-film-schleife-klein.mp4':'hoverpoint-film-schleife.mp4');lauf()},{rootMargin:'500px 0px'});
 nah.observe(s);
 new IntersectionObserver(e=>{sicht=e[e.length-1].isIntersecting;if(bg.src)lauf()},{threshold:.15}).observe(s);
 pa.addEventListener('click',()=>{halt=!halt;pa.setAttribute('aria-pressed',halt);pa.setAttribute('aria-label',halt?'Hintergrundvideo abspielen':'Hintergrundvideo anhalten');lauf()});
}
s.querySelector('.hpfilm-los').addEventListener('click',()=>{
 if(!f.src)f.src=a+(schmal.matches||spar?'hoverpoint-film-720.mp4':'hoverpoint-film-1080.mp4');
 k.showModal();lauf();const p=f.play();if(p)p.catch(()=>{});
});
const zu=()=>{f.pause();k.close()}; /* sofort still, nicht erst beim close-Ereignis */
k.querySelector('.hpfilm-zu').addEventListener('click',zu);
k.addEventListener('click',e=>{if(e.target===k)zu()});
k.addEventListener('cancel',()=>f.pause());
k.addEventListener('close',()=>{f.pause();lauf()});
})();
