# Lichtpunkte-Reels (01.01.2027)
Erstes Reel: „Ein Satz genügt“ (34 s + 6 s End-Screen). Alles besteht aus 60.000 Lichtpunkten, die von Form zu Form fliegen. Rechnet im Chat auf der CPU, rund 0,3 s je Bild, der ganze Film dauert wenige Minuten.
1. Daneben legen: `hoverpoint-drohne.glb` (kino3d/drohne-modell), `End-Screen-3D.mp4` (kino3d/end-screen), `logo1.png` (abgehoben/a), `plex.ttf` (kino3d/reel-kitz/tex), `archivo.ttf` (aus website/drohnies-welt archivo.woff2 mit fontTools, braucht brotli), Musik „Hoverpoint 2027 B Weitblick.mp3“ als `w.mp3` (Laptop, Downloads). `schirm.py` erwartet den Ordner /tmp/lp.
2. `pip install trimesh soundfile librosa brotli numba opencv-python`, dann `python3 schirm.py` (Handybild).
3. Probebilder: `python3 r.py pr 3.3,18.9,29.5` (Sekunden). Film: `python3 r.py voll 0 1 x`. Vorhandene Bilder werden übersprungen.
4. `python3 ton.py` (-20 LUFS), `bash film.sh ZIEL.mp4` (unter 25 MB).
Neue Szene: Formation `f_...(t)` liefert x, y, Größe, Helligkeit, Farbe je Punkt, in `FO` und `DA_` eintragen, Schnittzeiten in `C`. Schrift: Klasse `Text`.
