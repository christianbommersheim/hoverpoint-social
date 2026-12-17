// Hoverpoint-Quartett v2: Daten für 23 Länder (+ Joker). Schreibt data2.json.
import fs from 'node:fs';
import { createRequire } from 'node:module';
import * as d3 from 'd3-geo';
import { feature, mesh } from 'topojson-client';
const require = createRequire(import.meta.url);
const topo50 = require('world-atlas/countries-50m.json');
const topo10 = require('world-atlas/countries-10m.json');
const countries = feature(topo50, topo50.objects.countries).features;

const G = {
  A: { name: 'Alpen & Mitte', color: '#0DB5CB' },
  B: { name: 'Benelux & Frankreich', color: '#E9A12A' },
  C: { name: 'Atlantik', color: '#E2574C' },
  D: { name: 'Skandinavien & Island', color: '#5B7CFA' },
  E: { name: 'Finnland & Baltikum', color: '#2FAE6B' },
  F: { name: 'Mittel- & Südosteuropa', color: '#A55BE0' },
};
// Versicherungspflicht für private Flüge (vereinfacht, aus dem Hoverpoint-Regelwerk):
// Rang 1 = jede Drohne … 5 = keine Pflicht (privat). Anzeige-Text dazu.
const INS = { all: [1, 'jede Drohne'], g250: [2, 'ab 250 g'], g900: [3, 'ab 900 g'], a2: [3, 'ab A2/A3'], kg20: [4, 'ab 20 kg'], none: [5, 'keine (privat)'] };

// code, iso2, ISO-num, Name, Fläche, Einwohner Mio., Gipfel, Hauptstadt [Name, lat, lon], Versicherung, Szene,
// Darum Urlaub (kurz), Highlights, Beste Zeit, Achte auf, Geozonen-Quelle
const L = [
 ['A1','de','276','Deutschland',357588,83.6,['Zugspitze',2962],['Berlin',52.52,13.40],'rhein',
  'Nordsee, Alpen und alles dazwischen.','Rheintal · Ostseeküste · Allgäu','Mai bis September',
  'Haftpflicht für jede Drohne. Wohngrundstücke, Naturschutzgebiete und Nationalparks sind Geozonen.','DFS / dipul'],
 ['A2','at','040','Österreich',83879,9.2,['Großglockner',3798],['Wien',48.21,16.37],'alpsee',
  'Bergseen und Gipfel, Sommer wie Winter.','Salzkammergut · Tirol · Wachau','Juni bis September',
  'Eigene Luftfahrt-Haftpflicht nötig. Nationalparks wie die Hohen Tauern nur mit Bewilligung.','Austro Control'],
 ['A3','ch','756','Schweiz',41285,9.0,['Dufourspitze',4634],['Bern',46.95,7.45],'peak',
  'Viertausender, Gletscher, glasklare Seen.','Berner Oberland · Tessin · Engadin','Juni bis September',
  'Haftpflicht ab 250 g. Die Schweiz wendet die EASA-Regeln an.','BAZL'],
 ['A4','li','438','Liechtenstein',160,0.04,['Grauspitz',2599],['Vaduz',47.14,9.52],'burgberg',
  'Ein ganzes Land für ein Wochenende.','Rheintal · Malbun · Gaflei','Mai bis Oktober',
  'Schweizer Luftfahrtrecht gilt. Sperrzonen um die Regierungsgebäude in Vaduz.','BAZL'],
 ['B1','be','056','Belgien',30689,11.9,['Signal de Botrange',694],['Brüssel',50.85,4.35],'ardennen',
  'Altstädte, Schokolade und Ardennen.','Ardennen · Brügge · Belgische Küste','Mai bis September',
  'Haftpflicht ab 900 g. Amtliche Karte: Droneguide von Skeyes.','BCAA / Droneguide'],
 ['B2','nl','528','Niederlande',41543,18.0,['Vaalserberg',322],['Amsterdam',52.37,4.90],'tulpen',
  'Grachten, Tulpen, Strand und Rad.','Bollenstreek · Zeeland · Friesland','April bis September',
  'Viele Kontrollzonen um Flughäfen. Mindestalter 16 Jahre.','Ministerie IenW'],
 ['B3','lu','442','Luxemburg',2586,0.68,['Kneiff',560],['Luxemburg',49.61,6.13],'burgtal',
  'Burgen, Mosel und Felsen.','Müllerthal · Mosel · Ösling','Mai bis Oktober',
  'Haftpflicht für jede Drohne. Maßgeblich ist die Geozonen-Karte auf dem Geoportail.','DAC'],
 ['B4','fr','250','Frankreich',551695,66.4,['Mont Blanc',4805],['Paris',48.86,2.35],'lavendel',
  'Lavendel, Alpen, Atlantik und Wein.','Provence · Bretagne · Französische Alpen','Juni bis September',
  'Nachtflüge in der offenen Kategorie verboten. Über Paris gilt ein Flugverbot.','DGAC'],
 ['C1','es','724','Spanien',505990,49.1,['Teide',3715],['Madrid',40.42,-3.70],'kueste',
  'Sonne, Strände und Inseln.','Andalusien · Kanaren · Costa Brava','April bis Juni, Sept. bis Okt.',
  'Haftpflicht für jede Drohne, egal wie leicht. Geozonen bei ENAIRE.','ENAIRE'],
 ['C2','pt','620','Portugal',92226,10.7,['Pico',2351],['Lissabon',38.72,-9.14],'bogen',
  'Atlantik, Felsbuchten und Surfspots.','Algarve · Douro-Tal · Madeira','April bis Oktober',
  'Haftpflicht für private Drohnen ab 900 g.','ANAC Portugal'],
 ['C3','ie','372','Irland',70273,5.4,['Carrauntoohil',1039],['Dublin',53.35,-6.26],'klippen',
  'Grüne Klippen am Wild Atlantic Way.','Wild Atlantic Way · Connemara · Kerry','Mai bis September',
  'Privat unter 20 kg keine Versicherungspflicht, gewerblich immer.','Irish Aviation Authority'],
 ['C4','gb','826','Großbritannien',243610,69.3,['Ben Nevis',1345],['London',51.51,-0.13],'highlands',
  'Highlands, Cornwall und London.','Schottische Highlands · Cornwall · Lake District','Mai bis September',
  'Sperrzonen um Flughäfen und Gefängnisse.','NATS'],
 ['D1','dk','208','Dänemark',42951,6.0,['Møllehøj',171],['Kopenhagen',55.68,12.57],'duenen',
  'Strände, Dünen und Hygge.','Skagen · Westküste Jütland · Bornholm','Juni bis August',
  'Haftpflicht ab 250 g. Rund um Flugplätze 4 bis 8 km Sperrzone.','Trafikstyrelsen'],
 ['D2','se','752','Schweden',450295,10.6,['Kebnekaise',2097],['Stockholm',59.33,18.07],'schweden',
  'Wälder, Seen und Mitternachtssonne.','Schären · Dalarna · Lappland','Juni bis August',
  '1.000 m Abstand zu Hubschrauberlandeplätzen. Im Nationalpark Sarek nur mit Genehmigung.','LFV / Transportstyrelsen'],
 ['D3','no','578','Norwegen',385207,5.6,['Galdhøpiggen',2469],['Oslo',59.91,10.75],'fjord',
  'Fjorde, Berge und Polarlicht.','Fjordnorwegen · Lofoten · Senja','Juni bis August, Polarlicht ab Sept.',
  'Haftpflicht für fast jede Drohne. 120 m gelten ab Boden oder Wasser.','Luftfartstilsynet'],
 ['D4','is','352','Island',103000,0.39,['Hvannadalshnúkur',2110],['Reykjavík',64.15,-21.94],'vulkan',
  'Vulkane, Gletscher und Wasserfälle.','Südküste · Snæfellsnes · Nordisland','Juni bis August, Polarlicht ab Sept.',
  '150 m Abstand u. a. zu Kraftwerken, Krankenhäusern und Botschaften.','Samgöngustofa'],
 ['E1','fi','246','Finnland',338455,5.6,['Halti',1324],['Helsinki',60.17,24.94],'aurora',
  'Seen, Sauna, Lappland.','Lappland · Saimaa-Seenplatte · Turku-Schären','Juni bis August, Polarlicht ab Sept.',
  'Versicherung erst ab 20 kg Pflicht. Amtliche Übersicht: droneinfo.fi.','Traficom'],
 ['E2','ee','233','Estland',45335,1.37,['Suur Munamägi',318],['Tallinn',59.44,24.75],'altstadt',
  'Mittelalter, Inseln und Ostsee.','Saaremaa · Pärnu · Peipussee','Juni bis August',
  'Gilt als drohnenfreundlich, Sperrzonen live in der amtlichen Karte.','EANS'],
 ['E3','lv','428','Lettland',64589,1.86,['Gaiziņkalns',312],['Riga',56.95,24.11],'strand',
  'Jugendstil und lange Sandstrände.','Jūrmala · Kurzeme-Küste · Riga','Juni bis August',
  'Strengere Versicherungspflicht als die EU-Grundregel. Mindestalter 16 Jahre.','LGS'],
 ['F1','cz','203','Tschechien',78871,10.9,['Sněžka',1603],['Prag',50.08,14.42],'felsen',
  'Burgen, Felsen und Prag.','Südmähren · Český Krumlov · Elbtal','Mai bis September',
  'Privat bis 20 kg keine Versicherungspflicht. Über Prag viele Sperrzonen.','ŘLP ČR'],
 ['F2','sk','703','Slowakei',49035,5.4,['Gerlachovský štít',2655],['Bratislava',48.15,17.11],'tatra',
  'Hohe Tatra und Burgruinen.','Zips · Liptau · Bratislava','Mai bis September',
  'Remote ID Pflicht, nachts grünes Blinklicht. Versicherung für fast jede Drohne.','Dopravný úrad'],
 ['F3','si','705','Slowenien',20271,2.13,['Triglav',2864],['Ljubljana',46.06,14.51],'smaragd',
  'Alpen, Adria und smaragdgrüne Flüsse.','Goriška Brda · Piran · Pohorje','Mai bis September',
  'Im Triglav-Nationalpark Flugverbot. Über bebautem Gebiet strenge Regeln.','CAA Slovenia'],
 ['F4','bg','100','Bulgarien',110994,6.4,['Musala',2925],['Sofia',42.70,23.32],'schwarzmeer',
  'Schwarzes Meer und Gebirge.','Schwarzmeerküste · Rosental · Plowdiw','Juni bis September',
  'Flüge in Sperr- und Beschränkungsgebieten 7 Tage vorher anmelden.','CAA Bulgaria'],
 ['F5','ro','642','Rumänien',238397,19.0,['Moldoveanu',2544],['Bukarest',44.43,26.10],'karpaten',
  'Karpaten, Burgen und Serpentinen.','Siebenbürgen · Transfăgărășan · Maramureș','Juni bis September',
  'Vor jedem Flug die NOTAMs prüfen. Luftbilder brauchen oft eine Genehmigung des Militärs.','ROMATSA'],
];
const INSC = { DE:'all', AT:'all', CH:'g250', LI:'g250', BE:'g900', NL:'kg20', LU:'all', FR:'none', ES:'all', PT:'g900', IE:'kg20', GB:'none',
  DK:'g250', SE:'kg20', NO:'all', IS:'kg20', FI:'kg20', EE:'kg20', LV:'a2', CZ:'kg20', SK:'all', SI:'kg20', BG:'kg20', RO:'kg20' };
if (L.length !== 24) throw new Error('Anzahl');

function dayLen(lat) {
  const decl = 23.44 * Math.PI / 180, phi = lat * Math.PI / 180, h0 = -0.833 * Math.PI / 180;
  const c = (Math.sin(h0) - Math.sin(phi) * Math.sin(decl)) / (Math.cos(phi) * Math.cos(decl));
  return Math.round(2 * Math.acos(Math.max(-1, Math.min(1, c))) * 180 / Math.PI / 15 * 60);
}
const keepPart = (num, lon, lat) => {
  if (num === '642') return true;
  if (num === '620') return lon > -10;
  if (num === '724') return lat > 35.5;
  if (num === '578') return lon > 4 && lat < 72;
  return lon > -32 && lon < 45 && lat > 27 && lat < 72;
};
function mainParts(f) {
  const polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
  const keep = polys.filter(p => { const [lon, lat] = d3.geoCentroid({ type: 'Polygon', coordinates: p }); return keepPart(f.id, lon, lat); });
  return { type: 'Feature', geometry: { type: 'MultiPolygon', coordinates: keep } };
}
function coast(num) { // Küstenlinie auf der Karte 1:10 Mio., ohne Überseegebiete
  const m = mesh(topo10, topo10.objects.countries, (a, b) => a === b && a.id === num);
  let len = 0;
  for (const line of m.coordinates) { const mid = line[Math.floor(line.length / 2)]; if (keepPart(num, mid[0], mid[1])) len += d3.geoLength({ type: 'LineString', coordinates: line }); }
  return Math.round(len * 6371 / 10) * 10;
}
const out = L.map(([code, iso2, num, name, area, pop, peak, cap, scene, why, hl, time, rule, src]) => {
  const f = countries.find(c => c.id === num);
  const g = mainParts(f);
  const proj = d3.geoMercator().fitExtent([[6, 6], [154, 154]], g);
  const ins = INS[INSC[iso2.toUpperCase()]];
  return { code, neu: code === 'F5', group: code[0], iso2, name, density: Math.round(pop * 1e6 / area), day: dayLen(cap[1]), coast: coast(num),
    peak, ins, scene, why, hl, time, rule, src, cap: cap[0],
    path: d3.geoPath(proj)(g), capXY: proj([cap[2], cap[1]]),
    flag: fs.readFileSync(`node_modules/flag-icons/flags/4x3/${iso2}.svg`, 'utf8'),
    entry: iso2 === 'gb' ? 'Eigene Registrierung bei der CAA: Flyer-ID und Operator-ID.' : iso2 === 'de' ? 'Wohnsitz hier: Registrierung beim LBA. Sonst gilt deine EASA-Registrierung.' : 'Deine Registrierung aus DE, AT oder CH gilt hier (EASA).' };
});
fs.writeFileSync('data2.json', JSON.stringify({ groups: G, cards: out }));
for (const o of out) console.log(o.code, o.name, o.density, o.day, o.coast, o.ins[1]);
