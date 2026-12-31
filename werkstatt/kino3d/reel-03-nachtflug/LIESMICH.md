# Reel 03 „Nachtflug“ (Probebilder 31.12.2026)
Schnitte auf 116,2 BPM: 0 / 4,13 / 10,33 / 15,49 / 20,65 / 25,82 / 29,95 s (718,8 Bilder, danach End-Screen).
- Nahszenen 0 (Dunkel), 2 (nasses Gehäuse), 4 (Handy): `n3.js` mit `kino.js`, `modelle.js` aus reel-01/02. `python3 go.py 720 1280 0:99:1 20 fr`, dazu `hoverpoint-drohne.glb` aus `../drohne-modell`.
- Landschaft 1 (Steigflug), 3 (Pilot), 5 (Totale): `n.js`, gebaut mit `nacht.py` im Ordner von `../landschaft` (erzeugt film4.js, world4.js, sky4.js), Start `python3 go4.py n 720 1280 100:248:1 0 fr`.
- Pilot: `export.py` macht aus `werkstatt/signal3d/meter/pilot.blend` die Datei `pilot.glb` (MakeHuman, CC0).
- Blinklicht: `blk(t)`, ein Blitz alle zwei Schläge, in beiden Dateien gleich halten.
- Bilder genau am Schnitt mischen zwei Szenen: einzeln mit etwas späterer Zeit rechnen.
- Alles rechnen: `alles.sh` (rund 85 Minuten, vorhandene Bilder werden übersprungen), dann `fr/` und `fn/` nach `voll/` zusammenführen, `ton.py`, `titel.py tv full`, `film.sh`.
