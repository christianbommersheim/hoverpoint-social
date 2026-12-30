# 3D-Reel Kitzrettung „Gleich kommt der Mäher“ (30.12.2026)
45,3 s mit Schlussbild, gleiche Machart wie `werkstatt/cockpit3d`.
1. `kitz3.py`/`kitz4.py` nehmen die Karte „Live-Suche“ aus der Kitz-Demo auf, `tex_kitz.py` macht daraus Texturen.
2. `Q=FAST PF=FAST python3 kitz.py render 1 1180` rechnet die Bilder nach `outk/` (2 Kerne, rund 5 Stunden, setzt nach Abbruch fort). Vorschau: `P=30 N=6 Q=FAST PF=FAST python3 kitz.py prev 5,20,33`.
3. `kitz3d_bau.py` ergänzt den Einstieg (nur jedes zweite Bild gerechnet) und verlinkt nach `kz/`; `kitz3d_ton.py <Suno-MP3>` macht den Ton; `fertig.sh kitz3d <Ziel>.mp4` setzt alles zusammen.
Im Bild steht Sa., 15.05.: vorher veröffentlichen oder neu aufnehmen. Musikdateien liegen nicht hier.
