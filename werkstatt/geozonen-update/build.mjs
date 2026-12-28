// Baut index.html für das Geozonen-Update-Bild (1080×1350).
import fs from 'node:fs';
import { createRequire } from 'node:module';
import * as d3 from 'd3-geo';
import { feature } from 'topojson-client';
const require = createRequire(import.meta.url);
const topo = require('world-atlas/countries-50m.json');
const landTopo = require('world-atlas/land-50m.json');

const countries = feature(topo, topo.objects.countries).features;
const land = feature(landTopo, landTopo.objects.land);

// ISO-3166 numerisch
const LIVE = ['276','040','756','438','442','250','724','208','528','752','578','233','372','056','246','620','100','826','203','703','428','352','705','642'];
const REQ = ['616','348','191','300','196','470','440','688','008','070','499','492','268','792', // Europa (+ Kosovo über Name)
  '392','344','158','702','764','458','554','512','144','462','036','784','360','608','704', // Asien & Pazifik
  '710','404','646','516','834','480','690', // Afrika
  '124','188','304','388','060','591','780','170','484','214','076']; // Amerika & Arktis
const isReq = f => (REQ.includes(f.id) && f.properties.name !== 'Ashmore and Cartier Is.') || f.properties.name === 'Kosovo';
const isLive = f => LIVE.includes(f.id);

const liveF = countries.filter(isLive);
const reqF = countries.filter(isReq);
if (liveF.length !== 24) throw new Error('live ' + liveF.length);
if (reqF.length !== 48) throw new Error('req ' + reqF.length);

// Live-Länder: nur die Teile in und um Europa einfärben (keine Überseegebiete, kein Spitzbergen)
function europeanParts(f) {
  const polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
  const keep = polys.filter(p => {
    const [lon, lat] = d3.geoCentroid({ type: 'Polygon', coordinates: p });
    return lon > -32 && lon < 45 && lat > 27 && lat < 72;
  });
  return { type: 'Feature', properties: f.properties, geometry: { type: 'MultiPolygon', coordinates: keep } };
}
const liveGeo = { type: 'FeatureCollection', features: liveF.map(europeanParts) };
const reqGeo = { type: 'FeatureCollection', features: reqF };

const W = 888;
// ---------- Europa (rechte Spalte) ----------
const EW = 574, EH = Number(process.env.EH || 452), EY = Number(process.env.EY || 392);
const eu = d3.geoConicConformal().parallels([43, 62]).rotate([-14, 0]);
eu.fitExtent([[0, 14], [EW, EH - 14]], { type: 'MultiPoint', coordinates: [[14, 34.4], [14, 71.4]] });
eu.clipExtent([[-20, -20], [EW + 20, EH + 20]]);
const pe = d3.geoPath(eu);
const grat = d3.geoGraticule().step([10, 10])();
const dot = (proj, lon, lat) => proj([lon, lat]).map(v => v.toFixed(1));
// Grönland gehört zur Weltkarte; im Europa-Ausschnitt wäre es nur ein Streifen am Rand
const reqEu = { type: 'FeatureCollection', features: reqF.filter(f => f.id !== '304') };
const euDots = [
  ['req', 7.42, 43.74], // Monaco
  ['req', 14.42, 35.9], // Malta
].map(([c, lon, lat]) => { const [x, y] = dot(eu, lon, lat); return `<circle class="d ${c}" cx="${x}" cy="${y}" r="6.5"/>`; }).join('');
for (const [n, lon, lat] of [['Island W', -24.5, 65.5], ['Georgien O', 46.7, 41.5], ['Portugal W', -9.5, 38.7], ['Zypern', 33, 35], ['Nordkap', 25.8, 71.2], ['Malta', 14.4, 35.8]]) console.log(n, dot(eu, lon, lat).join(','));

// ---------- Welt ----------
const wo = d3.geoNaturalEarth1().rotate([-11, 0]);
wo.fitWidth(W, { type: 'Sphere' });
const top = wo([11, 84])[1], bot = wo([11, -52])[1];
const [tx, ty] = wo.translate();
wo.translate([tx, ty - top]);
const WH = Math.round(bot - top);
const pw = d3.geoPath(wo);
const woDots = [
  [114.17, 22.3], // Hongkong
  [103.82, 1.35], // Singapur
  [121, 23.7], // Taiwan
  [29.9, -2.0], // Ruanda
  [-84.1, 9.9], // Costa Rica
  [73.5, 3.2], // Malediven
  [-64.75, 32.3], // Bermuda
  [57.55, -20.25], // Mauritius
  [55.45, -4.68], // Seychellen
  [-61.3, 10.5], // Trinidad und Tobago
  [-77.3, 18.1], // Jamaika
].map(([lon, lat]) => { const [x, y] = dot(wo, lon, lat); return `<circle class="d req" cx="${x}" cy="${y}" r="5.5"/>`; }).join('');

const html = `<!doctype html><meta charset="utf8">
<style>
@font-face{font-family:Arch;src:url(node_modules/@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2);font-weight:100 900;font-stretch:62% 125%}
@font-face{font-family:Plex;src:url(node_modules/@fontsource-variable/ibm-plex-sans/files/ibm-plex-sans-latin-wght-normal.woff2);font-weight:100 700}
@font-face{font-family:Mono;src:url(node_modules/@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2)}
*{box-sizing:border-box;margin:0}
body{width:1080px;height:1350px;overflow:hidden;background:#12151A;color:#F0F6F8;font-family:Plex}
.a{position:absolute}
.tq{color:#0DB5CB}.am{color:#F5B23E}.mu{color:#9DB0BB}
.mono{font-family:Mono;font-size:22px;letter-spacing:.14em;text-transform:uppercase}
.h{font-family:Arch;font-weight:800;font-stretch:88%;font-size:80px;line-height:1.02;letter-spacing:-.012em}
.panel{left:96px;width:${W}px;border-radius:14px;overflow:hidden;background:#171C23}
svg{display:block}
.land{fill:#2B343E}
.live{fill:#0DB5CB;stroke:#12151A;stroke-width:.9;stroke-linejoin:round}
.req{fill:#F5B23E;stroke:#12151A;stroke-width:.9;stroke-linejoin:round}
.d{stroke:#12151A;stroke-width:2}
.g{fill:none;stroke:#F0F6F8;stroke-opacity:.05;stroke-width:1}
.tag{left:18px;top:14px;color:#C9D6DD}
.leg{font:600 26px Plex;color:#F0F6F8;white-space:nowrap}
.leg i{display:inline-block;width:22px;height:22px;border-radius:6px;margin-right:12px;vertical-align:-3px}
.col{display:flex;flex-direction:column;justify-content:center}
.rule{height:2px;background:#2B343E;margin:30px 0 26px}
.r{font:600 26px Plex;white-space:nowrap;margin-top:16px;display:flex;align-items:baseline}
.r b{font-family:Arch;font-weight:800;font-stretch:88%;font-size:46px;line-height:1;color:#F5B23E;width:66px;flex:none}
</style>
<svg class="a" width="1080" height="1350" style="opacity:.13"><g fill="none" stroke="#0DB5CB" stroke-width="2.5"><circle cx="965" cy="120" r="150"/><circle cx="965" cy="120" r="250"/><circle cx="965" cy="120" r="350"/></g></svg>

<div class="a" style="left:96px;top:62px;display:flex;align-items:center;gap:16px"><img src="logo1.png" style="width:74px"><div style="font-family:Arch;font-weight:900;font-stretch:88%;font-size:44px;letter-spacing:-.01em">Hoverpoint</div></div>
<div class="a mono mu" style="right:96px;top:86px">Stand 28.12.2026</div>

<div class="a mono tq" style="left:96px;top:164px">Geozonen-Update</div>
<div class="a h" style="left:96px;top:198px;width:${W}px"><span class="tq">24</span> Länder live.<br><span class="am">48</span> weitere angefragt.</div>

<div class="a col" style="left:96px;top:${EY}px;width:292px;height:${EH}px">
<div class="leg"><i style="background:#0DB5CB"></i>Geozonen live</div>
<div class="leg" style="margin-top:14px"><i style="background:#F5B23E"></i>angefragt</div>
<div class="rule"></div>
<div class="mono mu" style="font-size:19px;letter-spacing:.1em">Angefragt in</div>
<div class="r"><b>15</b>Europa</div>
<div class="r"><b>15</b>Asien &amp; Pazifik</div>
<div class="r"><b>7</b>Afrika</div>
<div class="r"><b>11</b>Amerika &amp; Arktis</div>
</div>

<div class="a panel" style="left:${96 + W - EW}px;width:${EW}px;top:${EY}px;height:${EH}px">
<svg width="${EW}" height="${EH}"><path class="g" d="${pe(grat)}"/><path class="land" d="${pe(land)}"/><path class="req" d="${pe(reqEu)}"/><path class="live" d="${pe(liveGeo)}"/><g>${euDots}</g></svg>
<div class="a mono tag" style="left:auto;right:18px">Europa</div>
</div>

<div class="a panel" style="top:${EY + EH + 22}px;height:${WH}px">
<svg width="${W}" height="${WH}"><path class="g" d="${pw(grat)}"/><path class="land" d="${pw(land)}"/><path class="req" d="${pw(reqGeo)}"/><path class="live" d="${pw(liveGeo)}"/><g>${woDots}</g></svg>
<div class="a mono tag" style="top:auto;bottom:14px">Weltweit</div>
</div>

<div class="a" style="left:96px;right:96px;bottom:40px;display:flex;justify-content:space-between;align-items:baseline">
<div style="font:600 26px Plex">Drohnenregeln für <b style="font-weight:700">140 Länder</b></div>
<div style="font-family:Arch;font-weight:800;font-stretch:88%;font-size:30px" class="tq">hoverpoint.info</div>
</div>
<div class="a" style="left:0;bottom:0;width:1080px;height:12px;background:#0DB5CB"></div>
`;
fs.writeFileSync(new URL('./index.html', import.meta.url), html);
console.log('EH', EH, 'WH', WH, 'Welt endet', EY + EH + 22 + WH);
