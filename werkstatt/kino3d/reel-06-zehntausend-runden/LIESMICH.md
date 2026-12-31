# Reel 06 „Zehntausend Runden“ (Probebilder 31.12.2026)
Name nur Arbeitstitel, nicht einblenden. Schnitte auf 116,2 BPM wie Reel 03 bis 05: 0 / 4,13 / 10,33 / 15,49 / 20,65 / 25,82 / 29,95 s.
- Alle Szenen in `m6.js` mit `kino.js`, `modelle.js` und `hoverpoint-drohne.glb` (siehe reel-05). Start `python3 go.py 720 1280 0:719:1 20 fr`. Braucht `nm`, `nmo` und den Ordner `sch/`.
- 0 Kante im Staub, 1 Jahreszeiten, 2 Kratzer im Streiflicht, 3 Handy, 4 neuer Propeller (rastet bei 23,15 s ein), 5 Start von der Werkbank.
- Wiederverwendbar: `staub` (weiche Punkte, wachsen mit der Unschärfe), `bahn` (Lichtstrahl), `werkstatt`, `blattMat` (Gebrauchsspuren), `flock` (Schnee).
- `p_*.jpg`: Sommer, Herbst, Winter, aus der Wiesenplatte von Reel 05 umgefärbt.
- Handybild `schirm06.html` nach der Web-App (`DroneAccessories.tsx`, `Hangar.prop` in `de.json`, 31.12.2026), Beispielwerte. „Tausch nach X h“ ist weggelassen, weil kein Intervall als Zahl gezeigt werden soll. `schirm.py` nimmt 48 Bilder auf.

## Neue Fassung in Blender (31.12.2026, `blender/`)
Echte Werkstatt und Wiesen als 360-Grad-Foto (Poly Haven, CC0), gescanntes Werkzeug, Drohne in echter Größe (35 cm). `b6.py A B1 B2 B3 C D E F` rechnet acht Standbilder, `holen.sh` lädt die Vorlagen, Name in der Automatik: `runden`. Bogen: `Zehntausend-Runden_Probebilder-Grafikkarte.jpg`. Offen vor dem Film: Kratzer in C schwächer, Drohne in F ganz ins Bild, Bewegung aller Einstellungen (Vorlage sind Zeiten und Kamera in `m6.js`).

## Film Fassung 2 (31.12.2026 fertig, Freigabe offen)
- `blender/film6.py A|B|C|D|E|F|alle|schnitt`, baut auf `b6.py` auf. `NUR="31;32"` rechnet einzelne Bilder, `W` und `SP` steuern Größe und Strahlen. Klein im Chat testen: `AUS=/tmp/x W=216 SP=10 NUR=8,31 python3 film6.py A`.
- Gemessen bei 1080x1920, 256 Strahlen: 719 Bilder in 3,1 Kartenstunden (9 Aufgaben zu je rund 21 Minuten, 3 gleichzeitig, etwa 65 Minuten). Handy 27 s, Kratzer 13 s, Start 17 s je Bild.
- Danach im Chat: Bilder aus `rohfilm.mp4` nach `voll/`, Titel `titel.py tv full`, Ton `ton.py`, `film.sh` (ohne Hochrechnen und Nachschärfen).
- Wiederverwendbar: `Wolke` (Staub, Schnee als Punkt-Instanzen), `Kam`, `werkstatt`, `telefon`, `blattmat`, `laub`, Überblendung mehrerer Himmel in Einstellung B.
