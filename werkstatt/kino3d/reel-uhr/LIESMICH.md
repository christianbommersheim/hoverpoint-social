# Uhr-Reel „Der Blick“ (Look-Entwicklung, 31.12.2026)
Probebilder: `Uhr-Reel_Probebilder.jpg`. Noch kein Film, Freigabe offen.
**Warum es echter wirkt:** Landschaft, Himmel und Licht sind eine echte 360-Grad-Fotoaufnahme (Poly Haven `hilly_terrain_01`, CC0), 3D-Modelle stehen in genau diesem Licht. Keine Gesichter. Jacke gedeckt statt türkis.
- `uhr.py`: eigene runde Uhr ohne Markenvorbild, Haut, Härchen, Ärmel hochgeschoben, `anlegen()` setzt die Uhr ans linke Handgelenk von `signal3d/meter/pilot.blend`. `GPU=1` schaltet OptiX/CUDA ein.
- Uhrgröße: `GR` in `uhr.py` (.84 = 36 mm, Christian 31.12.: „Uhr ist zu groß“).
- `heli.py`: eigener Hubschrauber, keine echte Kennung. `szene.py ABCDEFGH`: acht Einstellungen (`SP` Strahlen, `W` Breite). `look.py`: Entwicklung auf 1080x1920.
- `schirm/`: echte Bildschirme aus dem Code der Wear-App (`FilmShots.kt.txt` als Test neben `StoreShots.kt`, 640 dpi). Nur `meldung.png` ist nachgebaut (Systemmitteilung, Wortlaut aus `strings.xml`). HELI21 ist erfunden.
- `/home/claude/ph`: Poly Haven über `../schreibtisch/hol_polyhaven.py` (HDRI 8k, grass_medium_01/02, dandelion_01 in 2k). Vor `szene.py`: `python3 live.py; python3 osd.py` (Bild der Fernsteuerung).
- `gpu/`: Paket für den Testlauf auf Cloud Run (L4). Auf der Grafikkarte noch nicht gelaufen.
- Zeiten auf 2 Kernen, 720x1280, 80 Strahlen: Uhr 2 bis 3,5 Minuten je Bild, Himmel-Einstellungen unter 1,5 Minuten.
