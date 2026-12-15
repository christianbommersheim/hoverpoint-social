// Baut data.json für das Hoverpoint-Drohnen-Quartett (23 Länder mit amtlichen Geozonen + Joker).
import fs from 'node:fs';
import { createRequire } from 'node:module';
import * as d3 from 'd3-geo';
import { feature } from 'topojson-client';
const require = createRequire(import.meta.url);
const topo = require('world-atlas/countries-50m.json');
const countries = feature(topo, topo.objects.countries).features;

// Gruppen wie im Quartett: A1–F4. Werte: Fläche km², Einwohner (Mio., 2025, gerundet), höchster Gipfel,
// Hauptstadt mit Breitengrad (für den längsten Tag am 21. Juni).
const G = {
  A: { name: 'Alpen & Mitte', color: '#0DB5CB' },
  B: { name: 'Benelux & Frankreich', color: '#F5B23E' },
  C: { name: 'Atlantik', color: '#E2574C' },
  D: { name: 'Skandinavien & Island', color: '#5B7CFA' },
  E: { name: 'Finnland & Baltikum', color: '#3DBE7A' },
  F: { name: 'Mittel- & Südosteuropa', color: '#B464E8' },
};
const L = [
  ['A1','de','276','Deutschland',357588,83.6,['Zugspitze',2962],['Berlin',52.52,13.40],
    'Von der Nordsee bis zu den Alpen: Watt, Burgen, Seen und Weinberge, alles in ein paar Stunden erreichbar.',
    'Motive: Küstenorte, Mittelgebirge, Rheintal, Weinberge.',
    'Haftpflicht für jede Drohne Pflicht. Wohngrundstücke und Naturschutzgebiete sind Geozonen.'],
  ['A2','at','040','Österreich',83879,9.2,['Großglockner',3798],['Wien',48.21,16.37],
    'Berge, Seen und Skigebiete, im Sommer wie im Winter.',
    'Motive: Bergseen, Almen, Gletscherpanoramen.',
    'Eigene Luftfahrt-Haftpflicht Pflicht. In Nationalparks nur mit Bewilligung.'],
  ['A3','ch','756','Schweiz',41285,9.0,['Dufourspitze',4634],['Bern',46.95,7.45],
    'Gipfel über 4.000 Meter, glasklare Seen und Panoramabahnen.',
    'Motive: Seen vor Bergkulisse, Passstraßen, Gletscher.',
    'Haftpflicht ab 250 g Pflicht. Die Schweiz wendet die EASA-Regeln an.'],
  ['A4','li','438','Liechtenstein',160,0.04,['Grauspitz',2599],['Vaduz',47.14,9.52],
    'Ein ganzes Land, das du an einem Wochenende erkundest.',
    'Motive: Rheintal und Alpenpanorama auf kleinstem Raum.',
    'Schweizer Luftfahrtrecht gilt. Haftpflicht ab 250 g Pflicht, Sperrzonen um Regierungsgebäude.'],
  ['B1','be','056','Belgien',30689,11.9,['Signal de Botrange',694],['Brüssel',50.85,4.35],
    'Altstädte, Schokolade, Pommes und die grünen Ardennen.',
    'Motive: Ardennen-Täler, Nordseestrand, Kanäle.',
    'Haftpflicht für private Drohnen ab 900 g Pflicht.'],
  ['B2','nl','528','Niederlande',41543,18.0,['Vaalserberg',322],['Amsterdam',52.37,4.90],
    'Grachten, Tulpenfelder, Strände und Radwege ohne Ende.',
    'Motive: Blumenfelder im Frühjahr, Dünen, Polder und Windmühlen.',
    'Viele Kontrollzonen um Flughäfen. Mindestalter 16 Jahre.'],
  ['B3','lu','442','Luxemburg',2586,0.68,['Kneiff',560],['Luxemburg',49.61,6.13],
    'Kleines Land mit großen Burgen, Weinbergen an der Mosel und Felsen im Müllerthal.',
    'Motive: Burgen, Moseltal, Felsenlandschaften.',
    'Haftpflicht für jede Drohne Pflicht. Maßgeblich ist die Geozonen-Karte auf dem Geoportail.'],
  ['B4','fr','250','Frankreich',551695,66.4,['Mont Blanc',4805],['Paris',48.86,2.35],
    'Côte d’Azur, Lavendel, Alpen, Atlantik und Weinregionen in einem Land.',
    'Motive: Lavendelfelder, Steilküsten, Weinberge.',
    'Nachtflüge in der offenen Kategorie grundsätzlich verboten.'],
  ['C1','es','724','Spanien',505990,49.1,['Teide',3715],['Madrid',40.42,-3.70],
    'Sonne, Strände, Inseln und lebendige Städte, fast das ganze Jahr.',
    'Motive: Steilküsten, Vulkanlandschaften auf den Kanaren, Olivenhaine.',
    'Haftpflicht für jede Drohne Pflicht, egal wie leicht.'],
  ['C2','pt','620','Portugal',92226,10.7,['Pico',2351],['Lissabon',38.72,-9.14],
    'Atlantikküste, Surfspots, Felsbuchten an der Algarve und Lissabon.',
    'Motive: Felsbuchten, Weinterrassen am Douro, Azoren.',
    'Haftpflicht für private Drohnen ab 900 g Pflicht.'],
  ['C3','ie','372','Irland',70273,5.4,['Carrauntoohil',1039],['Dublin',53.35,-6.26],
    'Grüne Hügel, Klippen und der Wild Atlantic Way.',
    'Motive: Steilküsten, Halbinseln, Burgruinen.',
    'Privat unter 20 kg keine Versicherungspflicht, gewerblich immer.'],
  ['C4','gb','826','Großbritannien',243610,69.3,['Ben Nevis',1345],['London',51.51,-0.13],
    'London, schottische Highlands, Cornwall und der Lake District.',
    'Motive: Highlands, Kreidefelsen, Seenlandschaften.',
    'Eigene Regeln seit dem Brexit: Flyer-ID und Operator-ID über die britische CAA.'],
  ['D1','dk','208','Dänemark',42951,6.0,['Møllehøj',171],['Kopenhagen',55.68,12.57],
    'Strände, Dünen, Hygge und Kopenhagen.',
    'Motive: Dünen, Kreidefelsen, Leuchttürme.',
    'Haftpflicht ab 250 g Pflicht. Um Flugplätze 4 bis 8 km Sperrzone.'],
  ['D2','se','752','Schweden',450295,10.6,['Kebnekaise',2097],['Stockholm',59.33,18.07],
    'Wälder, Seen, Schären und Mitternachtssonne.',
    'Motive: Schärengärten, Seenlandschaften, Polarlicht im Norden.',
    '1.000 m Abstand zu Hubschrauberlandeplätzen. In Schutzgebieten wie Sarek nur mit Genehmigung.'],
  ['D3','no','578','Norwegen',385207,5.6,['Galdhøpiggen',2469],['Oslo',59.91,10.75],
    'Fjorde, Berge, Polarlicht und Mitternachtssonne.',
    'Motive: Fjorde von oben, Wasserfälle, Küstenstraßen.',
    'Haftpflicht für fast jede Drohne Pflicht. 120 m gelten ab Boden oder Wasser.'],
  ['D4','is','352','Island',103000,0.39,['Hvannadalshnúkur',2110],['Reykjavík',64.15,-21.94],
    'Vulkane, Gletscher, Wasserfälle und heiße Quellen.',
    'Motive: Gletscherflüsse, Lavafelder, schwarze Strände.',
    '150 m Abstand u. a. zu Kraftwerken, Krankenhäusern und Botschaften.'],
  ['E1','fi','246','Finnland',338455,5.6,['Halti',1324],['Helsinki',60.17,24.94],
    'Tausende Seen, Sauna, Lappland und Polarlicht.',
    'Motive: Seenplatten, verschneite Wälder, Polarlicht.',
    'Versicherung erst ab 20 kg Pflicht. Amtliche Übersicht: droneinfo.fi.'],
  ['E2','ee','233','Estland',45335,1.37,['Suur Munamägi',318],['Tallinn',59.44,24.75],
    'Die mittelalterliche Altstadt von Tallinn, Moore und Inseln.',
    'Motive: Ostseeküste, Inseln, weite Wälder.',
    'Gilt als drohnenfreundlich. Versicherung erst ab 20 kg Pflicht.'],
  ['E3','lv','428','Lettland',64589,1.86,['Gaiziņkalns',312],['Riga',56.95,24.11],
    'Jugendstil in Riga, lange Sandstrände und viel Wald.',
    'Motive: Ostseestrände, Flusstäler, Wälder.',
    'Strengere Versicherungspflicht als die EU-Grundregel (A2, A3, spezielle Kategorie).'],
  ['F1','cz','203','Tschechien',78871,10.9,['Sněžka',1603],['Prag',50.08,14.42],
    'Prag, Burgen, Felsenstädte und Bierkultur.',
    'Motive: Burgen, Sandsteinfelsen, Flussschleifen.',
    'Privat bis 20 kg keine Versicherungspflicht. Über Prag viele Sperrzonen.'],
  ['F2','sk','703','Slowakei',49035,5.4,['Gerlachovský štít',2655],['Bratislava',48.15,17.11],
    'Hohe Tatra, Burgruinen und Tropfsteinhöhlen.',
    'Motive: Bergpanoramen, Burgruinen, Stauseen.',
    'Remote ID und bei Nacht grünes Blinklicht Pflicht.'],
  ['F3','si','705','Slowenien',20271,2.13,['Triglav',2864],['Ljubljana',46.06,14.51],
    'Alpen, Adria und smaragdgrüne Flüsse auf kleinem Raum.',
    'Motive: Flusstäler, Weinberge, Karstlandschaft.',
    'Im Triglav-Nationalpark Flugverbot (Geozone). Über bebautem Gebiet strenge Regeln.'],
  ['F4','bg','100','Bulgarien',110994,6.4,['Musala',2925],['Sofia',42.70,23.32],
    'Schwarzmeerküste, Rila-Gebirge und alte Klöster.',
    'Motive: Steilküsten, Gebirgsseen, Rosentäler.',
    'Flüge in Sperr- und Beschränkungsgebieten 7 Tage vorher anmelden.'],
];
if (L.length !== 23) throw new Error('Anzahl ' + L.length);

// Längster Tag (21. Juni) in der Hauptstadt: Sonnenauf- bis -untergang, Höhe -0,833°
function dayLen(lat) {
  const decl = 23.44 * Math.PI / 180, phi = lat * Math.PI / 180, h0 = -0.833 * Math.PI / 180;
  const c = (Math.sin(h0) - Math.sin(phi) * Math.sin(decl)) / (Math.cos(phi) * Math.cos(decl));
  if (c <= -1) return 24 * 60;
  const H = Math.acos(c);
  return Math.round(2 * H * 180 / Math.PI / 15 * 60);
}
function mainParts(f) {
  const polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
  const keep = polys.filter(p => {
    const [lon, lat] = d3.geoCentroid({ type: 'Polygon', coordinates: p });
    if (f.id === '620') return lon > -10;            // Portugal: Festland
    if (f.id === '724') return lat > 35.5;           // Spanien: ohne Kanaren
    if (f.id === '578') return lon > 4 && lat < 72;  // Norwegen: ohne Jan Mayen/Spitzbergen
    return lon > -32 && lon < 45 && lat > 27 && lat < 72;
  });
  return { type: 'Feature', properties: f.properties, geometry: { type: 'MultiPolygon', coordinates: keep } };
}
const SRC = {"A1": "DFS / dipul", "A2": "Austro Control", "A3": "BAZL", "A4": "BAZL", "B1": "BCAA / Droneguide", "B2": "Ministerie IenW", "B3": "DAC", "B4": "DGAC", "C1": "ENAIRE", "C2": "ANAC Portugal", "C3": "Irish Aviation Authority", "C4": "NATS", "D1": "Trafikstyrelsen", "D2": "LFV / Transportstyrelsen", "D3": "Luftfartstilsynet", "D4": "Samgöngustofa", "E1": "Traficom", "E2": "EANS", "E3": "LGS", "F1": "ŘLP ČR", "F2": "Dopravný úrad", "F3": "CAA Slovenia", "F4": "CAA Bulgaria"};
const SW = 430, SH = 360;
const out = L.map(([code, iso2, num, name, area, pop, peak, cap, why, motiv, rule]) => {
  const f = countries.find(c => c.id === num);
  if (!f) throw new Error('kein Umriss ' + name);
  const g = mainParts(f);
  const [[x0, y0], [x1, y1]] = d3.geoBounds(g);
  const proj = d3.geoMercator().fitExtent([[10, 10], [SW - 10, SH - 10]], g);
  const path = d3.geoPath(proj)(g);
  const capXY = proj([cap[2], cap[1]]);
  const flag = fs.readFileSync(`node_modules/flag-icons/flags/4x3/${iso2}.svg`, 'utf8');
  return {
    code, group: code[0], iso2, name, area, pop, density: Math.round(pop * 1e6 / area),
    peak, src: SRC[code], cap: cap[0], day: dayLen(cap[1]), why, motiv, rule, path, capXY, flag,
  };
});
const groups = {};
for (const k of Object.keys(G)) groups[k] = { ...G[k], members: out.filter(o => o.group === k).map(o => o.name) };
fs.writeFileSync('data.json', JSON.stringify({ groups, cards: out }, null, 0));
for (const o of out) console.log(o.code, o.name, o.density, Math.floor(o.day / 60) + ':' + String(o.day % 60).padStart(2, '0'));
