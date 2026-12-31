# Bauplan: 3D-Reels in Kinoqualität (30.12.2026)
> **31.12.2026: Rendern auf der Grafikkarte und mehr Realismus:** zuerst `gpu-render/LIESMICH.md` lesen.

Für jeden Chat, der für Hoverpoint 3D-Reels oder Drohnie-Filme rendert. Christian findet die Reels aus dem Chat „3D aus Code“ deutlich besser als die übrigen 3D-Reels und möchte, dass andere Chats dieses Niveau erreichen. Vergleich mit gleicher Figur und gleicher Kamera: `filmbild/vergleich.jpg` (links bisher, rechts neu).

## Zuerst: Was bleibt, wie es ist
Handlung, Figuren, Schnitt und Christians Entscheidungen des jeweiligen Projekts gelten weiter. Drohnie nicht umzeichnen. Bereits eingeplante Reels nicht ohne Christians OK ersetzen. Es geht um **Licht, Kamera, Material und Bildberechnung**.

## Woran es bisher liegt (geprüft an `filmklassiker/kern.js` und zwei Reels)
| Bisher | Wirkung | Neu |
|---|---|---|
| 1 Bild je Filmbild, in 0,6-facher Größe | Flimmern, Treppen, ruckelige Bewegung | 16 bis 40 Teilbilder mitteln |
| Alles gleich scharf | Puppenstube, kein Blickpunkt | Tiefenschärfe auf die Augen |
| Kein Umgebungslicht mit Reflexen | Plastik ohne Glanz | Environment-Map |
| Rauheit fast überall 0,7 | jedes Material sieht gleich aus | je Material eigene Rauheit |
| BoxGeometry mit scharfen Kanten | Pappe | gebrochene Kanten |
| Grundlicht hellt alles auf | flach | Hauptlicht, kühles Gegenlicht, wenig Aufhellung |
| Harte Schatten | künstlich | Lichtquelle mit Ausdehnung |
| Kamera steht frontal auf Augenhöhe | Theaterbühne | Kamera nah, tief, immer leicht in Bewegung |
| Leere Luft | steril | Staub, Dunst, Lichtstrahlen |

## Schnellster Weg: `filmbild/kino.js`
Funktioniert mit normalen three.js-Szenen und Standardmaterialien. Getestet mit three.js im Headless-Chromium (`python3 t.py` nach Anpassen des Pfads).
```js
import {kino,kiste,umgebung} from './kino.js';
umgebung(R,scene,.28);              // Reflexe: .25 Nacht/Innenraum, .8 Tag. AmbientLight dafür löschen
const K=kino(R,1080,1920);
K.bild({scene,cam,t,update:t=>pose(t), // pose(t) setzt ALLES nur aus t, ohne Zufall und ohne Zähler
  S:24, blende:.05, fokus:augenPosition, verschluss:.5,
  lichter:[{l:hauptlicht,r:.5}], ex:.62});
K.look.sat.value=1.12;              // Farbe; tief/hell = Schatten kühl, Lichter warm
```
- **S:** 8 zum Probieren, 16 bis 24 für den Film, 40 bei sehr unscharfem Hintergrund (sonst sieht man einzelne Kopien).
- **blende:** Linsenradius in Szenen-Einheiten. Richtwert 1 bis 2 % des Abstands zur Figur. Nahaufnahme mehr, Totale fast 0.
- **Eigener Filmlook** (VHS, Schwarz-Weiß): das gemittelte Bild an die eigene Nachbearbeitung geben, nicht beides hintereinander.
- **Blender/Cycles:** Teilbilder entfallen, dort dieselben Regeln: Tiefenschärfe an, Motion Blur an, AgX, Bevel auf alle Kanten, große Flächenlichter, HDRI schwach.

## Regeln für jede Einstellung
1. **Ein Hauptlicht** mit klarer Richtung, am besten seitlich hinter der Figur. Dazu ein kühles Gegenlicht als Kante. Schatten dürfen dunkel sein.
2. **Kamera nah und tief.** Brennweite 27 bis 35 Grad für Nahaufnahmen, 50 bis 65 Grad für Tempo. Immer eine langsame Bewegung plus leichtes Handzittern (`hand()` in `film_alt.js`).
3. **Vordergrund, Motiv, Hintergrund.** Etwas Unscharfes vorn (Halm, Kugel, Türrahmen) macht sofort Tiefe.
4. **Einstellungsgrößen wechseln:** nah, halbnah, total. Sieben bis neun Einstellungen auf 25 bis 30 s, Schnitte auf der Musik.
5. **Materialien trennen:** Glas .03 bis .08, Lack .25, Holz .45, Stoff .9; Metall mit metalness 1. Flächen brauchen Struktur (Rauschen in Farbe und Rauheit), nie eine einzige Farbe.
6. **Größe zeigen:** kleine Drohne vor großer Welt.
7. **Bewegung mit Gewicht:** anfahren, überschwingen, ausschwingen. Nie linear.
8. **Farben:** zwei Hauptfarben je Szene, dazu eine Signalfarbe. Kühle Schatten, warme Lichter.

## Dramaturgie
- In den ersten zwei Sekunden passiert etwas Sichtbares.
- Eine Botschaft je Reel, sie fällt am Ende. Vorher höchstens vier kurze Zeilen, jede mindestens drei Sekunden.
- Einmal pro Reel ein Bild, das es in echt nicht gibt (Dorf bricht aus dem Handy, Handy schwebt über Wolken, Kontrollzone als Turm).
- Übertreibung ja, Regelbruch nein: Drohne nie über Häusern, Menschen oder in einer Zone. Abstände rechnerisch prüfen.
- Zonen in verschiedenen Arten, natürlichen Formen und Höhen, nicht als einzelnes Rechteck. Als Beispiel kennzeichnen.

## Vorgaben von Christian
- Keine Sprecherstimme. Musik ja, ab 2027 die Suno-Stücke „Hoverpoint 2027“ A, B, C (liegen auf dem Laptop unter Downloads, nicht im Repo).
- Reels −20 LUFS, unter 25 MB, 1080×1920, 24 Bilder/s, mindestens 5 Mbit/s.
- Keine bekannten Figuren, Titel oder Musik anderer.
- Neuer End-Screen (`end-screen/End-Screen-3D.mp4`, 6 s, mit Ton-Ende aus „Welt im Handy“): Ob er überall gilt, hat Christian noch nicht entschieden. Für Drohnie-Reels vorher fragen.

## Arbeitsweise, die Zeit spart
1. Drehbuch als Liste: Einstellung, Sekunden, Kamera, Licht, was passiert.
2. **Je Einstellung ein bis zwei Probebilder** in 360×640, als Kontaktbogen ansehen, ändern. Meist drei Runden.
3. Zwei Bilder in voller Größe prüfen. Erst dann alles rendern.
4. Bilder einzeln speichern und vorhandene überspringen, dann schadet ein Abbruch nicht.
5. **Nur ein Renderlauf gleichzeitig**, sonst reicht der Speicher (8 GB) nicht. In 720×1280 rechnen, mit Lanczos auf 1080×1920 vergrößern und leicht schärfen. Rund 3 bis 5 s je Bild.
6. Nach dem Zusammenbau Kontaktbogen über den ganzen Film, Länge, Größe und Lautheit messen. Ton kann Claude nur messen, nicht hören: das Christian sagen.

## Landschaften: `landschaft/`
Eigener Renderer mit Dorf, Wiese, realistischer Drohne, Himmel, Wolkenmeer, Talnebel, Staub, Regenbogen, Zonen und Route.
- `c2.js` Welt im Handy · `b2.js` Das Unsichtbare · `d2.js` Dein Moment · `a2.js` Von 0 auf 120 · `e.js` End-Screen
- `vol2.js` Wolken, Nebel, Staub, Lichtstrahlen · `world_basis.js` Welt und Materialien · `sky_basis.js` Himmel · `film_alt.js` Bildausgabe, Drohne, Helfer
- `film.js` (Handy), `film2.js` (die anderen drei) und `film_e.js` (End-Screen) sind fertig zusammengebaut und direkt lauffähig. Die `bau*.py` erzeugen sie neu; dort stehen feste Pfade `/home/claude/w/v4` und `../v3` (dort heißen die beiden Basisdateien `world.js` und `sky.js`).
- Start: Ordner nach `/home/claude/w/v4`, `npm install three playwright`, `nm` als Verweis auf `node_modules`, dann `python3 go.py c 360 640 5,14,25 3 probe`. Für `film2.js` und `film_e.js` eine Kopie von `index.html` und `go.py` mit dem anderen Dateinamen anlegen (macht `bau5.py` bzw. `bau_e.py`).

## Titel, Ton, Zusammenbau: `titel-ton/`
Titel als HTML mit Transparenz (`kino.html`, `ovk.py`), Ton aus Musik und selbst erzeugten Geräuschen (`ton_ohne.py`), Gewitter-Überlagerung (`sturm2.py`), ffmpeg (`mux5.sh`). Braucht `base.css`, `base.js` und `img/` aus `werkstatt/teilbare-reels`.

## Prüfliste vor dem Abschicken
- [ ] Erkennt man in jedem Standbild sofort, wohin man schauen soll?
- [ ] Gibt es Kanten, die nach Pappe aussehen, oder Flächen ohne Struktur?
- [ ] Sind Bewegungen weich und haben sie Gewicht?
- [ ] Ist die Botschaft ohne Ton verständlich und lange genug lesbar?
- [ ] Fliegt die Drohne überall regelkonform?
- [ ] Neben ein Standbild aus „Welt im Handy“ gelegt: Fällt das eigene ab? Dann noch eine Runde.
