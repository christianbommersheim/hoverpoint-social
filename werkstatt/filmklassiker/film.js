import {R,U,present,wait,q,g} from './kern.js';import * as X from './text.js';
const v=q.get('v')||'a';
await Promise.all(['40px Russo','40px Chango','40px Lime','700 40px PF','800 40px PD','40px VT','40px Bebas','900 40px Arch','800 40px Arch','700 40px Arch','600 40px Plex','700 40px Plex'].map(f=>document.fonts.load(f)));
const {default:mk}=await import(`./reel_${v}.js`);const F=mk();await Promise.all([...wait,...X.need]);
window.DUR=84;
window.draw=t=>{t=Math.min(t,83.999);X.clear();for(const k of['fl','glitch','pause','rew'])U[k].value=0;U.fade.value=1;U.ex.value=1;U.bl.value=.6;U.look.value={a:0,b:1,c:2,d:0}[v];U.T.value=t;
 const r=F(t);r.nach&&r.nach();present(r.S,r.C);R.getContext().finish()};
window.draw(0);window.ready=true;
