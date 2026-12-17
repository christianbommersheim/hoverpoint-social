# Hoverpoint-Quartett (Länder mit amtlichen Geozonen)

Karussell 4:5 (1080×1350) in zwei Teilen à 14 Bildern (Instagram erlaubt höchstens 20), dazu je ein Reel 9:16 mit Schlussbild und je ein PDF für LinkedIn-Dokumentkarussells.

1. Ordner kopieren, `npm install`, `img/` mit logo0, logo1, cool, zwinkert, winkt aus `werkstatt/teilbare-reels/img/` anlegen.
2. Länderdaten in `build.mjs` (Fläche, Einwohner, Gipfel, Hauptstadt, Texte, Geozonen-Quelle). Regeltexte stammen aus `assets/data/hoverpoint_drohnen_regeln.json` im App-Repo (vereinfacht). `node build.mjs` schreibt data.json.
3. `python3 -m http.server 8124`, dann `python3 shot.py png cover1 A1 …` (Seiten: cover1, cover2, A1–F4, E4 = Joker, end1, end2).
4. Reel: `python3 reel.py 1` bzw. `2`, Ton mit `audio_quartett.py` (braucht audio_shop.py aus teilbare-reels), Schlussbild mit `splice.py` aus teilbare-reels anhängen.

Neues Land: in die passende Gruppe aufnehmen oder Joker ersetzen; Zahlen 23/28 auf Joker, Titel und Schlussseite mitziehen.

## Version 2 (16.12.2026, Christian: „etwas besser ausarbeiten“)
Spielbare Karten im Format 63 × 88 mm: `build2.mjs` → data2.json, `card2.html` (Modus `m=slide` 1080×1350 oder `m=print` 900×1257), Illustrationen in `scenes.js`, Fotos mit `python3 shot2.py slide|print <ordner> id …` (zusätzlich `rules`, `back`). Werte: Platz zum Fliegen (▼), längster Flugtag, Versicherungspflicht privat (Rang), Küste (Karte 1:10 Mio.), Bergpanorama (▲). Druckbogen A4 3×3 mit Rückseiten gespiegelt (beidseitig, lange Kante).

## Rumänien (17.12.2026, Christian: „um Rumänien erweitern und als neuestes Land besonders hervorheben“)
- Rumänien = Karte **F5** (Gruppe F hat jetzt fünf Karten, in der Quartett-Variante reichen dort vier). Goldenes Band „NEU · Land Nr. 24“, goldener Innenrahmen, „Neu dabei“ in der Kopfzeile. Szene `karpaten` (Burg, Transfăgărășan-Serpentinen). Geozonen-Quelle ROMATSA (Auflage der Freigabe).
- 24 statt 23 Länder auf Titel, Joker („Neuestes Land: Rumänien“ statt der Zahl angefragter Länder), Schlussseiten. Teil 2: Rumänien direkt nach dem Titel (16 Bilder).
- Reels: `reel3.py`, Musik `audio_schnitt.py` (teilbare-reels) mit Schnitten bei k·3,8+0,2 s, Tonart a, dann `splice.py … endcard`. Druckbogen: 26 Vorderseiten auf 3 Bögen.
