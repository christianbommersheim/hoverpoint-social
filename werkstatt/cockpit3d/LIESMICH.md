# 3D-Reel „Morgen, 9 Uhr. Wer fliegt?“ (29.12.2026)
Eine Kamerafahrt ohne Schnitt, gerechnet in Blender (Cycles, `pip install bpy`). Ersetzt die erste Fassung `Hoverpoint-Reel-Wer-fliegt-morgen.mp4`.
1. `tex.py` baut die Texturen aus `werkstatt/teilbare-reels/img/cockpit/` (echte Aufnahmen der Business-Demo; Pfad S anpassen; braucht tex/plex.ttf = IBM Plex Sans variabel).
2. Vorschau `python3 scene.py prev 4.2,9.0,16.4` (Sekunden), Film `N=6 Q=FAST PF=FAST python3 scene.py render 1 999` (593 Bilder, auf 2 Kernen rund 2,5 Stunden, setzt nach Abbruch fort).
3. `cockpit3d.html` in die Werkstatt teilbare-reels legen, Bilder nach `b3/`, `shot.py cockpit3d full` legt die Überschriften darüber.
4. `cockpit3d_ton.py <Suno-MP3>`: Musik „Hoverpoint 2027 A Cockpit lang“ (Suno, 122,0 BPM), Einsatz bei 94,545 s = Sekunde 3,94 im Film, dazu Drohne, Luftzug, Handyton. −20 LUFS.
Im Bild steht Di., 16.03.: vorher veröffentlichen oder neu aufnehmen. Die Musikdateien liegen nicht hier, sondern in Suno und auf dem Laptop unter Downloads.

**Lange Fassung (45,3 s, gültig seit 29.12.2026 abends):** `HK=1 N=6 Q=FAST PF=FAST python3 scene.py seg hook`, danach `… scene.py seg a,b,c,d,e,f,g` rechnet gedehnte Lesefenster nach `out2/`; `cockpit3d_bau.py` verlinkt alles in Reihenfolge (1180 Bilder); `fertig.sh cockpit3d <Ziel>.mp4` macht Überschriften, Schlussbild und Ton. Musik jetzt ab Takt 44, Einsatz bei Sekunde 7,87.
