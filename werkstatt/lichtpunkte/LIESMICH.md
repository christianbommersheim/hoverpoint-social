# Lichtpunkte-Reels (01.01.2027)
Erstes Reel: „Ein Satz genügt“ (34 s + 6 s End-Screen). Alles besteht aus 60.000 Lichtpunkten, die von Form zu Form fliegen. Rechnet im Chat auf der CPU, rund 0,3 s je Bild, der ganze Film dauert wenige Minuten.
1. Daneben legen: `hoverpoint-drohne.glb` (kino3d/drohne-modell), `End-Screen-3D.mp4` (kino3d/end-screen), `logo1.png` (abgehoben/a), `plex.ttf` (kino3d/reel-kitz/tex), `archivo.ttf` (aus website/drohnies-welt archivo.woff2 mit fontTools, braucht brotli), Musik „Hoverpoint 2027 B Weitblick.mp3“ als `w.mp3` (Laptop, Downloads). `schirm.py` erwartet den Ordner /tmp/lp.
2. `pip install trimesh soundfile librosa brotli numba opencv-python`, dann `python3 schirm.py` (Handybild).
3. Probebilder: `python3 r.py pr 3.3,18.9,29.5` (Sekunden). Film: `python3 r.py voll 0 1 x`. Vorhandene Bilder werden übersprungen.
4. `python3 ton.py` (-20 LUFS), `bash film.sh ZIEL.mp4` (unter 25 MB).
Neue Szene: Formation `f_...(t)` liefert x, y, Größe, Helligkeit, Farbe je Punkt, in `FO` und `DA_` eintragen, Schnittzeiten in `C`. Schrift: Klasse `Text`.

## Fassung 2 (01.01.2027): `r2.py`, `ton2.py`, `film2.sh`
Christian fand Fassung 1 nicht mitreißend. Neu: echte Kamera im Raum (`kam(t)`), Bewegungsunschärfe als Striche, Pilot (`pilot.glb` aus kino3d/reel-03-nachtflug, daneben legen), Höhenlinien-Gelände, Verfolgung des Lichts, Schwarm, Wirbel, Stille, Knall auf den Musikeinsatz bei 82,46 s, Überflug der Drohne. `r2.py` lädt `r.py`. Film: zweimal parallel `python3 r2.py v2 0 2 x` und `python3 r2.py v2 1 2 x`, rund 9 Minuten. Schnitte in `TC`.

`echt.py` baut das Handybild aus echten Aufnahmen der Web-App (Ordner `echt/`, 01.01.2027, Route Koblenz bis Rüdesheim, Filter Burg / Schloss) nach `sch2/`. Vor `r2.py` laufen lassen.

**Gültig:** `app.py` mit Christians App-Screenshots (Ordner `app/`, 01.01.2027) nach `sch3/`; die Karte schwebt in `r2.py` vor dem Handy. `echt.py` (Web-App) ist überholt.
