# Reel 09 „Über Nacht“ (Blender, Grafikkarte, Probebilder 01.01.2027)
Schnitte auf 116,2 BPM wie Reel 03 bis 08 (719 Bilder). Name in der Automatik: `ueber-nacht`.
- `n9.py A,B,C,D,E,F|alle|schnitt`, baut auf `b6.py`, `film6.py` (Reel 06), `k7.py` (Reel 07), `t8.py` und `stadt.py` (Reel 08) auf. `holen.sh` lädt die Vorlagen (Poly Haven, CC0). Vollständiger Auftrag samt `inhalt`: `render-auftraege/2027-01-01-ueber-nacht-12-start.json`. Für den Film `n9.py alle`, ohne `NUR` und `NEU`, `aufgaben` 9, `minuten` 60, einmal `leeren`.
- Klein im Chat: `HD=1k W=360 SP=20 NEU=1 AUS=/tmp/k NUR=205 python3 n9.py B`, braucht `/home/claude/nacht`, `tueren`, `klartext`, `runden` als Verweise und `bpy==5.3.1`.
- A Drohne landet am Abend, B Nacht im Zeitraffer und Kuppel, C gleicher Platz am Morgen, D Handy auf dem Tisch, E Fallschirme öffnen sich, F Pilot schaut zu, Drohne bleibt im Rucksack.
- Wiederverwendbar: `ort.py` (Anhöhe mit Picknicktisch und Baum, Tal, Dorf, Wälder aus gescannten Bäumen, fünf Tageszeiten mit `welt`/`setz`, Dunst nach Entfernung ohne Rauschen mit `luft`, `Kuppel`), `springer.py` (Flächenfallschirm mit Öffnung, fünf Farben), `weit()` (Wiese von oben ohne Raster), `kopf()` (Blick nach oben).
- Dunst bei Bäumen nur mit dem Alpha der Blätter mischen, sonst leuchten die durchsichtigen Flächen. Springer vor dem Piloten laden (Objektnamen).
- Handybild `schirm09.html` nach der Web-App (`NotamList.tsx`, `de.json`, 01.01.2027), Beispieldaten. Die Einordnung in Klartext ist Pro, ohne Pro steht dort der Originaltext.
- Gemessen bei 1080x1920, 128 Strahlen: A 22 bis 30, B 16 bis 31, C 23 bis 29, D 19 bis 24, E 18 bis 25, F 24 bis 32 s je Bild.
- Film gerechnet am 01.01.2027: 719 Bilder, 9 Aufgaben, 93 Minuten, höchstens 3 Karten gleichzeitig (also höchstens 4,7 Kartenstunden). Schnitt über `python3 n9.py schnitt`, Titel `titel.py ORDNER full`, Ton `ton.py Weitblick.mp3`, Zusammenbau mit `../reel-06-zehntausend-runden/film.sh`. Kein Flackern gefunden.
- Im Handybild steht 15. bis 16.05.2027. Für einen anderen Termin Datum in `schirm09.html` ändern, `schirm.py` laufen lassen und nur Szene D (Bilder 372 bis 495) neu rechnen.
- Ton: ruhiger Teil von Weitblick bis Schlag 40, Einsatz mit den Fallschirmen. Nur gemessen, nicht gehört.
