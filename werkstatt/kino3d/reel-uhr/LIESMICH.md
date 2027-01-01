# Uhr-Reel „Der Blick“ (Look-Entwicklung, 31.12.2026)
Probebilder: `Uhr-Reel_Probebilder.jpg`. Noch kein Film, Freigabe offen.
**Warum es echter wirkt:** Landschaft, Himmel und Licht sind eine echte 360-Grad-Fotoaufnahme (Poly Haven `hilly_terrain_01`, CC0), 3D-Modelle stehen in genau diesem Licht. Keine Gesichter. Jacke gedeckt statt türkis.
- `uhr.py`: eigene runde Uhr ohne Markenvorbild, Haut, Härchen, Ärmel hochgeschoben, `anlegen()` setzt die Uhr ans linke Handgelenk von `signal3d/meter/pilot.blend`. `GPU=1` schaltet OptiX/CUDA ein.
- Uhrgröße: `GR` in `uhr.py` (.84 = 36 mm, Christian 31.12.: „Uhr ist zu groß“).
- `heli.py`: eigener Hubschrauber, keine echte Kennung. `szene.py ABCDEFGH`: acht Einstellungen (`SP` Strahlen, `W` Breite). `look.py`: Entwicklung auf 1080x1920.
- `schirm/`: echte Bildschirme aus dem Code der Wear-App (`FilmShots.kt.txt` als Test neben `StoreShots.kt`, 640 dpi). Nur `meldung.png` ist nachgebaut (Systemmitteilung, Wortlaut aus `strings.xml`). HELI21 ist erfunden.
- `/home/claude/ph`: Poly Haven über `../schreibtisch/hol_polyhaven.py` (HDRI 8k, grass_medium_01/02, dandelion_01 in 2k). Vor `szene.py`: `python3 live.py; python3 osd.py` (Bild der Fernsteuerung).
- Zeiten auf 2 Kernen, 720x1280, 80 Strahlen: Uhr 2 bis 3,5 Minuten je Bild, Himmel-Einstellungen unter 1,5 Minuten.
- `film.py`: ganzer Film in 13 Einstellungen (84 s). Grafikkarte: `../gpu-render/`.

## Fassung 2 (01.01.2027, fertig, Freigabe offen)
Christian: Uhr sitzt nicht in einer Linie mit dem Handrücken, Hände zu grob, Film zeigt zu wenig von der Uhr-App.
- `arm_rig.blend`: neuer linker Arm mit Hand, Nägeln, Sehnen und Skelett. Quelle: Blender Studio Human Base Meshes 1.4.1 (CC0), gebaut mit `aus.py`, `rig.py`, `rig2.py`. Rechte Hand = gespiegelt.
- `arm.py`: Uhr flach auf dem Handrücken (Abweichung gemessen rund 2 Grad), Band folgt dem Querschnitt des Handgelenks, Haut gibt nach, Ärmel, Haare, Haltungen. Für andere Reels nutzbar.
- `griff.py`: legt die Hände rechnerisch an die Fernsteuerung an, Ergebnis `griff.json`.
- `szene2.py`: neue Einstellungen R T K L Q H E. Bildschirme `schirm/n_*.png` sind echte App-Seiten (`FilmShots.kt.txt`).
- Den Rollwinkel in `uhr.py` (`dreh_=48`) nicht mehr verwenden, er war die Ursache für den falschen Sitz.
- `film2.py`: Bewegungen der zehn neuen Einstellungen. Ganzer Film: 1.380 Bilder, 224 Strahlen, 87 Minuten, 6 bis 9,5 s je Bild, dichte Wiese 25 s. Die uebrigen Szenen kommen aus dem Rohfilm der Fassung 1.
- `fassung2/`: Titel, Ton (Musik setzt beim Blick auf die Uhr ein, 20,3 s, Schlag auf das Schlussbild 78,5 s) und Zusammenbau, 84,5 s.
