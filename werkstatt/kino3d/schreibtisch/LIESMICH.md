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
Geprüft hier ohne Karte: leere Umgebung, Daten laden, Aufteilung vollständig (729 Bilder), Schnitt 65 s. **Nicht geprüft: Lauf auf der Karte, Zeiten, Kosten.**
