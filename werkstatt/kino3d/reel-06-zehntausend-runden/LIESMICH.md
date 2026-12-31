# Reel 06 „Zehntausend Runden“ (Probebilder 31.12.2026)
Name nur Arbeitstitel, nicht einblenden. Schnitte auf 116,2 BPM wie Reel 03 bis 05: 0 / 4,13 / 10,33 / 15,49 / 20,65 / 25,82 / 29,95 s.
- Alle Szenen in `m6.js` mit `kino.js`, `modelle.js` und `hoverpoint-drohne.glb` (siehe reel-05). Start `python3 go.py 720 1280 0:719:1 20 fr`. Braucht `nm`, `nmo` und den Ordner `sch/`.
- 0 Kante im Staub, 1 Jahreszeiten, 2 Kratzer im Streiflicht, 3 Handy, 4 neuer Propeller (rastet bei 23,15 s ein), 5 Start von der Werkbank.
- Wiederverwendbar: `staub` (weiche Punkte, wachsen mit der Unschärfe), `bahn` (Lichtstrahl), `werkstatt`, `blattMat` (Gebrauchsspuren), `flock` (Schnee).
- `p_*.jpg`: Sommer, Herbst, Winter, aus der Wiesenplatte von Reel 05 umgefärbt.
- Handybild `schirm06.html` nach der Web-App (`DroneAccessories.tsx`, `Hangar.prop` in `de.json`, 31.12.2026), Beispielwerte. „Tausch nach X h“ ist weggelassen, weil kein Intervall als Zahl gezeigt werden soll. `schirm.py` nimmt 48 Bilder auf.

## Neue Fassung in Blender (31.12.2026, `blender/`)
Echte Werkstatt und Wiesen als 360-Grad-Foto (Poly Haven, CC0), gescanntes Werkzeug, Drohne in echter Größe (35 cm). `b6.py A B1 B2 B3 C D E F` rechnet acht Standbilder, `holen.sh` lädt die Vorlagen, Name in der Automatik: `runden`. Bogen: `Zehntausend-Runden_Probebilder-Grafikkarte.jpg`. Offen vor dem Film: Kratzer in C schwächer, Drohne in F ganz ins Bild, Bewegung aller Einstellungen (Vorlage sind Zeiten und Kamera in `m6.js`).
