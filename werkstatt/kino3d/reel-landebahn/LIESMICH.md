# Freitags-Reel „Landebahn zu“ (Blender, Grafikkarte, Probebilder 31.12.2026)
Name in der Automatik: `landebahn`. 719 Bilder, Schnitte 0 / 2,0 / 4,13 / 10,33 / 13,43 / 18,59 / 25,82 / 29,95 s.
- `lb.py A,G,B,C,D,E,F|alle|schnitt`: A Drohne steigt, G Bahnlichter gehen aus, B Pilot, C leere Bahn, D Kamera steigt, Flughafen und Zone, E Handy, F Drohne am Boden, Flugzeug landet.
- Braucht `runden` (b6, film6, look, Drohne), `klartext/k7.py`, `tisch3d/flugzeug.py`, `pilot.blend`. Vollständiger Auftrag samt `inhalt`: `render-auftraege/2026-12-31-landebahn-5-start.json`. Für den Film `NUR` und `NEU` weglassen, `aufgaben` 9, `minuten` 60, einmal `leeren`.
- Himmel: See `small_harbour_sunset`, Bahn `rural_winter_roadside` (Poly Haven, CC0).
- Handybild: echte Screenshots von Christian (31.12.), `schirm.py KARTE ZONE`. Unkenntlich: Orte, Flughafen, Koordinaten, Drohnenmodell. Die Originale liegen nicht im Repo.
- A und B bewusst ohne Flughafen, sonst verraten die Lichter die Auflösung.
- Titel: `titel.py ORDNER full`, braucht `/home/claude/w/ov` mit base.css, base.js, img und node_modules (wie Reel 07).
- Wiederverwendbar: `see` (Ufer, Wasser, Schilf, Baumreihe), `airport`, `bahn`, `zone`, `kahl` (Winterbäume).
- Gemessen bei 1080x1920, 192 Strahlen: A 14 bis 21, G 8 bis 11, B 13 bis 21, C 8 bis 11, D 15 bis 18, E 12 bis 16, F 12 bis 16 s je Bild. Ganzer Film gemessen: 2,4 Kartenstunden reine Bildzeit.
- Zusammenbau im Chat: Rohfilm nach `voll/`, `titel.py tv2 full`, `ende.html` als `ende.png` (transparent, 1080x1920), `ton.py MUSIK.mp3`, `film.sh END-SCREEN ZIEL`.
- Bilder 365 bis 371: Die Zonenkante war vor dem Aufleuchten kurz als dunkler Strich zu sehen, im Chat wegretuschiert. Bei neuem Rechnen in `lb.py` (Szene D, `an`) die Kante erst ab 1,95 s einblenden.
