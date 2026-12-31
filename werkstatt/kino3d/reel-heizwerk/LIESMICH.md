# Reel „Wer fliegt morgen?“ (Heizwerk) auf Kino-Niveau
- `film.py probe T,T,…` einzelne Sekunden, `film.py alle` ganzer Film (944 Bilder, 24 je Sekunde), `film.py schnitt` Rohfilm. Klein ohne Grafikkarte: `W=360 SP=24 RAUSCH=.08 python3 film.py probe 0.5`.
- Einstellungen: B Tabelle und Zettel, A Chat, K Hoverpoint Business ganz, C „kein Pilot“, P Piloten, S Meldung bei Jana, H Handy vor dem Werk, D Drohne über dem Dach, W Schluss. Zeiten in `PLAN`, sie liegen auf der Musik des alten Reels.
- `grund.py` Materialien, Kamerafahrt, Rechnen. `buero.py` Büro am Abend und Janas Tisch. `werk.py` Heizwerk in echten Maßen (Halle 30 x 16 x 9 m, Kesselhaus 17 m, Kamine 34 und 29 m, Speicher 21 m), Jana, Drohne (0,38 m).
- `tex/`: Bildschirme aus der Business-Demo (Uhr auf 15.03.2027 gestellt, `aufnahme/`), Tabelle, Chat und Zettel selbst gebaut. Alle Daten erfunden.
- Himmel: Poly Haven `abandoned_tank_farm_05` (CC0). Auftrag als Vorlage: `render-auftraege/2026-12-31-heizwerk-11-start.json`.
- Fertig machen: `film.py schnitt` auf der Karte, `roh.mp4` abholen, dann `titel-ton/fertig.sh ROHFILM ZIEL.mp4` (Überschriften, Ton aus dem alten Reel plus Geräusche, 3D-End-Screen). Arbeitsplatz `/home/claude/w/tr` = Kopie von `werkstatt/teilbare-reels` mit `npm install`.
- Gerechnet am 31.12.2026: 160 Strahlen, Rauschgrenze 0,02, 8 bis 13 s je Bild, 8 Aufgaben, 22:34 bis 23:37 Uhr. Ergebnis: `reels/2027-03-02-wer-fliegt-morgen-3d/`.
