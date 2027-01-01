# Teaser „Schreibtisch und 3D-Projektor“ (Look-Entwicklung, 31.12.2026)
Umbau nach Christians Regieidee vom 31.12., 13:13. Drei Standbilder liegen hier (`Neuer-Look_*.jpg`), noch kein Film.
**Quellen:** Landschaft = swisstopo (swissALTI3D, swissSURFACE3D Raster, SWISSIMAGE; Nennung „© swisstopo“ im Film nötig). Möbel, Bäume, Himmel, Holz = Poly Haven (CC0). Monitor, Tastatur, Maus, Handy, Projektor selbst gebaut, ohne Marken.
1. `hol_landschaft.py NAME E0 E1 N0 N1 NAH…` (Kilometerkacheln LV95): `oeschinen 2619 2628 1144 1153 2620 2624 1148 1151`, `zuerich 2678 2689 1252 1263 2682 2685 1256 1259`. Braucht rasterio, pyproj, scipy in /home/claude/bv.
2. `hol_polyhaven.py model|hdri|tex NAME AUFLOESUNG` nach /home/claude/ph (Liste der Namen steht in den Skripten). `schlank.py` macht aus den Fichten kleine Dateien.
3. `tisch.py BREITE SAMPLES AUS KAMERA ZIEL BRENNWEITE FOKUS`, Handybild über `APP=…/app/wetter.png`. `berge.py ORDNER BREITE SAMPLES AUS KAMERA ZIEL BRENNWEITE [DROHNE]`, Umgebungsvariablen AZ, EL (Sonne), EX (Belichtung).
Bilder: Schreibtisch 1600 px rund 145 s, Berge 1600 px rund 250 s, 1280 px rund 140 s (2 Kerne ohne Grafikkarte). Bäume stehen dort, wo der Laserscan echte zeigt. Speicher 8 GB ist knapp.
Offen: senkrechte Felswände sind verzogen (Felsmaterial seitlich auftragen), Bewegung, Sprung vom Projektor in die Welt, Hand beim Schlag, Küste.
`app/`: Bildschirme im Morgenlicht-Design (8.19), aus AppScreens „Morgenlicht 2026-12 Handy“ Revision 5.

## Szene 1 als Film (31.12., 20 s, Vorschau `Szene-1_Vorschau.mp4`)
`weg1.py` = ein Kameraweg für Tisch und Welt (Umrechnung `tisch()`/`welt()`, Miniatur und Flughafen liegen exakt übereinander, Überblendung zwischen 2600 und 1100 m Abstand). `szene1.sh` rechnet `flughafen.py` und `tisch.py` (12 Bilder/s, 800 px, zusammen gut 1 Stunde ohne Grafikkarte: Flughafen ~21 s je Bild, Tisch ~12 s). `schnitt1.py ORDNER MUSIK AUS` setzt Farbe, Text, Ton. Skripte erwarten die Daten unter /home/claude/geo, /home/claude/ph, /home/claude/ml.
Offen: Hand beim Schlag, Karten schärfer (Web-Bildschirm in doppelter Größe aufnehmen), Handy zeigt Hamburg statt Zürich, Terminal aus Höhendaten wirkt grob.

## Umstellung auf die Google-Grafikkarte (31.12., 16:09 Auftrag Christian)
Drei Szenen in einem Paket (`gpu/teaser-1.zip`, 10 MB): `SZ=zuerich|wind|see` in `weg1.py` (Ort, Bildschirme, Karten, Flugweg). Wind = Windpark Mont-Crosin, Räder an den amtlichen Standorten (BFE), See = Oeschinensee, Handy = Web-App in Handybreite.
- `cloud.sh` läuft in Christians Cloud Shell: lädt das Paket hoch, legt den Job `teaser-render` an, rechnet mit drei Karten, schneidet und lädt den Film herunter. `vorschau` = 12 Bilder/s, 1280, 64 Strahlen, 9 Aufgaben. `voll` = 24 Bilder/s, 1920, 160 Strahlen, 24 Aufgaben.
- `vorbereiten.sh` holt Landschaft und Modelle beim ersten Mal selbst und legt sie als `teaser-daten-1.tar` in den Bucket. Ändern sich die Daten, Nummer erhöhen.
- `gpu.py` teilt die Bilder auf, überspringt vorhandene. Nach Änderungen an einer Szene die Bilder im Bucket (`film-teaser-*/SZENE`) löschen lassen, sonst bleiben die alten.
- Neues Paket: Dateien wie in der ZIP zusammenstellen, Nummer hochzählen (auch in `cloud.sh`).
Geprüft hier ohne Karte: leere Umgebung, Daten laden, Aufteilung vollständig (729 Bilder), Schnitt 65 s. 

## Lauf über die Automatik (31.12., 16:29 bis 18:12) – geprüft
Aufträge `render-auftraege/2026-12-31-teaser-vorschau-*` sind die Vorlage: erst `rechnen` (9 Aufgaben), dann `schnitt` (1 Aufgabe, gut 5 Minuten), dann `holen`. `cloud.sh` wird nicht mehr gebraucht. Aktuelles Paket `gpu/teaser-19.zip`.
- Zeiten bei 1280, 64 Strahlen: Tisch 1,5 bis 1,9 s, Zürich 5,5 s, Wind 6,4 s, See 9,8 s je Bild. Ein Durchgang 58 Kartenminuten.
- Nur einen Teil neu rechnen: Umgebung `TISCH=tisch4` (alle Tischbilder) oder `WELT=welt5` (alle Flugbilder) nimmt neue Unterordner, der Rest bleibt. Dieselben Werte beim Schnitt angeben. Die gültige Vorschau hat `tisch5` und `welt5`.
- Vor dem Schnitt warten, bis alle Aufgaben `ENDE 0` melden. `holen` liefert sonst den alten Film.
- Projektor: rechteckiger Geländeblock (`HA`, `HB`), Überhöhung `UEB` läuft beim Sprung auf 1 zurück, `HUB` in `weg1.py` hebt Block und Kamera gemeinsam. Leuchtfarben unter AgX schwach halten (um 1), sonst wird Rot zu Rosa.

## Realismus der Flugszenen (31.12., 19:50)
- `gebaeude.py`: echte Gebäude aus swissBUILDINGS3D 3.0 (`gebaeude_zuerich.npz`, erzeugt mit `gebaeude_auslesen.py` aus den CityGML-Blättern 1071-41 bis -44), Dächer aus dem Luftbild, Fassaden gebaut.
- `flugzeug.py`: 69 neutrale 3D-Flugzeuge auf den Plätzen aus dem Luftbild. `retusche.py` entfernt dort die fotografierten.
- `fels()` in `flughafen.py`: Felsscan seitlich auf Steilwände. Bäume jetzt als 3D-Bäume bis 1.300 m, keine Beulen aus dem Höhenscan mehr.
- Volle Qualität gemessen (Auftrag `teaser-voll`, 18 Bilder, 1920, 160 Strahlen): Tisch 4 bis 10 s, Zürich 13 s, Wind 14 s, See 22 bis 31 s je Bild. Ganzer Film grob 4,5 bis 5 Kartenstunden. Die Probebilder liegen schon im Ordner und werden übersprungen.

## App-Bildschirme und längere Flüge (31.12., 22:48)
- Je Szene 27 s, davon rund 12 s Flug (`DX` in `weg1.py`), Film 86 s. Zeiten in `schnitt.py` (Texte, Ton) hängen daran.
- `web/`: `*_handy.png` und `*_handy2.png` = Christians App-Screenshots (8.20, hell), `*_web.jpg` = Web-App hell, `*_k1.jpg`/`*_k2.jpg` = Karten, die aus Monitor und Handy treten. `WISCH` in `tisch.py` bewegt den Handy-Bildschirm.
- Schrift ab Sekunde 18 je Szene steht im schwarzen Balken.
- Vorschau: 106 Kartenminuten rechnen, 7 schneiden.

## Volle Fassung (01.01.2027, 02:15) – fertig
Name `teaser-voll`, Ordner `tisch6` und `welt6`, Paket `gpu/teaser-19.zip`. 1920×1080, 24 Bilder/s, 2.064 Bilder, 86 s, −16 LUFS. Rechnen 427 Kartenminuten in 11 Aufgaben (je 33 bis 43 Minuten), Schnitt 19 Minuten.
Je Bild: Tisch 5,6 s, Zürich 12,4 s, Wind 14,2 s, See 30,2 s. Der fertige Film liegt nicht im Repo, sondern bei Christian im APP-Ordner und im Speicher der Automatik.
Nur ein anderes Handybild oder die Hand: neuen Ordner `TISCH=tisch7` mit `SZENEN=…` rechnen (rund 30 Kartenminuten je Szene), vorher die übrigen Tischbilder übernehmen oder mitrechnen.

## Flug durch die Drohnenlinse (01.01.2027)
Wunsch Christian: In jeder Szene geht es durch die Linse der Drohne zurück an den Schreibtisch statt rückwärts heraus. Je Szene 63 neue Bilder außen (`LIN=1 flughafen.py`, Kamerafahrt `weg1.lin`) und einmal 45 Bilder Objektiv (`linse.py`, durchsichtiger Hintergrund), der Rest kommt aus `tisch6`/`welt6`. Film damit rund 94 s. Zeitplan in `schnitt.py` (L0 bis L3).
- Rechnen: `python3 gpu.py lin`, Ordner per `LINO`. Kurze Probe: `BIS=26 FILM=probe.mp4 python3 gpu.py schnitt`.
- `lin7`: Probe Szene 1 (Streifen in der Linsenfassung). Ganzer Film: `LINO=lin8`, davor `linse/lin7` nach `linse/lin8` kopieren, das Objektiv ist gut.
- Gemessen: Zürich 12,5 s je Bild. Die Probe brauchte mit Schnitt 40 Minuten auf einer Karte.
- Ganzer Film erst nach Christians OK starten.

## Neuer Linsenflug (01.01.2027, ersetzt den Abschnitt darüber)
Christian zur ersten Probe: „nicht spektakulär genug, außerdem nicht realistisch genug“. Jetzt ohne Schnitt: Bullet-Time statt eingefrorener Zeit (Christian, 15:18: Rotoren drehen langsam weiter, Rumpf pendelt), Kamera schwingt um die Drohne und zwischen den Rotoren durch, fliegt in ein echtes Objektiv (Brechung, Vergütung, Blende aus neun Lamellen) bis auf die Farbpixel des Sensors; daraus werden die Leuchtpunkte des Monitors, und die Kamera zieht rückwärts aus dem Bildschirm an den Schreibtisch.
1. `gpu.py pano`: Rundumbild je Landschaft vom Ort der Drohne (`flughafen.py`, `PANO=10240`), liegt in `teaser-voll/SZENE/pano9`. Liefert Hintergrund, Licht und Spiegelungen.
2. `gpu.py makro`: je Szene 138 Bilder `makro.py` (Ordner `mak14_mak`, Zürich übernimmt das Objektivinnere aus `mak10_mak`) und 32 Bilder `tisch.py` mit `MON=32` (Ordner `mon11`).
3. `gpu.py schnitt`: Szene 32,3 s, Film 101,9 s.
- Startpunkt am Monitor (`PU` in `tisch.py`): Sperrzone auf der Karte, rote Ampel im Wetter-Check, grüne Schweiz im Regelwerk.
- Gemessen: außen 2,9 s je Bild, im Objektiv 14 bis 26 s, Monitor 5,2 s. Szene 1 zusammen 27 Kartenminuten.
- Hier im Chat reicht der Speicher nicht für das Rundumbild. Zum Testen `klein.hdr` abholen und als `PANOF` angeben.
- **Ganzer Film fertig (01.01.2027, 19:40):** `teaser-voll/teaser-bullet.mp4`, 101,9 s, Full HD. Bullet-Time-Lauf 61 Kartenminuten, Schnitt 22 Minuten. Liegt bei Christian auf dem Laptop, nicht im Repo.

## Drei verschiedene Rückwege und neue Urlaubsszene (01.01.2027, abends)
Christian, 18:54: Überleitung von 3D zum Schreibtisch „jedes mal anders“, Urlaubsszene zu lang, „da muss mehr passieren“.
- **Flughafen:** Flug durch die Linse (unverändert).
- **Wind:** Kamera fliegt ans Windrad, ein Blatt wischt durchs Bild, links davon steht schon der Schreibtisch. Deckungsgleich, weil beide Welten dieselbe Kamera haben (`weg1.blatt`, `flughafen.py` mit `BLATT=1`, `tisch.py` mit `MODUS=blatt`). Ordner `wind/bla7_w`, `wind/bla7_t`.
- **See:** Sturz in den See, unter Wasser (`wasser.py`, Ordner `see/was7`), Auftauchen aus dem Mini-See auf dem Projektor (`tisch.py` mit `MODUS=see`, Ordner `see/auf7`). Gischt, Wasserlinie und Tropfen entstehen in `schnitt.py`.
- **Ort gewechselt:** Oeschinensee raus, dort ist Drohnenfliegen gerichtlich verboten (oeschinensee.ch). Neu: Lungernsee (OW). Amtliche Karte am 01.01.2027 im 500-m-Raster abgefragt: über dem See keine Zone, der 5-km-Bereich Meiringen beginnt südwestlich. Örtliches Verbot nicht gefunden.
- **Einstellungen** (`urlaub.py`, Dinge in `urlaub_dinge.py`): a Anflug, b Steg und Ruderboote, c Segelboot von oben, d Steigflug bis an das 120-m-Netz, e Sturz. Laubbäume in `laub.py` (undurchsichtige Blätter, Poly-Haven-Laubbäume wurden schwarz).
- Rechnen: `python3 gpu.py neu`, Auswahl mit `NUR=a,b,...`, Messen mit `JEDES=17`. Im Chat: `SPAR=1 ORTHO=2048`, sonst reicht der Speicher nicht.
- Gemessen in Full HD: a 17,8 s, b 18,5 s, c 15 s, d 16 s, e 19,5 s, Wasser 7,8 s, Auftauchen 7,3 s, Windrad 13,4 s je Bild.
- `schnitt.py`: Ausschnitt mit `VON` und `BIS` (Sekunden). Ganzer Film 93,8 s.
- **Ganzer Film (01.01.2027, OK Christian 21:30):** 93,8 s, Name `teaser-voll`, Datei `teaser-94.mp4`. Schrift am See steht oben (`y_` in `schnitt.py`), sonst verdeckt sie die Drohne. Wetterbild bleibt (Christian, 21:30).
