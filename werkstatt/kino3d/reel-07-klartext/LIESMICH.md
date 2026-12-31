# Reel 07 „Klartext“ (Blender, Grafikkarte, Probebilder 31.12.2026)
Schnitte auf 116,2 BPM wie Reel 03 bis 06: 0 / 4,13 / 10,33 / 15,49 / 20,65 / 25,82 / 29,95 s (719 Bilder). Name in der Automatik: `klartext`.
- `k7.py A,B,C,D,E,F|alle|schnitt`, baut auf `../reel-06-zehntausend-runden/blender` (`b6.py`, `film6.py`, `look.py`, `spur.png`, Drohne) auf. `holen.sh` lädt die Vorlagen (Poly Haven, CC0). Vollständiger Auftrag samt `inhalt`: `render-auftraege/2026-12-31-klartext-5-start.json`.
- Klein im Chat: `AUS=/tmp/k W=324 SP=16 NUR=84 python3 k7.py A`, braucht `/home/claude/klartext` und `/home/claude/runden` als Verweise und Blender als `bpy==5.3.1`.
- A Wand senkt sich, B Pilot davor mit Schattenwurf, C Risse, D Handy am Baumstumpf, E Buchstaben fallen wie Blätter, F Drohne neben der Kontrollzone (Glasturm, Drohne bleibt außerhalb).
- Blick nach -y, dadurch liegt +x im Bild links. Sonne: Azimut -96, Höhe 11,5 Grad.
- Wiederverwendbar: `wiese` (große Fläche aus dichten Grasflicken, 70 x 100 m in wenigen Sekunden), `wand` (Schriftwand aus 1337 Buchstaben), `risse`/`bruch` (Buchstaben teilen), `welt`, Glaszone in F.
- Kürzel auf der Wand sind erfunden (EDXX, B0000/27, NfL 2-000-27).
- Handybild `schirm07.html` nach der Web-App (`GeozoneCheck.tsx`, `GeozoneCheck` in `de.json`, 31.12.2026), Beispielstadt. 45 m in Zone 3 nach NfL 2026-1-3960: vor dem Einplanen prüfen.
- Gemessen bei 1080x1920, 128 Strahlen, Rauschgrenze 0,02: A 36, B 32, C 24, D 12, E 29, F 16 s je Bild, zusammen rund 5 Kartenstunden.
- Film gerechnet am 31.12.2026: 719 Bilder, 5,2 Kartenstunden, 1:45 Stunden Wartezeit. Schnitt über `python3 k7.py schnitt`, Titel `titel.py ORDNER full`, Zusammenbau mit `../reel-06-zehntausend-runden/film.sh`.
- Zwei Schnittfassungen: `ton.py` (Reihenfolge ABCDEF wie im Skript) und `ton_handy_zuerst.py` (ABDCEF, Bilder und Titel 248 bis 371 mit 372 bis 495 getauscht).
