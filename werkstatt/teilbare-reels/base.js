const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),pr=(t,a,d)=>cl((t-a)/d),L=(a,b,k)=>a+(b-a)*k;
const eo=k=>1-(1-k)**3,eio=k=>k<.5?4*k**3:1-(-2*k+2)**3/2,back=k=>{const c=1.9;return 1+(c+1)*(k-1)**3+c*(k-1)**2};
const $=i=>document.getElementById(i);const pop=(e,t,a,b=99)=>{const k=pr(t,a,.28),o=pr(t,b,.18);e.style.opacity=k>0&&o<1?cl(k*3)*(1-o):0;e.style.scale=L(.7,1,back(k))};
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
